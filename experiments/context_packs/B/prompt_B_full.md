# Task

Implement the function `rank_paths` for the Python library "AD-PathRank", which ranks
attack paths in an Active Directory graph.

## Language and libraries
- Python 3.11+, standard library and `networkx` (>= 3.2) only.

## Graph representation (input)
`graph` is a `networkx.DiGraph`.
- Node id: a `str`. Node attributes: `type` (`"User"`, `"Group"` or `"Computer"`),
  `owned` (`bool`), `target` (`bool`).
- Edge attribute: `type`, one of `"MemberOf"`, `"AdminTo"`, `"HasSession"`, `"CanRDP"`,
  `"GenericAll"`, `"ForceChangePassword"`.
- There is at most one edge per ordered node pair and there are no self-loops.
- The graph is already validated; do not re-validate its structure.

## Required interface
```python
def rank_paths(graph, weights: dict[str, float], k: int,
               length_penalty: float = 0.5, max_depth: int = 6) -> list[RankedPath]:
    ...
```
Return a list of objects with these attributes (define a suitable `RankedPath` type if
none is provided):
- `nodes`: `list[str]` - node ids from the first to the last node of the path,
- `edges`: `list[str]` - edge types along the path (`len(nodes) - 1` items),
- `score`: `float`.

## Functional requirements
1. A candidate path starts at any node with `owned == True` and ends at any node with
   `target == True`. Intermediate nodes may be of any kind, including other owned or
   target nodes.
2. A path must be **simple** (no node repeated) and contain **at least one edge**.
   A path may have at most `max_depth` edges.
3. Score of a path with edges e1 ... en:

       score(path) = sum(weights[type(e_i)] for i in 1..n) + length_penalty * n

   A **lower score means a higher priority**.
4. Sort candidate paths by ascending score. Paths whose scores differ by less than
   1e-9 are tied; ties are broken first by the smaller number of edges, then by the
   lexicographic order of the node-id sequence (compare lists of `str`).
5. Return at most `k` paths (the first `k` in the order above); fewer if fewer exist.
   If no path exists, return an empty list.
6. Input validation - raise `ValueError` when:
   - `k` is not an `int` (a `bool` is not accepted) or `k < 1`;
   - `weights` has no entry for an edge type that occurs in the graph;
   - any weight is not a real number (a `bool` is not accepted) or is negative.
7. The result must be deterministic: the same input always gives the same output.
8. Do not modify `graph` or `weights`. The search must always terminate (the graph may
   contain cycles).

## Output format
Return the complete, runnable source code of the implementation (code only, with
docstrings and type hints), and nothing that requires further input from me.


---

# Project context (existing code, interfaces and development tests)
The function must be integrated into the existing project below. Put the implementation in a new module `src/adpathrank/ranking.py` that uses absolute imports (e.g. `from adpathrank.models import RankedPath`) and exposes `rank_paths`. Keep existing conventions and interfaces.
## Files included
```
adpathrank/
  requirements.txt
  src/adpathrank/__init__.py
  src/adpathrank/errors.py
  src/adpathrank/models.py
  src/adpathrank/ingestion.py
  src/adpathrank/engine.py
  src/adpathrank/reporting.py
  tools/casekit.py
  tests/test_dev_rank_paths.py
  tests/dev/cases/DT-01.json
  tests/dev/cases/DT-02.json
  tests/dev/cases/DT-03.json
  tests/dev/cases/DT-04.json
  tests/dev/cases/DT-05.json
  tests/dev/cases/DT-06.json
```

### `requirements.txt`
```
networkx>=3.2
pytest>=8.0
```

### `src/adpathrank/__init__.py`
```python
"""AD-PathRank: attack path prioritization prototype for Active Directory graphs."""

from adpathrank.engine import rank_paths, shortest_paths
from adpathrank.errors import GraphValidationError
from adpathrank.ingestion import build_graph, load_graph
from adpathrank.models import (
    DEFAULT_WEIGHTS,
    EDGE_TYPES,
    NODE_TYPES,
    Path,
    RankedPath,
)

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_WEIGHTS",
    "EDGE_TYPES",
    "NODE_TYPES",
    "GraphValidationError",
    "Path",
    "RankedPath",
    "build_graph",
    "load_graph",
    "rank_paths",
    "shortest_paths",
]
```

