"""AC-3, AC-4, AC-5: baseline (shortest path) mode."""

import json
from pathlib import Path

from adpathrank import build_graph, shortest_paths

CASES = Path(__file__).resolve().parents[1] / "dev" / "cases"


def graph_of(case_id: str):
    return build_graph(json.loads((CASES / f"{case_id}.json").read_text(encoding="utf-8"))["graph"])


def test_ac3_returns_only_minimal_length_paths():
    paths = shortest_paths(graph_of("DT-01"))  # direct 1-edge path exists
    assert [p.nodes for p in paths] == [["u1", "DC01"]]
    assert paths[0].edges == ["GenericAll"]


def test_ac3_all_equal_length_paths_sorted_lexicographically():
    paths = shortest_paths(graph_of("DT-04"))
    assert [p.nodes for p in paths] == [["u1", "a", "DC01"], ["u1", "b", "DC01"]]


def test_ac3_global_minimum_across_owned_and_targets():
    paths = shortest_paths(graph_of("DT-02"))  # u2->s2 has 1 edge, others longer
    assert [p.nodes for p in paths] == [["u2", "s2"]]


def test_ac4_no_path_returns_empty_list():
    assert shortest_paths(graph_of("DT-03")) == []


def test_ac4_no_owned_or_no_target_nodes():
    graph = build_graph({"nodes": [{"id": "a", "type": "User"}], "edges": []})
    assert shortest_paths(graph) == []


def test_ac5_deterministic():
    graph = graph_of("DT-01")
    first = [(p.nodes, p.edges) for p in shortest_paths(graph)]
    for _ in range(5):
        assert [(p.nodes, p.edges) for p in shortest_paths(graph)] == first
