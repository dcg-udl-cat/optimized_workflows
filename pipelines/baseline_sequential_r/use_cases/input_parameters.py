from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class InputParameters:
    cancers: List[str]
    medicine: str
