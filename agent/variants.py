import subprocess
from dataclasses import dataclass, field

from claude_agent_sdk import ClaudeAgentOptions, HookMatcher, ResultMessage, query

from test_loop import check_tests

MAX_BLOCKS = 3


@dataclass
class Attempt:
    report: str
    model: str
    blocks: int = 0
    extra_cost: float = 0.0
    feedback: list = field(default_factory=list)

    def block(self, reason):
        self.blocks += 1
        self.feedback.append(reason)
        return {"decision": "block", "reason": reason}


def hooks_for(variant, attempt):
    if variant == "A":
        return {}

    if variant == "B":
        async def on_stop(input, tool_use_id, ctx):
            if attempt.blocks >= MAX_BLOCKS:
                return {}
            problem = check_tests("/work")
            return attempt.block(problem) if problem else {}

    elif variant == "C":
        async def on_stop(input, tool_use_id, ctx):
            if attempt.blocks >= MAX_BLOCKS:
                return {}
            problem = await verify(attempt)
            return attempt.block(problem) if problem else {}

    else:
        raise ValueError(f"unknown variant {variant}")

    return {"Stop": [HookMatcher(hooks=[on_stop], timeout=600)]}


VERIFY = """You are reviewing a fix someone made for this bug report:

{report}

Here is their diff:

{diff}

You can read files in the current directory to check context, but you can't run anything.
Does the diff actually fix the reported bug, without breaking anything else?

End your answer with a line that says exactly VERDICT: PASS or VERDICT: FAIL.
If FAIL, say what's wrong first."""


async def verify(attempt):
    # diff against the starting commit, the agent sometimes commits its own work
    subprocess.run(["git", "add", "-A", "-N"], cwd="/work")
    diff = subprocess.run(["git", "diff", "start"], cwd="/work", capture_output=True, text=True).stdout
    if not diff.strip():
        return "You haven't changed any files yet."

    options = ClaudeAgentOptions(
        model=attempt.model,
        cwd="/work",
        tools=["Read"],
        allowed_tools=["Read"],
        max_turns=10,
        setting_sources=[],
    )

    answer = ""
    prompt = VERIFY.format(report=attempt.report, diff=diff[:20000])
    try:
        async for msg in query(prompt=prompt, options=options):
            if isinstance(msg, ResultMessage):
                attempt.extra_cost += msg.total_cost_usd or 0
                answer = msg.result or ""
    except Exception as e:
        attempt.feedback.append(f"verifier crashed: {e}")
        return None

    if "VERDICT: PASS" in answer:
        return None
    return "A reviewer looked at your diff and doesn't think it's done:\n\n" + answer