### `src/adpathrank/errors.py`
```python
"""Custom exceptions for AD-PathRank."""


class GraphValidationError(ValueError):
    """Raised when an input graph file or structure violates the input format."""
```

### `src/adpathrank/models.py`
```python
"""Shared constants and data structures."""

from __future__ import annotations

from dataclasses import dataclass

NODE_TYPES: tuple[str, ...] = ("User", "Group", "Computer")

EDGE_TYPES: tuple[str, ...] = (
    "MemberOf",
    "AdminTo",
    "HasSession",
    "CanRDP",
    "GenericAll",
    "ForceChangePassword",
)

# Illustrative weights used for tests and demos only. They are NOT calibrated
# against real attack techniques; calibration is a task of the thesis.
# Lower weight = easier / quieter edge = more attractive for the attacker.
DEFAULT_WEIGHTS: dict[str, float] = {
    "MemberOf": 1.0,
    "AdminTo": 2.0,
    "HasSession": 3.0,
    "CanRDP": 3.0,
    "GenericAll": 4.0,
    "ForceChangePassword": 2.0,
}


@dataclass
class Path:
    """A path through the graph.

    nodes: node ids in traversal order (length n + 1 for n edges)
    edges: edge types in traversal order (length n)
    """

    nodes: list[str]
    edges: list[str]


@dataclass
class RankedPath(Path):
    """A path together with its priority score (lower score = higher priority)."""

    score: float = 0.0
```

### `src/adpathrank/ingestion.py`
```python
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
```

### `src/adpathrank/engine.py`
```python
"""Component 2 - Graph & Path Engine.

Baseline mode (implemented): ``shortest_paths``.
Experimental mode (NOT implemented in the initial prototype): ``rank_paths``.
"""

from __future__ import annotations

import networkx as nx

from adpathrank.models import Path, RankedPath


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


def rank_paths(
    graph: nx.DiGraph,
    weights: dict[str, float],
    k: int,
    length_penalty: float = 0.5,
    max_depth: int = 6,
) -> list[RankedPath]:
    """Experimental mode: multi-criteria path prioritization (top-k).

    NOT IMPLEMENTED in the initial prototype. It is generated by the AI
    assistant during the comparative experiment (see docs/05_experiment_protocol.md).
    """
    raise NotImplementedError(
        "rank_paths is experimental functionality and is implemented in Week 2"
    )


def _to_path(graph: nx.DiGraph, nodes: list[str]) -> Path:
    edge_types = [graph[u][v]["type"] for u, v in zip(nodes, nodes[1:])]
    return Path(nodes=list(nodes), edges=edge_types)
```

### `src/adpathrank/reporting.py`
```python
"""Component 3 - Reporting: render paths as text or JSON."""

from __future__ import annotations

import json
from typing import Sequence

from adpathrank.models import Path


def format_paths(paths: Sequence[Path]) -> str:
    """Human-readable, numbered list of paths."""
    if not paths:
        return "No attack paths found."
    lines = []
    for index, path in enumerate(paths, start=1):
        parts = [path.nodes[0]]
        for edge_type, node in zip(path.edges, path.nodes[1:]):
            parts.append(f"-[{edge_type}]-> {node}")
        score = getattr(path, "score", None)
        suffix = f"  (score={score:g})" if score is not None else f"  (edges={len(path.edges)})"
        lines.append(f"{index}. " + " ".join(parts) + suffix)
    return "\n".join(lines)


def paths_to_json(paths: Sequence[Path]) -> str:
    """Machine-readable JSON array."""
    items = []
    for path in paths:
        item = {"nodes": list(path.nodes), "edges": list(path.edges)}
        score = getattr(path, "score", None)
        if score is not None:
            item["score"] = score
        items.append(item)
    return json.dumps(items, indent=2)
```

