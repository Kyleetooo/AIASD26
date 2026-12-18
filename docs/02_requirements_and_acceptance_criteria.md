# 02. Requirements, specification decisions and acceptance criteria

> Acceptance criteria are fixed **before** the AI-generated experimental code exists and are not changed after seeing results.

## 1. Input format (simplified JSON)
```json
{
  "nodes": [{"id": "u1", "type": "User", "owned": true, "target": false}],
  "edges": [{"source": "u1", "target": "g1", "type": "MemberOf"}]
}
```
- Node types: `User`, `Group`, `Computer`. `owned` / `target` are optional booleans (default `false`).
- Edge types: `MemberOf`, `AdminTo`, `HasSession`, `CanRDP`, `GenericAll`, `ForceChangePassword`. Edges are directed.

## 2. Prioritization model
For a path with edges e1 ... en:

    score(path) = sum( w[type(e_i)] ) + lambda * n          (lower score = higher priority)

`w` is a weight table (parameter, each >= 0), `lambda` = `length_penalty` (default 0.5), `n` = number of edges.
The illustrative weights used in tests are `MemberOf=1, AdminTo=2, HasSession=3, CanRDP=3, GenericAll=4, ForceChangePassword=2`
(**not calibrated**; calibration against real techniques belongs to the thesis).

Worked example (weights above, lambda = 0.5): `u1-MemberOf->g1-AdminTo->DC01` = 1 + 2 + 0.5*2 = **4.0**;
`u1-GenericAll->DC01` = 4 + 0.5 = **4.5**; `u1-HasSession->c1-AdminTo->DC01` = 3 + 2 + 1.0 = **6.0**.
The baseline mode returns only the 1-edge path; the prioritization ranks it second.

## 3. Specification decisions (S-1 ... S-7)
| ID | Decision |
|---|---|
| S-1 | Lower score is better. |
| S-2 | A path starts at any owned node, ends at any target node; intermediate nodes may be of any kind (including owned/target). |
| S-3 | Paths are simple (no repeated node) and have at least one edge; at most `max_depth` edges (default 6). |
| S-4 | Ties (score difference < 1e-9): fewer edges first, then lexicographic order of the node-id sequence. |
| S-5 | Graph has at most one edge per ordered node pair and no self-loops (enforced by ingestion). |
| S-6 | `rank_paths` raises `ValueError` for invalid `k` (non-int, bool, < 1) and for invalid weights (missing type present in graph, non-number, bool, negative). |
| S-7 | Results are compared by `nodes` and `score` (tolerance 1e-9); `edges` are informational. |

## 4. Interfaces
```python
load_graph(path: str) -> nx.DiGraph                      # raises GraphValidationError (subclass of ValueError)
shortest_paths(graph) -> list[Path]                      # baseline mode
rank_paths(graph, weights, k, length_penalty=0.5, max_depth=6) -> list[RankedPath]   # experimental
# Path: nodes: list[str], edges: list[str];  RankedPath = Path + score: float
```
Graph representation: `networkx.DiGraph`; node attributes `type`, `owned`, `target`; edge attribute `type`.

## 5. Acceptance criteria
**Initial prototype (Week 1)**
| ID | Criterion | Verified by |
|---|---|---|
| AC-1 | A valid JSON file loads; node/edge counts equal the file; edge direction and attributes are preserved. | `tests/unit/test_ingestion.py` |
| AC-2 | Invalid input (malformed JSON, missing required field, unknown node/edge type, duplicate id, edge to unknown node, self-loop, duplicate edge pair) raises `GraphValidationError` with a reason. | `tests/unit/test_ingestion.py` |
| AC-3 | `shortest_paths` returns all owned->target paths with the globally minimal number of edges, sorted lexicographically. | `tests/unit/test_shortest_paths.py` |
| AC-4 | If no path exists, both modes return an empty list (no exception). | unit tests, DT-03 |
| AC-5 | Output is deterministic: identical input gives identical output. | unit test; tie-break tests DT-04, ET-08 |

**Experimental functionality (Week 2)**
| ID | Criterion | Verified by |
|---|---|---|
| AC-6 | Each score equals the manual calculation by the formula (tolerance 1e-9). | DT-01, DT-02 / ET-01, ET-02 |
| AC-7 | Results are sorted by ascending score with the tie-break rule S-4. | DT-01, DT-02, DT-04 / ET-01, ET-02, ET-08 |
| AC-8 | At most `k` paths are returned (fewer if fewer exist); invalid `k` raises `ValueError`. | DT-02, DT-05 / ET-02, ET-05 |
| AC-9 | Only simple paths with 1..`max_depth` edges are returned; cycles never cause non-termination. | DT-02 / ET-03, ET-04, ET-07 |
| AC-10 | Invalid weights raise `ValueError`. | DT-06 / ET-06 |

## 6. Test cases
- 6 development tests (2 typical, 2 boundary, 2 invalid): `03_dev_test_cases.md`, fixtures in `tests/dev/cases/`.
- 8 evaluation tests (2 typical, 4 boundary, 2 invalid), different from the development tests: kept in the separate
  evaluation pack (`eval_tests/`), **never shown to the AI assistant**.
- Expected results were computed by hand from the formula before any AI-generated `rank_paths` existed, and were
  additionally cross-checked with an independent throw-away implementation that is not part of the repository.
