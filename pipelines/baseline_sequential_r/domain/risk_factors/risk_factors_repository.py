from abc import ABC, abstractmethod

from domain.person.cip import Cip
from domain.risk_factors.risk_factors import RiskFactors


class RiskFactorsRepository(ABC):
    @abstractmethod
    def get_risk_factors(self, cip: Cip) -> RiskFactors:
        pass
