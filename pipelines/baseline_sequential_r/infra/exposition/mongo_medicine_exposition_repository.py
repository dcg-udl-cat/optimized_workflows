from typing import Any, Dict, List, Optional

from domain.debug.logger import Logger
from domain.exposition.medicine_exposition_repository import MedicineExpositionRepository
from domain.exposition.medicine_historical import MedicineHistorical
from domain.exposition.patients_exposition import PatientsExposition
from domain.exposition.year import Year
from domain.person.age import Age, AgeGroup
from domain.person.cip import Cip
from domain.person.gender import Gender
from domain.person.person import Person
from infra.common.mongo_connection import MongoConnection


class MongoMedicineExpositionRepository(MedicineExpositionRepository):
    def __init__(self, logger: Logger):
        self.logger = logger
        self.cache: Dict[str, Dict[AgeGroup, PatientsExposition]] = {}

    def get_exposition_from(self, medicine: str, age_group: AgeGroup) -> PatientsExposition:
        cache_medicine = self.cache.get(medicine)
        if not cache_medicine:
            return self.get_exposition_from_database(medicine, age_group)
        exposition: Optional[PatientsExposition] = cache_medicine.get(age_group)
        if not exposition:
            return self.get_exposition_from_database(medicine, age_group)
        return exposition

    def get_exposition_from_database(
        self, medicine: str, age_group: AgeGroup
    ) -> PatientsExposition:
        mongo_collection: str = (
            MongoMedicineExpositionRepository._get_mongo_collection_from_medicine(medicine)
        )
        with MongoConnection(self.logger) as mongo:
            collection = mongo[mongo_collection]
            expositions = collection.find(
                {"age": {"$gte": age_group.minimum(), "$lt": age_group.max()}}
            )
            patients_exposition = PatientsExposition()
            for exposition in expositions:
                self.add_exposition(exposition, patients_exposition)
            return patients_exposition

    def add_exposition(self, exposition: Dict[str, Any], patients_exposition: PatientsExposition):
        try:
            cip: Cip = Cip(exposition["cip"])
            age: Age = Age(exposition["age"])
            gender: Gender = Gender.from_string(exposition["gender"])
            person: Person = Person(cip=cip, gender=gender, age=age)
            medicine_historical = MongoMedicineExpositionRepository._get_medicine_historical(
                exposition["year_exposition"][0]
            )
            patients_exposition.add_patient(patient=person, historical=medicine_historical)
        except (ValueError, KeyError, IndexError):
            self.logger.debug(
                f"Ignoring a patient exposition because incorrect values: {exposition}"
            )

    @staticmethod
    def _get_medicine_historical(exposition_over_years: List[Any]):
        medicine_historical: MedicineHistorical = MedicineHistorical()
        for year_exposition in exposition_over_years:
            year: Year = Year(int(year_exposition))
            medicine_historical.add_year_history(
                year=year, medicines=exposition_over_years[year_exposition]
            )
        return medicine_historical

    @staticmethod
    def _get_mongo_collection_from_medicine(medicine: str) -> str:
        return (
            "patients_medicines_exposition"
            if len(medicine) == 5
            else "patients_medicines_exposition_atc7"
        )

    def cache_results(self, medicine: str, age_group: AgeGroup):
        cache_medicine = self.cache.setdefault(medicine, {})
        if not cache_medicine.get(age_group):
            cache_medicine[age_group] = self.get_exposition_from(medicine, age_group)
            self.logger.debug(f"Cached group age: {age_group}")
