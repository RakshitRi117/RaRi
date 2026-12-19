"""Discover MCP tools over stdio. Call one only when requested explicitly."""

import argparse
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from settings import ROOT

SERVERS = {
    "utility": ("mcp_servers.utilityServer", "get_current_time", {}),
    "weather": ("mcp_servers.weatherServer", "get_city_weather", {"city": "Delhi"}),
    "knowledge": (
        "mcp_servers.knowledgeBase.knowledgeBaseServer",
        "search_knowledge_base",
        {"query": "When does the studio ship preview builds?"},
    ),
}


async def inspect_server(name, call=False):
    module, tool, args = SERVERS[name]
    params = StdioServerParameters(command=sys.executable, args=["-m", module], cwd=str(ROOT))
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            for item in tools:
                print(f"{item.name}  {item.description}")
            if call:
                result = await client.call_tool(tool, args)
                if result.isError:
                    raise RuntimeError(f"{tool} failed")
                print("\n".join(item.text for item in result.content if item.type == "text"))
            return [item.name for item in tools]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", choices=SERVERS, default="utility", nargs="?")
    parser.add_argument("--call", action="store_true", help="Call the selected server's sample tool")
    args = parser.parse_args()
    asyncio.run(inspect_server(args.server, args.call))
