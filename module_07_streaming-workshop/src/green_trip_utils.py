import json


GREEN_TRIP_COLUMNS = [
    "lpep_pickup_datetime",
    "lpep_dropoff_datetime",
    "PULocationID",
    "DOLocationID",
    "passenger_count",
    "trip_distance",
    "tip_amount",
    "total_amount",
]

DATETIME_COLUMNS = [
    "lpep_pickup_datetime",
    "lpep_dropoff_datetime",
]

INT_COLUMNS = [
    "PULocationID",
    "DOLocationID",
    "passenger_count",
]

FLOAT_COLUMNS = [
    "trip_distance",
    "tip_amount",
    "total_amount",
]


def _is_missing(value):
    return value is None or value != value


def _to_python(value):
    if hasattr(value, "item"):
        value = value.item()
    return value


def _datetime_to_string(value):
    value = _to_python(value)
    if _is_missing(value):
        return None
    if hasattr(value, "to_pydatetime"):
        value = value.to_pydatetime()
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return str(value)


def _int_or_none(value):
    value = _to_python(value)
    if _is_missing(value):
        return None
    return int(value)


def _float_or_none(value):
    value = _to_python(value)
    if _is_missing(value):
        return None
    return float(value)


def row_to_green_trip(row):
    record = {column: row[column] for column in GREEN_TRIP_COLUMNS}

    for column in DATETIME_COLUMNS:
        record[column] = _datetime_to_string(record[column])

    for column in INT_COLUMNS:
        record[column] = _int_or_none(record[column])

    for column in FLOAT_COLUMNS:
        record[column] = _float_or_none(record[column])

    return record


def json_serializer(record):
    return json.dumps(record).encode("utf-8")


def json_deserializer(data):
    return json.loads(data.decode("utf-8"))
