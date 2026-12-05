import argparse
import json
import os
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from evals.docker import in_container
from evals.grade import grade
from evals.tasks import ROOT, load_tasks, make_workspace

MODELS = {
    "haiku": {"api": "claude-haiku-4-5", "vertex": "claude-haiku-4-5@20251001"},
    "sonnet": {"api": "claude-sonnet-4-5", "vertex": "claude-sonnet-4-5@20250929"},
}

lock = threading.Lock()


def attempt(task, variant, model, trial, out_file, max_turns):
    model_id = MODELS[model]["vertex" if os.environ.get("CLAUDE_CODE_USE_VERTEX") else "api"]

    with tempfile.TemporaryDirectory() as tmp:
        ws, out = Path(tmp) / "work", Path(tmp) / "out"
        out.mkdir()
        make_workspace(task, ws)
        (out / "report.txt").write_text(task["report"])

        r = in_container(ws, [
            "python", "/app/agent/run.py",
            "--variant", variant, "--model", model_id,
            "--report", "/out/report.txt", "--max-turns", str(max_turns),
        ], out=out)

        agent_file = out / "agent.json"
        if agent_file.exists():
            record = json.loads(agent_file.read_text())
        else:
            record = {"error": r.stderr[-3000:], "said_done": False}

        record["passed"] = grade(ws, task)

    record = {
        "task": task["id"],
        "difficulty": task.get("difficulty"),
        "variant": variant,
        "model": model,
        "trial": trial,
        **record,
    }
    with lock:
        with open(out_file, "a") as f:
            f.write(json.dumps(record) + "\n")

    mark = "PASS" if record["passed"] else "fail"
    print(f"{mark}  {task['id']:<24} {variant} {model} t{trial}  ${record.get('cost', 0):.4f}")
    return record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="haiku", choices=MODELS)
    p.add_argument("--variants", default="A,B,C")
    p.add_argument("--trials", type=int, default=3)
    p.add_argument("--tasks", help="comma separated task ids")
    p.add_argument("--max-turns", type=int, default=30)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--quick", action="store_true", help="5 tasks, 1 trial")
    args = p.parse_args()

    tasks = load_tasks()
    if args.tasks:
        tasks = [t for t in tasks if t["id"] in args.tasks.split(",")]
    if args.quick:
        tasks, args.trials = tasks[:5], 1

    runs = [
        (t, v, args.model, trial)
        for trial in range(1, args.trials + 1)
        for v in args.variants.split(",")
        for t in tasks
    ]

    label = "quick" if args.quick else args.model
    out_file = ROOT / "results" / f"{time.strftime('%Y%m%d-%H%M%S')}-{label}.jsonl"
    print(f"{len(runs)} attempts -> {out_file.relative_to(ROOT)}")

    with ThreadPoolExecutor(args.jobs) as pool:
        records = list(pool.map(lambda r: attempt(*r, out_file, args.max_turns), runs))

    passed = sum(r["passed"] for r in records)
    cost = sum(r.get("cost", 0) for r in records)
    print(f"\n{passed}/{len(records)} passed, ${cost:.2f} total")


if __name__ == "__main__":
    main()
