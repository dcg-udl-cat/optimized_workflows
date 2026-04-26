import time
from typing import Optional

from domain.debug.timer import Timer


class DateTimeTimer(Timer):
    def __init__(self):
        self._start: Optional[float] = None
        self._final: Optional[float] = None

    def start(self) -> None:
        self._start = time.perf_counter()

    def stop(self) -> None:
        self._final = time.perf_counter()

    def get_difference_in_seconds(self) -> float:
        if self._start is None or self._final is None:
            raise ValueError("You should start and stop the timer before getting the difference!")
        return self._final - self._start

    def get_difference_in_minutes(self) -> float:
        seconds_difference: float = self.get_difference_in_seconds()
        return seconds_difference / 60
