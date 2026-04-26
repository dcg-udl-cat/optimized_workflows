import sys
from typing import Generator

from domain.debug.logger import Logger
from infra.exposition.file_cancers_repository import FileCancersRepository
from infra.exposition.mongo_medicine_repository import MongoMedicineRepository
from use_cases.input_parameters import InputParameters


class SystemInputArguments:
    @staticmethod
    def get_input_parameters(logger: Logger) -> Generator[InputParameters, None, None]:
        if len(sys.argv) != 3:
            logger.info(
                "Didn't specify arguments, doing permutation with all the cancers and medicines"
            )
            cancers_repo = FileCancersRepository()
            medicine_repo = MongoMedicineRepository(logger)
            for cancer in cancers_repo.get_all_cancers():
                for medicine in medicine_repo.get_all_medicines():
                    logger.info(
                        "Starting comparing between cancer -> "
                        + cancer
                        + " and the medicine -> "
                        + medicine
                    )
                    yield InputParameters(cancers=cancer.split("-"), medicine=medicine)
        cancers: str = str(sys.argv[1])
        medicine_arg: str = str(sys.argv[2])
        logger.info(
            "Starting comparing between cancer -> "
            + cancers
            + " and the medicine -> "
            + medicine_arg
        )
        yield InputParameters(cancers=cancers.split("-"), medicine=medicine_arg)
