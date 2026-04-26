from dataclasses import dataclass

from domain.exposition.exposition_calculator import ExpositionCalculator
from domain.person.person import Person
from domain.risk_factors.risk_factors import RiskFactors


@dataclass(frozen=True)
class ClinicCasePerson:
    person: Person
    exposition: ExpositionCalculator
    risk_factors: RiskFactors
