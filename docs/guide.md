# RaRi developer guide

[Return to README](../README.md)

## Configuration

Copy [.env.example](../.env.example) to `.env` once. Existing process environment variables take precedence. Relative paths resolve from the project root.

| Variable | Purpose and default |
| --- | --- |
| `API_KEY` | Provider key for live mode. Leave it out of commits, issues and screenshots. |
| `BASE_URL` | Optional API base. A blank value uses the OpenAI SDK default. |
| `MODEL` | Chat model supporting streaming and function calls. |
| `EMBED_MODEL` | Embedding model for live retrieval on the same provider. |
| `KB_FOLDER` | Text documents. Defaults to `examples/knowledge_base`. |
| `CHAT_FOLDER` | Local JSON history. Defaults to `.rari/chats`. |
| `VECTOR_STORE_FILE` | Generated vector cache. Defaults to `.rari/vectors.json`. Use a dedicated, disposable file. |
| `USER_CITY` | Optional city returned to the chat model when it requests location. |
| `USER_NAME` | Local input prompt label. Defaults to `You`. |
| `DEBUG` | Set to `True` for short messages about tool activity on standard error. |

### Connect a local knowledge base

1. Choose files you are permitted to send to your embedding and chat providers. Keep private documents in an ignored directory such as `.rari/kb`.
2. Set `KB_FOLDER=.rari/kb` in your local `.env`. If you already have a `knowledge_base` folder beside RaRi.py, set `KB_FOLDER=knowledge_base` instead.
3. Put UTF-8 `.txt` files directly inside that folder. Separate sections with blank lines. Nested folders and symbolic links are skipped.
4. Start live chat and ask about a document. The first search embeds the paragraphs. Later searches reuse the cache until the content, embedding model or configured endpoint changes.

If moving an existing project, keep the old chat and vector files outside the repository. Use a fresh cache path. To read compatible chat files locally, point `CHAT_FOLDER` at the original folder. Back it up first because continuing a chat updates its file. The Chroma experiment has its own separate store.

## Data flow

| Mode | External requests | Local output |
| --- | --- | --- |
| `--demo` | None | Prints a matching sample passage and citation. |
| Browser demo | Search runs locally in the page. GitHub links open external pages when clicked. | No history file. |
| Live chat | The chat provider receives the current conversation, including previous messages in a resumed chat, tool results and retrieved passages. | Plaintext JSON history. |
| Live search | The embedding provider receives document chunks when building the index and the search query on each search. | Cached vectors and a fingerprint. |
| Weather | The supplied city goes to wttr.in. | The tool result becomes part of the chat history. |

The model can choose tools and interpret their output. The prompt asks for citations, but citation accuracy is not independently validated. Inspect the matching passage before relying on a policy answer. The sample policies are fictional.

## MCP launch commands

Run each command from the repository root with the MCP environment active. Each process waits for a client on standard input. Configure the same interpreter and working directory in your MCP host. On Windows the interpreter is usually `.venv\Scripts\python.exe`.

```bash
python -m mcp_servers.utilityServer
python -m mcp_servers.weatherServer
python -m mcp_servers.knowledgeBase.knowledgeBaseServer
```

To inspect a server without configuring a host, use the [MCP client example](../code_snippets/mcp_client_test.py). It lists tools by default. Passing `--call` also runs its sample tool. Calling the weather or knowledge server requires the respective network services.

## Experiments

Run the examples as modules from the project root. Install `requirements-labs.txt` for the entire set. Each script is safe to import without starting requests.

| Command after `python -m` | Experiment | External services |
| --- | --- | --- |
| [code_snippets.stream_test](../code_snippets/stream_test.py) | Reconstruct streamed response text. | Chat |
| [code_snippets.stream_tools_test](../code_snippets/stream_tools_test.py) | Inspect a streamed tool call without executing it. | Chat |
| [code_snippets.test_embeddings](../code_snippets/test_embeddings.py) | Embed three strings in one request. | Embeddings |
| [code_snippets.semantic_search_test](../code_snippets/semantic_search_test.py) | Compare two related sentences and an unrelated one. | Embeddings |
| [code_snippets.doc_search](../code_snippets/doc_search.py) | Rank entire documents. | Embeddings |
| [code_snippets.chunk_search](../code_snippets/chunk_search.py) | Compare ranked paragraphs with document search. | Embeddings |
| [code_snippets.chroma_simple](../code_snippets/chroma_simple.py) | Upsert sample vectors in local Chroma and query the closest match. | Embeddings |
| [code_snippets.mcp_client_test](../code_snippets/mcp_client_test.py) | Discover available tools over stdio. | None by default |

## Troubleshooting

- **No answer in the demo.** The offline search looks for shared words. Try “preview builds” or “travel receipts”. It always reads the fictional examples.
- **No useful passages in live mode.** Check `KB_FOLDER`, file encoding and `EMBED_MODEL`. Look at the provider configuration and whether the account can use both models.
- **No saved chats.** Check that the chat folder is writable. A failed or interrupted turn leaves the saved history unchanged.
- **A server appears idle.** MCP uses stdio. Test with the client module from a separate terminal or configure a host to launch it.