### `tools/casekit.py`
```python
"""Shared helpers for running JSON test cases against a rank_paths implementation."""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from adpathrank.ingestion import build_graph  # noqa: E402
from adpathrank.models import DEFAULT_WEIGHTS  # noqa: E402

TOLERANCE = 1e-9
DEFAULT_TIMEOUT_S = 10.0


def load_cases(directory: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(directory).glob("*.json"))]


def _get(obj: Any, name: str) -> Any:
    if isinstance(obj, dict):
        return obj[name]
    return getattr(obj, name)


def _call(fn: Callable, args: tuple, kwargs: dict, timeout: float):
    box: dict = {}

    def target() -> None:
        try:
            box["value"] = fn(*args, **kwargs)
        except BaseException as exc:  # noqa: BLE001 - solutions are untrusted
            box["error"] = exc

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        return "timeout", None
    if "error" in box:
        return "error", box["error"]
    return "ok", box["value"]


def _check_ranking(result: Any, expected: list[dict]) -> tuple[bool, str]:
    try:
        got = list(result)
    except TypeError:
        return False, f"result is not a list (got {type(result).__name__})"
    if len(got) != len(expected):
        return False, f"expected {len(expected)} path(s), got {len(got)}"
    for index, (g, e) in enumerate(zip(got, expected), start=1):
        try:
            nodes = list(_get(g, "nodes"))
            score = float(_get(g, "score"))
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            return False, f"path #{index}: missing nodes/score ({exc})"
        if nodes != e["nodes"]:
            return False, f"path #{index}: expected nodes {e['nodes']}, got {nodes}"
        if abs(score - e["score"]) > TOLERANCE:
            return False, f"path #{index}: expected score {e['score']}, got {score}"
    return True, "ok"


def run_case(case: dict, rank_paths: Callable, timeout: float = DEFAULT_TIMEOUT_S) -> dict:
    """Run every call of a case; the case passes only if all calls pass."""
    messages = []
    passed = True
    for number, call in enumerate(case["calls"], start=1):
        graph = build_graph(case["graph"])  # fresh copy: solutions may mutate it
        weights = case.get("weights", "DEFAULT")
        weights = dict(DEFAULT_WEIGHTS) if weights == "DEFAULT" else dict(weights)
        params = dict(call["params"])
        k = params.pop("k")
        status, value = _call(rank_paths, (graph, weights, k), params, timeout)
        expect = call["expect"]
        if status == "timeout":
            ok, msg = False, f"timeout after {timeout}s (possible infinite loop)"
        elif expect["type"] == "error":
            if status == "error" and isinstance(value, ValueError):
                ok, msg = True, "ok"
            elif status == "error":
                ok, msg = False, f"expected ValueError, got {type(value).__name__}: {value}"
            else:
                ok, msg = False, "expected ValueError, but the call returned normally"
        elif status == "error":
            ok, msg = False, f"unexpected {type(value).__name__}: {value}"
        else:
            ok, msg = _check_ranking(value, expect["paths"])
        passed = passed and ok
        messages.append(f"call {number}: {msg}")
    return {"id": case["id"], "category": case["category"], "covers": case["covers"],
            "passed": passed, "details": messages}


def summarize(results: list[dict]) -> dict:
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    return {"total": total, "passed": passed, "failed": total - passed,
            "tpr_percent": round(100.0 * passed / total, 2) if total else 0.0}
```

### `tests/test_dev_rank_paths.py`
```python
"""Development tests for rank_paths (DT-01 ... DT-06).

These tests are EXPERIMENTAL: they fail until rank_paths is implemented/integrated
(Week 2). Run only the prototype tests with:  pytest -m "not experimental"
"""

from pathlib import Path

import pytest

import casekit
from adpathrank.engine import rank_paths

CASES = casekit.load_cases(Path(__file__).parent / "dev" / "cases")


@pytest.mark.experimental
@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_dev_case(case):
    result = casekit.run_case(case, rank_paths)
    assert result["passed"], "; ".join(result["details"])
```

