# NYC Taxi Graph Analytics Pipeline

Portfolio-ready reconstruction of a graduate data-processing project. Phase 1
loads March 2022 NYC Yellow Taxi trips into Neo4j and runs PageRank and
breadth-first search over taxi-zone connections.

The `phase-1` branch captures this Docker/Neo4j milestone. The `phase-2` branch
adds Kafka and Kubernetes streaming, while `main` contains the consolidated
project.

## Phase 1 quick start

```bash
docker compose -f phase1/docker-compose.yml up --build
```

Neo4j Browser is available at <http://localhost:7474>. Copy `.env.example` to
`.env` to override local credentials. Do not commit that file.

## Data model

Each taxi zone is a `Location` node. Every valid Bronx taxi ride becomes a
directed `TRIP` relationship with distance, fare, pickup time, and drop-off
time properties.

## Source data

NYC Taxi & Limousine Commission, March 2022 Yellow Taxi trip records. The data
is downloaded during the image build and is intentionally excluded from Git.

