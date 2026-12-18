# AD-PathRank

Prototype for **prioritizing attack paths in internal Active Directory infrastructure**, built for
*Practical Assignment 1: Context Engineering & AI-Assisted Development* (AI-Assisted Software Development, AITU).
It is a simplified slice of the author's master's thesis topic and doubles as a testbed for a controlled experiment:
**how does extra project context change the correctness of AI-generated code?**

## Components
```mermaid
flowchart LR
    F[graph.json] --> I[Ingestion]
    I -->|nx.DiGraph| E[Graph & Path Engine]
    E -->|paths| R[Reporting / CLI]
```
| Component | Module | Status |
|---|---|---|
| Ingestion (load + validate JSON) | `src/adpathrank/ingestion.py` | implemented (Week 1) |
| Graph & Path Engine | `src/adpathrank/engine.py` | `shortest_paths` implemented; `rank_paths` **intentionally unimplemented** until the experiment |
| Reporting / CLI | `reporting.py`, `cli.py` | implemented (Week 1) |

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
pytest -m "not experimental"                           # prototype tests (AC-1 ... AC-5)
python -m adpathrank tests/dev/examples/example_graph.json
```
Input format and the prioritization model: `docs/02_requirements_and_acceptance_criteria.md`.

## Repository map
| Path | Purpose |
|---|---|
| `docs/` | problem definition, requirements and acceptance criteria, dev test cases, project context, experiment protocol |
| `src/adpathrank/` | source code |
| `tests/unit/`, `tests/dev/cases/` | prototype unit tests and development test cases (DT-01..06) |
| `tools/` | case runner, evaluation-pack hashing, context-pack builder, A/B comparison |
| `experiments/` | prompts, raw AI outputs, evaluation results, metrics (filled during Week 2) |
| `dev_log/` | Development Log |
| `report/` | report draft |

## Workflow
1. Week 1: requirements -> prototype -> tag `v0.1-prototype`.
2. Week 2: follow `docs/05_experiment_protocol.md` step by step (A and B in fresh sessions, first response only).
3. `python tools/compare.py` -> table + chart; write the discussion; integrate the better solution; tag `v1.0-final`.

## Integrity rules
- Evaluation tests are never shared with any AI tool and are committed only after the experiment sessions.
- All AI interactions are logged in `dev_log/`; no result or time is estimated or edited after the fact.
