<p align="center">
  <a href="https://rakshitri117.github.io/RaRi/"><img src="docs/assets/rari.svg" width="100%" alt="RaRi · A Python AI agent. Ask a question. See the source."></a>
</p>

<p align="center">
  <a href="https://rakshitri117.github.io/RaRi/#demo"><strong>Try the interactive demo ↗</strong></a>
  &nbsp; · &nbsp; <a href="#quick-start">Quick start</a>
  &nbsp; · &nbsp; <a href="#inside-rari">How it works</a>
  &nbsp; · &nbsp; <a href="#mcp-servers">MCP servers</a>
  &nbsp; · &nbsp; <a href="#experiments">Experiments</a>
</p>

**RaRi is a Python assistant for the terminal.** Ask about a policy and it can look up the relevant paragraphs, stream a reply and cite the source. Ask for the weather in your city and it can chain two tool calls. Close the terminal and pick up the conversation later with `/resume`.

<a href="https://rakshitri117.github.io/RaRi/#demo"><img src="docs/assets/trace.svg" width="100%" alt="Illustrated example of a question about preview builds and the matching source paragraph from releases.txt"></a>

The [browser demo](https://rakshitri117.github.io/RaRi/) lets you search 14 fictional passages and expand each citation. It uses local keyword matching and runs without an API key. The Python agent uses embeddings and a chat model.

## Quick start

Clone the repository and choose the instructions for your terminal. Python 3.11 or 3.12 is a good starting point.

```bash
git clone https://github.com/RakshitRi117/RaRi.git
cd RaRi
```

<details open>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install openai python-dotenv numpy requests
notepad .env
```

</details>

<details>
<summary><strong>macOS or Linux</strong></summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install openai python-dotenv numpy requests
```

Create `.env` in the repository root.

</details>

### Connect the models

Save these settings in `.env`. Replace the first three values with credentials and model IDs from an OpenAI-compatible provider. The chat model needs streaming and tool calling. For a custom endpoint, add `BASE_URL` with the provider's API base URL.

```dotenv
API_KEY=your_local_api_key
MODEL=your_chat_model
EMBED_MODEL=your_embedding_model
KB_FOLDER=docs/samples
VECTOR_STORE_FILE=vector_store.json
CHAT_FOLDER=chat_history
DEBUG=False
```

The [sample folder](docs/samples/) contains seven fictional text files for this walkthrough. To use your own documents, point `KB_FOLDER` at a local directory of UTF-8 `.txt` files. Use a fresh vector store filename whenever you change documents or embedding models. RaRi reuses an existing index at startup.

> [!IMPORTANT]
> On first launch, RaRi sends the paragraphs to the embedding provider. The chat model receives messages and tool results, including retrieved text. Weather requests send the city to wttr.in. Use documents you have permission to share. Keep keys, saved conversations and generated indexes local.

### Start a conversation

Run `.\.venv\Scripts\python.exe RaRi.py` in PowerShell, or `python RaRi.py` in the activated environment on macOS or Linux.

Try **“What does the travel policy say about receipts?”** Follow the citation back to [fieldwork.txt](docs/samples/fieldwork.txt). Paragraph numbers start at zero, so `#1` means the second paragraph.

| Type | What happens |
| --- | --- |
| `/new` | Start fresh while keeping saved conversations. |
| `/chats` | See saved chat titles, message counts and timestamps. |
| `/resume` | Choose a conversation by number. |
| `exit` | Leave the chat. |

## Inside RaRi

The agent can take up to five model rounds per question. Tool arguments often arrive in pieces. RaRi groups them by call index, then returns each result with its original call ID.

```mermaid
flowchart TD
    Q["Question and history"] --> M["Stream a model response"]
    M --> D{"Tool calls?"}
    D -->|Yes| T["Assemble and dispatch"]
    T --> R["Search documents"]
    T --> W["Time, city or weather"]
    R --> K["Rank paragraphs by cosine similarity"]
    K --> C["Two passages with source labels"]
    C --> M
    W --> M
    D -->|No| A["Display the answer"]
    A --> H["Save the conversation"]
```

| Component | Where to look |
| --- | --- |
| Streaming and the chat loop | [RaRi.py](RaRi.py) |
| Four function schemas and tool dispatch | [tools.py](tools.py) |
| Paragraph splitting, embedding cache and retrieval | [rag.py](rag.py) |
| Conversation persistence and resuming | [memory.py](memory.py) |
| Optional debug output | [Utilities/utilities.py](Utilities/utilities.py) |

The supplied city tool returns a fixed example city. A citation is a prompt instruction, so check the referenced paragraph when accuracy matters.

## MCP servers

The terminal calls Python functions directly. Three separate FastMCP servers expose the same kinds of tools to Model Context Protocol clients. Install `fastmcp` in your project environment to explore them.

| Server | Tools |
| --- | --- |
| [Utilities](mcp_servers/utilityServer.py) | `get_current_time` · `get_user_city` |
| [Weather](mcp_servers/weatherServer.py) | `get_city_weather` |
| [Knowledge base](mcp_servers/knowledgeBase/knowledgeBaseServer.py) | `search_knowledge_base` |

The [MCP client example](code_snippets/mcp_client_test.py) launches the knowledge server, lists its tools and makes a sample call. Run it from the repository root with the same model settings as the agent.

## Experiments

Eight standalone scripts explore the pieces behind RaRi. Several of them make live model requests as soon as they run.

| Explore | Examples |
| --- | --- |
| Streaming | [Response text](code_snippets/stream_test.py) · [Tool call fragments](code_snippets/stream_tools_test.py) |
| Embeddings | [Batched vectors](code_snippets/test_embeddings.py) · [Semantic similarity](code_snippets/semantic_search_test.py) |
| Retrieval | [Whole documents](code_snippets/doc_search.py) · [Individual paragraphs](code_snippets/chunk_search.py) |
| Integrations | [Chroma](code_snippets/chroma_simple.py) · [MCP client](code_snippets/mcp_client_test.py) |

The Chroma experiment also needs `chromadb`. Use `python -m code_snippets.stream_tools_test` from the repository root for the streaming example that imports `tools.py`.

---

<p align="center"><a href="https://rakshitri117.github.io/RaRi/">Explore RaRi ↗</a> &nbsp; · &nbsp; <a href="https://github.com/RakshitRi117">RakshitRi117</a></p>
