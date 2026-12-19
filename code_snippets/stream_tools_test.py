"""See the tool requests assembled from a stream without executing them."""

import json

from RaRi import build_tool_calls_payload, stream_chat
from settings import load_settings


def main():
    load_settings()
    _, calls = stream_chat([{"role": "user", "content": "What is the weather in Pune?"}])
    print(json.dumps(build_tool_calls_payload(calls), indent=2))


if __name__ == "__main__":
    main()
