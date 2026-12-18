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
