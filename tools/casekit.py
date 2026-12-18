"""Shared helpers for running JSON test cases against a rank_paths implementation."""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from adpathrank.ingestion import build_graph  # noqa: E402
from adpathrank.models import DEFAULT_WEIGHTS  # noqa: E402

TOLERANCE = 1e-9
DEFAULT_TIMEOUT_S = 10.0


def load_cases(directory: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(directory).glob("*.json"))]


def _get(obj: Any, name: str) -> Any:
    if isinstance(obj, dict):
        return obj[name]
    return getattr(obj, name)


def _call(fn: Callable, args: tuple, kwargs: dict, timeout: float):
    box: dict = {}

    def target() -> None:
        try:
            box["value"] = fn(*args, **kwargs)
        except BaseException as exc:  # noqa: BLE001 - solutions are untrusted
            box["error"] = exc

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        return "timeout", None
    if "error" in box:
        return "error", box["error"]
    return "ok", box["value"]


def _check_ranking(result: Any, expected: list[dict]) -> tuple[bool, str]:
    try:
        got = list(result)
    except TypeError:
        return False, f"result is not a list (got {type(result).__name__})"
    if len(got) != len(expected):
        return False, f"expected {len(expected)} path(s), got {len(got)}"
    for index, (g, e) in enumerate(zip(got, expected), start=1):
        try:
            nodes = list(_get(g, "nodes"))
            score = float(_get(g, "score"))
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            return False, f"path #{index}: missing nodes/score ({exc})"
        if nodes != e["nodes"]:
            return False, f"path #{index}: expected nodes {e['nodes']}, got {nodes}"
        if abs(score - e["score"]) > TOLERANCE:
            return False, f"path #{index}: expected score {e['score']}, got {score}"
    return True, "ok"


def run_case(case: dict, rank_paths: Callable, timeout: float = DEFAULT_TIMEOUT_S) -> dict:
    """Run every call of a case; the case passes only if all calls pass."""
    messages = []
    passed = True
    for number, call in enumerate(case["calls"], start=1):
        graph = build_graph(case["graph"])  # fresh copy: solutions may mutate it
        weights = case.get("weights", "DEFAULT")
        weights = dict(DEFAULT_WEIGHTS) if weights == "DEFAULT" else dict(weights)
        params = dict(call["params"])
        k = params.pop("k")
        status, value = _call(rank_paths, (graph, weights, k), params, timeout)
        expect = call["expect"]
        if status == "timeout":
            ok, msg = False, f"timeout after {timeout}s (possible infinite loop)"
        elif expect["type"] == "error":
            if status == "error" and isinstance(value, ValueError):
                ok, msg = True, "ok"
            elif status == "error":
                ok, msg = False, f"expected ValueError, got {type(value).__name__}: {value}"
            else:
                ok, msg = False, "expected ValueError, but the call returned normally"
        elif status == "error":
            ok, msg = False, f"unexpected {type(value).__name__}: {value}"
        else:
            ok, msg = _check_ranking(value, expect["paths"])
        passed = passed and ok
        messages.append(f"call {number}: {msg}")
    return {"id": case["id"], "category": case["category"], "covers": case["covers"],
            "passed": passed, "details": messages}


def summarize(results: list[dict]) -> dict:
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    return {"total": total, "passed": passed, "failed": total - passed,
            "tpr_percent": round(100.0 * passed / total, 2) if total else 0.0}
