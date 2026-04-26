from datetime import datetime
from typing import Dict, Literal, NotRequired, TypedDict

MALE = "male"
FEMALE = "female"

AGE_GROUP_50_59 = "50_59"
AGE_GROUP_60_69 = "60_69"
AGE_GROUP_70_79 = "70_79"
AGE_GROUP_80_89 = "80_89"
AGE_GROUP_90_110 = "90_110"

BMI_GROUP_NORMAL = "normal"
BMI_GROUP_OVERWEIGHT = "overweight"
BMI_GROUP_OBESITY = "obesity"

ICD10 = str


class Exposition(TypedDict):
    year: int
    atc: str
    dosis: float


class Cancer(TypedDict):
    loc3: str
    ltum3: str
    data_inc_pobl: datetime


class Patient(TypedDict):
    gender: Literal["male", "female"]
    age: int
    bmi: float
    expositions: list[Exposition]
    diagnostics: list[ICD10]
    cancers: list[Cancer]


Coefficient = str
Covariate = str
Covariates = Dict[Covariate, float]


class CoxResult(TypedDict):
    n: int
    number_of_events: int
    variables: dict[Coefficient, Covariates]


class AnalysisResult(TypedDict):
    medicine: str
    cancers: list[str]
    significant: bool
    cox_result: NotRequired[CoxResult]
    error: NotRequired[str]
