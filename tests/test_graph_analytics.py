from unittest.mock import Mock

import pytest

from phase1.interface import GraphAnalytics


def analytics_with_driver(records: list[dict]) -> GraphAnalytics:
    analytics = GraphAnalytics.__new__(GraphAnalytics)
    analytics.driver = Mock()
    analytics.driver.execute_query.return_value = (records, None, None)
    return analytics


def test_pagerank_returns_extremes() -> None:
    analytics = analytics_with_driver(
        [{"location": 1, "score": 0.9}, {"location": 2, "score": 0.1}]
    )

    result = analytics.pagerank(max_iterations=30, weight="distance")

    assert result == {
        "highest": {"location": 1, "score": 0.9},
        "lowest": {"location": 2, "score": 0.1},
    }


def test_pagerank_rejects_unknown_weight() -> None:
    analytics = analytics_with_driver([])

    with pytest.raises(ValueError, match="weight"):
        analytics.pagerank(weight="duration")


def test_bfs_returns_paths_for_each_target() -> None:
    expected = [{"target": 20, "path": [3, 18, 20], "hops": 2}]
    analytics = analytics_with_driver(expected)

    assert analytics.bfs(3, [20]) == expected

