import subprocess


def check_tests(workdir):
    lint = subprocess.run(["ruff", "check", "src"], cwd=workdir, capture_output=True, text=True)
    if lint.returncode != 0:
        return "Lint failed, fix these before finishing:\n\n" + lint.stdout[-3000:]

    tests = subprocess.run(
        ["python", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--benchmark-disable"],
        cwd=workdir, capture_output=True, text=True,
    )
    if tests.returncode != 0:
        return "Tests failed, fix these before finishing:\n\n" + tests.stdout[-3000:]

    return None
