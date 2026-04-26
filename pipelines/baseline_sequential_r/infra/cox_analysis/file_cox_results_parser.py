from typing import Dict, List, Optional

from domain.cox_analysis.cox_result import (
    Concordance,
    CoxVariables,
    CoxVariablesSummary,
    PrCode,
    SignificativeCode,
    Test,
    Tests,
)


class CoxFileParser:
    @staticmethod
    def get_n(line: str) -> Optional[int]:
        try:
            headers = line.replace(" ", "").split(",")
            return int(headers[0].split("=")[1])
        except (TypeError, ValueError, IndexError):
            return None

    @staticmethod
    def get_number_events(line: str) -> Optional[int]:
        try:
            headers = line.replace(" ", "").split(",")
            return int(headers[1].split("=")[1].replace("\n", ""))
        except (TypeError, ValueError, IndexError):
            return None

    @staticmethod
    def get_coxvariables(lines: List[str]) -> Optional[Dict[str, CoxVariables]]:
        variables: Dict[str, CoxVariables] = {}
        try:
            for i in range(0, 11):
                line: List[str] = lines[i].split()
                variable = line[0]
                coef = float(line[1])
                exp_coef = float(line[2])
                se_coef = float(line[3])
                z = float(line[4])
                pr_str = lines[i + 12]
                pr = pr_str.split()[1:]
                cox_variable = CoxVariables(
                    coef=coef, exp_coef=exp_coef, se_coef=se_coef, z=z, pr=CoxFileParser.get_pr(pr)
                )
                variables[variable] = cox_variable
        except (TypeError, ValueError, IndexError):
            return None
        return variables

    @staticmethod
    def get_pr(pr: List[str]) -> PrCode:
        index: Optional[int] = None
        for current_index, value in enumerate(pr):
            try:
                float(value)
                index = current_index
                break
            except ValueError:
                pass
        if index == 1 and len(pr) == 3:  # pr number (with <) and significiative code
            return PrCode(value=(pr[0] + pr[1]), sign=CoxFileParser.get_significative_code(pr[2]))
        if index == 1 and len(pr) == 2:  # pr number (with <) and without significative code
            return PrCode(value=(pr[0] + pr[1]), sign=CoxFileParser.get_significative_code(None))
        if index == 0 and len(pr) == 2:  # pr number and significiative code
            return PrCode(value=pr[0], sign=CoxFileParser.get_significative_code(pr[1]))
        if index == 0 and len(pr) == 1:  # only pr number
            return PrCode(value=pr[0], sign=CoxFileParser.get_significative_code(None))
        raise ValueError("Error getting PrCode from CoxVariable")

    @staticmethod
    def get_significative_code(value: Optional[str]) -> SignificativeCode:
        if value == "***":
            return SignificativeCode.THREE_STAR
        if value == "**":
            return SignificativeCode.TWO_STAR
        if value == "*":
            return SignificativeCode.ONE_STAR
        if value == ".":
            return SignificativeCode.DOT
        if value == " ":
            return SignificativeCode.SPACE
        if not value:
            return SignificativeCode.EMPTY
        raise ValueError(f"No value: {value} on Pr SignificativeCode")

    @staticmethod
    def get_coxvariables_summary(lines: List[str]) -> Optional[Dict[str, CoxVariablesSummary]]:
        variables_summary: Dict[str, CoxVariablesSummary] = {}
        try:
            for i in range(0, 11):
                line: List[str] = lines[i].split()
                variable = line[0]
                exp_coef = float(line[1])
                exp_negative_coef = float(line[2])
                lower_95 = float(line[3])
                upper_95 = float(line[4])
                cox_variable_summary = CoxVariablesSummary(
                    exp_coef=exp_coef,
                    exp_negative_coef=exp_negative_coef,
                    lower_95=lower_95,
                    upper_95=upper_95,
                )
                variables_summary[variable] = cox_variable_summary
        except (TypeError, ValueError, IndexError):
            return None
        return variables_summary

    @staticmethod
    def get_concordance(line: str) -> Optional[Concordance]:
        try:
            concordance_and_se = line.replace(" ", "").split("=")
            concordance = float(concordance_and_se[1].split("(")[0])
            se = float(concordance_and_se[2].split(")")[0])
            return Concordance(value=concordance, se=se)
        except (TypeError, ValueError, IndexError):
            return None

    @staticmethod
    def get_tests(lines: List[str]) -> Optional[Tests]:
        tests_arr: List[Test] = []
        try:
            for i in range(0, 3):
                line = lines[i].split("=")[1:]
                p: str = line[1].replace("\n", "")
                test_and_df = line[0].split(" ")
                test = float(test_and_df[1])
                df = int(test_and_df[4])
                tests_arr.append(Test(test=test, df=df, p=p))
            return Tests(
                likelihood_ratio_test=tests_arr[0],
                wald_test=tests_arr[1],
                score_logrank_test=tests_arr[2],
            )
        except (TypeError, ValueError, IndexError):
            return None
