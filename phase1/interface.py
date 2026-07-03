"""Neo4j Graph Data Science queries for NYC taxi-zone analytics."""

from __future__ import annotations

from neo4j import GraphDatabase


class GraphAnalytics:
    GRAPH_NAME = "nycTaxiZones"

    def __init__(self, uri: str, user: str, password: str) -> None:
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.driver.verify_connectivity()

    def close(self) -> None:
        self.driver.close()

    def create_projection(self) -> None:
        self.driver.execute_query(
            "CALL gds.graph.drop($name, false)", name=self.GRAPH_NAME
        )
        self.driver.execute_query(
            """
            CALL gds.graph.project(
              $name,
              'Location',
              'TRIP',
              {relationshipProperties: ['distance', 'fare']}
            )
            """,
            name=self.GRAPH_NAME,
        )

    def pagerank(self, max_iterations: int = 20, weight: str = "fare") -> dict:
        if weight not in {"fare", "distance"}:
            raise ValueError("weight must be 'fare' or 'distance'")
        records, _, _ = self.driver.execute_query(
            """
            CALL gds.pageRank.stream($name, {
              maxIterations: $iterations,
              relationshipWeightProperty: $weight
            })
            YIELD nodeId, score
            RETURN gds.util.asNode(nodeId).name AS location, score
            ORDER BY score DESC, location ASC
            """,
            name=self.GRAPH_NAME,
            iterations=max_iterations,
            weight=weight,
        )
        if not records:
            return {"highest": None, "lowest": None}
        return {"highest": dict(records[0]), "lowest": dict(records[-1])}

    def bfs(self, start_node: int, target_nodes: list[int]) -> list[dict]:
        records, _, _ = self.driver.execute_query(
            """
            MATCH (source:Location {name: $start})
            MATCH (target:Location) WHERE target.name IN $targets
            OPTIONAL MATCH path = shortestPath((source)-[:TRIP*]-(target))
            RETURN target.name AS target,
                   [node IN nodes(path) | node.name] AS path,
                   length(path) AS hops
            ORDER BY target
            """,
            start=start_node,
            targets=target_nodes,
        )
        return [dict(record) for record in records]

