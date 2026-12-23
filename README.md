<p align="center">
  <a href="https://rakshitri117.github.io/RaRi/"><img src="docs/assets/rari.svg" width="100%" alt="RaRi · Python AI agent with RAG, tool calling and chat memory, plus three MCP servers"></a>
</p>

<p align="center">
  <a href="https://rakshitri117.github.io/RaRi/#demo"><strong>Try the demo ↗</strong></a>
  &nbsp; · &nbsp; <a href="#rag">RAG</a>
  &nbsp; · &nbsp; <a href="#mcp-servers">MCP servers</a>
  &nbsp; · &nbsp; <a href="#inside-rari">Agent loop</a>
  &nbsp; · &nbsp; <a href="#quick-start">Quick start</a>
  &nbsp; · &nbsp; <a href="#experiments">Experiments</a>
</p>

**RaRi is a Python terminal agent that can show you the paragraph behind an answer.** It uses retrieval-augmented generation (RAG) to search your documents, streams replies as the model writes them and saves conversations locally. Three separate FastMCP servers make the tools available to Model Context Protocol (MCP) clients.

| Follow a request | What happens | Source |
| --- | --- | --- |
| [RAG and citations](https://rakshitri117.github.io/RaRi/#rag) | A policy question becomes a semantic search across embedded paragraphs. | [rag.py](rag.py) |
| [MCP tool discovery](https://rakshitri117.github.io/RaRi/#mcp) | An async client discovers a server's tools, inspects their schemas and calls one. | [Client](code_snippets/mcp_client_test.py) · [Servers](mcp_servers/) |
| [Streaming and tool chaining](https://rakshitri117.github.io/RaRi/#tools) | The agent assembles streamed function calls and can use one result to request another. | [RaRi.py](RaRi.py) · [tools.py](tools.py) |
| [Conversation memory](https://rakshitri117.github.io/RaRi/#memory) | A saved chat restores the messages and tool results behind a follow-up question. | [memory.py](memory.py) |

## RAG

Ask **“What receipt do I need for travel expenses?”** The answer should point to [fieldwork.txt #1](docs/samples/fieldwork.txt), the second paragraph in the sample file.

> Attach one receipt per journey and include the workshop code.

1. **Index the documents.** [RaRi's retriever](rag.py) splits UTF-8 text files at blank lines, numbers each paragraph from zero and stores its embedding, text and source in a local JSON index.
2. **Rank the passages.** The search tool embeds the query and uses NumPy to compare it with each paragraph by cosine similarity. [The tool](tools.py) requests the two closest matches.
3. **Generate a cited reply.** The model receives the passages with filename and paragraph labels. The [system prompt](RaRi.py) asks it to cite the source and say when it cannot find an answer. The citation is model-generated, so you can check it against the original text.

[Step through RAG ↗](https://rakshitri117.github.io/RaRi/#rag) · [See the separate ChromaDB experiment](code_snippets/chroma_simple.py)

## MCP servers

The terminal agent calls four Python functions directly. The MCP examples expose the same four capabilities through **three independent FastMCP servers**. An MCP client can discover a tool's name and input schema before calling it.

| Server | Tools | What the client receives |
| --- | --- | --- |
| [Knowledge base](mcp_servers/knowledgeBase/knowledgeBaseServer.py) | `search_knowledge_base` | Source-labelled passages from the [server's retriever](mcp_servers/knowledgeBase/rag.py) |
| [Utilities](mcp_servers/utilityServer.py) | `get_current_time`, `get_user_city` | Local date and time or the preset city, Bangalore |
| [Weather](mcp_servers/weatherServer.py) | `get_city_weather` | Current conditions for a supplied city from wttr.in |

The [async client example](code_snippets/mcp_client_test.py) starts the knowledge base server, calls `list_tools()` and sends a sample query with `call_tool()`. It prints the matching passages. In the terminal agent, a chat model takes the additional step of composing the answer.

[Walk through an MCP request ↗](https://rakshitri117.github.io/RaRi/#mcp)

## Inside RaRi

Ask **“What's the weather in my city?”** The model can request `get_user_city()`, then pass the returned city to `get_city_weather()`. The city tool uses a fixed example location.

[RaRi.py](RaRi.py) groups streamed tool-call fragments by index, reconstructs each function name and its JSON arguments, and pairs the result with the original call ID. It allows up to five model rounds per question.

```mermaid
flowchart TD
    Q["Question and chat history"] --> M["Stream a model response"]
    M --> D{"Tool calls?"}
    D -->|Yes| T["Assemble calls and dispatch by name"]
    T --> R["Search the knowledge base"]
    T --> W["Read time, city or weather"]
    R --> K["Rank paragraphs by cosine similarity"]
    K --> C["Return two labelled passages"]
    C --> M
    W --> M
    D -->|No| A["Finish streaming the answer"]
    A --> H["Save the conversation locally"]
```

**Conversation memory** lives in [memory.py](memory.py). RaRi writes each chat to a temporary file before replacing its JSON record. Type `/resume` to restore a conversation, including prior tool results. [Debug logging](Utilities/utilities.py) can show the tool calls and retrieval scores when `DEBUG=True`.

[Explore tool chaining ↗](https://rakshitri117.github.io/RaRi/#tools) · [Follow a saved chat ↗](https://rakshitri117.github.io/RaRi/#memory)

## Browser demo

<a href="https://rakshitri117.github.io/RaRi/#demo"><img src="docs/assets/trace.svg" width="100%" alt="Browser search for preview builds with a matching paragraph from releases.txt"></a>

[Try the offline search](https://rakshitri117.github.io/RaRi/#demo) across 14 fictional passages in seven files. It uses local keyword matching and expandable citations. The four illustrated walkthroughs explain the Python implementation without calling a model, connecting to an MCP server or sending your questions anywhere.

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
> On first launch, RaRi sends the paragraphs to the embedding provider. Search queries also go to the embedding provider. The chat model receives messages and tool results, including retrieved text and any history you resume. Weather requests send the city to wttr.in. Use documents you have permission to share. Keep keys, saved conversations and generated indexes local.

### Start a conversation

Run `.\.venv\Scripts\python.exe RaRi.py` in PowerShell, or `python RaRi.py` in the activated environment on macOS or Linux.

Try **“What does the travel policy say about receipts?”** Follow the citation back to [fieldwork.txt](docs/samples/fieldwork.txt). Paragraph numbers start at zero, so `#1` means the second paragraph.

| Type | What happens |
| --- | --- |
| `/new` | Start fresh while keeping saved conversations. |
| `/chats` | See saved chat titles, message counts and timestamps. |
| `/resume` | Choose a conversation by number. |
| `exit` | Leave the chat. |

### Try the MCP client

After the setup above, install `fastmcp` in the same virtual environment and run the example from the repository root.

```bash
python -m pip install fastmcp
python -m code_snippets.mcp_client_test
```

In PowerShell, use `.\.venv\Scripts\python.exe` in place of `python` if the environment is inactive. The example asks about maternity leave, which the fictional sample files do not cover. Use it to inspect discovery and the returned passages. The server ranks matches even when a policy is absent.

## Experiments

Eight standalone scripts explore the pieces behind RaRi. Several of them make live model requests as soon as they run.

| Explore | Examples |
| --- | --- |
| Streaming | [Response text](code_snippets/stream_test.py) · [Tool call fragments](code_snippets/stream_tools_test.py) |
| Embeddings | [Batched vectors](code_snippets/test_embeddings.py) · [Semantic similarity](code_snippets/semantic_search_test.py) |
| Retrieval | [Whole documents](code_snippets/doc_search.py) · [Individual paragraphs](code_snippets/chunk_search.py) |
| Integrations | [Chroma](code_snippets/chroma_simple.py) · [MCP client](code_snippets/mcp_client_test.py) |

The [ChromaDB experiment](code_snippets/chroma_simple.py) uses a persistent collection and needs `chromadb`. The terminal agent uses the JSON index described above. Use `python -m code_snippets.stream_tools_test` from the repository root for the streaming example that imports `tools.py`.

---

<p align="center"><a href="https://rakshitri117.github.io/RaRi/">Explore RaRi ↗</a> &nbsp; · &nbsp; <a href="https://github.com/RakshitRi117">RakshitRi117</a></p>
