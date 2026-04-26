from typing import Dict, Optional

from domain.debug.logger import Logger
from domain.person.cip import Cip, Scip
from domain.risk_factors.body_mass_index import BodyMassIndex
from domain.risk_factors.human_habits import HumanHabits, HumanHabitsBuilder
from domain.risk_factors.risk_factors import RiskFactors
from domain.risk_factors.risk_factors_repository import RiskFactorsRepository
from infra.common.mongo_connection import MongoConnection

ALCOHOL: str = "F10"
TOBACCO: str = "Z72"
WEED: str = "F12"
DIABETES_TYPE_1: str = "E10"
UNSPECIFIED_DIABETES: str = "E14"


class MongoRiskFactorsRepository(RiskFactorsRepository):
    def __init__(self, logger: Logger):
        self.logger = logger
        self.logger.debug("Caching all the body mass index data...")
        self.body_mass_index_patients: Dict[Scip, BodyMassIndex] = self._get_all_bmi()
        self.logger.debug(f"All the BMI data fetched! Total: {len(self.body_mass_index_patients)}")
        self.logger.debug("Caching all the risk factors...")
        self.human_habits: Dict[Scip, HumanHabits] = self._get_all_human_habits()
        self.logger.debug(f"All the RiskFactors fetched! Total: {len(self.human_habits)}")

    def get_risk_factors(self, cip: Cip) -> RiskFactors:
        scip: Scip = cip.get_scip()
        body_mass_index: Optional[BodyMassIndex] = self.body_mass_index_patients.get(scip)
        habits: Optional[HumanHabits] = self.human_habits.get(scip)
        human_habits: HumanHabits = habits if habits else HumanHabits()
        if not body_mass_index:
            self.logger.debug(
                f"Body Mass Index of CIP: {cip} doesn't exist. Generating it with a default value"
            )
            body_mass_index = BodyMassIndex.default()
        return RiskFactors(bmi=body_mass_index, habits=human_habits)

    def _get_all_bmi(self) -> Dict[Scip, BodyMassIndex]:
        with MongoConnection(self.logger) as mongo:
            collection = mongo["regPesTallaIMCMax"]
            result: Dict[Scip, BodyMassIndex] = {}
            list_body_mass_index = collection.find()
            for current_object in list_body_mass_index:
                current_scip: Scip = Scip(current_object["cip"])
                if not result.get(current_scip):
                    result[current_scip] = BodyMassIndex(
                        float(current_object["valor_imc"].replace(",", "."))
                    )
            return result

    def _get_all_human_habits(self) -> Dict[Scip, HumanHabits]:
        with MongoConnection(self.logger) as mongo:
            collection = mongo["regDiagnostics"]
            list_human_habits = collection.find()
            result: Dict[Scip, HumanHabitsBuilder] = {}
            for human_habits in list_human_habits:
                scip: Scip = Scip(human_habits["cip"])
                diagnostic: str = human_habits["diagnostic"]
                habits: Optional[HumanHabitsBuilder] = result.get(scip)
                current_habit_builder = MongoRiskFactorsRepository._get_human_habit_builder_from(
                    diagnostic, habits
                )
                result[scip] = current_habit_builder
            return {k: v.build() for k, v in result.items()}

    @staticmethod
    def _get_human_habit_builder_from(diagnostic: str, habits: Optional[HumanHabitsBuilder]):
        current_habits: HumanHabitsBuilder = habits if habits else HumanHabitsBuilder()
        if diagnostic == ALCOHOL:
            return current_habits.with_alcoholism()
        if diagnostic in (TOBACCO, WEED):
            return current_habits.with_smoking_habit()
        if diagnostic in (DIABETES_TYPE_1, UNSPECIFIED_DIABETES):
            return current_habits.with_diabetes()
        return current_habits
