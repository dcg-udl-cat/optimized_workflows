from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Year:
    year: int

    @staticmethod
    def get_last_year_studies() -> "Year":
        return Year(2017)

    @staticmethod
    def get_initial_year_studies() -> "Year":
        return Year(2007)

    def get_difference(self, other: "Year") -> int:
        return (self.year - other.year) + 1
