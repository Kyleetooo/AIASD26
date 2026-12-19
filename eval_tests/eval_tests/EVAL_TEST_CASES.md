# Evaluation test cases (ET-01 ... ET-08)

**Never share with the AI assistant.** Used only to assess generated solutions. Fixtures: `eval_tests/cases/`.

`W` = `{MemberOf:1, AdminTo:2, HasSession:3, CanRDP:3, GenericAll:4, ForceChangePassword:2}`; defaults `length_penalty=0.5`, `max_depth=6`. (O) = owned, (T) = target. Expected results are ordered; only `nodes` and `score` are compared (tolerance 1e-9).

## ET-01 - typical

- **Covers:** AC-6, AC-7
- **Purpose:** Two-edge group chain beats the direct 1-edge path; three distinct scores.
- **Nodes:** a(O), g, da(T), c
- **Edges:** `a -MemberOf-> g`; `g -MemberOf-> da`; `a -GenericAll-> da`; `a -CanRDP-> c`; `c -AdminTo-> da`
- **Call:** W (default table), k=3
- **Expected (call):** `[a,g,da]` 3.0<br>`[a,da]` 4.5<br>`[a,c,da]` 6.0

## ET-02 - typical

- **Covers:** AC-6, AC-7, AC-8, AC-9
- **Purpose:** Two owned and two target nodes; paths pass through a target (dc -> srv) and through another owned node (o1 -> o2); two exact ties (8.5 and 9.5) broken by S-4; k=6 of 10 candidates drops the four worst paths.
- **Nodes:** o1(O), o2(O), g1, g2, ws, dc(T), srv(T)
- **Edges:** `o2 -CanRDP-> ws`; `dc -AdminTo-> srv`; `o1 -ForceChangePassword-> o2`; `g2 -GenericAll-> dc`; `o1 -MemberOf-> g1`; `ws -CanRDP-> dc`; `o2 -MemberOf-> g2`; `g1 -AdminTo-> dc`
- **Call:** W (default table), k=6
- **Expected (call):** `[o1,g1,dc]` 4.0<br>`[o2,g2,dc]` 6.0<br>`[o1,g1,dc,srv]` 6.5<br>`[o2,ws,dc]` 7.0<br>`[o1,o2,g2,dc]` 8.5<br>`[o2,g2,dc,srv]` 8.5

## ET-03 - boundary

- **Covers:** AC-9
- **Purpose:** Cycle b <-> c: only simple paths are allowed; the search must terminate.
- **Nodes:** a(O), b, c, t(T)
- **Edges:** `a -MemberOf-> b`; `b -MemberOf-> c`; `c -MemberOf-> b`; `c -AdminTo-> t`
- **Call:** W (default table), k=5
- **Expected (call):** `[a,b,c,t]` 5.5

## ET-04 - boundary

- **Covers:** AC-9
- **Purpose:** 6-edge chain: included under the default max_depth (6), excluded with max_depth=5.
- **Nodes:** n0(O), n1, n2, n3, n4, n5, n6(T)
- **Edges:** `n0 -MemberOf-> n1`; `n1 -MemberOf-> n2`; `n2 -MemberOf-> n3`; `n3 -MemberOf-> n4`; `n4 -MemberOf-> n5`; `n5 -MemberOf-> n6`
- **Call 1:** W (default table), k=3
- **Expected (call 1):** `[n0,n1,n2,n3,n4,n5,n6]` 9.0
- **Call 2:** W (default table), k=3, max_depth=5
- **Expected (call 2):** `[]`

## ET-05 - invalid

- **Covers:** AC-8
- **Purpose:** k = 2.5 (not an integer) is invalid.
- **Nodes:** a(O), g, da(T), c
- **Edges:** `a -MemberOf-> g`; `g -MemberOf-> da`; `a -GenericAll-> da`; `a -CanRDP-> c`; `c -AdminTo-> da`
- **Call:** W (default table), k=2.5
- **Expected (call):** `ValueError`

## ET-06 - invalid

- **Covers:** AC-10
- **Purpose:** Negative weight for GenericAll.
- **Nodes:** a(O), g, da(T), c
- **Edges:** `a -MemberOf-> g`; `g -MemberOf-> da`; `a -GenericAll-> da`; `a -CanRDP-> c`; `c -AdminTo-> da`
- **Call:** custom weights: {"MemberOf": 1, "AdminTo": 2, "HasSession": 3, "CanRDP": 3, "GenericAll": -4, "ForceChangePassword": 2}, k=3
- **Expected (call):** `ValueError`

## ET-07 - boundary

- **Covers:** AC-9
- **Purpose:** Node is both owned and target; the only closed walk is not a simple path; zero-edge paths are excluded.
- **Nodes:** x(O)(T), g
- **Edges:** `x -MemberOf-> g`; `g -MemberOf-> x`
- **Call:** W (default table), k=3
- **Expected (call):** `[]`

## ET-08 - boundary

- **Covers:** AC-6, AC-7, AC-8
- **Purpose:** Non-integer weights, length_penalty=0.1. Three paths tie at exactly 1.1 (one 1-edge, two 2-edge): fewer edges first, then lexicographic. The two 2-edge sums differ by float noise (1.1 vs 1.0999999999999999) opposite to the lexicographic order, so comparison without tolerance gives a wrong order. Edges are listed in non-sorted order. Call 2 cuts the tie with k=2.
- **Nodes:** s(O), a, b, t(T)
- **Edges:** `s -CanRDP-> b`; `b -ForceChangePassword-> t`; `s -MemberOf-> t`; `a -AdminTo-> b`; `s -GenericAll-> a`; `a -HasSession-> t`
- **Weights:** custom: {"MemberOf": 1.0, "AdminTo": 0.2, "HasSession": 0.5, "CanRDP": 0.3, "GenericAll": 0.4, "ForceChangePassword": 0.6}
- **Call 1:** k=3, length_penalty=0.1
- **Expected (call 1):** `[s,t]` 1.1<br>`[s,a,t]` 1.1<br>`[s,b,t]` 1.1
- **Call 2:** k=2, length_penalty=0.1
- **Expected (call 2):** `[s,t]` 1.1<br>`[s,a,t]` 1.1
