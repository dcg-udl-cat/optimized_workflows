from pathlib import Path

import numpy as np
import pandas as pd
import typer
from data_types import (
    AGE_GROUP_50_59,
    AGE_GROUP_60_69,
    AGE_GROUP_70_79,
    AGE_GROUP_80_89,
    AGE_GROUP_90_110,
    BMI_GROUP_NORMAL,
    BMI_GROUP_OBESITY,
    BMI_GROUP_OVERWEIGHT,
    FEMALE,
    MALE,
    Patient,
)
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from typing_extensions import Annotated

try:
    import pyarrow as pa
    from pymongoarrow.api import find_pandas_all
    from pymongoarrow.schema import Schema

    HAS_PYMONGOARROW = True
except ImportError:
    HAS_PYMONGOARROW = False

current_path = Path(__file__).parent

load_dotenv(override=True)

if HAS_PYMONGOARROW:
    # -----------------------------------------------------------------------
    # PyArrow schema for BSON→columnar deserialization (matches flattened
    # schema). Using pymongoarrow avoids manual cursor iteration and reduces
    # deserialization overhead compared to the default PyMongo conversion.
    # -----------------------------------------------------------------------
    _EXPOSITION_STRUCT = pa.struct([
        pa.field("atc", pa.string()),
        pa.field("year", pa.int32()),
        pa.field("dosis", pa.float64()),
    ])

    _CANCER_STRUCT = pa.struct([
        pa.field("loc3", pa.string()),
        pa.field("data_inc_pobl", pa.timestamp("ms")),
    ])

    _PATIENT_SCHEMA = Schema({
        "gender": pa.string(),
        "age": pa.int32(),
        "bmi": pa.float64(),
        "diagnostics": pa.list_(pa.string()),
        "expositions": pa.list_(_EXPOSITION_STRUCT),
        "cancers": pa.list_(_CANCER_STRUCT),
    })


def _to_records(series: pd.Series) -> list:
    """Convert a Series of Arrow struct scalars or Python dicts to a list of dicts."""
    return [v.as_py() if hasattr(v, "as_py") else v for v in series]


