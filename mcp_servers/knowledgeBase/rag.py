"""The MCP and CLI entry points share a single index and citation format."""

from rag import search
from tools import format_passages


def search_knowledge_base(query: str) -> str:
    """Find relevant passages with a document name and paragraph number."""
    return format_passages(search(query, top_k=2))
