import asyncio
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

TOY = Path(__file__).parent.parent / "toy"


async def main():
    options = ClaudeAgentOptions(
        cwd=TOY,
        tools=["Read", "Edit", "Bash"],
        allowed_tools=["Read", "Edit", "Bash"],
        max_turns=10,
        setting_sources=[],
    )

    async for msg in query(prompt="The test is failing, fix the bug", options=options):
        print(msg)
        print()

        if isinstance(msg, ResultMessage):
            print(f"cost: ${msg.total_cost_usd:.4f}")
            print(f"usage: {msg.usage}")


asyncio.run(main())
