"""Component 1 - Ingestion: read and validate the simplified graph JSON format."""

from __future__ import annotations

import json
from typing import Any

import networkx as nx

from adpathrank.errors import GraphValidationError
from adpathrank.models import EDGE_TYPES, NODE_TYPES


def load_graph(path: str) -> nx.DiGraph:
    """Load a graph from a JSON file.

    Raises:
        GraphValidationError: file unreadable, malformed JSON, or invalid content.
    """
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise GraphValidationError(f"Malformed JSON in {path}: {exc}") from exc
    except OSError as exc:
        raise GraphValidationError(f"Cannot read {path}: {exc}") from exc
    return build_graph(data)


def build_graph(data: Any) -> nx.DiGraph:
    """Validate parsed JSON data and build a directed graph.

    Node attributes: ``type`` (str), ``owned`` (bool), ``target`` (bool).
    Edge attributes: ``type`` (str). At most one edge per ordered node pair.
    """
    if not isinstance(data, dict):
        raise GraphValidationError("Top-level JSON value must be an object")
    nodes = _require_list(data, "nodes")
    edges = _require_list(data, "edges")

    graph = nx.DiGraph()
    for index, node in enumerate(nodes):
        ctx = f"nodes[{index}]"
        if not isinstance(node, dict):
            raise GraphValidationError(f"{ctx} must be an object")
        node_id = _require_str(node, "id", ctx)
        node_type = _require_str(node, "type", ctx)
        if node_type not in NODE_TYPES:
            raise GraphValidationError(f"{ctx}: unknown node type {node_type!r}")
        owned = _optional_bool(node, "owned", ctx)
        target = _optional_bool(node, "target", ctx)
        if node_id in graph:
            raise GraphValidationError(f"{ctx}: duplicate node id {node_id!r}")
        graph.add_node(node_id, type=node_type, owned=owned, target=target)

    for index, edge in enumerate(edges):
        ctx = f"edges[{index}]"
        if not isinstance(edge, dict):
            raise GraphValidationError(f"{ctx} must be an object")
        source = _require_str(edge, "source", ctx)
        dest = _require_str(edge, "target", ctx)
        edge_type = _require_str(edge, "type", ctx)
        if source not in graph or dest not in graph:
            raise GraphValidationError(f"{ctx}: edge references unknown node")
        if edge_type not in EDGE_TYPES:
            raise GraphValidationError(f"{ctx}: unknown edge type {edge_type!r}")
        if source == dest:
            raise GraphValidationError(f"{ctx}: self-loop on {source!r} is not allowed")
        if graph.has_edge(source, dest):
            raise GraphValidationError(
                f"{ctx}: duplicate edge {source!r} -> {dest!r} (one edge per ordered pair)"
            )
        graph.add_edge(source, dest, type=edge_type)
    return graph


def _require_list(data: dict, key: str) -> list:
    if key not in data:
        raise GraphValidationError(f"Missing required field {key!r}")
    value = data[key]
    if not isinstance(value, list):
        raise GraphValidationError(f"Field {key!r} must be a list")
    return value


def _require_str(obj: dict, key: str, ctx: str) -> str:
    if key not in obj:
        raise GraphValidationError(f"{ctx}: missing required field {key!r}")
    value = obj[key]
    if not isinstance(value, str) or not value:
        raise GraphValidationError(f"{ctx}: field {key!r} must be a non-empty string")
    return value


def _optional_bool(obj: dict, key: str, ctx: str) -> bool:
    value = obj.get(key, False)
    if not isinstance(value, bool):
        raise GraphValidationError(f"{ctx}: field {key!r} must be a boolean")
    return value
