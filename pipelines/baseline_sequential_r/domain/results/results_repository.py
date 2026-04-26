from abc import ABC, abstractmethod

from domain.results.results import FailedResult, Result


class ResultsRepository(ABC):
    @abstractmethod
    def insert(self, result: Result):
        pass

    @abstractmethod
    def insert_failed_result(self, result: FailedResult):
        pass
