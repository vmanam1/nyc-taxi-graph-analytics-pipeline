"""Transform NYC TLC parquet data and load it into Neo4j in batches."""

from __future__ import annotations

import argparse
import os
from collections.abc import Iterator
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from neo4j import GraphDatabase

BRONX_ZONE_IDS = {
    3, 18, 20, 31, 32, 46, 47, 51, 58, 59, 60, 69, 78, 81, 94, 119,
    126, 136, 147, 159, 167, 168, 169, 174, 182, 183, 184, 185, 199,
    200, 208, 212, 213, 220, 235, 240, 241, 242, 247, 248, 250, 254, 259,
}


def batched(records: list[dict], size: int) -> Iterator[list[dict]]:
    for offset in range(0, len(records), size):
        yield records[offset : offset + size]


def transform(file_path: Path) -> list[dict]:
    columns = [
        "tpep_pickup_datetime", "tpep_dropoff_datetime", "PULocationID",
        "DOLocationID", "trip_distance", "fare_amount",
    ]
    trips = pq.read_table(file_path, columns=columns).to_pandas()
    trips = trips[
        trips.PULocationID.isin(BRONX_ZONE_IDS)
        & trips.DOLocationID.isin(BRONX_ZONE_IDS)
        & (trips.trip_distance > 0.1)
        & (trips.fare_amount > 2.5)
    ].copy()
    trips = trips.dropna(subset=columns)

    return [
        {
            "pickup": int(row.PULocationID),
            "dropoff": int(row.DOLocationID),
            "distance": float(row.trip_distance),
            "fare": float(row.fare_amount),
            "pickup_dt": pd.Timestamp(row.tpep_pickup_datetime).isoformat(),
            "dropoff_dt": pd.Timestamp(row.tpep_dropoff_datetime).isoformat(),
        }
        for row in trips.itertuples(index=False)
    ]


def load(uri: str, user: str, password: str, records: list[dict], batch_size: int) -> None:
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        driver.verify_connectivity()
        driver.execute_query(
            "CREATE CONSTRAINT location_name IF NOT EXISTS "
            "FOR (location:Location) REQUIRE location.name IS UNIQUE"
        )
        query = """
        UNWIND $trips AS trip
        MERGE (pickup:Location {name: trip.pickup})
        MERGE (dropoff:Location {name: trip.dropoff})
        CREATE (pickup)-[:TRIP {
            distance: trip.distance,
            fare: trip.fare,
            pickup_dt: datetime(trip.pickup_dt),
            dropoff_dt: datetime(trip.dropoff_dt)
        }]->(dropoff)
        """
        for batch in batched(records, batch_size):
            driver.execute_query(query, trips=batch)
    finally:
        driver.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--batch-size", type=int, default=2_000)
    args = parser.parse_args()
    load(
        os.getenv("NEO4J_URI", "neo4j://localhost:7687"),
        os.getenv("NEO4J_USER", "neo4j"),
        os.getenv("NEO4J_PASSWORD", "local-development-only"),
        transform(args.file),
        args.batch_size,
    )


if __name__ == "__main__":
    main()

