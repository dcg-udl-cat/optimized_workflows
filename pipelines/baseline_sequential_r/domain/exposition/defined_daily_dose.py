from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DefinedDailyDose:
    dose: float

    def get_category(self) -> str:
        return "1_exposition" if self.has_exposition() else "0_no_exposition"

    def has_exposition(self) -> bool:
        return self.dose >= 30.0

    def get_numerical(self) -> int:
        if self.dose == 0.0:
            return 0
        if self.dose < 28.0:
            return 1
        if 28.0 <= self.dose <= 83.0:
            return 2
        if self.dose > 83.0:
            return 3
        raise Exception(f"Numerical daily dose is None or something like that: {self.dose}")

    def __add__(self, other: Any) -> "DefinedDailyDose":
        if isinstance(other, DefinedDailyDose):
            return DefinedDailyDose(self.dose + other.dose)
        raise ValueError(f"Adding DefinedDailyDose to: {type(other)}")

    def __truediv__(self, other: Any) -> "DefinedDailyDose":
        if isinstance(other, DefinedDailyDose):
            return DefinedDailyDose(self.dose / other.dose)
        if isinstance(other, int):
            return DefinedDailyDose(self.dose / other)
        raise ValueError(f"Dividing DefinedDailyDose to: {type(other)}")
