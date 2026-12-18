# 05. Experiment protocol (runbook)

Goal: measure how project context (A: minimal vs B: extended) changes the correctness of AI-generated `rank_paths`.
Everything below must be done and recorded honestly; **no result, time or defect may be estimated or adjusted afterwards**.

## 0. Variables
| Type | Variables |
|---|---|
| Independent | Context configuration: A (task text only) vs B (task text + code + dev tests) |
| Dependent | TPR (% evaluation tests passed), ND (distinct root-cause defects), TDT (implementation + verification + correction, minutes) |
| Controlled | same AI tool and exact model version; same task text (identical sentence for sentence); same prototype commit; same evaluation tests (fixed by hash); same Python / networkx versions and machine; first response only; fresh session with no memory/history; same person measuring |

Hypothesis H1: B yields a higher TPR and lower ND than A. H0: no difference. *No improvement is a valid outcome.*

## 1. Before the experiment (freeze)
- [ ] `pytest -m "not experimental"` is green; prototype committed; **tag `v0.1-prototype`**; commit id recorded in the dev log.
- [ ] Evaluation pack is stored **outside** the repository folder that any AI tool can see (see section 6).
      Fingerprint recorded: `python tools/hash_cases.py <path>/eval_tests` -> `__________________` (date: ______)
- [ ] `python tools/build_context_pack.py` run on the tagged commit; hashes in `experiments/context_packs/*/MANIFEST.txt` saved.
- [ ] Environment recorded: OS ______, Python ______, networkx ______, AI tool ______, **exact model/version** ______, settings (temperature etc., if configurable) ______.
- [ ] Order of sessions decided by coin flip (A first / B first): ______ (reduces order/learning effects).

## 2. Session rules (both experiments)
1. **Fresh session** for each experiment: new chat, no project/workspace attached, **memory and chat-history features off**
   (e.g. a temporary/incognito chat, or a new API call without prior messages). Do not reuse the session in which this
   project was designed - it contains evaluation-test details.
2. Do not give the assistant access to the file system or repository (no IDE agent that indexes the project).
3. Paste the prompt **exactly** as generated (A: `prompt_A_full.md`, B: `prompt_B_full.md`).
4. **Use the first response only.** No follow-up prompts, no "please fix". If the answer is not code at all, record that as the result.
5. Save before touching anything: `prompt.md`, `response.md` (full, unedited), `raw/solution.py` (code copied as is).
   Commit immediately: `exp-A: raw AI output (unmodified)`.
6. Never paste evaluation tests, their results, or failure messages into the AI.

## 3. Time measurement (minutes, stopwatch, no rounding down)
| Phase | Starts | Ends |
|---|---|---|
| T_implementation | prompt is sent | AI code saved as `raw/solution.py` and importable |
| T_verification | first evaluation run | defects identified and classified, evaluation result saved |
| T_correction | you start fixing | corrected version passes all evaluation tests (or you stop - record that) |

Record start/end timestamps in `session.md`. Falsifying times is an academic-integrity violation.

## 4. Running the evaluation (identical for A and B)
```bash
python tools/run_cases.py --cases <path>/eval_tests/cases --solution experiments/A/raw/solution.py \
       --label A --out experiments/A/eval_result.json
python tools/run_cases.py --cases <path>/eval_tests/cases --solution experiments/B/raw/ranking.py \
       --label B --out experiments/B/eval_result.json
```
(B's module uses absolute imports from `adpathrank`, so run from the repo root.)

## 5. Counting defects (ND)
A defect is a **root cause** in the code. Several failing tests caused by the same wrong line/idea count once.
Example: "tie-break ignores edge count" fails ET-08 only -> 1 defect. "Search does not check visited nodes" fails ET-03
(timeout) and ET-07 -> still 1 defect. Write each defect in `defects.md` (id, description, failing cases, fix) and in
`experiments/metrics.json`. A crash/timeout, wrong exception type, wrong ordering, wrong score and wrong filtering are
different root causes unless one line of code explains them all.

## 6. Keeping evaluation tests away from the AI
- `eval_tests/` is listed in `.gitignore`. Keep the folder outside any directory opened in an AI-enabled IDE.
- Run evaluation from a plain terminal.
- After **both** sessions are finished and results are committed: copy `eval_tests/` into the repo, remove the
  `.gitignore` line, verify the fingerprint equals the recorded one, commit `Add evaluation tests (post-experiment)`.

## 7. After the sessions
1. Fill `experiments/metrics.json` (times, defects) -> `python tools/compare.py` -> `comparison.md/csv/png`.
2. Correct both solutions independently (in `corrected/`), measure T_correction, commit.
3. Answer the five discussion questions in the report using only the measured data.
4. Select the better solution (justify with TPR, ND, TDT *and* code quality), integrate it into `engine.py`
   (`rank_paths`), run **all** tests (dev + evaluation), commit `Final: integrate <A|B> solution`, tag `v1.0-final`.

## 8. Optional extension (not required, report separately)
Because LLM output is stochastic, you may repeat each condition n = 3-5 times in fresh sessions and report the mean and range
as supplementary data. The official A/B comparison remains the **first** run of each condition.

## Freeze record (filled 2026-12-18)
- Prototype tag: v0.1-prototype (commit fff8119)
- Evaluation pack fingerprint (tools/hash_cases.py): 3735cfcc40254cafb82f6db57d37d52dcd47fc268395f03d1d4e80412fbf694f
- Environment: Windows, Python 3.12.10, networkx 3.7
- Session order (coin flip): B first, then A
- AI tool and exact model/version (same in A and B): ______
