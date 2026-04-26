from abc import ABC, abstractmethod
from typing import List, Optional

from domain.exposition.year import Year
from domain.person.cip import Cip


class CancerRepository(ABC):
    @abstractmethod
    def get_cancer_year_from(self, cip: Cip) -> Optional[List[Year]]:
        pass
