import json
import multiprocessing
import signal
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import pika
import typer
from cox_analysis import calculate_cox_analysis, parse_cox_analysis, print_cox_analysis
from dotenv import load_dotenv
from pymongo import MongoClient
from transform import get_cox_df
from typing_extensions import Annotated, Optional

current_path = Path(__file__).parent

load_dotenv(override=True)

# ---------------------------------------------------------------------------
# Module-level shutdown event (main process / manual mode).
# ---------------------------------------------------------------------------
_shutdown = threading.Event()


def _on_signal(*_):
    _shutdown.set()
    print("Shutting down gracefully...")


signal.signal(signal.SIGINT, _on_signal)
signal.signal(signal.SIGTERM, _on_signal)


# ---------------------------------------------------------------------------
# Queue consumer loop — one thread consumes from RabbitMQ until shutdown.
# ---------------------------------------------------------------------------

def create_worker(amqp_uri: str, work, shutdown_event: threading.Event) -> None:
    connection = channel = None
    try:
        connection = pika.BlockingConnection(pika.URLParameters(amqp_uri))
        channel = connection.channel()
        channel.basic_qos(prefetch_count=1)
        channel.queue_declare("tasks", durable=True)
        while not shutdown_event.is_set():
            method_frame, _, body = channel.basic_get("tasks")
            if body is None:
                time.sleep(3)
                continue
            try:
                data = json.loads(body)
                work(data["medicine"], data["cancers"])
                channel.basic_ack(delivery_tag=method_frame.delivery_tag)
            except Exception as e:
                print(e)
                channel.basic_nack(delivery_tag=method_frame.delivery_tag)
        channel.close()
        connection.close()
    except Exception as e:
        if channel:
            channel.close()
        if connection:
            connection.close()
        raise e


# ---------------------------------------------------------------------------
# Parquet reader (fastparquet + zstd — matches manuscript §3.6).
# ---------------------------------------------------------------------------

def read_parquet(filename: str, data_path: Path, first_year: int, last_year: int) -> pd.DataFrame:
    file = data_path / f"{filename}_{first_year}_{last_year}.parquet"
    if not file.exists():
        raise FileNotFoundError(
            f"Data file {file} not found. Please run precalculate.py first."
        )
    return pd.read_parquet(file, engine="fastparquet")


# ---------------------------------------------------------------------------
# Process entry-point — called by multiprocessing.Pool.map().
# Each process loads its own copy of the DataFrames (~298 MB, manuscript §4.2)
# and spawns 2×cpu_count threads to consume tasks from RabbitMQ.
# ---------------------------------------------------------------------------

def _consumer_process(config: dict) -> None:
    """Worker process: loads DataFrames once then drives a thread pool of queue consumers."""
    # Child processes ignore SIGINT — the parent process manages shutdown.
    signal.signal(signal.SIGINT, signal.SIG_IGN)

    local_shutdown = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: local_shutdown.set())

    data_path = Path(config["data_path"])
    first_year: int = config["first_year"]
    last_year: int = config["last_year"]

    # Single Parquet read per process (no repeated MongoDB queries per combination).
    patients_df = read_parquet("patients", data_path, first_year, last_year)
    expositions_df = read_parquet("expositions", data_path, first_year, last_year)
    cancers_df = read_parquet("cancers", data_path, first_year, last_year)

    with MongoClient(config["mongo_uri"]) as mongo_client:
        results_collection = mongo_client[config["mongo_database"]][
            config["mongo_results_collection"]
        ]

        def work(medicine: str, cancers: list) -> None:
            # Idempotent execution: skip if result already persisted (manuscript §3.7).
            if results_collection.find_one({"medicine": medicine, "cancers": cancers}) is not None:
                return
            cox_df = get_cox_df(
                patients_df, expositions_df, cancers_df, medicine, cancers, first_year
            )
            cph = calculate_cox_analysis(cox_df)
            result = parse_cox_analysis(cph, medicine, cancers)
            # Atomic upsert — safe for concurrent workers and re-runs.
            results_collection.update_one(
                {"medicine": medicine, "cancers": cancers},
                {"$set": result},
                upsert=True,
            )

        # 2×cpu_count threads per process (manuscript §3.5 parallelisation strategy).
        num_threads = multiprocessing.cpu_count() * 2
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            for _ in range(num_threads):
                executor.submit(create_worker, config["amqp_uri"], work, local_shutdown)


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

