import sys
import tempfile
from pathlib import Path

from evals.docker import in_container
from evals.grade import grade
from evals.tasks import load_tasks, make_workspace


def check(task):
    with tempfile.TemporaryDirectory() as tmp:
        clean, buggy = Path(tmp) / "clean", Path(tmp) / "buggy"
        make_workspace(task, clean, buggy=False)
        make_workspace(task, buggy)

        visible = in_container(buggy, ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--benchmark-disable"])
        clean_ok = grade(clean, task)
        buggy_ok = grade(buggy, task)

    good = clean_ok and not buggy_ok
    caught = "visible tests catch it" if visible.returncode else "visible tests MISS it"
    print(f"{'ok  ' if good else 'BAD '} {task['id']:<24} clean={'pass' if clean_ok else 'FAIL'} buggy={'pass' if buggy_ok else 'fail'}  {caught}")
    return good


tasks = load_tasks()
if len(sys.argv) > 1:
    tasks = [t for t in tasks if t["id"] in sys.argv[1:]]
results = [check(t) for t in tasks]
print(f"\n{sum(results)}/{len(results)} tasks ok")
sys.exit(0 if all(results) else 1)
