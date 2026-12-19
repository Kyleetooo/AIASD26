Experiment B (extended context)
Date: 2026-12-19 12:32
Tool: Claude (claude.ai), separate account, new chat, no Project, no memory
Model: Sonnet 5
Prompt: experiments/context_packs/B/prompt_B_full.md (unmodified)
Used: first response only, no follow-up prompts
Note: the response contained 2 python blocks with 'def rank_paths'. Extraction rule (same for A and B): the first python block containing 'def rank_paths' is saved unmodified as raw/ranking.py; the second block (an integration snippet) was ignored. The first extraction attempt stopped with an error and changed nothing.
