from typing import List

from domain.clinic_case.clinic_case_person import ClinicCasePerson
from domain.clinic_case.clinic_case_writer import ClinicCaseWriter
from infra.clinic_case.case_formatter import CaseFormatter
from infra.clinic_case.result_file_generator import ResultFileGenerator


class FileSystemClinicCaseWriter(ClinicCaseWriter):
    def __init__(self, result_file: ResultFileGenerator):
        self.lines: List[str] = [CaseFormatter.get_headers()]
        self.result_file = result_file

    def write_all_cases(self, cases: List[ClinicCasePerson]):
        with open(self.result_file.get_dataset_filename(), "w", encoding="utf-8") as file:
            file.write(CaseFormatter.get_headers())
            file.writelines([CaseFormatter.format(case) for case in cases])