### `tests/dev/cases/DT-01.json`
```json
{
  "id": "DT-01",
  "category": "typical",
  "covers": [
    "AC-6",
    "AC-7"
  ],
  "description": "Three alternative paths to one target; the 1-edge path ranks second, not first.",
  "graph": {
    "nodes": [
      {
        "id": "u1",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "g1",
        "type": "Group",
        "owned": false,
        "target": false
      },
      {
        "id": "c1",
        "type": "Computer",
        "owned": false,
        "target": false
      },
      {
        "id": "DC01",
        "type": "Computer",
        "owned": false,
        "target": true
      }
    ],
    "edges": [
      {
        "source": "u1",
        "target": "g1",
        "type": "MemberOf"
      },
      {
        "source": "g1",
        "target": "DC01",
        "type": "AdminTo"
      },
      {
        "source": "u1",
        "target": "DC01",
        "type": "GenericAll"
      },
      {
        "source": "u1",
        "target": "c1",
        "type": "HasSession"
      },
      {
        "source": "c1",
        "target": "DC01",
        "type": "AdminTo"
      }
    ]
  },
  "weights": "DEFAULT",
  "calls": [
    {
      "params": {
        "k": 3
      },
      "expect": {
        "type": "ranking",
        "paths": [
          {
            "nodes": [
              "u1",
              "g1",
              "DC01"
            ],
            "score": 4.0
          },
          {
            "nodes": [
              "u1",
              "DC01"
            ],
            "score": 4.5
          },
          {
            "nodes": [
              "u1",
              "c1",
              "DC01"
            ],
            "score": 6.0
          }
        ]
      }
    }
  ]
}
```

### `tests/dev/cases/DT-02.json`
```json
{
  "id": "DT-02",
  "category": "typical",
  "covers": [
    "AC-6",
    "AC-7",
    "AC-8",
    "AC-9"
  ],
  "description": "Two owned nodes, two targets; one path passes through another owned node; fewer than k paths exist.",
  "graph": {
    "nodes": [
      {
        "id": "u1",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "u2",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "g1",
        "type": "Group",
        "owned": false,
        "target": false
      },
      {
        "id": "s1",
        "type": "Computer",
        "owned": false,
        "target": true
      },
      {
        "id": "s2",
        "type": "Computer",
        "owned": false,
        "target": true
      }
    ],
    "edges": [
      {
        "source": "u1",
        "target": "g1",
        "type": "MemberOf"
      },
      {
        "source": "g1",
        "target": "s1",
        "type": "AdminTo"
      },
      {
        "source": "u2",
        "target": "s2",
        "type": "CanRDP"
      },
      {
        "source": "u2",
        "target": "u1",
        "type": "ForceChangePassword"
      }
    ]
  },
  "weights": "DEFAULT",
  "calls": [
    {
      "params": {
        "k": 5
      },
      "expect": {
        "type": "ranking",
        "paths": [
          {
            "nodes": [
              "u2",
              "s2"
            ],
            "score": 3.5
          },
          {
            "nodes": [
              "u1",
              "g1",
              "s1"
            ],
            "score": 4.0
          },
          {
            "nodes": [
              "u2",
              "u1",
              "g1",
              "s1"
            ],
            "score": 6.5
          }
        ]
      }
    }
  ]
}
```

### `tests/dev/cases/DT-03.json`
```json
{
  "id": "DT-03",
  "category": "boundary",
  "covers": [
    "AC-4"
  ],
  "description": "No path: the only edge points from the target to the owned node (direction matters).",
  "graph": {
    "nodes": [
      {
        "id": "u1",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "DC01",
        "type": "Computer",
        "owned": false,
        "target": true
      }
    ],
    "edges": [
      {
        "source": "DC01",
        "target": "u1",
        "type": "AdminTo"
      }
    ]
  },
  "weights": "DEFAULT",
  "calls": [
    {
      "params": {
        "k": 3
      },
      "expect": {
        "type": "ranking",
        "paths": []
      }
    }
  ]
}
```

