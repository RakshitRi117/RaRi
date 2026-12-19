"""Run with python -m mcp_servers.utilityServer."""

from mcp.server.fastmcp import FastMCP

from settings import load_settings
from tools import get_current_time, get_user_city

mcp = FastMCP("RaRi Utilities")
mcp.tool()(get_current_time)
mcp.tool()(get_user_city)

if __name__ == "__main__":
    load_settings()
    mcp.run()
