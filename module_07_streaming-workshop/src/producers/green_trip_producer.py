import os
import sys
from pathlib import Path
from time import time

import pandas as pd
from kafka import KafkaProducer

# Allow direct execution via `uv run python src/producers/green_trip_producer.py`.
SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from green_trip_utils import GREEN_TRIP_COLUMNS, json_serializer, row_to_green_trip


DATA_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2025-10.parquet"
TOPIC_NAME = "green-trips"
BOOTSTRAP_SERVER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")


def main():
    producer = KafkaProducer(
        bootstrap_servers=[BOOTSTRAP_SERVER],
        value_serializer=json_serializer,
    )

    df = pd.read_parquet(DATA_URL, columns=GREEN_TRIP_COLUMNS)

    print(f"Sending {len(df)} green taxi trips to {TOPIC_NAME}...")

    t0 = time()
    for values in df.itertuples(index=False, name=None):
        row = dict(zip(GREEN_TRIP_COLUMNS, values))
        producer.send(TOPIC_NAME, value=row_to_green_trip(row))

    producer.flush()
    producer.close()

    t1 = time()
    print(f"took {(t1 - t0):.2f} seconds")


if __name__ == "__main__":
    main()
