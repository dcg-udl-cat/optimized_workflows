from dataclasses import dataclass


@dataclass(frozen=True)
class HumanHabits:
    is_alcoholic: bool = False
    has_diabetes: bool = False
    is_smoker: bool = False


class HumanHabitsBuilder:
    def __init__(self):
        self.is_alcoholic: bool = False
        self.has_diabetes: bool = False
        self.is_smoker: bool = False

    def with_alcoholism(self) -> "HumanHabitsBuilder":
        self.is_alcoholic = True
        return self

    def with_smoking_habit(self) -> "HumanHabitsBuilder":
        self.is_smoker = True
        return self

    def with_diabetes(self) -> "HumanHabitsBuilder":
        self.has_diabetes = True
        return self

    def build(self) -> HumanHabits:
        return HumanHabits(
            is_alcoholic=self.is_alcoholic, has_diabetes=self.has_diabetes, is_smoker=self.is_smoker
        )
