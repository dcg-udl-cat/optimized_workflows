from abc import ABC, abstractmethod


class Timer(ABC):
    @abstractmethod
    def start(self) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass

    @abstractmethod
    def get_difference_in_seconds(self) -> float:
        pass

    @abstractmethod
    def get_difference_in_minutes(self) -> float:
        pass
