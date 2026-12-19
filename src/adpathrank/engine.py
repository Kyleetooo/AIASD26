"""Component 2 - Graph & Path Engine.

Baseline mode (implemented): ``shortest_paths``.
Experimental mode (integrated after the A/B experiment, see ranking.py): ``rank_paths``.
"""

from __future__ import annotations

import networkx as nx

from adpathrank.models import Path
from adpathrank.ranking import rank_paths  # noqa: F401  (integrated from Experiment A)


def shortest_paths(graph: nx.DiGraph) -> list[Path]:
    """Baseline mode: all paths with the minimal number of edges.

    Considers paths from any owned node to any target node, with at least one
    edge. Result is sorted by the lexicographic order of the node-id sequence.
    Returns an empty list when no path exists.
    """
    owned = sorted(n for n, d in graph.nodes(data=True) if d.get("owned"))
    targets = sorted(n for n, d in graph.nodes(data=True) if d.get("target"))

    candidates: list[list[str]] = []
    for source in owned:
        for dest in targets:
            if source == dest:
                continue
            try:
                candidates.extend(nx.all_shortest_paths(graph, source, dest))
            except nx.NetworkXNoPath:
                continue
    if not candidates:
        return []
    shortest = min(len(p) for p in candidates)
    best = sorted(p for p in candidates if len(p) == shortest)
    return [_to_path(graph, nodes) for nodes in best]


def _to_path(graph: nx.DiGraph, nodes: list[str]) -> Path:
    edge_types = [graph[u][v]["type"] for u, v in zip(nodes, nodes[1:])]
    return Path(nodes=list(nodes), edges=edge_types)
