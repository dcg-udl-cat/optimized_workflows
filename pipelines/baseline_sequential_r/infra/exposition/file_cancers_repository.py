from typing import Set

from domain.exposition.cancers_repository import CancersRepository


class FileCancersRepository(CancersRepository):
    def get_all_cancers(self) -> Set[str]:
        with open("data/cancers.txt", encoding="UTF-8") as file:
            return {line.strip() for line in file.readlines()}
