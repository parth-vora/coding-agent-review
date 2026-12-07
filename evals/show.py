import argparse
import json

from evals.summarize import load
from evals.tasks import ROOT


def short(text, n=400):
    text = str(text).strip()
    return text if len(text) <= n else text[:n] + f" ... [{len(text) - n} more chars]"


def show(r):
    print("=" * 80)
    print(f"{r['task']}  variant {r['variant']}  {r['model']}  trial {r['trial']}")
    print(f"passed={r['passed']}  said_done={r.get('said_done')}  turns={r.get('turns')}  "
          f"blocks={r.get('blocks')}  ${r.get('cost', 0):.4f}")
    if r.get("error"):
        print(f"error: {short(r['error'])}")
    print()

    for m in r.get("transcript", []):
        for b in m.get("content") or []:
            if not isinstance(b, dict):
                continue
            if "name" in b:
                print(f"  > {b['name']}: {short(json.dumps(b['input']), 200)}")
            elif "tool_use_id" in b:
                out = short(b.get("content"), 300).replace("\n", "\n    ")
                print(f"    {out}")
            elif "text" in b and m["type"] == "AssistantMessage":
                print(f"  {short(b['text'])}")

    for i, fb in enumerate(r.get("feedback", []), 1):
        print(f"\n  [hook block {i}] {short(fb, 600)}")
    print()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="*")
    p.add_argument("--task")
    p.add_argument("--variant")
    p.add_argument("--all", action="store_true", help="show passes too")
    args = p.parse_args()

    records = load(args.files or sorted((ROOT / "results").glob("*.jsonl")))
    for r in records:
        if args.task and r["task"] != args.task:
            continue
        if args.variant and r["variant"] != args.variant:
            continue
        if r["passed"] and not args.all:
            continue
        show(r)


if __name__ == "__main__":
    main()
