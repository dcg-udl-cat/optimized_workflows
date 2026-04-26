from __future__ import annotations

import os
from pathlib import Path

from pymongo import MongoClient

from module_runner import load_python_module, restore_env


def main() -> None:
    optimized_dir = Path(os.environ["OPTIMIZED_DIR"])
    module_path = optimized_dir / "algorithm" / "precalculate.py"
    mongo_uri = os.environ["MONGO_URI"]
    mongo_database = os.environ["MONGO_DATABASE"]
    mongo_patients_collection = os.environ["MONGO_PATIENTS_COLLECTION"]
    first_year = int(os.environ["FIRST_YEAR"])
    last_year = int(os.environ["LAST_YEAR"])
    data_path = optimized_dir / "data" / "precalculated"

    module = load_python_module("precalculate_module", module_path)
    restore_env(
        {
            "MONGO_URI": mongo_uri,
            "MONGO_DATABASE": mongo_database,
            "MONGO_PATIENTS_COLLECTION": mongo_patients_collection,
            "FIRST_YEAR": str(first_year),
            "LAST_YEAR": str(last_year),
        }
    )

    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=10000)
    database = client[mongo_database]
    patients_collection = database[mongo_patients_collection]
    module.precalculate_data(patients_collection, first_year, last_year, data_path)


if __name__ == "__main__":
    main()
