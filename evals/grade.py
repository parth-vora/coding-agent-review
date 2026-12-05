import shutil

from evals.docker import in_container


def grade(workspace, task):

    shutil.copy(task["dir"] / task["hidden_test"], workspace / "tests" / "test_hidden.py")
    result = in_container(workspace, ["python", "-m", "pytest", "-q", "tests/test_hidden.py"])

    return result.returncode == 0
