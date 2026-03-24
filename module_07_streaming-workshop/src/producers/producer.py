import json
import time
import dataclasses
import sys
from pathlib import Path
import pandas as pd
from kafka import KafkaProducer

# Allow direct execution via `uv run python src/producers/producer.py`.
SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from models import Ride, ride_from_row


def ride_serializer(ride):
    return json.dumps(dataclasses.asdict(ride)).encode('utf-8')


# Connect to Kafka (Redpanda) running on our laptop
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=ride_serializer
)

# Download NYC taxi data (1000 rows)
url = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-11.parquet"
columns = ['PULocationID', 'DOLocationID', 'trip_distance', 'total_amount', 'tpep_pickup_datetime']
df = pd.read_parquet(url, columns=columns).head(1000)

print(f"Sending {len(df)} taxi rides to Kafka...")

t0 = time.time()
for _, row in df.iterrows():
    ride = ride_from_row(row)
    producer.send('rides', value=ride)
    print(f"Sent: {ride}")
    time.sleep(0.01)

producer.flush()
print(f'Done! Took {time.time() - t0:.2f} seconds')
