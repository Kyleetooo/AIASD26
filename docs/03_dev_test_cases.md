# Development test cases (DT-01 ... DT-06)

These tests may be shown to the AI assistant (Experiment B context). Fixtures: `tests/dev/cases/`.

`W` = `{MemberOf:1, AdminTo:2, HasSession:3, CanRDP:3, GenericAll:4, ForceChangePassword:2}`; defaults `length_penalty=0.5`, `max_depth=6`. (O) = owned, (T) = target. Expected results are ordered; only `nodes` and `score` are compared (tolerance 1e-9).

## DT-01 - typical

- **Covers:** AC-6, AC-7
- **Purpose:** Three alternative paths to one target; the 1-edge path ranks second, not first.
- **Nodes:** u1(O), g1, c1, DC01(T)
- **Edges:** `u1 -MemberOf-> g1`; `g1 -AdminTo-> DC01`; `u1 -GenericAll-> DC01`; `u1 -HasSession-> c1`; `c1 -AdminTo-> DC01`
- **Call:** W (default table), k=3
- **Expected (call):** `[u1,g1,DC01]` 4.0<br>`[u1,DC01]` 4.5<br>`[u1,c1,DC01]` 6.0

## DT-02 - typical

- **Covers:** AC-6, AC-7, AC-8, AC-9
- **Purpose:** Two owned nodes, two targets; one path passes through another owned node; fewer than k paths exist.
- **Nodes:** u1(O), u2(O), g1, s1(T), s2(T)
- **Edges:** `u1 -MemberOf-> g1`; `g1 -AdminTo-> s1`; `u2 -CanRDP-> s2`; `u2 -ForceChangePassword-> u1`
- **Call:** W (default table), k=5
- **Expected (call):** `[u2,s2]` 3.5<br>`[u1,g1,s1]` 4.0<br>`[u2,u1,g1,s1]` 6.5

## DT-03 - boundary

- **Covers:** AC-4
- **Purpose:** No path: the only edge points from the target to the owned node (direction matters).
- **Nodes:** u1(O), DC01(T)
- **Edges:** `DC01 -AdminTo-> u1`
- **Call:** W (default table), k=3
- **Expected (call):** `[]`

## DT-04 - boundary

- **Covers:** AC-7
- **Purpose:** Equal scores and equal lengths: tie broken lexicographically by node-id sequence.
- **Nodes:** u1(O), a, b, DC01(T)
- **Edges:** `u1 -MemberOf-> b`; `u1 -MemberOf-> a`; `a -AdminTo-> DC01`; `b -AdminTo-> DC01`
- **Call:** W (default table), k=2
- **Expected (call):** `[u1,a,DC01]` 4.0<br>`[u1,b,DC01]` 4.0

## DT-05 - invalid

- **Covers:** AC-8
- **Purpose:** k = 0 is invalid.
- **Nodes:** u1(O), g1, c1, DC01(T)
- **Edges:** `u1 -MemberOf-> g1`; `g1 -AdminTo-> DC01`; `u1 -GenericAll-> DC01`; `u1 -HasSession-> c1`; `c1 -AdminTo-> DC01`
- **Call:** W (default table), k=0
- **Expected (call):** `ValueError`

## DT-06 - invalid

- **Covers:** AC-10
- **Purpose:** Weight table lacks HasSession, which occurs in the graph.
- **Nodes:** u1(O), g1, c1, DC01(T)
- **Edges:** `u1 -MemberOf-> g1`; `g1 -AdminTo-> DC01`; `u1 -GenericAll-> DC01`; `u1 -HasSession-> c1`; `c1 -AdminTo-> DC01`
- **Call:** custom weights: {"MemberOf": 1, "AdminTo": 2, "CanRDP": 3, "GenericAll": 4, "ForceChangePassword": 2}, k=3
- **Expected (call):** `ValueError`
