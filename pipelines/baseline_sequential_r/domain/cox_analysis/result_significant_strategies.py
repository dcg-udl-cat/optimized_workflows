"""
This file contains all the different strategies that can be used for
detecting if a CoxResult is significant or not.
"""
from domain.cox_analysis.cox_result import CoxResult, CoxVariablesSummary

VARIABLE_EXPOSITION_OVER_5_YEARS = "category_years_expositionmore_5_years"


def exposition_strategy(cox_result: CoxResult) -> bool:
    variable_summary: CoxVariablesSummary = cox_result.variables_summary[
        VARIABLE_EXPOSITION_OVER_5_YEARS
    ]
    return (variable_summary.lower_95 > 1 and variable_summary.upper_95 > 1) or (
        variable_summary.lower_95 < 1 and variable_summary.upper_95 < 1
    )
