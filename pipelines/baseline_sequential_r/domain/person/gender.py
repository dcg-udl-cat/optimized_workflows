from dataclasses import dataclass
from enum import Enum
from typing import Optional


@dataclass
class _GenderRepresentation:
    string: str
    binary: int


class Gender(Enum):
    FEMALE = _GenderRepresentation(binary=0, string="Female")
    MALE = _GenderRepresentation(binary=1, string="Male")

    def get_binary(self) -> int:
        return self.value.binary

    @staticmethod
    def from_string(gender: Optional[str]) -> "Gender":
        for current in Gender:
            if current.value.string == gender:
                return current
        raise ValueError(f"Couldn't create gender from string: {gender}")

    def __str__(self) -> str:
        return self.value.string

    def __repr__(self) -> str:
        return self.__str__()
