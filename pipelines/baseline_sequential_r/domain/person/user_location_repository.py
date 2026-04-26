from abc import ABC, abstractmethod

from domain.person.cip import Cip


class UserLocationRepository(ABC):
    @abstractmethod
    def is_from_lleida(self, cip: Cip) -> bool:
        pass
