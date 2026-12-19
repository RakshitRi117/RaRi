"""Update the offline showcase using only the reviewed example passages."""

import json
from pathlib import Path

from rag import SAMPLES, create_chunks

page = Path(__file__).resolve().parents[1] / "docs" / "index.html"
start, sep, tail = page.read_text(encoding="utf-8").partition("const passages=")
_, end, rest = tail.partition(";\nconst get")
if not sep or not end:
    raise SystemExit("Could not locate embedded data.")
payload = json.dumps(create_chunks(SAMPLES), indent=2).replace("<", r"\u003c")
page.write_text(start + sep + payload + end + rest, encoding="utf-8")
