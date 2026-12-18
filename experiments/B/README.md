# Experiment B - extended context

Store here, **unedited**, in this order:

| File | Content |
|---|---|
| `session.md` | date/time, AI tool, exact model/version, settings, chat mode (fresh session, memory/history off), time stamps (start, response received) |
| `prompt.md` | the exact text that was sent (copy of `context_packs/B/prompt_B_full.md`) |
| `response.md` | the full first response of the AI, untouched |
| `raw/ranking.py` | the code from the response, copied **without any change** |
| `eval_result.json` | output of `python tools/run_cases.py --cases eval_tests/cases --solution experiments/B/raw/ranking.py --label B --out experiments/B/eval_result.json` |
| `defects.md` | list of distinct root-cause defects found (-> ND) |
| `corrected/solution.py` | the version after YOUR corrections (only after everything above is saved and committed) |
