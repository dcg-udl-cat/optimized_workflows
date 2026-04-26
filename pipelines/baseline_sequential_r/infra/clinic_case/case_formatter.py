from domain.clinic_case.clinic_case_person import ClinicCasePerson
from domain.exposition.defined_daily_dose import DefinedDailyDose
from domain.exposition.exposition_calculator import ExpositionCalculator
from domain.person.person import Person
from domain.risk_factors.risk_factors import RiskFactors


class CaseFormatter:
    @staticmethod
    def get_headers() -> str:
        return (
            "cip,gender,numeric_gender,age,age_group,numeric_age_group,"
            "ddd_exposition,exposition,numeric_exposition,categroy_exposition,"
            "years_observed,total_years_exposition,category_years_exposition,"
            "from_lleida,imc_group,drinking,smoking,diabetes,cancer,numeric_cancer\n"
        )

    @staticmethod
    def format(case: ClinicCasePerson) -> str:
        return (
            f"{CaseFormatter._format_person(case.person)},"
            f"{CaseFormatter._format_exposition(case.exposition)},"
            "LL,"
            f"{CaseFormatter._format_risk_factors(case.risk_factors)},"
            f"{CaseFormatter._format_has_cancer(case.exposition.has_cancer)}\n"
        )

    @staticmethod
    def _format_person(person: Person) -> str:
        return (
            f"{person.cip.value},{person.gender},"
            f"{person.gender.get_binary()},{person.age.value},"
            f"{person.age.get_age_group()},{person.age.get_age_group().get_binary()}"
        )

    @staticmethod
    def _format_exposition(exposition: ExpositionCalculator) -> str:
        ddd_exposition: DefinedDailyDose = exposition.get_ddd_exposition()
        return (
            f"{ddd_exposition.dose},"
            f"{ddd_exposition.get_category()},"
            f"{ddd_exposition.get_numerical()},"
            f"{exposition.get_category_exposition_years()},"
            f"{exposition.get_years_observed()},"
            f"{exposition.get_total_years_expositions()},"
            f"{exposition.categorize_total_years_expositions()}"
        )

    @staticmethod
    def _format_risk_factors(risk_factors: RiskFactors) -> str:
        return (
            f"{risk_factors.bmi.get_group().value},"
            f"{'Yes' if risk_factors.habits.is_alcoholic else 'No'},"
            f"{'Yes' if risk_factors.habits.is_smoker else 'No'},"
            f"{'Yes' if risk_factors.habits.has_diabetes else 'No'}"
        )

    @staticmethod
    def _format_has_cancer(has_cancer: bool) -> str:
        if has_cancer:
            return "Yes,1"
        return "No,0"
