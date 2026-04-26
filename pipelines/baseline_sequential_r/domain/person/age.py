from dataclasses import dataclass
from enum import Enum


@dataclass
class _AgeRepresentation:
    binary: int
    string: str
    age_range: range


class AgeGroup(Enum):
    BETWEEN_50_59 = _AgeRepresentation(binary=1, string="50-59", age_range=range(50, 60))
    BETWEEN_60_69 = _AgeRepresentation(binary=2, string="60-69", age_range=range(60, 70))
    BETWEEN_70_79 = _AgeRepresentation(binary=3, string="70-79", age_range=range(70, 80))
    BETWEEN_80_89 = _AgeRepresentation(binary=4, string="80-89", age_range=range(80, 90))
    BETWEEN_90_110 = _AgeRepresentation(binary=5, string="90-110", age_range=range(90, 110))

    @staticmethod
    def from_age(age: int) -> "AgeGroup":
        for age_group in AgeGroup:
            if age in age_group.value.age_range:
                return age_group
        raise Exception(f"Age: {age} can't be created inside an Age Group")

    def minimum(self) -> int:
        return self.value.age_range.start

    def max(self) -> int:
        return self.value.age_range.stop

    def __str__(self) -> str:
        return self.value.string

    def __repr__(self) -> str:
        return self.__str__()

    def get_binary(self) -> int:
        return self.value.binary


@dataclass(frozen=True)
class Age:
    value: int

    def get_age_group(self) -> AgeGroup:
        return AgeGroup.from_age(self.value)
