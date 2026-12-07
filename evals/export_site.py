import json
from collections import Counter, defaultdict

from evals.show import short
from evals.summarize import load, summarize
from evals.tasks import ROOT, load_tasks

RESULTS = ROOT / "results"


def ran_tests(r):
    return any(
        b.get("name") == "Bash" and "pytest" in json.dumps(b.get("input", ""))
        for m in r["transcript"] if m["type"] == "AssistantMessage"
        for b in m["content"]
    )


def steps(r):
    out = []
    for m in r["transcript"]:
        for b in m.get("content") or []:
            if not isinstance(b, dict):
                continue
            if "name" in b:
                out.append({"kind": "tool", "tool": b["name"], "text": short(json.dumps(b["input"]), 300)})
            elif "tool_use_id" in b:
                out.append({"kind": "result", "text": short(b.get("content"), 400)})
            elif "text" in b and m["type"] == "AssistantMessage":
                out.append({"kind": "text", "text": short(b["text"], 700)})
    for fb in r.get("feedback", []):
        out.append({"kind": "hook", "text": short(fb, 700)})
    return out


def edits(r):
    out = []
    for m in r["transcript"]:
        if m["type"] != "AssistantMessage":
            continue
        for b in m["content"]:
            if b.get("name") == "Edit":
                out.append({
                    "file": b["input"]["file_path"].split("/")[-1],
                    "old": b["input"]["old_string"][:900],
                    "new": b["input"]["new_string"][:900],
                })
    return out


def last_words(r):
    last = ""
    for m in r["transcript"]:
        if m["type"] == "AssistantMessage":
            for b in m["content"]:
                if "text" in b:
                    last = b["text"]
    return last[:900]


def source_part(patch):
    # only the src/ hunks, not the test deletions
    keep, out = False, []
    for line in patch.splitlines():
        if line.startswith("diff --git"):
            keep = " a/src/" in line
        if keep:
            out.append(line)
    return "\n".join(out)


JUDGE_CARDS = [
    ("naturaldelta-unit-rollover", "C", 1),
    ("naturalsize-carry", "C", 1),
    ("naturaldelta-month-rounding", "C", 3),
]


def examples(records, tags, tasks):
    find = {(r["task"], r["variant"], r["trial"]): r for r in records}
    cards = []
    for key in JUDGE_CARDS:
        r = find[key]
        rejected = [fb for fb in r.get("feedback", []) if not fb.startswith("verifier crashed")]
        cards.append({
            "task": key[0], "report": tasks[key[0]]["report"],
            "edits": edits(r), "passed": r["passed"],
            "reviewer": "rejected" if rejected else "approved",
            "reviewer_text": rejected[0][:1500] if rejected else "",
        })

    bugs = {}
    for tid in ["natural-list-drop", "naturaldelta-unit-rollover"]:
        t = tasks[tid]
        bugs[tid] = {
            "report": t["report"],
            "patch": source_part((t["dir"] / t["patch"]).read_text()),
            "hidden_test": (t["dir"] / t["hidden_test"]).read_text(),
        }

    cause_examples = {}
    for tag in tags["tags"]:
        r = find.get((tag["task"], tag["variant"], tag["trial"]))
        if r and tag["cause"] not in cause_examples:
            cause_examples[tag["cause"]] = {**tag, "last_words": last_words(r), "edits": edits(r)[:2]}

    return {"judge": cards, "bugs": bugs, "causes": cause_examples}


def interventions(records):
    by_variant = defaultdict(list)
    for r in records:
        by_variant[r["variant"]].append(r)

    ran = {v: [sum(ran_tests(r) for r in rs), len(rs)] for v, rs in by_variant.items()}

    hook = Counter()
    for r in by_variant["B"]:
        for fb in r.get("feedback", []):
            hook["lint" if fb.startswith("Lint") else "tests"] += 1

    c = by_variant["C"]
    finished = [r for r in c if r["said_done"]]
    rejections = [fb for r in c for fb in r.get("feedback", []) if not fb.startswith("verifier crashed")]
    reviewer = {
        "approved_correct": sum(r["passed"] for r in finished),
        "approved_wrong": sum(not r["passed"] for r in finished),
        "rejected": len(rejections),
        "crashed": sum(fb.startswith("verifier crashed") for r in c for fb in r.get("feedback", [])),
        "cost": sum(r.get("verifier_cost", 0) for r in c),
        "total_cost": sum(r.get("cost", 0) for r in c),
    }
    return {"ran_tests": ran, "hook_blocks": dict(hook), "reviewer": reviewer}


def matrix(records):
    m = defaultdict(lambda: defaultdict(list))
    for r in sorted(records, key=lambda r: r["trial"]):
        outcome = "pass" if r["passed"] else ("false_done" if r.get("said_done") else "out_of_turns")
        m[r["task"]][r["variant"]].append(outcome)
    return m


def main():
    main_run = load(sorted(RESULTS.glob("*.jsonl")))
    hill = load(sorted((RESULTS / "hillclimb").glob("*.jsonl")))
    pilot = load([RESULTS / "pilot" / "v1-haiku.jsonl"])
    tags = json.loads((RESULTS / "failure_tags.json").read_text())

    hill_tasks = sorted({r["task"] for r in hill})
    baseline = [r for r in main_run if r["variant"] == "B" and r["task"] in hill_tasks]

    tasks = {t["id"]: t for t in load_tasks()}
    hill_quote = ""
    for r in hill:
        for m in r["transcript"]:
            for b in m.get("content") or []:
                if isinstance(b, dict) and "hours rounding to 24" in b.get("text", ""):
                    hill_quote = hill_quote or b["text"][:400]
    data = {
        "examples": {**examples(main_run, tags, tasks), "hill_quote": hill_quote},
        "summary": summarize(main_run),
        "pilot": summarize(pilot),
        "interventions": interventions(main_run),
        "failure_causes": {
            "labels": tags["causes"],
            "counts": Counter(t["cause"] for t in tags["tags"]),
        },
        "hillclimb": {
            "tasks": hill_tasks,
            "before": summarize(baseline),
            "after": summarize(hill),
            "per_task": {
                t: {
                    "before": [r["passed"] for r in baseline if r["task"] == t],
                    "after": [r["passed"] for r in hill if r["task"] == t],
                }
                for t in hill_tasks
            },
        },
        "matrix": matrix(main_run),
        "tasks": {
            k: {"report": t["report"], "difficulty": t["difficulty"]} for k, t in tasks.items()
        },
        "attempts": [
            {
                "task": r["task"], "variant": r["variant"], "trial": r["trial"],
                "passed": r["passed"], "said_done": r.get("said_done"), "turns": r.get("turns"),
                "cost": r.get("cost"), "blocks": r.get("blocks"), "steps": steps(r),
            }
            for r in main_run + hill
        ],
        "total_cost": sum(r.get("cost", 0) for r in main_run + hill + pilot)
        + sum(r.get("cost", 0) for r in load([RESULTS / "pilot" / "v2-hard-A.jsonl"])),
    }

    out = ROOT / "web" / "data.json"
    out.write_text(json.dumps(data, default=str))
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
