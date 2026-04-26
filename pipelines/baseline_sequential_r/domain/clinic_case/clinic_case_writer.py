from abc import ABC, abstractmethod
from typing import List

from domain.clinic_case.clinic_case_person import ClinicCasePerson


class ClinicCaseWriter(ABC):
    @abstractmethod
    def write_all_cases(self, cases: List[ClinicCasePerson]):
        pass
