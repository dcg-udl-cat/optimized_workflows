from typing import Dict, Set, cast

from pymongo.cursor import Cursor

from domain.debug.logger import Logger
from domain.exposition.medicine_repository import MedicineRepository
from infra.common.mongo_connection import MongoConnection


class MongoMedicineRepository(MedicineRepository):
    def __init__(self, logger: Logger):
        self.logger = logger

    def get_all_medicines(self) -> Set[str]:
        self.logger.info("Fetching all the medicines atc7 names")
        return self._get_all_medicines("patients_medicines_exposition_atc7")

    def _get_all_medicines(self, name_repo: str) -> Set[str]:
        result_medicines = set()
        with MongoConnection(logger=self.logger) as mongo:
            collection = mongo[name_repo]
            years_exposition = collection.find(
                {},
                {"year_exposition": 1},
            )
            cast(Cursor, years_exposition)
            for year in years_exposition:
                years: Dict[int, Dict[str, int]] = year["year_exposition"][0]
                for _year, medicine in years.items():
                    for name, _dosis in medicine.items():
                        result_medicines.add(name)
        self.logger.debug(f"We have {len(result_medicines)} on: {name_repo}")
        return result_medicines
