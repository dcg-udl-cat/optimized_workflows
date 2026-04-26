from typing import Any, Dict, Union

from bson import Binary

from domain.cox_analysis.cox_result import (
    CoxResult,
    CoxVariables,
    CoxVariablesSummary,
    PrCode,
    Test,
)
from domain.debug.logger import Logger
from domain.results.results import FailedResult, Result
from domain.results.results_repository import ResultsRepository
from infra.common.mongo_connection import MongoConnection


class MongoResultsRepository(ResultsRepository):

    RESULTS_COLLECTION = "results_cox_analysis"

    def __init__(self, logger: Logger):
        self.logger = logger

    def insert(self, result: Result):
        with MongoConnection(logger=self.logger) as mongo_db:
            collection = mongo_db[MongoResultsRepository.RESULTS_COLLECTION]
            collection.insert_one(
                {
                    "cancers": result.cancers,
                    "medicine": result.medicine,
                    "result_type": "data",
                    "cox_result": MongoResultsRepository._get_cox_result_dict_from(result.results),
                    "significant": result.significant,
                }
            )

    def insert_failed_result(self, result: FailedResult):
        with MongoConnection(logger=self.logger) as mongo_db:
            collection = mongo_db[MongoResultsRepository.RESULTS_COLLECTION]
            with open(result.result_file, "rb") as f:
                encoded = Binary(f.read())
                collection.insert_one(
                    {
                        "cancers": result.cancers,
                        "medicine": result.medicine,
                        "result_type": "file",
                        "cox_result": encoded,
                        "significant": False,
                    }
                )

    @staticmethod
    def _get_cox_result_dict_from(result: CoxResult) -> Dict[str, Any]:
        return {
            "n": result.n,
            "number_of_events": result.number_of_events,
            "variables": MongoResultsRepository._get_variables_from(result.variables),
            "variables_summary": MongoResultsRepository._get_variables_summary_from(
                result.variables_summary
            ),
            "concordance": {"value": result.concordance.value, "se": result.concordance.se},
            "tests": {
                "likelihood_ratio_test": MongoResultsRepository._get_test_from(
                    result.tests.likelihood_ratio_test
                ),
                "wald_test": MongoResultsRepository._get_test_from(result.tests.wald_test),
                "score_logrank_test": MongoResultsRepository._get_test_from(
                    result.tests.score_logrank_test
                ),
            },
        }

    @staticmethod
    def _get_variables_from(variables: Dict[str, CoxVariables]) -> Dict[str, Any]:
        return {
            key: MongoResultsRepository._get_coxvariable_dict_from(value)
            for (key, value) in variables.items()
        }

    @staticmethod
    def _get_coxvariable_dict_from(variables: CoxVariables) -> Dict[str, Any]:
        return {
            "coef": variables.coef,
            "exp_coef": variables.exp_coef,
            "se_coef": variables.se_coef,
            "z": variables.z,
            "pr": MongoResultsRepository._get_prcode_dict_from(variables.pr),
        }

    @staticmethod
    def _get_prcode_dict_from(pr: PrCode) -> Dict[str, Union[str, Dict[str, Any]]]:
        return {
            "value": pr.value,
            "significative_code": {"type": pr.sign.name, "value": pr.sign.value},
        }

    @staticmethod
    def _get_variables_summary_from(variables: Dict[str, CoxVariablesSummary]) -> Dict[str, Any]:
        return {
            key: MongoResultsRepository._get_coxvariable_summary_from(value)
            for (key, value) in variables.items()
        }

    @staticmethod
    def _get_coxvariable_summary_from(variable_summary: CoxVariablesSummary) -> Dict[str, float]:
        return {
            "exp_coef": variable_summary.exp_coef,
            "exp_negative_coef": variable_summary.exp_negative_coef,
            "lower_95": variable_summary.lower_95,
            "upper_95": variable_summary.upper_95,
        }

    @staticmethod
    def _get_test_from(test: Test) -> Dict[str, Union[float, str, int]]:
        return {"test": test.test, "df": test.df, "p": test.p}
