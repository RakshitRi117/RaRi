"""Run with python -m mcp_servers.weatherServer."""

from mcp.server.fastmcp import FastMCP

from tools import get_city_weather

mcp = FastMCP("RaRi Weather")
mcp.tool()(get_city_weather)

if __name__ == "__main__":
    mcp.run()
