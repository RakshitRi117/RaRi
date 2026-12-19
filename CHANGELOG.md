# Changelog

## Unreleased

### Agent

- Added an offline search demo with sample passages and source references.
- Preserved streamed tool calls, the five-round limit, chat history and four available tools.
- Made the default city and terminal label configurable.
- Deferred indexing until the first knowledge search. Refresh the cache when documents, model or endpoint change.
- Shared retrieval logic across the CLI and MCP servers. Exposed the tools through the MCP Python SDK.
- Made all eight experiments importable without running provider requests.

### Presentation and maintenance

- Added animated README graphics and a standalone, interactive search demo with light and dark appearances.
- Added automated tests, weekly dependency checks and a pre-publication file check.
