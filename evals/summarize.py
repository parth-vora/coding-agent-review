import json
import sys
from collections import defaultdict
from pathlib import Path

from evals.tasks import ROOT


def load(files):
    records = []
    for f in files:
        records += [json.loads(line) for line in open(f)]
    return records


def summarize(records):
    groups = defaultdict(list)
    for r in records:
        groups[(r["model"], r["variant"])].append(r)

    rows = []
    for (model, variant), rs in sorted(groups.items()):
        passed = [r for r in rs if r["passed"]]
        said_done = [r for r in rs if r.get("said_done")]
        cost = sum(r.get("cost", 0) for r in rs)

        # pass^k: share of tasks where every trial passed
        by_task = defaultdict(list)
        for r in rs:
            by_task[r["task"]].append(r["passed"])
        all_passed = sum(all(v) for v in by_task.values())

        rows.append({
            "model": model,
            "variant": variant,
            "attempts": len(rs),
            "tasks": len(by_task),
            "fix_rate": len(passed) / len(rs),
            "pass_all_trials": all_passed / len(by_task),
            "false_done_rate": sum(not r["passed"] for r in said_done) / max(len(said_done), 1),
            "avg_turns": sum(r.get("turns") or 0 for r in rs) / len(rs),
            "total_cost": cost,
            "cost_per_fix": cost / len(passed) if passed else None,
        })
    return rows


def main():
    files = sys.argv[1:] or sorted((ROOT / "results").glob("*.jsonl"))
    rows = summarize(load(files))

    print(f"{'model':<8}{'var':<5}{'n':>4}{'fixed':>8}{'pass^k':>8}{'false done':>12}{'turns':>7}{'$/fix':>8}{'total $':>9}")
    for r in rows:
        per_fix = f"{r['cost_per_fix']:.3f}" if r["cost_per_fix"] is not None else "-"
        print(
            f"{r['model']:<8}{r['variant']:<5}{r['attempts']:>4}"
            f"{r['fix_rate']:>8.0%}{r['pass_all_trials']:>8.0%}{r['false_done_rate']:>12.0%}"
            f"{r['avg_turns']:>7.1f}{per_fix:>8}{r['total_cost']:>9.2f}"
        )

    Path(ROOT / "results" / "summary.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
