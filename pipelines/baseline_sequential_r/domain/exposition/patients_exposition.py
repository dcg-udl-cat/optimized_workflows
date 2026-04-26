from typing import Generator, List, Tuple

from domain.exposition.medicine_historical import MedicineHistorical
from domain.person.person import Person


class PatientsExposition:
    def __init__(self):
        self.patients: List[Tuple[Person, MedicineHistorical]] = []

    def add_patient(self, patient: Person, historical: MedicineHistorical):
        self.patients.append((patient, historical))

    def __iter__(self) -> Generator:
        for person, historical in self.patients:
            yield person, historical
