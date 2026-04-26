from abc import ABC, abstractmethod


class Logger(ABC):
    @abstractmethod
    def info(self, text: str) -> None:
        pass

    @abstractmethod
    def debug(self, text: str) -> None:
        pass

    @abstractmethod
    def error(self, text: str) -> None:
        pass
