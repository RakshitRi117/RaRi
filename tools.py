"""The four tools available to the chat loop and MCP servers."""

import json
import os
from datetime import datetime
from urllib.parse import quote

from Utilities.utilities import log
from rag import sample_search, search

NO_ANSWER = "I could not find this in the knowledge base."


def get_current_time():
    """Get the host's current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_city_weather(city: str) -> str:
    """Get current weather for the supplied city from wttr.in."""
    import httpx

    city = city.strip()
    if not city or len(city) > 100 or not any(c.isalpha() for c in city):
        raise ValueError("Enter a city name.")
    url = f"https://wttr.in/{quote(city, safe='')}?format=3"
    response = httpx.get(url, timeout=10)
    response.raise_for_status()
    return response.text.strip()[:500]


def get_user_city() -> str:
    """Return the configured city or ask for one."""
    return os.getenv("USER_CITY", "").strip() or "No city configured. Ask for the city."


def format_passages(results):
    return "\n\n".join(
        f"[{r['source']} #{r['chunk_id']}]\n{r['text']}" for r in results
    ) or NO_ANSWER


def search_knowledge_base(query: str) -> str:
    """Search the configured documents. Return the two nearest passages and their sources."""
    results = search(query, top_k=2)
    log(f"Knowledge base returned {len(results)} passages")
    return format_passages(results)


def demo_answer(query):
    results = sample_search(query, top_k=1)
    if not results:
        return NO_ANSWER
    best = results[0]
    return f"{best['text']} ({best['source']} #{best['chunk_id']})"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time as a formatted string.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City to get the weather for.",
                    }
                },
                "required": ["city"]
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": "Returns the city where the user lives. Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search the configured text files for evidence about a specific topic. "
                            "Use this tool to answer questions about project documents or team procedures. "
                            "Returns the most relevant passages with their source.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's question, rewritten as a short, self-contained search query.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_user_city": get_user_city,
    "search_knowledge_base": search_knowledge_base,
}


def run_tool(tool_call):
    """Dispatch only registered names. Never put exception details into the prompt."""
    name = tool_call.function.name
    fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(name)
    if not fn:
        return "Unknown tool."
    try:
        args = json.loads(tool_call.function.arguments or "{}")
        if not isinstance(args, dict):
            return "Tool arguments must be a JSON object."
        return str(fn(**args))
    except Exception as exc:
        log(f"{name} failed ({type(exc).__name__})")
        return f"Could not run {name}. Check the inputs and local configuration."
