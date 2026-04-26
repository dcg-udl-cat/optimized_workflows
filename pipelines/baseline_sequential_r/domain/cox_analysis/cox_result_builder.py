from typing import Dict, Optional, cast

from domain.cox_analysis.cox_result import (
    Concordance,
    CoxResult,
    CoxVariables,
    CoxVariablesSummary,
    Tests,
)
from domain.debug.logger import Logger


class CoxResultBuilder:
    def __init__(self):
        self.n: Optional[int] = None
        self.number_of_events: Optional[int] = None
        self.variables: Optional[Dict[str, CoxVariables]] = None
        self.variables_summary: Optional[Dict[str, CoxVariablesSummary]] = None
        self.concordance: Optional[Concordance] = None
        self.tests: Optional[Tests] = None

    def add_n(self, n: Optional[int]) -> "CoxResultBuilder":
        self.n = n
        return self

    def add_number_of_events(self, number_of_events: Optional[int]) -> "CoxResultBuilder":
        self.number_of_events = number_of_events
        return self

    def add_variables(self, variables: Optional[Dict[str, CoxVariables]]) -> "CoxResultBuilder":
        self.variables = variables
        return self

    def add_variables_summary(
        self, variables_summary: Optional[Dict[str, CoxVariablesSummary]]
    ) -> "CoxResultBuilder":
        self.variables_summary = variables_summary
        return self

    def add_concordance(self, concordance: Optional[Concordance]) -> "CoxResultBuilder":
        self.concordance = concordance
        return self

    def add_tests(self, tests: Optional[Tests]) -> "CoxResultBuilder":
        self.tests = tests
        return self

    def build(self, logger: Logger) -> Optional[CoxResult]:
        if not self.n:
            logger.error("No N parameter found while building CoxResult")
        if not self.number_of_events:
            logger.error("No number_of_events parameter found while building CoxResult")
        if not self.variables:
            logger.error("No Cox variables found while building CoxResult")
        if not self.variables_summary:
            logger.error("No cox variables summaries found while building CoxResult")
        if not self.concordance:
            logger.error("No concordance found while building CoxResult")
        if not self.tests:
            logger.error("No tests found while building CoxResult")
        if not all(
            (
                self.n,
                self.number_of_events,
                self.variables,
                self.variables_summary,
                self.concordance,
                self.tests,
            )
        ):
            return None
        return CoxResult(
            n=cast(int, self.n),
            number_of_events=cast(int, self.number_of_events),
            variables=cast(Dict[str, CoxVariables], self.variables),
            variables_summary=cast(Dict[str, CoxVariablesSummary], self.variables_summary),
            concordance=cast(Concordance, self.concordance),
            tests=cast(Tests, self.tests),
        )
