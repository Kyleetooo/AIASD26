Experiment A (minimal context)
Date: 2026-12-19 12:35
Tool: Claude (claude.ai), separate account, new chat, no Project, no memory
Model: Sonnet 5
Prompt: experiments/context_packs/A/prompt_A_full.md (unmodified)
Used: first response only, no follow-up prompts
Extraction rule: first python block containing 'def rank_paths', saved unmodified.
Note: the first evaluation attempt at 12:40:14 crashed before any test ran because of a bug in the evaluation runner (tools/run_cases.py did not register the loaded module in sys.modules, which @dataclass needs). The runner was fixed and the verification clock for A was restarted after the fix; the infrastructure time is excluded from T_verification. The bug is not a defect of the AI solution and is not counted in ND.
Note: A_verif_end was first marked at 18:07:29 (326.08 min after the start) because the author was away; that value is not working time. The raw line stays in experiments/timelog.csv. The verification end used for the metrics is the last logged action before the break (2026-12-19T12:43:07). The author did not review the solution code line by line; the review was done by the assistant.
