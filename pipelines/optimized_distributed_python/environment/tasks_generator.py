import pika
import typer
from pymongo import MongoClient
from typing_extensions import Annotated
import json
from dotenv import load_dotenv
import pandas as pd
import pika
import json
from typing import Optional
import random
from pathlib import Path

current_path = Path(__file__).parent

load_dotenv(override=True)


def main(
    amqp_uri: Annotated[str, typer.Option(envvar="AMQP_URI")],
    mongo_uri: Annotated[Optional[str], typer.Option(envvar="MONGO_URI")] = None,
    mongo_database: Annotated[
        str, typer.Option(envvar="MONGO_DATABASE")
    ] = "pharmacy_cancer_logical",
    mongo_results_collection: Annotated[
        str, typer.Option(envvar="MONGO_RESULTS_COLLECTION")
    ] = "coxph_results",
    data_path: Annotated[Path, typer.Option(envvar="DATA_PATH")] = "../data/precalculated",
):
    data_path = current_path / data_path

    # Connect to the message broker
    connection = pika.BlockingConnection(pika.URLParameters(amqp_uri))
    channel = connection.channel()
    channel.queue_declare(queue="tasks", durable=True)

    # Get all the possible combinations
    cancers_df = pd.read_parquet(data_path / "cancers_2007_2020.parquet")
    expositions_df = pd.read_parquet(data_path / "expositions_2007_2020.parquet")
    loc3_unique = cancers_df.index.levels[1]
    atc_unique = expositions_df.index.levels[1]
    all_combinations = ((loc3, atc) for loc3 in loc3_unique for atc in atc_unique)

    # Connect to the database
    if mongo_uri:
        mongo_client: MongoClient = MongoClient(mongo_uri)
        db = mongo_client[mongo_database]
        results_collection = db[mongo_results_collection]
        cursor = results_collection.find({}, {"_id": 0, "cancers": 1, "medicine": 1})
        done_combinations = set((tuple(doc["cancers"]), doc["medicine"]) for doc in cursor)

        # Get pending combinations
        pending_combinations = (
            (loc3, atc)
            for loc3, atc in all_combinations
            if (tuple([loc3]), atc) not in done_combinations
        )
    else:
        pending_combinations = all_combinations

    pending_combinations = list(pending_combinations)
    random.shuffle(pending_combinations)
    for loc3, atc in pending_combinations:
        message = {"cancers": [loc3], "medicine": atc}
        channel.basic_publish(
            exchange="",
            properties=pika.BasicProperties(
                delivery_mode=pika.DeliveryMode.Persistent,
            ),
            routing_key="tasks",
            body=json.dumps(message),
        )


if __name__ == "__main__":
    typer.run(main)
