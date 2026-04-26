from os.path import exists
from typing import List, Optional

from domain.cox_analysis.cox_result import CoxResult
from domain.cox_analysis.cox_result_builder import CoxResultBuilder
from domain.cox_analysis.cox_results_repository import CoxRepository
from domain.debug.logger import Logger
from domain.results.results import FailedResult
from infra.cox_analysis.file_cox_results_parser import CoxFileParser


class FileCoxResultsRepository(CoxRepository):
    def __init__(self, logger: Logger, file: str):
        self.logger = logger
        self.file = file

    def get(self, cancers: List[str], medicine: str) -> Optional[CoxResult]:
        lines: Optional[List[str]] = self._get_file_lines()
        if not lines:
            self.logger.error(
                f"File of CoxResults ({self.file}) doesn't exist or doesn't have any lines"
            )
            return None

        cox_result_builder = CoxResultBuilder()
        try:
            cox_result_builder.add_n(CoxFileParser.get_n(lines[3]))
            cox_result_builder.add_number_of_events(CoxFileParser.get_number_events(lines[3]))
            cox_result_builder.add_variables(CoxFileParser.get_coxvariables(lines[6:29]))
            cox_result_builder.add_variables_summary(
                CoxFileParser.get_coxvariables_summary(lines[33:44])
            )
            cox_result_builder.add_concordance(CoxFileParser.get_concordance(lines[45]))
            cox_result_builder.add_tests(CoxFileParser.get_tests(lines[46:49]))
        except IndexError:
            pass
        return cox_result_builder.build(logger=self.logger)

    def get_error_result(self, cancers: List[str], medicine: str) -> FailedResult:
        return FailedResult(cancers=cancers, medicine=medicine, result_file=self.file)

    def _get_file_lines(self) -> Optional[List[str]]:
        if not exists(self.file):
            return None
        with open(self.file, "r", encoding="utf-8") as file:
            return file.readlines()
