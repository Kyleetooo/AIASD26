# Experiment A - minimal context

Store here, **unedited**, in this order:

| File | Content |
|---|---|
| `session.md` | date/time, AI tool, exact model/version, settings, chat mode (fresh session, memory/history off), time stamps (start, response received) |
| `prompt.md` | the exact text that was sent (copy of `context_packs/A/prompt_A_full.md`) |
| `response.md` | the full first response of the AI, untouched |
| `raw/solution.py` | the code from the response, copied **without any change** |
| `eval_result.json` | output of `python tools/run_cases.py --cases eval_tests/cases --solution experiments/A/raw/solution.py --label A --out experiments/A/eval_result.json` |
| `defects.md` | list of distinct root-cause defects found (-> ND) |
| `corrected/solution.py` | the version after YOUR corrections (only after everything above is saved and committed) |
