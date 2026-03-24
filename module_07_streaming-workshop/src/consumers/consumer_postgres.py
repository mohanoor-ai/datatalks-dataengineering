from datetime import datetime
import sys
from pathlib import Path
import psycopg2
from kafka import KafkaConsumer

# Allow direct execution via `uv run python src/consumers/consumer_postgres.py`.
SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from models import ride_deserializer

consumer = KafkaConsumer(
    'rides',
    bootstrap_servers=['localhost:9092'],
    auto_offset_reset='earliest',
    group_id='rides-to-postgres',   # different group = independent offset tracking
    value_deserializer=ride_deserializer
)

conn = psycopg2.connect(host='localhost', port=5432,
                        database='postgres', user='postgres', password='postgres')
conn.autocommit = True
cur = conn.cursor()

print("Consuming and writing to Postgres...")
count = 0
for message in consumer:
    ride = message.value
    pickup_dt = datetime.fromtimestamp(ride.tpep_pickup_datetime / 1000)
    cur.execute(
        "INSERT INTO processed_events VALUES (%s, %s, %s, %s, %s)",
        (ride.PULocationID, ride.DOLocationID,
         ride.trip_distance, ride.total_amount, pickup_dt)
    )
    count += 1
    if count % 100 == 0:
        print(f"{count} rows inserted")
    if count >= 1000:
        break

consumer.close(); cur.close(); conn.close()
print("Done!")
