import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
BASE = ROOT / "tasks" / "base-repo"


def load_tasks():
    tasks = []
    for f in sorted((ROOT / "tasks").glob("*/task.json")):
        task = json.loads(f.read_text())
        task["dir"] = f.parent
        tasks.append(task)
    return tasks


def make_workspace(task, dst, buggy=True):
    shutil.copytree(BASE, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    if buggy:
        patch = task["dir"] / task["patch"]
        subprocess.run(["git", "apply", str(patch)], cwd=dst, check=True)

    # fresh history so the agent can't git diff its way to the answer
    git = ["git", "-c", "user.name=x", "-c", "user.email=x@x"]
    subprocess.run(["git", "init", "-q"], cwd=dst, check=True)
    subprocess.run(git + ["add", "-A"], cwd=dst, check=True)
    subprocess.run(git + ["commit", "-qm", "start"], cwd=dst, check=True)
    subprocess.run(["git", "tag", "start"], cwd=dst, check=True)
