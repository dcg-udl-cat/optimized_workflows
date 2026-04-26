from abc import ABC, abstractmethod
from typing import Set


class MedicineRepository(ABC):
    @abstractmethod
    def get_all_medicines(self) -> Set[str]:
        pass
