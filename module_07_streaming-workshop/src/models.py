import json
from dataclasses import dataclass


@dataclass
class Ride:
    PULocationID: int          # where the taxi picked someone up
    DOLocationID: int          # where it dropped them off
    trip_distance: float       # how far they went
    total_amount: float        # how much it cost
    tpep_pickup_datetime: int  # when it happened (number)


def ride_from_row(row):
    return Ride(
        PULocationID=int(row['PULocationID']),
        DOLocationID=int(row['DOLocationID']),
        trip_distance=float(row['trip_distance']),
        total_amount=float(row['total_amount']),
        tpep_pickup_datetime=int(row['tpep_pickup_datetime'].timestamp() * 1000),
    )


def ride_deserializer(data):
    json_str = data.decode('utf-8')
    ride_dict = json.loads(json_str)
    return Ride(**ride_dict)