from dataclasses import dataclass

from domain.cox_analysis.cox_results_repository import CoxRepository
from domain.exposition.cancer_repository import CancerRepository
from domain.exposition.medicine_exposition_repository import MedicineExpositionRepository
from domain.person.user_location_repository import UserLocationRepository
from domain.results.results_repository import ResultsRepository
from domain.risk_factors.risk_factors_repository import RiskFactorsRepository


@dataclass(frozen=True)
class FetchRepositories:
    location: UserLocationRepository
    risk_factors: RiskFactorsRepository


@dataclass(frozen=True)
class MedicineCancerRepositories:
    cancer: CancerRepository
    exposition: MedicineExpositionRepository


@dataclass(frozen=True)
class ResultRepositories:
    cox_repo: CoxRepository
    write_repository: ResultsRepository
