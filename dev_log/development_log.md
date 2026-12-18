# Development Log

One row per significant development task. Approaches compared later (Assignment 5): **Code Generation (CG)** vs **Code Review (CR)**;
non-code activities are marked *Spec* (specification drafting) so they stay out of that comparison.
Times are in minutes. `__` = to be filled by the author from real measurements - never estimated retroactively.

| ID | Task | Acceptance criteria | AI tool / model | Approach | Context given to AI | Impl. / Verif. / Corr. (min) | Defects found | Decision & verification |
|---|---|---|---|---|---|---|---|---|
| D-01 | Select project, define problem, I/O, scope | Topic satisfies minimum project requirements; scope split initial vs experimental | Claude (chat) - model: __ [CONFIRM in UI] | Spec | Course assignment PDF, thesis topic | __ / __ / __ | n/a | Topic = AD-PathRank, tied to thesis; to confirm with instructor: __ |
| D-02 | Formulate model, spec decisions S-1..S-7, acceptance criteria AC-1..AC-10 | >= 8 verifiable criteria; formula unambiguous | Claude (chat) - model: __ | Spec | Problem definition from D-01 | __ / __ / __ | Ambiguities found while writing tests (S-2, S-5 added) | Author reviewed every criterion and recomputed examples: [CONFIRM] |
| D-03 | Design 6 dev + 8 evaluation test cases with hand-computed expected results | >= 6 + 6; 2 typical / 2 boundary / 2 invalid per set; eval differs from dev | Claude (chat) - model: __ | Spec | Spec and AC from D-02 | __ / __ / __ | n/a | Expected values re-verified by an independent throw-away implementation and 4 deliberately wrong variants (each failed >= 1 eval test) |
| D-04 | Generate repo scaffold and initial prototype (ingestion, shortest_paths, reporting/CLI, tools) | AC-1..AC-5 pass; `rank_paths` unimplemented | Claude (chat) - model: __ | CG | Spec, test cases | __ / __ / __ | __ | `pytest -m "not experimental"` = 26 passed (re-run by author: [CONFIRM]); commit __ |
| D-05 | Experiment A: generate `rank_paths` with minimal context | see AC-6..AC-10 | __ | CG | Task text only | __ / __ / __ | __ | __ |
| D-06 | Experiment B: generate `rank_paths` with extended context | see AC-6..AC-10 | __ (same model as D-05) | CG | Task text + code + dev tests | __ / __ / __ | __ | __ |
| D-07 | Correct both solutions, select the better, integrate | all dev + eval tests pass | __ | __ | __ | __ / __ / __ | __ | __ |

## Notes
- Prompts and responses of D-05 and D-06 are stored in `experiments/A|B/`.
- Honesty note: D-01..D-04 were produced in an interactive AI-assisted session (the assignment asks for criteria to be formulated
  independently before AI interaction - the author must state here how this was handled and reviewed): ______
