from concurrent.futures import ThreadPoolExecutor
from typing import List

from domain.debug.logger import Logger
from domain.person.age import AgeGroup
from infra.exposition.mongo_medicine_exposition_repository import MongoMedicineExpositionRepository
from infra.exposition.mongodb_cancer_repository import MongoCancerRepository
from infra.person.mongo_user_location_repository import MongoUserLocationRepository
from infra.risk_factors.mongo_risk_factors_repository import MongoRiskFactorsRepository
from use_cases.input_parameters import InputParameters
from use_cases.repositories import FetchRepositories, MedicineCancerRepositories


def _init_user_location_repo(logger: Logger):
    return MongoUserLocationRepository(logger=logger)


def _init_cancer_location_repo(logger: Logger, cancers: List[str]):
    return MongoCancerRepository(logger=logger, cancers=cancers)


def _init_risk_factor_repo(logger: Logger):
    return MongoRiskFactorsRepository(logger=logger)


def _cache_exposition(
    exposition_repo: MongoMedicineExpositionRepository, medicine: str, age: AgeGroup
):
    exposition_repo.cache_results(medicine, age)


def get_fetch_repositories(logger: Logger) -> FetchRepositories:
    with ThreadPoolExecutor() as executor:
        r1 = executor.submit(_init_user_location_repo, logger)
        r2 = executor.submit(_init_risk_factor_repo, logger)
        user_repository: MongoUserLocationRepository = r1.result()
        risk_factors_repository: MongoRiskFactorsRepository = r2.result()
        return FetchRepositories(location=user_repository, risk_factors=risk_factors_repository)


def get_medicine_or_cancer_repositories(
    params: InputParameters, logger: Logger
) -> MedicineCancerRepositories:
    exposition_repository = MongoMedicineExpositionRepository(logger=logger)
    with ThreadPoolExecutor() as executor:
        f1 = executor.submit(_init_cancer_location_repo, logger, params.cancers)
        results = []
        for age in AgeGroup:
            results.append(
                executor.submit(_cache_exposition, exposition_repository, params.medicine, age)
            )
        cancer_repository: MongoCancerRepository = f1.result()
        for result in results:
            result.result()
        return MedicineCancerRepositories(
            cancer=cancer_repository, exposition=exposition_repository
        )
