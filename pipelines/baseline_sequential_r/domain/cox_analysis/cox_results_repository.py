from abc import ABC, abstractmethod
from typing import List, Optional

from domain.cox_analysis.cox_result import CoxResult
from domain.results.results import FailedResult


class CoxRepository(ABC):
    @abstractmethod
    def get(self, cancers: List[str], medicine: str) -> Optional[CoxResult]:
        pass

    @abstractmethod
    def get_error_result(self, cancers: List[str], medicine: str) -> FailedResult:
        pass
