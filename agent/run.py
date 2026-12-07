import argparse
import asyncio
import json
import time
from dataclasses import asdict

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    UserMessage,
    query,
)

from variants import Attempt, hooks_for

PROMPT = """A user reported this bug in the humanize library. The code is in the current directory.

{report}

Fix it."""

# hill-climb round 1: the top failure cause was fixing only the example in the report
CHECK_SIMILAR = """

The report shows one example. Before you finish, check whether the same mistake
affects other inputs or other places in the code, and fix those too."""


async def main():
    p = argparse.ArgumentParser()
    p.add_argument("--variant", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--max-turns", type=int, default=30)
    args = p.parse_args()

    report = open(args.report).read()
    attempt = Attempt(report=report, model=args.model)

    options = ClaudeAgentOptions(
        model=args.model,
        cwd="/work",
        tools=["Read", "Edit", "Bash"],
        allowed_tools=["Read", "Edit", "Bash"],
        max_turns=args.max_turns,
        setting_sources=[],
        hooks=hooks_for(args.variant.rstrip("+"), attempt),
    )

    prompt = PROMPT.format(report=report)
    if args.variant.endswith("+"):
        prompt += CHECK_SIMILAR

    transcript = []
    result = None
    error = None
    start = time.time()

    try:
        async for msg in query(prompt=prompt, options=options):
            if isinstance(msg, (AssistantMessage, UserMessage)):
                transcript.append({"type": type(msg).__name__, **asdict(msg)})
            if isinstance(msg, ResultMessage):
                result = msg
    except Exception as e:
        error = str(e)

    usage = (result.usage or {}) if result else {}
    agent_cost = (result.total_cost_usd or 0) if result else 0
    record = {
        "said_done": bool(result and result.subtype == "success" and not result.is_error),
        "turns": result.num_turns if result else None,
        "seconds": round(time.time() - start, 1),
        "cost": round(agent_cost + attempt.extra_cost, 6),
        "verifier_cost": round(attempt.extra_cost, 6),
        "tokens_in": usage.get("input_tokens", 0),
        "tokens_out": usage.get("output_tokens", 0),
        "tokens_cache_read": usage.get("cache_read_input_tokens", 0),
        "tokens_cache_write": usage.get("cache_creation_input_tokens", 0),
        "blocks": attempt.blocks,
        "feedback": attempt.feedback,
        "error": error,
        "transcript": transcript,
    }

    with open("/out/agent.json", "w") as f:
        json.dump(record, f, default=str)


asyncio.run(main())
