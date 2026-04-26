from abc import ABC, abstractmethod
from typing import Set


class CancersRepository(ABC):
    @abstractmethod
    def get_all_cancers(self) -> Set[str]:
        pass
