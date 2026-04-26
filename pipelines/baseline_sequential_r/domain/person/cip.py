from dataclasses import dataclass

from domain.person.invalid_cip_exception import InvalidCipException, InvalidScipException


@dataclass(frozen=True, order=True)
class Scip:
    value: str

    def __post_init__(self):
        if len(self.value) != 13:
            raise InvalidScipException(f"Illegal Scip: {self.value}, len: {len(self.value)}")


@dataclass(frozen=True, order=True)
class Cip:
    value: str

    def __post_init__(self):
        if len(self.value) != 14:
            raise InvalidCipException(f"Illegal Cip: {self.value}, len: {len(self.value)}")

    def get_scip(self) -> Scip:
        return Scip(self.value[:-1])
