"""Build the comparative table and chart from REAL experiment data.

Inputs (all produced by you during the experiment):
  experiments/A/eval_result.json, experiments/B/eval_result.json   (tools/run_cases.py)
  experiments/metrics.json                                         (filled manually)
Outputs: experiments/comparison.md, comparison.csv, comparison.png
Nothing is estimated: missing values stop the script.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parents[1] / "experiments"
TIME_KEYS = ("implementation_min", "verification_min", "correction_min")


def fail(message: str) -> None:
    sys.exit(f"ERROR: {message}")


def load(label: str) -> dict:
    result_path = EXP / label / "eval_result.json"
    if not result_path.exists():
        fail(f"{result_path} not found - run tools/run_cases.py for experiment {label} first")
    summary = json.loads(result_path.read_text(encoding="utf-8"))["summary"]
    metrics_all = json.loads((EXP / "metrics.json").read_text(encoding="utf-8"))
    m = metrics_all[label]
    for key in TIME_KEYS:
        if m.get(key) is None:
            fail(f"metrics.json: {label}.{key} is not filled in")
    if m.get("defects") is None:
        fail(f"metrics.json: {label}.defects is not filled in (use [] if there are none)")
    return {
        "total": summary["total"], "passed": summary["passed"], "failed": summary["failed"],
        "tpr": summary["tpr_percent"], "nd": len(m["defects"]),
        "impl": m["implementation_min"], "verif": m["verification_min"], "corr": m["correction_min"],
        "tdt": m["implementation_min"] + m["verification_min"] + m["correction_min"],
    }


def main() -> None:
    a, b = load("A"), load("B")
    rows = [
        ("Total evaluation tests", "total"), ("Number of passed tests", "passed"),
        ("Number of failed tests", "failed"), ("Test Pass Rate, %", "tpr"),
        ("Number of identified defects", "nd"), ("Implementation time, min", "impl"),
        ("Verification time, min", "verif"), ("Correction time, min", "corr"),
        ("Total Development Time, min", "tdt"),
    ]
    lines = ["| Metric | Exp. A | Exp. B |", "|---|---|---|"] + [f"| {n} | {a[k]} | {b[k]} |" for n, k in rows]
    (EXP / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (EXP / "comparison.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["metric", "A", "B"])
        writer.writerows([[n, a[k], b[k]] for n, k in rows])
    print("\n".join(lines))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed - table written, chart skipped (pip install matplotlib)")
        return
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    axes[0].bar(["A", "B"], [a["tpr"], b["tpr"]], color=["#8da0cb", "#66c2a5"])
    axes[0].set_title("Test Pass Rate (%)"); axes[0].set_ylim(0, 100)
    axes[1].bar(["A", "B"], [a["nd"], b["nd"]], color=["#8da0cb", "#66c2a5"])
    axes[1].set_title("Identified defects (ND)"); axes[1].yaxis.get_major_locator().set_params(integer=True)
    bottoms = [0, 0]
    for key, label in (("impl", "Implementation"), ("verif", "Verification"), ("corr", "Correction")):
        vals = [a[key], b[key]]
        axes[2].bar(["A", "B"], vals, bottom=bottoms, label=label)
        bottoms = [x + y for x, y in zip(bottoms, vals)]
    axes[2].set_title("Total Development Time (min)"); axes[2].legend(fontsize=8)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(EXP / "comparison.png", dpi=200)
    print(f"chart: {EXP / 'comparison.png'}")


if __name__ == "__main__":
    main()
