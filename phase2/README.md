# Phase 2: Streaming on Kubernetes

Phase 2 extends the batch graph with an event-driven path:

```text
NYC TLC records -> Kafka -> Neo4j Connector -> Neo4j -> GDS analytics
```

## Prerequisites

- Docker
- Minikube
- kubectl
- Helm 3
- Python 3.11+

## Deploy

Create the local secret without committing credentials:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl -n nyc-taxi create secret generic neo4j-auth \
  --from-literal=NEO4J_PASSWORD=change-me
kubectl apply -f k8s/zookeeper.yaml
kubectl apply -f k8s/kafka.yaml
helm repo add neo4j https://helm.neo4j.com/neo4j
helm upgrade --install taxi-neo4j neo4j/neo4j \
  --namespace nyc-taxi -f k8s/neo4j-values.yaml
kubectl apply -f k8s/kafka-neo4j-connector.yaml
```

Use `kubectl port-forward` to expose Kafka or Neo4j locally while developing.

Stream a bounded local sample after forwarding Kafka port 9092:

```bash
python data_producer.py ../data/yellow_tripdata_2022-03.parquet --limit 10000
```

