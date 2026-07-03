# NYC Taxi Graph Analytics Pipeline

[![CI](https://github.com/vmanam1/nyc-taxi-graph-analytics-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/vmanam1/nyc-taxi-graph-analytics-pipeline/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A graph-based streaming analytics system built from NYC Yellow Taxi trip data.
The project models taxi zones and trips in Neo4j, ranks influential zones with
PageRank, finds routes with breadth-first search, and extends batch ingestion
into a Kafka pipeline deployed on Kubernetes.

This repository is a cleaned and documented portfolio edition of a graduate
project for CSE 511: Data Processing at Scale at Arizona State University.

## Architecture

```mermaid
flowchart LR
    TLC[NYC TLC parquet] --> Producer[Python producer]
    Producer --> Kafka[Kafka broker]
    Kafka --> Connect[Neo4j Kafka connector]
    Connect --> Neo4j[(Neo4j graph)]
    Neo4j --> GDS[Graph Data Science]
    GDS --> PR[PageRank]
    GDS --> BFS[Breadth-first search]
```

## What it demonstrates

- Batched, filtered parquet ingestion rather than one database call per trip
- A property graph with `Location` nodes and directed `TRIP` relationships
- Weighted PageRank over trip distance or fare
- Multi-target shortest-path traversal using breadth-first search semantics
- Kafka-based event ingestion and a Neo4j sink connector
- Reproducible Docker and Kubernetes environments
- Credential-free configuration, automated tests, and GitHub Actions CI

## Data model

```mermaid
flowchart LR
    P["Location<br/>name: integer"]
    D["Location<br/>name: integer"]
    P -->|"TRIP<br/>distance: float<br/>fare: float<br/>pickup_dt: datetime<br/>dropoff_dt: datetime"| D
```

The ingestion step retains valid March 2022 trips whose pickup and drop-off
zones are both in the Bronx, with positive distance and fare thresholds.

## Repository layout

```text
phase1/
  Dockerfile             Neo4j and loader image
  docker-compose.yml     local graph environment
  data_loader.py         parquet transformation and batched Cypher writes
  interface.py           PageRank and BFS analytics API
phase2/
  data_producer.py       Kafka event producer
  k8s/                   Kafka, ZooKeeper, connector, and Neo4j manifests
tests/                    unit and manifest tests
```

## Run Phase 1 locally

Prerequisites: Docker with Compose and at least 4 GB of available memory.

```bash
cp .env.example .env
# Set a local password in .env, then:
docker compose -f phase1/docker-compose.yml up --build
```

Open Neo4j Browser at <http://localhost:7474>. The first build downloads the
March 2022 Yellow Taxi parquet file from the NYC Taxi & Limousine Commission.

Example analytics usage:

```python
from phase1.interface import GraphAnalytics

analytics = GraphAnalytics("neo4j://localhost:7687", "neo4j", "your-password")
analytics.create_projection()
print(analytics.pagerank(max_iterations=20, weight="fare"))
print(analytics.bfs(start_node=3, target_nodes=[18, 20, 31]))
analytics.close()
```

## Run Phase 2 on Minikube

Phase 2 requires Minikube, kubectl, Helm 3, and enough resources for Kafka and
Neo4j. Full deployment steps are in [phase2/README.md](phase2/README.md).

## Validate

```bash
python -m pip install -r requirements-dev.txt
ruff check .
pytest
```

CI runs the same lint and test suite on every branch and pull request.

## Milestone branches

- [`phase-1`](../../tree/phase-1): Dockerized Neo4j batch ingestion and GDS analytics
- [`phase-2`](../../tree/phase-2): Kafka and Kubernetes streaming extension
- `main`: consolidated, tested, and documented portfolio version

## Engineering tradeoffs

The Kubernetes configuration intentionally uses one Kafka broker, one
ZooKeeper node, plaintext listeners, and Neo4j Community Edition so it can run
on a local Minikube cluster. A production deployment would add replication,
TLS/SASL, network policies, observability, backups, schema governance, and a
managed secret store.

## Data source

[NYC Taxi & Limousine Commission Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page),
March 2022 Yellow Taxi records. The dataset is downloaded at build time and is
not committed to this repository.

## License

Code in this portfolio edition is available under the [MIT License](LICENSE).

