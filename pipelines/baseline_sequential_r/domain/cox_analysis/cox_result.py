from dataclasses import dataclass
from enum import Enum
from typing import Dict


class SignificativeCode(Enum):
    THREE_STAR = 0
    TWO_STAR = 0.001
    ONE_STAR = 0.01
    DOT = 0.05
    SPACE = 0.1
    EMPTY = 1


@dataclass(frozen=True, order=True)
class PrCode:
    value: str
    sign: SignificativeCode


@dataclass(frozen=True, order=True)
class CoxVariablesSummary:
    exp_coef: float
    exp_negative_coef: float
    lower_95: float
    upper_95: float


@dataclass(frozen=True, order=True)
class Concordance:
    value: float
    se: float


@dataclass(frozen=True, order=True)
class Test:
    test: float
    df: int
    p: str


@dataclass(frozen=True, order=True)
class Tests:
    likelihood_ratio_test: Test
    wald_test: Test
    score_logrank_test: Test


@dataclass(frozen=True, order=True)
class CoxVariables:
    coef: float
    exp_coef: float
    se_coef: float
    z: float
    pr: PrCode


@dataclass(frozen=True, order=True)
class CoxResult:
    n: int
    number_of_events: int
    variables: Dict[str, CoxVariables]
    variables_summary: Dict[str, CoxVariablesSummary]
    concordance: Concordance
    tests: Tests
