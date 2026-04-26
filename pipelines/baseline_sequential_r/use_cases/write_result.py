from typing import Optional, Callable

from domain.cox_analysis.cox_result import CoxResult
from domain.debug.logger import Logger
from domain.results.results import Result
from use_cases.input_parameters import InputParameters
from use_cases.repositories import ResultRepositories


class WriteResult:
    def __init__(
        self,
        params: InputParameters,
        repositories: ResultRepositories,
        logger: Logger,
        significant_result_strategy: Callable[[CoxResult], bool],
    ):
        self.medicine = params.medicine
        self.cancers = params.cancers
        self.logger = logger
        self.cox_repo = repositories.cox_repo
        self.result_repo = repositories.write_repository
        self.is_significant = significant_result_strategy

    def run(self):
        result: Optional[CoxResult] = self.cox_repo.get(
            cancers=self.cancers, medicine=self.medicine
        )
        if not result:
            self.logger.error(
                f"Couldn't find results for medicine: {self.medicine}"
                f"and cancers: {self.cancers}. Saving to database an error"
            )
            error_result = self.cox_repo.get_error_result(self.cancers, self.medicine)
            self.result_repo.insert_failed_result(error_result)
            return
        self.logger.info("Writing CoxResults to repository...")
        self.result_repo.insert(self._get_result(result))

    def _get_result(self, cox_result: CoxResult) -> Result:
        return Result(
            cancers=self.cancers,
            medicine=self.medicine,
            results=cox_result,
            significant=self.is_significant(cox_result),
        )
