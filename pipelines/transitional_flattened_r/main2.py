import csv
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Literal, TypedDict

import typer
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from typing_extensions import Annotated

load_dotenv(override=True)  # Load environment variables from .env file


class Cancer(TypedDict):
    loc3: str
    ltum3: str
    data_inc_pobl: datetime


class Exposition(TypedDict):
    year: int
    atc: str
    dosis: float


class Patient(TypedDict):
    _id: str  # CIP
    id: int
    gender: Literal["Male", "Female"]
    age: int
    bmi: float
    province: int
    expositions: list[Exposition]
    diagnostics: list[str]  # list[ICD10]
    cancers: list[Cancer]


def get_age_group(age: int):
    if age < 60:
        return "50-59"
    if age < 70:
        return "60-69"
    if age < 80:
        return "70-79"
    if age < 90:
        return "80-89"
    return "90-110"


def get_imc_group(imc: float):
    if imc < 25:
        return "normal"
    if imc < 30:
        return "overweight"
    return "obesity"


def get_is_drinking(diagnostics: list[str]):
    return "Yes" if ("F10" in diagnostics) else "No"


def get_is_smoking(diagnostics: list[str]):
    return "Yes" if any(x in ["F12", "Z72"] for x in diagnostics) else "No"


def get_is_diabetes(diagnostics: list[str]):
    return "Yes" if any(x in ["E10", "E14"] for x in diagnostics) else "No"


def get_numeric_cancer(cancers: list[Cancer]):
    return 1 if cancers else 0


def get_years_observed(
    expositions: list[Exposition],
    cancers: list[Cancer],
    first_observed_year: int,
    last_observed_year: int,
    first_year_exposition: int,
    last_year_exposition: int
):
    if expositions:
        #first_exposition_year = min(expositions, key=lambda x: x["year"])["year"]
        first_exposition_year = first_year_exposition
        if cancers:
            first_cancer_year = min(cancers, key=lambda x: x["data_inc_pobl"])["data_inc_pobl"].year
            return (min(first_exposition_year, first_cancer_year), first_cancer_year)
        #return (first_exposition_year, last_observed_year)
        first_exposition_year = min(expositions, key=lambda x: x["year"])["year"]
        last_exposition_year = max(expositions, key=lambda x: x["year"])["year"]
        return first_exposition_year, last_exposition_year

    if cancers:
        first_cancer_year = min(cancers, key=lambda x: x["data_inc_pobl"])["data_inc_pobl"].year
        return (first_observed_year, first_cancer_year)
    
    
    if last_year_exposition > last_observed_year:
        return (first_year_exposition, last_observed_year)
    return (first_year_exposition, last_year_exposition)


def get_category_years_exposition(expositions: list[Exposition], last_observed_year: int):
    filtered_expositions = list(filter(lambda x: x["year"] <= last_observed_year, expositions))

    if not filtered_expositions:
        return "0_years"

    ddd_mean = sum(map(lambda x: x["dosis"], filtered_expositions)) / len(filtered_expositions)
    if ddd_mean < 30:
        return "0_years"

    years_exposition = len(filtered_expositions)

    if years_exposition < 5:
        return "0_years"
    return "more_5_years"


def get_row(patient: Patient, start_year: int, end_year: int):
    cip = patient.get("_id", None)
    gender = patient.get("gender", None)
    age = patient.get("age", None)
    bmi = patient.get("bmi", 23.5)
    diagnostics = patient.get("diagnostics", [])
    cancers = patient.get("cancers", []) or []
    expositions = patient.get("expositions", []) or []
    first_year_exposition = patient.get("first_year_exposition", None)
    last_year_exposition = patient.get("last_year_exposition", None)



    first_year_observed, last_year_observed = get_years_observed(
        expositions, cancers, start_year, end_year, first_year_exposition, last_year_exposition
    )
    years_observed = last_year_observed - first_year_observed + 1

    return [
        cip,
        gender,
        get_age_group(age) if age else None,
        get_category_years_exposition(expositions, last_year_observed),
        get_imc_group(bmi),
        years_observed,
        get_numeric_cancer(cancers),
        get_is_drinking(diagnostics),
        get_is_smoking(diagnostics),
        get_is_diabetes(diagnostics)
    ]


def main(
    icd10: Annotated[list[str], typer.Argument()],
    atc: Annotated[str, typer.Argument()],
    database: Annotated[str, typer.Option()],
    collection: Annotated[str, typer.Option()],
    first_observed_year: Annotated[int, typer.Option()],
    last_observed_year: Annotated[int, typer.Option()],
    mongo_uri: Annotated[str, typer.Option(envvar="MONGO_URI")] = "mongodb://127.0.0.1:27017",
):
    mongo_client: MongoClient = MongoClient(mongo_uri)
    patients_collection: Collection[Patient] = mongo_client[database][collection]

    # 1. Fetch patient data

    patients = patients_collection.aggregate(
        [   
            {"$match": {"province": 25, "age": {"$gte": 50}}},
            {
                "$addFields": {
                    "expositions": {
                        "$filter": {
                            "input": "$expositions",
                            "as": "exp",
                            "cond": {
                                "$and": [
                                    {"$gte": ["$$exp.year", first_observed_year]},
                                    {"$lte": ["$$exp.year", last_observed_year]},
                                    {"$eq": ["$$exp.atc", atc]},
                                ]
                            },
                        }
                    },
                    "cancers": {
                        "$filter": {
                            "input": "$cancers",
                            "as": "cancer",
                            "cond": {"$or": [{"$eq": ["$$cancer.loc3", x]} for x in icd10]},
                        }
                    },
                    "first_year_exposition" : {
                        "$min": "$expositions.year"
                    },
                    "last_year_exposition": {
                        "$max": "$expositions.year"
                    }
                }
            },
            {
                "$project": {
                    "gender": 1,
                    "age": 1,
                    "bmi": 1,
                    "diagnostics": 1,
                    "cancers": 1,
                    "expositions": 1,
                    "_id": 1,
                    "first_year_exposition": 1,
                    "last_year_exposition": 1
                }
            },
        ]
    )

    # 2. Generate CSV file

    output_folder = Path("./tmp")
    output_folder.mkdir(exist_ok=True)

    data_file = output_folder / f"{'_'.join(icd10)}_{atc}.csv"
    results_file = output_folder / f"{'_'.join(icd10)}_{atc}_results.txt"

    with open(data_file, "w", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile, delimiter=",")
        writer.writerow(
            [
                "cip",
                "gender",
                "age_group",
                "category_years_exposition",
                "imc_group",
                "years_observed",
                "numeric_cancer",
                "drinking",
                "smoking",
                "diabetes"
            ]
        )
        writer.writerows(
            get_row(patient, first_observed_year, last_observed_year) for patient in patients
        )

    # 3. Run R analysis

    subprocess.run(["./r_analysis/run_analysis.sh", data_file, results_file], check=True)


if __name__ == "__main__":
    typer.run(main)
