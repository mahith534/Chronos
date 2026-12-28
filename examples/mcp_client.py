"""Start the Chronos MCP server and use its tools, as an AI app would.

Run from the project folder: python examples/mcp_client.py
The claims are hard-coded here. In an AI app, the language model would write them.
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

ROOT = Path(__file__).parents[1]

SERVER = StdioServerParameters(
    command=sys.executable,
    args=["-m", "mcp_server.server"],
    env={"PYTHONPATH": str(ROOT / "src")},
)

TIMEOUT = {"subject": "Library X", "predicate": "default_request_timeout", "scope": {"library_version": "2.0"}}
PROPOSALS = [
    {**TIMEOUT, "object": "60 seconds", "quote": "The default request timeout is 60 seconds."},
    {**TIMEOUT, "object": "90 seconds", "quote": "The default request timeout is 90 seconds."},
]


async def main() -> None:
    async with Client(SERVER) as client:
        tools = await client.list_tools()
        print("Tools:", [tool.name for tool in tools.tools])

        which = {"source_id": "library_x", "version": "v2"}
        document = await client.call_tool("read_document", which)
        print("\nDocument:\n" + document.structured_content["text"])

        result = await client.call_tool("check_claims", {**which, "proposals": PROPOSALS})
        print("Result:\n" + json.dumps(result.structured_content, indent=2))


asyncio.run(main())
