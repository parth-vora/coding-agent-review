import os
import subprocess
from pathlib import Path

IMAGE = "selfcheck-agent"
ENV_VARS = ["ANTHROPIC_API_KEY", "CLAUDE_CODE_USE_VERTEX", "CLOUD_ML_REGION", "ANTHROPIC_VERTEX_PROJECT_ID"]
ADC = Path.home() / ".config/gcloud/application_default_credentials.json"


def in_container(workspace, cmd, out=None, timeout=900):
    args = ["docker", "run", "--rm", "-v", f"{workspace}:/work"]
    if out:
        args += ["-v", f"{out}:/out"]
    for var in ENV_VARS:
        if os.environ.get(var):
            args += ["-e", var]
    if os.environ.get("CLAUDE_CODE_USE_VERTEX") and ADC.exists():
        args += ["-v", f"{ADC}:/home/agent/.config/gcloud/application_default_credentials.json:ro"]
    return subprocess.run(args + [IMAGE] + cmd, capture_output=True, text=True, timeout=timeout)
