from pyflink.datastream import StreamExecutionEnvironment
from pyflink.table import EnvironmentSettings, StreamTableEnvironment


def log_aggregation():
    env = StreamExecutionEnvironment.get_execution_environment()
    env.enable_checkpointing(10 * 1000)
    env.set_parallelism(3)
    settings = EnvironmentSettings.new_instance().in_streaming_mode().build()
    t_env = StreamTableEnvironment.create(env, environment_settings=settings)

    try:
        t_env.execute_sql("""
            CREATE TABLE events (
                PULocationID INTEGER,
                DOLocationID INTEGER,
                trip_distance DOUBLE,
                total_amount DOUBLE,
                tpep_pickup_datetime BIGINT,
                event_timestamp AS TO_TIMESTAMP_LTZ(tpep_pickup_datetime, 3),
                WATERMARK for event_timestamp as event_timestamp - INTERVAL '5' SECOND
            ) WITH (
                'connector' = 'kafka',
                'properties.bootstrap.servers' = 'redpanda:29092',
                'topic' = 'rides',
                'scan.startup.mode' = 'earliest-offset',
                'properties.auto.offset.reset' = 'earliest',
                'format' = 'json'
            )
        """)

        t_env.execute_sql("""
            CREATE TABLE processed_events_aggregated (
                window_start TIMESTAMP(3),
                PULocationID INT,
                num_trips BIGINT,
                total_revenue DOUBLE,
                PRIMARY KEY (window_start, PULocationID) NOT ENFORCED
            ) WITH (
                'connector' = 'jdbc',
                'url' = 'jdbc:postgresql://postgres:5432/postgres',
                'table-name' = 'processed_events_aggregated',
                'username' = 'postgres',
                'password' = 'postgres',
                'driver' = 'org.postgresql.Driver'
            )
        """)

        t_env.execute_sql("""
            INSERT INTO processed_events_aggregated
            SELECT
                window_start,
                PULocationID,
                COUNT(*) AS num_trips,
                SUM(total_amount) AS total_revenue
            FROM TABLE(
                TUMBLE(TABLE events, DESCRIPTOR(event_timestamp), INTERVAL '1' HOUR)
            )
            GROUP BY window_start, PULocationID
        """).wait()

    except Exception as e:
        print("Error:", str(e))


if __name__ == '__main__':
    log_aggregation()