def precalculate_data(
    patients_collection: Collection[Patient], first_year: int, last_year: int, data_path: Path
):
    query = {"province": 25, "age": {"$gte": 50}}
    projection = {
        "_id": 0,
        "gender": 1,
        "age": 1,
        "bmi": 1,
        "diagnostics": 1,
        "cancers": 1,
        "expositions": 1,
    }

    if HAS_PYMONGOARROW:
        print("Fetching data (single bulk read via pymongoarrow)...")
        raw_df = find_pandas_all(
            patients_collection,
            query,
            schema=_PATIENT_SCHEMA,
            projection=projection,
        )
    else:
        print("Fetching data (single bulk read via PyMongo fallback)...")
        docs = list(patients_collection.find(query, projection))
        raw_df = pd.DataFrame.from_records(
            docs,
            columns=["gender", "age", "bmi", "diagnostics", "cancers", "expositions"],
        )

        # Keep downstream explode operations predictable for missing arrays.
        for col in ["diagnostics", "cancers", "expositions"]:
            raw_df[col] = raw_df[col].apply(lambda v: v if isinstance(v, list) else [])

    # Assign sequential 1-based integer IDs (consistent with downstream joins).
    raw_df.index = pd.Index(range(1, len(raw_df) + 1), dtype=np.uint32, name="id")

    # ------------------------------------------------------------------
    # Step 1: Decompose the document into three normalised DataFrames
    # (patients, cancers, expositions) + a diagnostics auxiliary table.
    # This layout enables efficient columnar operations (Fig. split_df).
    # ------------------------------------------------------------------
    print("Decomposing into DataFrames...")

    # Patients — flat demographic fields
    patients_df = raw_df[["gender", "age", "bmi"]].copy()

    # Diagnostics — list<string> exploded to (id, diagnostic) pairs
    _diag = raw_df["diagnostics"].explode().dropna()
    diagnostics_df = _diag.rename("diagnostic").to_frame()

    # Cancers — list<struct{loc3, data_inc_pobl}> exploded to (id, loc3, year)
    _canc = raw_df["cancers"].explode().dropna()
    cancers_df = pd.DataFrame(_to_records(_canc), index=_canc.index)[["loc3", "data_inc_pobl"]]
    cancers_df = cancers_df.rename(columns={"data_inc_pobl": "year"})
    cancers_df["year"] = pd.to_datetime(cancers_df["year"]).dt.year

    # Expositions — list<struct{atc, year, dosis}> exploded to (id, atc, year, dosis)
    _exp = raw_df["expositions"].explode().dropna()
    expositions_df = pd.DataFrame(_to_records(_exp), index=_exp.index)[["atc", "year", "dosis"]]

    print("Casting data types...")

    patients_df = patients_df.astype({
        "gender": pd.CategoricalDtype(categories=[MALE, FEMALE]),
        "age": np.uint8,
    })

    cancers_df = cancers_df.astype({"year": np.uint16})

    expositions_df = expositions_df.astype({
        "year": np.uint16,
        "dosis": np.float32,
    })

    print("Creating indexes...")

    patients_df = patients_df.sort_index()
    cancers_df = cancers_df.set_index(["loc3", "year"], append=True).sort_index()
    expositions_df = expositions_df.set_index(["atc", "year"], append=True).sort_index()
    diagnostics_df = diagnostics_df.set_index("diagnostic", append=True).sort_index()

    print(f"Filtering values between {first_year} and {last_year}...")

    # Filter cancers values
    cancers_df = cancers_df.loc[(slice(None), slice(None), slice(first_year, last_year)), :]

    # Filter expositions values
    expositions_df = expositions_df.loc[(slice(None), slice(None), slice(first_year, last_year)), :]
    filtered_cancers_count = len(cancers_df)
    filtered_expositions_count = len(expositions_df)

    print("Adding columns...")

    # Add age_group
    patients_df["age_group"] = pd.cut(
        patients_df["age"],
        right=False,
        bins=[0, 60, 70, 80, 90, np.inf],
        labels=[
            AGE_GROUP_50_59,
            AGE_GROUP_60_69,
            AGE_GROUP_70_79,
            AGE_GROUP_80_89,
            AGE_GROUP_90_110,
        ],
    )

    # Add bmi_group
    patients_df["bmi"] = patients_df["bmi"].fillna(22.5)
    patients_df["bmi_group"] = pd.cut(
        patients_df["bmi"],
        right=False,
        bins=[0, 25, 30, np.inf],
        labels=[BMI_GROUP_NORMAL, BMI_GROUP_OVERWEIGHT, BMI_GROUP_OBESITY],
    )

    # Add drinking
    patients_df["drinking"] = False
    drinking_indexes = diagnostics_df[
        diagnostics_df.index.get_level_values("diagnostic") == "F10"
    ].index.get_level_values("id")
    patients_df.loc[drinking_indexes, "drinking"] = True

    # Add smoking
    patients_df["smoking"] = False
    smoking_indexes = diagnostics_df[
        diagnostics_df.index.get_level_values("diagnostic").isin(["F12", "Z72"])
    ].index.get_level_values("id")
    patients_df.loc[smoking_indexes, "smoking"] = True

    # Add diabetes
    patients_df["diabetes"] = False
    diabetes_indexes = diagnostics_df[
        diagnostics_df.index.get_level_values("diagnostic").isin(["E10", "E14"])
    ].index.get_level_values("id")
    patients_df.loc[diabetes_indexes, "diabetes"] = True

    # Add first_observed_year and last_observed_year
    expositions_range_df = (
        expositions_df.reset_index()
        .groupby("id")
        .agg(first_observed_year=("year", "min"), last_observed_year=("year", "max"))
    )
    expositions_range_df = expositions_range_df.fillna(
        {"first_observed_year": first_year, "last_observed_year": last_year}
    )
    patients_df = patients_df.join(expositions_range_df, how="left", on="id")

    # Select columns
    patients_df = patients_df[
        [
            "gender",
            "age_group",
            "bmi_group",
            "drinking",
            "smoking",
            "diabetes",
            "first_observed_year",
            "last_observed_year",
        ]
    ]

    # One-hot encoding categorical variables
    patients_df = pd.get_dummies(
        patients_df,
        columns=["gender", "age_group", "bmi_group"],
        drop_first=True,
    )

    print("Saving data...")

    data_path.mkdir(parents=True, exist_ok=True)

    cancers_path = data_path / f"cancers_{first_year}_{last_year}.parquet"
    expositions_path = data_path / f"expositions_{first_year}_{last_year}.parquet"
    patients_path = data_path / f"patients_{first_year}_{last_year}.parquet"

    # fastparquet + zstd compression — optimal format per file-format benchmarks (§3.6).
    cancers_df.to_parquet(cancers_path, engine="fastparquet", compression="zstd")
    expositions_df.to_parquet(expositions_path, engine="fastparquet", compression="zstd")
    patients_df.to_parquet(patients_path, engine="fastparquet", compression="zstd")

    print("")
    print("Precalculate summary")
    print(f"  Patients loaded: {len(patients_df)}")
    print(f"  Diagnostics rows: {len(diagnostics_df)}")
    print(f"  Expositions rows in range [{first_year}, {last_year}]: {filtered_expositions_count}")
    print(f"  Cancers rows in range [{first_year}, {last_year}]: {filtered_cancers_count}")
    print("  Output files:")
    print(f"    - {cancers_path.resolve()}")
    print(f"    - {expositions_path.resolve()}")
    print(f"    - {patients_path.resolve()}")


def main(
    mongo_uri: Annotated[str, typer.Option(envvar="MONGO_URI")],
    first_year: Annotated[int, typer.Argument(envvar="FIRST_YEAR")],
    last_year: Annotated[int, typer.Argument(envvar="LAST_YEAR")],
    mongo_database: Annotated[
        str, typer.Option(envvar="MONGO_DATABASE")
    ] = "pharmacy_cancer_logical",
    mongo_patients_collection: Annotated[
        str, typer.Option(envvar="MONGO_PATIENTS_COLLECTION")
    ] = "patients_analysis",
    data_path: Annotated[Path, typer.Option(envvar="DATA_PATH")] = Path("../data/precalculated"),
):
    data_path = current_path / data_path

    with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000) as mongo_client:
        database: Database = mongo_client[mongo_database]
        patients_collection: Collection[Patient] = database[mongo_patients_collection]

        if mongo_database not in mongo_client.list_database_names():
            raise ValueError(f"Database {mongo_database} not found")

        if mongo_patients_collection not in database.list_collection_names():
            raise ValueError(f"Collection {mongo_patients_collection} not found")

        precalculate_data(patients_collection, first_year, last_year, data_path)


if __name__ == "__main__":
    typer.run(main)