def main(
    medicine: Annotated[Optional[str], typer.Argument(envvar="MEDICINE")] = None,
    cancers: Annotated[Optional[list[str]], typer.Argument(envvar="CANCERS")] = None,
    mongo_uri: Annotated[Optional[str], typer.Option(envvar="MONGO_URI")] = None,
    amqp_uri: Annotated[Optional[str], typer.Option(envvar="AMQP_URI")] = None,
    first_year: Annotated[Optional[int], typer.Option(envvar="FIRST_YEAR")] = 2007,
    last_year: Annotated[Optional[int], typer.Option(envvar="LAST_YEAR")] = 2020,
    mongo_database: Annotated[
        str, typer.Option(envvar="MONGO_DATABASE")
    ] = "pharmacy_cancer_logical",
    mongo_results_collection: Annotated[
        str, typer.Option(envvar="MONGO_RESULTS_COLLECTION")
    ] = "coxph_results",
    data_path: Annotated[Path, typer.Option(envvar="DATA_PATH")] = "data",
):
    data_path = current_path / data_path
    manual_mode = medicine is not None and cancers is not None

    if not manual_mode and not amqp_uri:
        raise ValueError("Specify either AMQP_URI or MEDICINE and CANCERS")

    if manual_mode:
        # ---------------------------------------------------------------
        # Single-task mode: load DataFrames in this process, run one fit.
        # ---------------------------------------------------------------
        patients_df = read_parquet("patients", data_path, first_year, last_year)
        expositions_df = read_parquet("expositions", data_path, first_year, last_year)
        cancers_df = read_parquet("cancers", data_path, first_year, last_year)

        print(f"Calculating results for {medicine} and {cancers}")
        cox_df = get_cox_df(
            patients_df, expositions_df, cancers_df, medicine, cancers, first_year
        )
        cph = calculate_cox_analysis(cox_df)

        if mongo_uri:
            with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000) as client:
                result = parse_cox_analysis(cph, medicine, cancers)
                client[mongo_database][mongo_results_collection].update_one(
                    {"medicine": medicine, "cancers": cancers},
                    {"$set": result},
                    upsert=True,
                )
                print(f"Result saved for {medicine} / {cancers}")

        print_cox_analysis(cph)

    else:
        # ---------------------------------------------------------------
        # Queue mode: one OS process per CPU, each with 2×cpu_count threads.
        # multiprocessing.Pool.map() blocks until all processes finish.
        # Each process re-loads DataFrames from Parquet (~298 MB each).
        # ---------------------------------------------------------------
        if not mongo_uri:
            raise ValueError("Specify MONGO_URI to save results in queue mode")

        # Verify infrastructure before spawning processes.
        with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000):
            pass
        conn = pika.BlockingConnection(pika.URLParameters(amqp_uri))
        ch = conn.channel()
        ch.queue_declare("tasks", durable=True)
        conn.close()

        config = {
            "amqp_uri": amqp_uri,
            "mongo_uri": mongo_uri,
            "mongo_database": mongo_database,
            "mongo_results_collection": mongo_results_collection,
            "data_path": str(data_path),
            "first_year": first_year,
            "last_year": last_year,
        }

        num_processes = multiprocessing.cpu_count()
        print(
            f"Listening for tasks — {num_processes} processes × "
            f"{multiprocessing.cpu_count() * 2} threads each..."
        )
        with multiprocessing.Pool(processes=num_processes) as pool:
            pool.map(_consumer_process, [config] * num_processes)


if __name__ == "__main__":
    typer.run(main)
