import os
import subprocess

IMAGE = "selfcheck-agent"
ENV_VARS = ["ANTHROPIC_API_KEY"]


def in_container(workspace, cmd, out=None, timeout=900):
    args = ["docker", "run", "--rm", "-v", f"{workspace}:/work"]
    if out:
        args += ["-v", f"{out}:/out"]
    for var in ENV_VARS:
        if os.environ.get(var):
            args += ["-e", var]
    return subprocess.run(args + [IMAGE] + cmd, capture_output=True, text=True, timeout=timeout)
