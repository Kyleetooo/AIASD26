Experiment A (minimal context)
Date: 2026-12-19 12:35
Tool: Claude (claude.ai), separate account, new chat, no Project, no memory
Model: Sonnet 5
Prompt: experiments/context_packs/A/prompt_A_full.md (unmodified)
Used: first response only, no follow-up prompts
Extraction rule: first python block containing 'def rank_paths', saved unmodified.
Note: the first evaluation attempt at 12:40:14 crashed before any test ran because of a bug in the evaluation runner (tools/run_cases.py did not register the loaded module in sys.modules, which @dataclass needs). The runner was fixed and the verification clock for A was restarted after the fix; the infrastructure time is excluded from T_verification. The bug is not a defect of the AI solution and is not counted in ND.
