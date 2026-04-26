from typing import Union

import pandas as pd
from data_types import AnalysisResult
from lifelines import CoxPHFitter


def is_significant(cph: CoxPHFitter) -> bool:
    try:
        covariate = cph.summary.loc["yearsExpositionMore5"]
        lower_95 = covariate["exp(coef) lower 95%"]
        upper_95 = covariate["exp(coef) upper 95%"]
        return bool((lower_95 > 1 and upper_95 > 1) or (lower_95 < 1 and upper_95 < 1))
    except KeyError:
        return False


def calculate_cox_analysis(cox_df: pd.DataFrame) -> Union[CoxPHFitter, Exception]:
    try:
        assert "yearsExpositionMore5" in cox_df.columns, (
            "Column 'yearsExpositionMore5' missing from cox_df; check transform.get_cox_df."
        )
        # Efron tie-handling, no penalization, no stratification — matches the
        # R coxph() baseline described in the paper (Section: IPC Elimination).
        cph = CoxPHFitter(penalizer=0.1)
        cph.fit(cox_df, duration_col="observed_years", event_col="has_cancer")
        return cph
    except Exception as e:
        return e


def parse_cox_analysis(
    cph: Union[CoxPHFitter, Exception], medicine: str, cancers: list[str]
) -> AnalysisResult:
    if isinstance(cph, Exception):
        return {
            "medicine": medicine,
            "cancers": cancers,
            "significant": False,
            "error": str(cph),
        }

    results = {}
    results["medicine"] = medicine
    results["cancers"] = cancers
    results["significant"] = is_significant(cph)
    results["cox_result"] = {}
    results["cox_result"]["n"] = len(cph.event_observed)
    results["cox_result"]["number_of_events"] = int(cph.event_observed.sum())
    results["cox_result"]["variables"] = cph.summary.to_dict()
    return results


def print_cox_analysis(cph: Union[CoxPHFitter, Exception]) -> None:
    if isinstance(cph, Exception):
        print(f"Error: {cph}")
        return

    cph.print_summary()
