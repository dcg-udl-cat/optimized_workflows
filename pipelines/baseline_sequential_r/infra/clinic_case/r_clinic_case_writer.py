import subprocess
from typing import List

from domain.clinic_case.clinic_case_person import ClinicCasePerson
from domain.clinic_case.clinic_case_writer import ClinicCaseWriter
from domain.debug.logger import Logger
from infra.clinic_case.filesystem_clinic_case_writer import FileSystemClinicCaseWriter
from infra.clinic_case.result_file_generator import ResultFileGenerator


class RClinicCaseWriter(ClinicCaseWriter):
    def __init__(self, result: ResultFileGenerator, logger: Logger):
        self.logger = logger
        self.results = result
        self.writer = FileSystemClinicCaseWriter(self.results)

    def write_all_cases(self, cases: List[ClinicCasePerson]):
        self.writer.write_all_cases(cases)
        output_file: str = self.results.get_cox_results_file()
        self.logger.info(f"Running R Cox Analysis and saving it to file: {output_file}")
        subprocess.run(
            ["./r_analysis/run_analysis.sh", self.results.get_dataset_filename(), output_file],
            check=True,
        )
