"""Run with python -m mcp_servers.knowledgeBase.knowledgeBaseServer."""

from mcp.server.fastmcp import FastMCP

from mcp_servers.knowledgeBase.rag import search_knowledge_base
from settings import load_settings

mcp = FastMCP("RaRi Knowledge Base")
mcp.tool()(search_knowledge_base)

if __name__ == "__main__":
    load_settings()
    mcp.run()
