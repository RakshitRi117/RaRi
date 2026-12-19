<h1 align="center"><img src="docs/assets/rari.svg" width="100%" alt="RaRi · A Python AI agent. Ask a question. See the source."></h1>

<p align="center">
  <a href="https://rakshitri117.github.io/RaRi/"><strong>Try the live demo ↗</strong></a> &nbsp; · &nbsp;
  <a href="#quick-start">Quick start</a> &nbsp; · &nbsp;
  <a href="#live-mode">Live mode</a> &nbsp; · &nbsp;
  <a href="#how-it-works">Architecture</a> &nbsp; · &nbsp;
  <a href="#mcp-servers">MCP servers</a> &nbsp; · &nbsp;
  <a href="docs/guide.md">Developer guide</a>
</p>

**RaRi** is a Python agent that runs in your terminal. It streams answers, searches a folder of text files and saves conversations so you can pick them up later. When a question calls for a tool, the agent can look up a passage, read the local clock, check a configured city or fetch its weather.

## Quick start

From the project root, run this with Python 3.11 or 3.12.

```bash
python RaRi.py --demo
```

The demo searches 14 fictional passages using keywords. It works offline with the Python standard library. Try your own question.

```bash
python RaRi.py --demo "How do I request annual leave?"
```

<img src="docs/assets/trace.svg" width="100%" alt="Offline sample. The demo studio ships preview builds every Wednesday at 2 PM UTC. Source releases.txt, paragraph 0.">

Try the [interactive demo](https://rakshitri117.github.io/RaRi/) or open [docs/index.html](docs/index.html) locally. Select a question, then expand the citation to read the original passage in context. Both demos use [seven sample documents](examples/knowledge_base/) from a fictional studio, covering releases, incidents, interviews, onboarding, time off, wellness and travel. Your own knowledge base can stay in an ignored local folder.

## Live mode

Live chat uses a provider that supports the OpenAI Chat Completions format, streaming tool calls and embeddings. Your provider may charge for requests. Read [what leaves your machine](docs/guide.md#data-flow) before connecting a private folder.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Fill in `API_KEY`, `MODEL` and `EMBED_MODEL` in your local `.env`. Set `BASE_URL` if your provider needs a custom endpoint. To search your own approved documents, set `KB_FOLDER` to a local folder of UTF-8 text files. See [configuration](docs/guide.md#configuration) for details.

Run `.\.venv\Scripts\python.exe RaRi.py` in PowerShell or `python RaRi.py` in the activated environment.

| Command | What happens |
| --- | --- |
| `/new` | Start a conversation and keep the last one on disk. |
| `/chats` | List chat titles and message counts, most recent first. |
| `/resume` | Reopen a saved chat by number. |
| `/help` | Show the command list. |
| `/quit` | Leave the terminal session. |

## How it works

A question can take several model calls. For example, a weather request for “my city” may first need a city lookup. RaRi groups streamed function arguments by call index and returns each result with its matching call ID. A turn can run for up to five model rounds.

```mermaid
flowchart TD
    Q["Terminal question"] --> M["Streaming model"]
    M --> D{"Tool requested?"}
    D -->|Yes| T["Tool dispatcher"]
    T --> K["Paragraph search"]
    K --> V["Rank cached embeddings"]
    V --> R["Two source passages"]
    T --> W["Time, city or weather"]
    R --> M
    W --> M
    D -->|No| A["Stream the answer"]
    A --> H["Save local chat"]
```

For questions about the documents, the system prompt asks the model to use the retrieved evidence, cite the filename and paragraph, and acknowledge gaps. A citation like `releases.txt #0` means the first nonempty paragraph in that file. The model can still make mistakes. Check the source when an answer matters.

## MCP servers

The terminal uses Python functions directly. Three standalone [Model Context Protocol servers](mcp_servers/) expose the same capabilities over standard input and output for other clients.

| Server | Tools |
| --- | --- |
| [Utility](mcp_servers/utilityServer.py) | `get_current_time`, `get_user_city` |
| [Weather](mcp_servers/weatherServer.py) | `get_city_weather` |
| [Knowledge base](mcp_servers/knowledgeBase/knowledgeBaseServer.py) | `search_knowledge_base` |

From an environment with the MCP dependencies installed, discover all four tools and make a local time call.

```bash
python -m pip install -r requirements-mcp.txt
python -m code_snippets.mcp_client_test utility --call
python -m code_snippets.mcp_client_test weather
python -m code_snippets.mcp_client_test knowledge
```

## Explore the code

| Start here | What to look for |
| --- | --- |
| [RaRi.py](RaRi.py) | Streaming, tool assembly, chat commands and the step limit |
| [tools.py](tools.py) | Schemas, dispatch and source formatting |
| [rag.py](rag.py) | Paragraph splitting, embedding cache and cosine ranking |
| [memory.py](memory.py) | Atomic writes, history and recovery from unreadable files |
| [Eight experiments](docs/guide.md#experiments) | From individual embeddings to document search, Chroma and MCP |

## Development

```bash
python -m pip install -r requirements-mcp.txt
python -m unittest discover -s tests -v
python scripts/check_public_files.py
```

The tests simulate model and weather calls and start real MCP servers locally. The last command checks the staged Git snapshot for common private files and credential patterns. Review your changes as well.

See the [update workflow](CONTRIBUTING.md) and [changelog](CHANGELOG.md).
