from __future__ import annotations

import os
from pathlib import Path

from module_runner import load_python_module, restore_env


def main() -> None:
    optimized_dir = Path(os.environ["OPTIMIZED_DIR"])
    module_path = optimized_dir / "algorithm" / "worker.py"
    medicine = os.environ["MEDICINE"]
    mongo_uri = os.environ["MONGO_URI"]
    mongo_database = os.environ["MONGO_DATABASE"]
    mongo_results_collection = os.environ["MONGO_RESULTS_COLLECTION"]
    first_year = int(os.environ["FIRST_YEAR"])
    last_year = int(os.environ["LAST_YEAR"])
    cancers = [c for c in os.environ["CANCERS_JOINED"].split(",") if c]
    data_path = optimized_dir / "data" / "precalculated"

    module = load_python_module("worker_module", module_path)
    restore_env(
        {
            "MEDICINE": medicine,
            "MONGO_URI": mongo_uri,
            "MONGO_DATABASE": mongo_database,
            "MONGO_RESULTS_COLLECTION": mongo_results_collection,
            "FIRST_YEAR": str(first_year),
            "LAST_YEAR": str(last_year),
        }
    )

    module.main(
        medicine=medicine,
        cancers=cancers,
        mongo_uri=mongo_uri,
        amqp_uri=None,
        first_year=first_year,
        last_year=last_year,
        mongo_database=mongo_database,
        mongo_results_collection=mongo_results_collection,
        data_path=data_path,
    )


if __name__ == "__main__":
    main()
