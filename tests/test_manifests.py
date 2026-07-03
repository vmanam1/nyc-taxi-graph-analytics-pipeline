from pathlib import Path

import yaml


def test_kubernetes_manifests_are_valid_yaml() -> None:
    manifests = sorted(
        path for path in Path("phase2/k8s").glob("*.yaml") if path.name != "neo4j-values.yaml"
    )

    assert manifests
    for manifest in manifests:
        documents = list(yaml.safe_load_all(manifest.read_text(encoding="utf-8")))
        assert all(
            document and "apiVersion" in document and "kind" in document
            for document in documents
        )


def test_neo4j_helm_values_are_valid_yaml() -> None:
    values = yaml.safe_load(
        Path("phase2/k8s/neo4j-values.yaml").read_text(encoding="utf-8")
    )

    assert values["neo4j"]["edition"] == "community"
    assert "graph-data-science" in values["plugins"]
