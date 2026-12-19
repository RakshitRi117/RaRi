import json
import re
import unittest
import xml.etree.ElementTree as ET

from rag import ROOT, SAMPLES, create_chunks
from scripts.check_public_files import private


class PublicFiles(unittest.TestCase):
    def test_local_artifacts(self):
        for path in (
            ".env", ".env.local", ".venv/bin/python", "chat_history/chat.json",
            "chroma/chroma.sqlite3", "chromadbStorage/index.bin",
            "knowledge_base/vector_store.json", "Utilities/__pycache__/m.pyc",
            ".rari/chats/history.json",
        ):
            self.assertTrue(private(path), path)
        self.assertFalse(private(".env.example"))
        self.assertFalse(private("mcp_servers/knowledgeBase/rag.py"))

    def test_embedded_samples_match(self):
        page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
        data = re.search(r"const passages=(\[.*?\]);\nconst get", page, flags=re.S)
        self.assertIsNotNone(data)
        self.assertEqual(json.loads(data.group(1)), create_chunks(SAMPLES))

    def test_animated_graphics(self):
        for name in ("rari.svg", "trace.svg"):
            path = ROOT / "docs/assets" / name
            self.assertTrue(ET.parse(path).getroot().tag.endswith("svg"))
            self.assertIn("prefers-reduced-motion", path.read_text(encoding="utf-8"))
