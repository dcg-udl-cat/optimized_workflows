from dataclasses import dataclass

from domain.person.age import Age
from domain.person.cip import Cip
from domain.person.gender import Gender


@dataclass(frozen=True)
class Person:
    cip: Cip
    gender: Gender
    age: Age
