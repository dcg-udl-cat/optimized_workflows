from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from module_runner import restore_env


def main() -> None:
    optimized_dir = Path(os.environ["OPTIMIZED_DIR"])
    module_path = optimized_dir / "algorithm" / "worker.py"
    mongo_uri = os.environ["MONGO_URI"]
    amqp_uri = os.environ["AMQP_URI"]
    mongo_database = os.environ["MONGO_DATABASE"]
    mongo_results_collection = os.environ["MONGO_RESULTS_COLLECTION"]
    first_year = int(os.environ["FIRST_YEAR"])
    last_year = int(os.environ["LAST_YEAR"])
    data_path = optimized_dir / "data" / "precalculated"

    restore_env(
        {
            "MONGO_URI": mongo_uri,
            "AMQP_URI": amqp_uri,
            "MONGO_DATABASE": mongo_database,
            "MONGO_RESULTS_COLLECTION": mongo_results_collection,
            "FIRST_YEAR": str(first_year),
            "LAST_YEAR": str(last_year),
            "DATA_PATH": str(data_path),
        }
    )

    # Run worker.py as a real script so multiprocessing can import worker
    # symbols by module name in spawned processes.
    subprocess.run(
        [
            sys.executable,
            str(module_path),
            "--mongo-uri",
            mongo_uri,
            "--amqp-uri",
            amqp_uri,
            "--first-year",
            str(first_year),
            "--last-year",
            str(last_year),
            "--mongo-database",
            mongo_database,
            "--mongo-results-collection",
            mongo_results_collection,
            "--data-path",
            str(data_path),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
