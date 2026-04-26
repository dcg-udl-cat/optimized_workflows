from abc import ABC, abstractmethod

from domain.exposition.patients_exposition import PatientsExposition
from domain.person.age import AgeGroup


class MedicineExpositionRepository(ABC):
    @abstractmethod
    def get_exposition_from(self, medicine: str, age_group: AgeGroup) -> PatientsExposition:
        pass
