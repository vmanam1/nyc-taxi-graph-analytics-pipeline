"""Stream NYC TLC parquet rows to Kafka as JSON events."""

from __future__ import annotations

import argparse
import json
from datetime import date, datetime
from pathlib import Path

import pyarrow.parquet as pq
from confluent_kafka import Producer


def json_default(value: object) -> str:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(f"Cannot encode {type(value).__name__}")


def stream(file_path: Path, bootstrap_servers: str, topic: str, limit: int | None) -> None:
    producer = Producer({"bootstrap.servers": bootstrap_servers})
    sent = 0
    parquet = pq.ParquetFile(file_path)
    columns = [
        "tpep_pickup_datetime", "tpep_dropoff_datetime", "PULocationID",
        "DOLocationID", "trip_distance", "fare_amount",
    ]
    for batch in parquet.iter_batches(batch_size=1_000, columns=columns):
        for event in batch.to_pylist():
            if limit is not None and sent >= limit:
                producer.flush()
                return
            producer.produce(topic, json.dumps(event, default=json_default).encode())
            producer.poll(0)
            sent += 1
    producer.flush()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    parser.add_argument("--topic", default="nyc-taxi-trips")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    stream(args.file, args.bootstrap_servers, args.topic, args.limit)


if __name__ == "__main__":
    main()

