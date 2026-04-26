import infra.repositories_factory_cache as repo_cache_factory
from domain.debug.logger import Logger
from domain.debug.timer import Timer
from domain.cox_analysis.result_significant_strategies import exposition_strategy
from infra.clinic_case.r_clinic_case_writer import RClinicCaseWriter
from infra.clinic_case.result_file_generator import ResultFileGenerator
from infra.cox_analysis.file_cox_results_repository import FileCoxResultsRepository
from infra.debug.console_logger import ConsoleLogger
from infra.debug.datetime_timer import DateTimeTimer
from infra.results.mongo_results_repository import MongoResultsRepository
from infra.system_arguments import SystemInputArguments
from use_cases.fetch_cancer_data import FetchCancerData
from use_cases.repositories import FetchRepositories, ResultRepositories, MedicineCancerRepositories
from use_cases.write_result import WriteResult


def run_use_case(log: Logger):
    fetch_repositories: FetchRepositories = repo_cache_factory.get_fetch_repositories(logger)
    for params in SystemInputArguments.get_input_parameters(log):
        # Use case 1: Fetch all the data and write the results
        cancer_repo: MedicineCancerRepositories = (
            repo_cache_factory.get_medicine_or_cancer_repositories(params, log)
        )
        results = ResultFileGenerator(params)
        writer = RClinicCaseWriter(result=results, logger=log)
        use_case = FetchCancerData(
            logger=log, fetch_repo=fetch_repositories, cancer_repo=cancer_repo, writer=writer
        )
        try:
            use_case.run(params)
            # Use case 2: Fetch the result data and save it
            result_repos = ResultRepositories(
                cox_repo=FileCoxResultsRepository(log, results.get_cox_results_file()),
                write_repository=MongoResultsRepository(logger=log),
            )
            write_use_case = WriteResult(
                params=params,
                logger=log,
                repositories=result_repos,
                significant_result_strategy=exposition_strategy,
            )
            write_use_case.run()
        except ValueError:
            log.info(f"Ignoring {params.cancers} with {params.medicine} because no medicine found")


if __name__ == "__main__":
    timer: Timer = DateTimeTimer()
    logger: Logger = ConsoleLogger()
    timer.start()
    run_use_case(logger)
    timer.stop()
    logger.info(f"Total time: {timer.get_difference_in_seconds()}")
