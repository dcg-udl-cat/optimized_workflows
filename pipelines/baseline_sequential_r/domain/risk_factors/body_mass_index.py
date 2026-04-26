from dataclasses import dataclass
from enum import Enum


class BodyWeightGroup(Enum):
    NORMAL = "normal"
    OVERWEIGHT = "overweight"
    OBESITY = "obesity"


@dataclass(frozen=True)
class BodyMassIndex:
    value: float

    def get_group(self) -> BodyWeightGroup:
        if self.value < 25.0:
            return BodyWeightGroup.NORMAL
        if 25.0 <= self.value < 30.0:
            return BodyWeightGroup.OVERWEIGHT
        if self.value >= 30.0:
            return BodyWeightGroup.OBESITY
        raise Exception(f"Not allowed group {self.value}")

    @staticmethod
    def default() -> "BodyMassIndex":
        return BodyMassIndex(23.5)
