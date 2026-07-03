#!/usr/bin/env bash
set -euo pipefail

/startup/docker-entrypoint.sh neo4j &
neo4j_pid=$!

cleanup() {
  kill "$neo4j_pid" 2>/dev/null || true
  wait "$neo4j_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

until wget -qO- http://localhost:7474 >/dev/null; do
  sleep 2
done

python3 /app/data_loader.py /data/source/yellow_tripdata_2022-03.parquet
wait "$neo4j_pid"

