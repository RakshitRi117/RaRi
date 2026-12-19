"""Keep diagnostics off the MCP standard output stream."""

import os
import sys


def log(text):
    if os.getenv("DEBUG", "").lower() == "true":
        print(f"  {text}", file=sys.stderr)
