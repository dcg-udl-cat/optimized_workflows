from typing import List, Optional

from domain.clinic_case.clinic_case_person import ClinicCasePerson
from domain.clinic_case.clinic_case_writer import ClinicCaseWriter
from domain.debug.logger import Logger
from domain.exposition.exposition_calculator import ExpositionCalculator
from domain.exposition.medicine_historical import MedicineHistorical
from domain.exposition.patients_exposition import PatientsExposition
from domain.exposition.year import Year
from domain.person.age import AgeGroup
from domain.person.person import Person
from domain.risk_factors.risk_factors import RiskFactors
from use_cases.input_parameters import InputParameters
from use_cases.repositories import FetchRepositories, MedicineCancerRepositories


class FetchCancerData:
    def __init__(
        self,
        logger: Logger,
        fetch_repo: FetchRepositories,
        cancer_repo: MedicineCancerRepositories,
        writer: ClinicCaseWriter,
    ):
        self.logger = logger
        self.clinic_case_writer = writer
        self.cancer_repo = cancer_repo.cancer
        self.location_repo = fetch_repo.location
        self.exposition_repo = cancer_repo.exposition
        self.risk_factors_repo = fetch_repo.risk_factors

    def run(self, input_params: InputParameters):
        cases: List[ClinicCasePerson] = []
        for age_group in AgeGroup:
            exposition: PatientsExposition = self.exposition_repo.get_exposition_from(
                input_params.medicine, age_group
            )
            self._analysis_users(exposition, input_params.medicine, cases)
        if not any(case.exposition.get_ddd_exposition().has_exposition() for case in cases):
            raise ValueError("Doesn't have any cases!")
        self.clinic_case_writer.write_all_cases(cases)

    def _analysis_users(
        self, expositions: PatientsExposition, medicine: str, cases: List[ClinicCasePerson]
    ):
        for person, historical in expositions:
            if self.location_repo.is_from_lleida(person.cip):
                cases.append(self._get_clinic_case(person, historical, medicine))

    def _get_clinic_case(self, person: Person, historical: MedicineHistorical, medicine: str):
        cancer_year: Optional[List[Year]] = self.cancer_repo.get_cancer_year_from(person.cip)
        exposition = ExpositionCalculator(historical, cancer_year, medicine)
        risk_factors: RiskFactors = self.risk_factors_repo.get_risk_factors(person.cip)
        return ClinicCasePerson(person, exposition, risk_factors)
