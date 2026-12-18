`task_description.md` is the single source of the task text. It is IDENTICAL in A and B.
Run `python tools/build_context_pack.py` (after tagging the prototype commit) to generate the final
prompts in `experiments/context_packs/{A,B}/`. The script also checks that nothing related to
evaluation tests is present.
