# 04. Project context (Context Engineering)

## 1. Context inventory (what the project "knows")
| # | Context element | Where it lives |
|---|---|---|
| 1 | Project description and functional requirements | `docs/01_*`, `docs/02_*`, `experiments/prompts/task_description.md` |
| 2 | Project structure | section 3 below |
| 3 | Input/output data formats | `docs/02_*` (section 1, 4), `src/adpathrank/ingestion.py` |
| 4 | Libraries and dependencies | `requirements.txt` |
| 5 | Existing source code and interfaces | `src/adpathrank/*.py` (incl. the `rank_paths` stub with its signature) |
| 6 | Development tests | `tests/dev/cases/DT-*.json`, `tests/test_dev_rank_paths.py`, `tools/casekit.py` |
| 7 | README | `README.md` |

## 2. Context configurations (the independent variable)
| | Experiment A - minimal | Experiment B - extended |
|---|---|---|
| Task description, requirements, formula, interface, graph representation | yes (`task_description.md`) | yes - identical text |
| Existing source code (`models`, `errors`, `ingestion`, `engine`, `reporting`, `__init__`) | no | yes |
| Development tests (6 cases + runner) | no | yes |
| Dependencies (`requirements.txt`) | stated in the task text | file included |
| Evaluation tests | **never** | **never** |
| Other project files / chat history / memory | no | no |

Prompts are generated reproducibly by `tools/build_context_pack.py`, which also fails if evaluation-related text leaks in.

## 3. Project structure
```
adpathrank/
|-- dev_log/
|   `-- development_log.md
|-- docs/
|   |-- 01_problem_definition.md
|   |-- 02_requirements_and_acceptance_criteria.md
|   |-- 03_dev_test_cases.md
|   |-- 04_project_context.md
|   `-- 05_experiment_protocol.md
|-- experiments/
|   |-- A/
|   |   |-- raw/
|   |   |   `-- .gitkeep
|   |   `-- README.md
|   |-- B/
|   |   |-- raw/
|   |   |   `-- .gitkeep
|   |   `-- README.md
|   |-- prompts/
|   |   |-- README.md
|   |   `-- task_description.md
|   |-- metrics.example.json
|   `-- metrics.json
|-- report/
|   `-- REPORT_DRAFT.md
|-- src/
|   `-- adpathrank/
|       |-- __init__.py
|       |-- __main__.py
|       |-- cli.py
|       |-- engine.py
|       |-- errors.py
|       |-- ingestion.py
|       |-- models.py
|       `-- reporting.py
|-- tests/
|   |-- dev/
|   |   |-- cases/   (DT-01.json ... DT-06.json)
|   |   `-- examples/
|   |       `-- example_graph.json
|   |-- unit/
|   |   |-- test_cli.py
|   |   |-- test_ingestion.py
|   |   `-- test_shortest_paths.py
|   |-- conftest.py
|   `-- test_dev_rank_paths.py
|-- tools/
|   |-- build_context_pack.py
|   |-- casekit.py
|   |-- compare.py
|   |-- hash_cases.py
|   `-- run_cases.py
|-- .gitignore
|-- README.md
|-- pyproject.toml
|-- pytest.ini
|-- requirements-dev.txt
`-- requirements.txt
```

## 4. Components and data flow
```mermaid
flowchart LR
    F[graph.json] --> I[Ingestion<br/>load_graph / build_graph]
    I -->|nx.DiGraph| E[Graph & Path Engine<br/>shortest_paths / rank_paths]
    E -->|list of Path / RankedPath| R[Reporting<br/>text / JSON / CLI]
```
