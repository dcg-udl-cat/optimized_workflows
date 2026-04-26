from typing import Iterable, List, Optional

from domain.exposition.defined_daily_dose import DefinedDailyDose
from domain.exposition.medicine_historical import Exposition, MedicineHistorical
from domain.exposition.year import Year


class ExpositionCalculator:
    def __init__(
        self,
        years_of_exposition: MedicineHistorical,
        year_cancer: Optional[Iterable[Year]],
        medicine: str,
    ):
        self.historical: MedicineHistorical = years_of_exposition
        self.year_cancer: Optional[Iterable[Year]] = year_cancer
        self.has_cancer: bool = bool(year_cancer)
        self.medicine = medicine

    def get_ddd_exposition(self) -> DefinedDailyDose:
        years_of_exposition: List[Exposition] = self._get_exposition()
        if len(years_of_exposition) < 5:
            return DefinedDailyDose(0)
        doses = self._get_doses()
        total_exposition = sum(doses, DefinedDailyDose(0))
        return total_exposition / len(doses)

    def _get_doses(self) -> List[DefinedDailyDose]:
        return [exposition.dose for exposition in self._get_exposition()]

    def _get_exposition(self) -> List[Exposition]:
        years_of_exposition: List[Exposition] = self.historical.get_medicine_exposition(
            self.medicine
        )
        return [exposition for exposition in years_of_exposition if exposition.year < self._todo()]

    def _todo(self) -> Year:
        if self.has_cancer:
            return min(self.year_cancer)  # type: ignore
        return Year.get_last_year_studies()

    def get_category_exposition_years(self) -> str:
        years_of_exposition: List[Exposition] = self._get_exposition()
        if len(years_of_exposition) < 5:
            return "0_no_exposition"
        years_observed: int = self.get_years_observed()
        if years_observed <= 1:
            return "1_1_year"
        if 1 < years_observed < 5:
            return "2_2_5_year"
        return "3_5_years"

    def get_years_observed(self) -> int:
        years_of_exposition: List[Exposition] = self._get_exposition()
        if self.has_cancer and years_of_exposition:
            return self._get_years_cancer_and_exposition()
        if self.has_cancer and not years_of_exposition:
            return self._get_years_cancer_and_no_exposition()
        if not self.has_cancer and years_of_exposition:
            return self._get_years_no_cancer_and_exposition()
        return self._get_years_no_cancer_and_no_exposition()

    def _get_years_cancer_and_exposition(self) -> int:
        initial_year: Year = self.historical.get_year_first_medicine_from(self.medicine)
        final_year: Year = min(self.year_cancer)  # type: ignore
        if final_year < initial_year:
            return 0
        return final_year.get_difference(initial_year)

    def _get_years_cancer_and_no_exposition(self) -> int:
        initial_year: Year = Year.get_initial_year_studies()
        final_year: Year = min(self.year_cancer)  # type: ignore
        return final_year.get_difference(initial_year)

    def _get_years_no_cancer_and_exposition(self) -> int:
        initial_year: Year = self.historical.get_year_first_medicine_from(self.medicine)
        final_year: Year = self.historical.get_year_last_medicine_from(self.medicine)
        return final_year.get_difference(initial_year)

    def _get_years_no_cancer_and_no_exposition(self) -> int:
        initial_year: Year = Year.get_initial_year_studies()
        final_year: Year = self.historical.get_year_last_medicine()
        return final_year.get_difference(initial_year)

    def get_total_years_expositions(self) -> int:
        return len(self._get_doses())

    def categorize_total_years_expositions(self) -> str:
        ddd_exposition: DefinedDailyDose = self.get_ddd_exposition()
        if ddd_exposition.dose < 30:
            return "0_years"
        years_of_exposition: int = self.get_total_years_expositions()
        if years_of_exposition < 1:
            return "0_years"
        if years_of_exposition in range(1, 3):
            return "1-2_years"
        if years_of_exposition in range(3, 5):
            return "3-4_years"
        return "more_5_years"

    def __str__(self) -> str:
        return f"Has Cancer: {self.has_cancer}. Years of exposition: {self.historical}"

    def __repr__(self) -> str:
        return self.__str__()
