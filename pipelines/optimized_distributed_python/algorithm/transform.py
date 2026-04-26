import pandas as pd


def get_cox_df(
    patients_df: pd.DataFrame,
    expositions_df: pd.DataFrame,
    cancers_df: pd.DataFrame,
    medicine: str,
    cancers: list[str],
    first_year: int,
) -> pd.DataFrame:
    cox_df = patients_df.copy(deep=True)  # Copy to reuse patients_df

    # Get with_cancer_df
    try:
        with_cancer_df = (
            cancers_df.loc[(slice(None), cancers), :]
            .reset_index()
            .groupby("id")
            .agg(first_year=("year", "min"))
        )
    except KeyError:
        with_cancer_df = pd.DataFrame(columns=["first_year"])

    # Get exposed_df
    try:
        exposed_df = (
            expositions_df.loc[(slice(None), medicine, slice(None)), :]
            .reset_index()
            .groupby("id")
            .agg(
                first_year=("year", "min"),
                last_year=("year", "max"),
                dosis_mean=("dosis", "mean"),
                years_exposed=("year", "count"),
            )
        )
    except KeyError:
        exposed_df = pd.DataFrame(
            columns=["first_year", "last_year", "dosis_mean", "years_exposed"]
        )

    # Calculate has_cancer using default-value assignment (faster than isin):
    # assign the majority value first, then overwrite only the minority subset.
    cox_df["has_cancer"] = False
    cox_df.loc[with_cancer_df.index, "has_cancer"] = True

    # Binary exposition feature: True when >= 5 years exposure with mean dose >= 30 DDD.
    # Name matches the covariate expected by cox_analysis.is_significant().
    cox_df["yearsExpositionMore5"] = cox_df.index.isin(
        exposed_df[(exposed_df["years_exposed"] >= 5) & (exposed_df["dosis_mean"] >= 30)].index
    )

    # Set last_observed_year for patients with cancer
    cox_df.loc[with_cancer_df.index, "last_observed_year"] = with_cancer_df["first_year"]

    # Set observed years range for case_2 (!cancer & exposed)
    case_2_df = exposed_df[~exposed_df.index.isin(with_cancer_df.index)]
    cox_df.loc[case_2_df.index, "first_observed_year"] = case_2_df["first_year"]
    cox_df.loc[case_2_df.index, "last_observed_year"] = case_2_df["last_year"]

    # Set first_observed_year for case_3 (!cancer & !exposed)
    case_3_ids = with_cancer_df.index.difference(exposed_df.index)
    cox_df.loc[case_3_ids, "first_observed_year"] = first_year

    # Calculate observed_years
    cox_df["observed_years"] = (
        cox_df["last_observed_year"] - cox_df["first_observed_year"]
    ).astype("uint8")

    cox_df = cox_df.drop(columns=["first_observed_year", "last_observed_year"])

    return cox_df
