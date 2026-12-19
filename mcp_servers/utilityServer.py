from fastmcp import FastMCP
from datetime import datetime

# Making mcp server
mcp = FastMCP("Utility Server")

@mcp.tool() # Now this method is registered as mcp tool
def get_current_time():
    """Return date and time as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where the user lives. Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city."""
    return "Bangalore"

mcp.run(show_banner=False)