import re

from use_cases.input_parameters import InputParameters


class ResultFileGenerator:
    def __init__(self, params: InputParameters):
        cancers_separated_with_commas: str = re.sub(r"[\[\]' ]", "", str(params.cancers))
        cancers_str: str = cancers_separated_with_commas.replace(",", "_")
        self.file_name = f"{cancers_str}_{params.medicine}"
        self.path = "aspirina/"
        self.file_type = ".csv"

    def get_dataset_filename(self) -> str:
        return self._get_file_name_path() + self.file_type

    def _get_file_name_path(self) -> str:
        return self.path + self.file_name

    def get_cox_results_file(self) -> str:
        return f"{self._get_file_name_path()}_results.txt"
