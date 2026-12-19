"""Run JSON test cases against a rank_paths implementation.

Examples:
  python tools/run_cases.py --cases tests/dev/cases
  python tools/run_cases.py --cases eval_tests/cases --solution experiments/A/raw/solution.py \
      --label A --out experiments/A/eval_result.json
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import casekit  # noqa: E402


def load_rank_paths(solution: str | None):
    if solution is None:
        from adpathrank.engine import rank_paths
        return rank_paths
    path = Path(solution).resolve()
    name = "solution_" + hashlib.sha1(str(path).encode()).hexdigest()[:8]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # needed by @dataclass in loaded solutions
    spec.loader.exec_module(module)
    if not hasattr(module, "rank_paths"):
        raise SystemExit(f"{path} does not define rank_paths")
    return module.rank_paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases", required=True, help="directory with *.json cases")
    parser.add_argument("--solution", help="python file defining rank_paths (default: adpathrank.engine)")
    parser.add_argument("--label", default="run")
    parser.add_argument("--out", help="write JSON result here")
    parser.add_argument("--timeout", type=float, default=casekit.DEFAULT_TIMEOUT_S)
    args = parser.parse_args()

    rank_paths = load_rank_paths(args.solution)
    results = [casekit.run_case(c, rank_paths, args.timeout) for c in casekit.load_cases(Path(args.cases))]
    summary = casekit.summarize(results)

    for r in results:
        print(f"{'PASS' if r['passed'] else 'FAIL'}  {r['id']}  [{r['category']}]  {'; '.join(r['details']) if not r['passed'] else ''}")
    print(f"\n{args.label}: {summary['passed']}/{summary['total']} passed, TPR = {summary['tpr_percent']}%")

    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"label": args.label, "solution": args.solution, "summary": summary,
                                   "results": results}, indent=2) + "\n", encoding="utf-8")
    sys.stdout.flush()
    code = 0 if summary["failed"] == 0 else 1
    if any("timeout" in d for r in results for d in r["details"]):
        os._exit(code)  # runaway solution threads must not keep the process alive
    return code


if __name__ == "__main__":
    sys.exit(main())
