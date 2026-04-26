from dataclasses import dataclass

from domain.risk_factors.body_mass_index import BodyMassIndex
from domain.risk_factors.human_habits import HumanHabits


@dataclass(frozen=True)
class RiskFactors:
    bmi: BodyMassIndex
    habits: HumanHabits
