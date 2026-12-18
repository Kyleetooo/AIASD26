"""AC-1, AC-2: loading and validation."""

import json

import pytest

from adpathrank import GraphValidationError, build_graph, load_graph

VALID = {
    "nodes": [
        {"id": "u1", "type": "User", "owned": True, "target": False},
        {"id": "g1", "type": "Group"},
        {"id": "DC01", "type": "Computer", "target": True},
    ],
    "edges": [
        {"source": "u1", "target": "g1", "type": "MemberOf"},
        {"source": "g1", "target": "DC01", "type": "AdminTo"},
    ],
}


def write(tmp_path, data) -> str:
    path = tmp_path / "graph.json"
    path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
    return str(path)


def test_ac1_valid_graph_counts_and_direction(tmp_path):
    graph = load_graph(write(tmp_path, VALID))
    assert graph.number_of_nodes() == 3
    assert graph.number_of_edges() == 2
    assert graph.has_edge("u1", "g1") and not graph.has_edge("g1", "u1")
    assert graph.nodes["u1"]["owned"] is True and graph.nodes["g1"]["owned"] is False
    assert graph.nodes["DC01"]["target"] is True
    assert graph["g1"]["DC01"]["type"] == "AdminTo"


def mutate(**changes):
    data = json.loads(json.dumps(VALID))
    for key, fn in changes.items():
        fn(data)
    return data


INVALID_CASES = {
    "missing_nodes_key": lambda d: d.pop("nodes"),
    "nodes_not_list": lambda d: d.update(nodes={}),
    "node_missing_id": lambda d: d["nodes"][0].pop("id"),
    "node_missing_type": lambda d: d["nodes"][0].pop("type"),
    "node_unknown_type": lambda d: d["nodes"][0].update(type="Printer"),
    "node_owned_not_bool": lambda d: d["nodes"][0].update(owned="yes"),
    "duplicate_node_id": lambda d: d["nodes"].append({"id": "u1", "type": "User"}),
    "edge_unknown_node": lambda d: d["edges"].append({"source": "u1", "target": "ghost", "type": "MemberOf"}),
    "edge_unknown_type": lambda d: d["edges"][0].update(type="Teleport"),
    "edge_missing_source": lambda d: d["edges"][0].pop("source"),
    "edge_self_loop": lambda d: d["edges"].append({"source": "u1", "target": "u1", "type": "MemberOf"}),
    "edge_duplicate_pair": lambda d: d["edges"].append({"source": "u1", "target": "g1", "type": "CanRDP"}),
}


@pytest.mark.parametrize("name", sorted(INVALID_CASES))
def test_ac2_invalid_structure_rejected(name):
    data = json.loads(json.dumps(VALID))
    INVALID_CASES[name](data)
    with pytest.raises(GraphValidationError):
        build_graph(data)


def test_ac2_top_level_not_object():
    with pytest.raises(GraphValidationError):
        build_graph([])


def test_ac2_malformed_json(tmp_path):
    with pytest.raises(GraphValidationError, match="Malformed JSON"):
        load_graph(write(tmp_path, "{not json"))


def test_ac2_missing_file(tmp_path):
    with pytest.raises(GraphValidationError):
        load_graph(str(tmp_path / "nope.json"))
