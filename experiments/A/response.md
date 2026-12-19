```python
"""
AD-PathRank: ranking of attack paths in an Active Directory graph.

This module implements :func:`rank_paths`, which enumerates simple paths
between "owned" nodes and "target" nodes in a directed Active Directory
attack graph (represented as a ``networkx.DiGraph``), scores them according
to a caller-supplied weighting of edge types, and returns the best ``k``
paths in ascending order of score (lower score = higher priority).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import cmp_to_key
from numbers import Real
from typing import Any

import networkx as nx

#: Tolerance below which two scores are considered tied.
_EPS = 1e-9


@dataclass(frozen=True)
class RankedPath:
    """A single ranked attack path.

    Attributes:
        nodes: Node ids from the first to the last node of the path.
        edges: Edge types along the path (``len(nodes) - 1`` items).
        score: The path's score; lower means higher priority.
    """

    nodes: list[str] = field(default_factory=list)
    edges: list[str] = field(default_factory=list)
    score: float = 0.0


def _validate_k(k: Any) -> None:
    if isinstance(k, bool) or not isinstance(k, int):
        raise ValueError("k must be an int (not bool)")
    if k < 1:
        raise ValueError("k must be >= 1")


def _validate_weights(graph: nx.DiGraph, weights: dict[str, float]) -> None:
    # Every edge type occurring in the graph must have a weight entry.
    used_types = {d.get("type") for _, _, d in graph.edges(data=True)}
    for edge_type in used_types:
        if edge_type not in weights:
            raise ValueError(f"missing weight for edge type {edge_type!r}")

    # Every weight provided must be a non-negative real number (not bool).
    for edge_type, w in weights.items():
        if isinstance(w, bool) or not isinstance(w, Real):
            raise ValueError(f"weight for {edge_type!r} is not a real number")
        if float(w) < 0:
            raise ValueError(f"weight for {edge_type!r} is negative")


def _compare_paths(a: RankedPath, b: RankedPath) -> int:
    """Comparator implementing the required ordering and tie-break rules."""
    diff = a.score - b.score
    if abs(diff) >= _EPS:
        return -1 if diff < 0 else 1

    # Tie on score: fewer edges wins.
    if len(a.edges) != len(b.edges):
        return -1 if len(a.edges) < len(b.edges) else 1

    # Still tied: lexicographic order of node-id sequence.
    if a.nodes != b.nodes:
        return -1 if a.nodes < b.nodes else 1

    return 0


def rank_paths(
    graph: nx.DiGraph,
    weights: dict[str, float],
    k: int,
    length_penalty: float = 0.5,
    max_depth: int = 6,
) -> list[RankedPath]:
    """Rank attack paths in an Active Directory graph.

    A candidate path is a simple path (no repeated nodes) with at least one
    edge, starting at a node with ``owned == True`` and ending at a node
    with ``target == True``, containing at most ``max_depth`` edges.

    Each path's score is::

        score = sum(weights[type(e_i)] for e_i in path edges) + length_penalty * num_edges

    Paths are returned sorted by ascending score (lower score = higher
    priority). Scores within ``1e-9`` of each other are considered tied;
    ties are broken first by the smaller number of edges, then by the
    lexicographic order of the node-id sequence. At most ``k`` paths are
    returned.

    Args:
        graph: A ``networkx.DiGraph`` with node attributes ``type``,
            ``owned``, ``target`` and edge attribute ``type``.
        weights: Mapping from edge type to a non-negative weight.
        k: Maximum number of paths to return (must be a positive ``int``).
        length_penalty: Per-edge penalty added to the score.
        max_depth: Maximum number of edges allowed in a path.

    Returns:
        A list of :class:`RankedPath`, of length at most ``k``.

    Raises:
        ValueError: If ``k`` is invalid, if ``weights`` is missing an entry
            for some edge type occurring in the graph, or if any weight is
            not a non-negative real number.
    """
    _validate_k(k)
    _validate_weights(graph, weights)

    owned_nodes = [n for n, d in graph.nodes(data=True) if d.get("owned")]
    target_nodes = [n for n, d in graph.nodes(data=True) if d.get("target")]
    target_set = set(target_nodes)

    candidates: list[RankedPath] = []

    for source in owned_nodes:
        for target in target_set:
            if source == target:
                # A simple path with at least one edge cannot start and
                # end at the same node.
                continue
            for node_path in nx.all_simple_paths(
                graph, source=source, target=target, cutoff=max_depth
            ):
                if len(node_path) < 2:
                    continue
                edge_types: list[str] = []
                total = 0.0
                for u, v in zip(node_path, node_path[1:]):
                    etype = graph[u][v]["type"]
                    edge_types.append(etype)
                    total += float(weights[etype])
                num_edges = len(edge_types)
                score = total + length_penalty * num_edges
                candidates.append(
                    RankedPath(nodes=list(node_path), edges=edge_types, score=score)
                )

    candidates.sort(key=cmp_to_key(_compare_paths))

    return candidates[:k]
```
