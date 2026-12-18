"""Assemble the exact prompts for Experiment A (minimal) and B (extended context).

  python tools/build_context_pack.py            # builds experiments/context_packs/{A,B}
  python tools/build_context_pack.py --check    # only verify there is no evaluation-test leakage

A = task description only.
B = the SAME task description + project source code + development tests.
The script refuses to build if anything evaluation-related ends up in a pack.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "context_packs"
TASK = ROOT / "experiments" / "prompts" / "task_description.md"

B_FILES = [
    "requirements.txt",
    "src/adpathrank/__init__.py",
    "src/adpathrank/errors.py",
    "src/adpathrank/models.py",
    "src/adpathrank/ingestion.py",
    "src/adpathrank/engine.py",
    "src/adpathrank/reporting.py",
    "tools/casekit.py",
    "tests/test_dev_rank_paths.py",
] + [f"tests/dev/cases/DT-0{i}.json" for i in range(1, 7)]

FORBIDDEN_MARKERS = ("eval_tests", "ET-0", "EVAL_TEST_CASES", "evaluation test case")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def assert_clean(name: str, text: str) -> None:
    for marker in FORBIDDEN_MARKERS:
        if marker in text:
            sys.exit(f"LEAKAGE CHECK FAILED in {name}: found {marker!r}. Remove it before the experiment.")


def tree_listing() -> str:
    lines = ["adpathrank/"]
    for rel in B_FILES:
        lines.append(f"  {rel}")
    return "\n".join(lines)


def build() -> None:
    task = TASK.read_text(encoding="utf-8").replace("\r\n", "\n")
    prompt_a = task
    parts = [task, "\n\n---\n\n# Project context (existing code, interfaces and development tests)\n",
             "The function must be integrated into the existing project below. Put the implementation in a new "
             "module `src/adpathrank/ranking.py` that uses absolute imports (e.g. `from adpathrank.models import "
             "RankedPath`) and exposes `rank_paths`. Keep existing conventions and interfaces.\n",
             "## Files included\n```\n" + tree_listing() + "\n```\n"]
    for rel in B_FILES:
        content = (ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")
        lang = "json" if rel.endswith(".json") else "python" if rel.endswith(".py") else ""
        parts.append(f"\n### `{rel}`\n```{lang}\n{content.rstrip()}\n```\n")
    prompt_b = "".join(parts)

    for label, text in (("A", prompt_a), ("B", prompt_b)):
        assert_clean(f"prompt {label}", text)
        folder = OUT / label
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"prompt_{label}_full.md").write_text(text, encoding="utf-8")
        (folder / "MANIFEST.txt").write_text(
            f"Experiment {label}\nprompt sha256: {sha(text)}\nprompt characters: {len(text)}\n"
            + ("files: none (task description only)\n" if label == "A" else "files:\n" + "\n".join(f"  - {f}" for f in B_FILES) + "\n"),
            encoding="utf-8")
        print(f"built {folder / f'prompt_{label}_full.md'}  ({len(text)} chars, sha256 {sha(text)[:12]}...)")


if __name__ == "__main__":
    if "--check" in sys.argv:
        for rel in B_FILES:
            assert_clean(rel, (ROOT / rel).read_text(encoding="utf-8"))
        assert_clean("task description", TASK.read_text(encoding="utf-8"))
        print("no leakage markers found")
    else:
        build()
