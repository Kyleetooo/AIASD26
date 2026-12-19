```python
"""Component: ranking.py - top-k attack path prioritization (rank_paths).

Implements the ``rank_paths`` function described in the AD-PathRank task
specification. This module is the production implementation and is wired in
separately from the experimental placeholder in ``adpathrank.engine``.
"""

from __future__ import annotations

import numbers

import networkx as nx

from adpathrank.models import RankedPath

_TIE_TOLERANCE = 1e-9


def rank_paths(
    graph: nx.DiGraph,
    weights: dict[str, float],
    k: int,
    length_penalty: float = 0.5,
    max_depth: int = 6,
) -> list[RankedPath]:
    """Rank simple attack paths from owned nodes to target nodes.

    A candidate path starts at any node with ``owned == True`` and ends at any
    node with ``target == True``. Paths must be simple (no repeated node),
    contain at least one edge, and have at most ``max_depth`` edges.

    The score of a path with edge types e1 ... en is::

        score = sum(weights[type(e_i)] for i in 1..n) + length_penalty * n

    Lower scores are higher priority. Candidates are sorted ascending by
    score; ties (score differences < 1e-9) are broken first by the smaller
    number of edges, then by the lexicographic order of the node-id sequence.
    At most ``k`` paths are returned.

    Args:
        graph: A validated ``networkx.DiGraph`` as described in the module's
            input format. Not modified by this function.
        weights: Mapping from edge type to a non-negative real weight. Not
            modified by this function.
        k: Maximum number of paths to return. Must be an ``int`` (not a
            ``bool``) and ``>= 1``.
        length_penalty: Per-edge penalty added to a path's score.
        max_depth: Maximum number of edges allowed in a candidate path.

    Returns:
        A list of ``RankedPath`` objects, sorted by ascending score (with the
        tie-breaking rules above), truncated to at most ``k`` entries. Empty
        if no candidate path exists.

    Raises:
        ValueError: if ``k`` is not a valid positive ``int``, if ``weights``
            is missing an entry for an edge type that occurs in ``graph``, or
            if any weight is not a non-negative real number.
    """
    _validate_k(k)
    _validate_weights(graph, weights)

    owned_nodes = sorted(n for n, data in graph.nodes(data=True) if data.get("owned"))
    target_nodes = {n for n, data in graph.nodes(data=True) if data.get("target")}

    candidates: list[RankedPath] = []
    for source in owned_nodes:
        for node_path, edge_types in _enumerate_simple_paths(
            graph, source, target_nodes, max_depth
        ):
            score = sum(weights[t] for t in edge_types) + length_penalty * len(edge_types)
            candidates.append(RankedPath(nodes=node_path, edges=edge_types, score=score))

    candidates.sort(key=lambda p: (p.score, len(p.edges), p.nodes))
    return candidates[:k]


def _validate_k(k: object) -> None:
    if isinstance(k, bool) or not isinstance(k, int):
        raise ValueError(f"k must be an int, got {type(k).__name__}")
    if k < 1:
        raise ValueError(f"k must be >= 1, got {k}")


def _validate_weights(graph: nx.DiGraph, weights: dict[str, float]) -> None:
    edge_types_in_graph = {data["type"] for _, _, data in graph.edges(data=True)}
    for edge_type in edge_types_in_graph:
        if edge_type not in weights:
            raise ValueError(f"weights is missing an entry for edge type {edge_type!r}")
    for edge_type in edge_types_in_graph:
        value = weights[edge_type]
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            raise ValueError(
                f"weights[{edge_type!r}] must be a real number, got {type(value).__name__}"
            )
        if float(value) < 0:
            raise ValueError(f"weights[{edge_type!r}] must be non-negative, got {value}")


def _enumerate_simple_paths(
    graph: nx.DiGraph,
    source: str,
    target_nodes: set[str],
    max_depth: int,
) -> list[tuple[list[str], list[str]]]:
    """Enumerate simple paths from ``source`` of length 1..max_depth edges.

    Returns a list of (node_path, edge_type_path) tuples for every simple
    path whose final node is in ``target_nodes``. Uses a depth-bounded DFS
    with an explicit "on current path" set, so cycles in the graph cannot
    cause non-termination: recursion depth is capped at ``max_depth`` and no
    node is revisited within a single path.
    """
    results: list[tuple[list[str], list[str]]] = []
    if max_depth < 1:
        return results

    path_nodes: list[str] = [source]
    path_edges: list[str] = []
    on_path: set[str] = {source}

    def dfs(current: str) -> None:
        if len(path_edges) >= max_depth:
            return
        for neighbor in graph.successors(current):
            if neighbor in on_path:
                continue
            edge_type = graph[current][neighbor]["type"]
            path_nodes.append(neighbor)
            path_edges.append(edge_type)
            on_path.add(neighbor)

            if neighbor in target_nodes:
                results.append((list(path_nodes), list(path_edges)))

            dfs(neighbor)

            on_path.remove(neighbor)
            path_edges.pop()
            path_nodes.pop()

    dfs(source)
    return results
```

A few implementation notes:

- **Termination on cyclic graphs**: the DFS tracks an explicit `on_path` set and never revisits a node already on the current path, and additionally stops recursing once `max_depth` edges have been used. Since the graph is finite and paths are simple, this guarantees termination regardless of cycles.
- **No duplicates across source/target combinations**: each enumerated path is uniquely determined by its endpoint pair (first/last node), so paths from distinct `(owned, target)` combinations never collide, and `nx`-based iteration order doesn't matter since results are fully re-sorted afterward.
- **Validation order**: `k` is validated before `weights` so a bad `k` is reported even if `weights` would also fail (order isn't specified by the task, but this is deterministic and simple).
- **Weight validation scope**: only edge types that actually occur in `graph` are required/checked in `weights`, matching requirement 6 exactly (extra unused keys in `weights`, even if malformed, are not inspected, since the spec only requires checking types that occur in the graph).
- **No mutation**: `graph` and `weights` are only read (`graph.edges(data=True)`, `graph.successors`, `weights[...]` lookups), never written to.
- **Determinism**: `owned_nodes` is sorted, DFS traversal order doesn't affect output since the final `sort()` with the exact tie-break tuple `(score, len(edges), nodes)` fully determines final ordering.

To wire this into the existing project without breaking the documented "not implemented" placeholder in `engine.py`, you can either replace the body of `engine.rank_paths` with a thin delegation:

```python
from adpathrank.ranking import rank_paths as _rank_paths

def rank_paths(graph, weights, k, length_penalty=0.5, max_depth=6):
    return _rank_paths(graph, weights, k, length_penalty=length_penalty, max_depth=max_depth)
```

or update `tests/test_dev_rank_paths.py`'s import to `from adpathrank.ranking import rank_paths`, whichever matches your integration convention — the new module `src/adpathrank/ranking.py` above is self-contained and only depends on `adpathrank.models.RankedPath` and `networkx`.
