from dataclasses import dataclass
from typing import Dict, Iterable, List

from domain.exposition.defined_daily_dose import DefinedDailyDose
from domain.exposition.year import Year


@dataclass(frozen=True)
class Exposition:
    year: Year
    dose: DefinedDailyDose


class MedicineHistorical:
    def __init__(self):
        self.historical: Dict[Year, Dict[str, int]] = {}

    def add_year_history(self, year: Year, medicines: Dict[str, int]):
        self.historical[year] = medicines

    def get_medicine_exposition(self, medicine: str) -> List[Exposition]:
        return [
            Exposition(year, DefinedDailyDose(medicines.get(medicine)))  # type: ignore
            for year, medicines in self.historical.items()
            if medicine in medicines
        ]

    def total_years_with_medicine(self, medicine: str) -> int:
        exposition: List[Exposition] = self.get_medicine_exposition(medicine)
        return len(exposition)

    def get_year_first_medicine(self) -> Year:
        return min(self._get_years_exposition_all_medicines())  # type: ignore

    def get_year_last_medicine(self) -> Year:
        return max(self._get_years_exposition_all_medicines())  # type: ignore

    def get_year_first_medicine_from(self, medicine: str) -> Year:
        return min(self._get_years_exposition(medicine))  # type: ignore

    def get_year_last_medicine_from(self, medicine: str) -> Year:
        return max(self._get_years_exposition(medicine))  # type: ignore

    def _get_years_exposition_all_medicines(self) -> Iterable[Year]:
        years: Iterable[Year] = list(self.historical.keys())
        if not years:
            raise Exception("Not medicine inside the historical, cannot get last one")
        return years

    def _get_years_exposition(self, medicine: str) -> Iterable[Year]:
        expositions: Iterable[Year] = [
            exposition.year for exposition in self.get_medicine_exposition(medicine)
        ]
        if not expositions:
            raise Exception(f"Medicine: {medicine} doesn't have any year in historical")
        return expositions
