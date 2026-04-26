from __future__ import annotations

import os
from pathlib import Path

from module_runner import load_python_module, restore_env


def main() -> None:
    optimized_dir = Path(os.environ["OPTIMIZED_DIR"])
    module_path = optimized_dir / "environment" / "tasks_generator.py"
    amqp_uri = os.environ["AMQP_URI"]
    mongo_uri = os.environ["MONGO_URI"]
    mongo_database = os.environ["MONGO_DATABASE"]
    mongo_results_collection = os.environ["MONGO_RESULTS_COLLECTION"]
    data_path = optimized_dir / "data" / "precalculated"

    module = load_python_module("tasks_module", module_path)
    restore_env(
        {
            "AMQP_URI": amqp_uri,
            "MONGO_URI": mongo_uri,
            "MONGO_DATABASE": mongo_database,
            "MONGO_RESULTS_COLLECTION": mongo_results_collection,
        }
    )

    module.main(
        amqp_uri=amqp_uri,
        mongo_uri=mongo_uri,
        mongo_database=mongo_database,
        mongo_results_collection=mongo_results_collection,
        data_path=data_path,
    )


if __name__ == "__main__":
    main()
