from dataclasses import dataclass
from typing import List

from domain.cox_analysis.cox_result import CoxResult


@dataclass(frozen=True, order=True)
class Result:
    cancers: List[str]
    medicine: str
    results: CoxResult
    significant: bool


@dataclass(frozen=True, order=True)
class FailedResult:
    cancers: List[str]
    medicine: str
    result_file: str