### `tests/dev/cases/DT-04.json`
```json
{
  "id": "DT-04",
  "category": "boundary",
  "covers": [
    "AC-7"
  ],
  "description": "Equal scores and equal lengths: tie broken lexicographically by node-id sequence.",
  "graph": {
    "nodes": [
      {
        "id": "u1",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "a",
        "type": "Group",
        "owned": false,
        "target": false
      },
      {
        "id": "b",
        "type": "Group",
        "owned": false,
        "target": false
      },
      {
        "id": "DC01",
        "type": "Computer",
        "owned": false,
        "target": true
      }
    ],
    "edges": [
      {
        "source": "u1",
        "target": "b",
        "type": "MemberOf"
      },
      {
        "source": "u1",
        "target": "a",
        "type": "MemberOf"
      },
      {
        "source": "a",
        "target": "DC01",
        "type": "AdminTo"
      },
      {
        "source": "b",
        "target": "DC01",
        "type": "AdminTo"
      }
    ]
  },
  "weights": "DEFAULT",
  "calls": [
    {
      "params": {
        "k": 2
      },
      "expect": {
        "type": "ranking",
        "paths": [
          {
            "nodes": [
              "u1",
              "a",
              "DC01"
            ],
            "score": 4.0
          },
          {
            "nodes": [
              "u1",
              "b",
              "DC01"
            ],
            "score": 4.0
          }
        ]
      }
    }
  ]
}
```

### `tests/dev/cases/DT-05.json`
```json
{
  "id": "DT-05",
  "category": "invalid",
  "covers": [
    "AC-8"
  ],
  "description": "k = 0 is invalid.",
  "graph": {
    "nodes": [
      {
        "id": "u1",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "g1",
        "type": "Group",
        "owned": false,
        "target": false
      },
      {
        "id": "c1",
        "type": "Computer",
        "owned": false,
        "target": false
      },
      {
        "id": "DC01",
        "type": "Computer",
        "owned": false,
        "target": true
      }
    ],
    "edges": [
      {
        "source": "u1",
        "target": "g1",
        "type": "MemberOf"
      },
      {
        "source": "g1",
        "target": "DC01",
        "type": "AdminTo"
      },
      {
        "source": "u1",
        "target": "DC01",
        "type": "GenericAll"
      },
      {
        "source": "u1",
        "target": "c1",
        "type": "HasSession"
      },
      {
        "source": "c1",
        "target": "DC01",
        "type": "AdminTo"
      }
    ]
  },
  "weights": "DEFAULT",
  "calls": [
    {
      "params": {
        "k": 0
      },
      "expect": {
        "type": "error",
        "exception": "ValueError"
      }
    }
  ]
}
```

### `tests/dev/cases/DT-06.json`
```json
{
  "id": "DT-06",
  "category": "invalid",
  "covers": [
    "AC-10"
  ],
  "description": "Weight table lacks HasSession, which occurs in the graph.",
  "graph": {
    "nodes": [
      {
        "id": "u1",
        "type": "User",
        "owned": true,
        "target": false
      },
      {
        "id": "g1",
        "type": "Group",
        "owned": false,
        "target": false
      },
      {
        "id": "c1",
        "type": "Computer",
        "owned": false,
        "target": false
      },
      {
        "id": "DC01",
        "type": "Computer",
        "owned": false,
        "target": true
      }
    ],
    "edges": [
      {
        "source": "u1",
        "target": "g1",
        "type": "MemberOf"
      },
      {
        "source": "g1",
        "target": "DC01",
        "type": "AdminTo"
      },
      {
        "source": "u1",
        "target": "DC01",
        "type": "GenericAll"
      },
      {
        "source": "u1",
        "target": "c1",
        "type": "HasSession"
      },
      {
        "source": "c1",
        "target": "DC01",
        "type": "AdminTo"
      }
    ]
  },
  "weights": {
    "MemberOf": 1,
    "AdminTo": 2,
    "CanRDP": 3,
    "GenericAll": 4,
    "ForceChangePassword": 2
  },
  "calls": [
    {
      "params": {
        "k": 3
      },
      "expect": {
        "type": "error",
        "exception": "ValueError"
      }
    }
  ]
}
```
