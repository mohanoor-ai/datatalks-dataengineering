import os
import sys
from pathlib import Path

from kafka import KafkaConsumer

# Allow direct execution via `uv run python src/consumers/green_trip_distance_consumer.py`.
SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from green_trip_utils import json_deserializer


TOPIC_NAME = "green-trips"
BOOTSTRAP_SERVER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")


def main():
    consumer = KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers=[BOOTSTRAP_SERVER],
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        consumer_timeout_ms=5000,
        group_id="green-trips-distance-counter",
        value_deserializer=json_deserializer,
    )

    trips_over_five = 0
    total_messages = 0

    for message in consumer:
        total_messages += 1
        trip_distance = message.value.get("trip_distance")
        if trip_distance is not None and float(trip_distance) > 5.0:
            trips_over_five += 1

    consumer.close()

    print(f"Read {total_messages} messages from {TOPIC_NAME}")
    print(f"Trips with trip_distance > 5.0: {trips_over_five}")


if __name__ == "__main__":
    main()
