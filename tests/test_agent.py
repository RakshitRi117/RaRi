import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import Mock, patch

import RaRi
import memory
import rag
import tools


def call(name, args="{}", ident="call-1", index=0):
    return Obj(id=ident, index=index, function=Obj(name=name, arguments=args))


def delta(text=None, calls=None):
    return Obj(choices=[Obj(delta=Obj(content=text, tool_calls=calls))])


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.kb = self.root / "docs"
        self.kb.mkdir()
        self.store = self.root / "vectors" / "kb.json"
        env = patch.dict(os.environ, {
            "CHAT_FOLDER": str(self.root / "chats"), "KB_FOLDER": str(self.kb),
            "VECTOR_STORE_FILE": str(self.store), "EMBED_MODEL": "fake",
            "MODEL": "mock", "USER_CITY": "", "DEBUG": "False",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)


class Retrieval(Workspace):
    def test_split_and_number(self):
        chunks = rag.chunk_document({"source": "d.txt", "text": "\nA\n \nB\n\n\n C  "})
        self.assertEqual([(x["text"], x["chunk_id"]) for x in chunks],
                         [("A", 0), ("B", 1), ("C", 2)])

    def test_no_documents_no_remote_call(self):
        with patch("rag.get_client") as client:
            self.assertEqual(tools.search_knowledge_base("holiday"), tools.NO_ANSWER)
            client.assert_not_called()

    def test_cosine(self):
        self.assertAlmostEqual(rag.cosine_similarity([3, 4], [6, 8]), 1)
        self.assertEqual(rag.cosine_similarity([0, 0], [3, 4]), 0)

    def test_rank_cite_and_refresh(self):
        file = self.kb / "sample.txt"
        file.write_text("cat\n\ndog", encoding="utf-8")
        (self.kb / "exclude.csv").write_text("ignored", encoding="utf-8")
        with patch("rag.get_embedding", side_effect=lambda s: [1, 0] if s == "cat" else [0, 1]) as embed:
            self.assertEqual(rag.search("dog", top_k=1)[0]["chunk_id"], 1)
            self.assertEqual(embed.call_count, 3)
            self.assertIn("[sample.txt #1]\ndog", tools.search_knowledge_base("dog"))
            self.assertEqual(embed.call_count, 4)
            file.write_text("cat", encoding="utf-8")
            self.assertEqual(len(rag.load_chunks()), 1)
            self.assertEqual(embed.call_count, 5)
            os.environ["EMBED_MODEL"] = "different"
            rag.load_chunks()
            self.assertEqual(embed.call_count, 6)
            self.store.write_text("broken", encoding="utf-8")
            self.assertEqual(len(rag.load_chunks()), 1)
            self.assertNotIn("cat", self.store.read_text(encoding="utf-8"))

    def test_offline_cli_without_packages(self):
        result = subprocess.run(
            [sys.executable, "-S", str(rag.ROOT / "RaRi.py"), "--demo"],
            cwd=self.root, capture_output=True, text=True, encoding="utf-8", check=True,
        )
        self.assertIn("(releases.txt #0)", result.stdout)
        self.assertFalse(self.store.exists())

    def test_sample_questions(self):
        for query, citation in [
            ("How do I request annual leave?", "(time-off.txt #0)"),
            ("Submit travel expenses", "(fieldwork.txt #0)"),
            ("What belongs in an incident handoff?", "(postmortems.txt #0)"),
            ("What is the hiring process?", "(interviews.txt #0)"),
            ("During onboarding, who is my mentor?", "(welcome.txt #0)"),
            ("Does the medical plan cover routine checkups?", "(wellness.txt #0)"),
        ]:
            self.assertIn(citation, tools.demo_answer(query))
        self.assertEqual(tools.demo_answer("Mars colonies"), tools.NO_ANSWER)


class Memory(Workspace):
    def test_history_and_resume(self):
        self.assertEqual(memory.list_chats(), [])
        messages = [{"role": "user", "content": "नमस्ते"}]
        path = memory.save_chat(None, messages)
        self.assertEqual(memory.load_chat(path)["messages"], messages)
        messages.append({"role": "assistant", "content": "Hello"})
        self.assertEqual(memory.save_chat(path, messages), path)
        self.assertEqual(memory.list_chats()[0]["count"], 2)
        self.assertEqual(list(memory.chat_folder().glob("*.tmp")), [])
        with patch("builtins.input", return_value="1"), redirect_stdout(io.StringIO()):
            history, saved = RaRi.choose_chat(memory.list_chats())
        self.assertEqual(saved, path)
        self.assertEqual(history, [RaRi.SYSTEM_MESSAGE] + messages)

    def test_corrupt_chat_is_skipped(self):
        self.assertIsNone(memory.load_chat(self.root / "missing"))
        memory.chat_folder().mkdir()
        for i, payload in enumerate(["{", "null", "[]", '{"messages": [4]}', '{"messages": []}']):
            (memory.chat_folder() / f"{i}.json").write_text(payload, encoding="utf-8")
        self.assertEqual(memory.list_chats(), [])

    def test_failed_write_preserves_prior_history(self):
        history = [{"role": "user", "content": "Hello"}]
        path = memory.save_chat(None, history)
        with patch("memory.os.replace", side_effect=OSError), self.assertRaises(OSError):
            memory.save_chat(path, history + [{"role": "assistant", "content": "reply"}])
        self.assertEqual(memory.load_chat(path)["messages"], history)
        self.assertEqual(list(memory.chat_folder().glob("*.tmp")), [])


class Agent(Workspace):
    def test_stream_assembles_interleaved_calls(self):
        client = Mock()
        client.chat.completions.create.return_value = [
            Obj(choices=[]), delta("One"), delta(" two"),
            delta(calls=[call("get_user_city", "{}", "b", 1), call("get_city_", '{"ci', "a")]),
            delta(calls=[call("weather", 'ty":"Pune"}', None)]),
        ]
        with patch("RaRi.get_client", return_value=client), redirect_stdout(io.StringIO()):
            text, calls = RaRi.stream_chat([])
        self.assertEqual(text, "One two")
        payload = RaRi.build_tool_calls_payload(calls)
        self.assertEqual([c["id"] for c in payload], ["a", "b"])
        self.assertEqual(payload[0]["function"]["name"], "get_city_weather")
        self.assertEqual(json.loads(payload[0]["function"]["arguments"]), {"city": "Pune"})

    def test_tool_round_trip(self):
        with patch("RaRi.stream_chat", side_effect=[("", [call("get_user_city")]), ("Done", [])]):
            history = RaRi.run_turn([RaRi.SYSTEM_MESSAGE], "Where?")
        self.assertEqual([m["role"] for m in history], ["system", "user", "assistant", "tool", "assistant"])
        self.assertEqual(history[3]["tool_call_id"], "call-1")
        self.assertIn("No city", history[3]["content"])

    def test_step_limit(self):
        with patch("RaRi.stream_chat", return_value=("", [call("get_current_time")])) as stream:
            with redirect_stdout(io.StringIO()):
                history = RaRi.run_turn([], "repeat")
        self.assertEqual(stream.call_count, 5)
        self.assertIn("step limit", history[-1]["content"])

    def test_interrupted_turn_preserves_history(self):
        history = [RaRi.SYSTEM_MESSAGE]
        with patch("RaRi.stream_chat", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            RaRi.run_turn(history, "hello")
        self.assertEqual(history, [RaRi.SYSTEM_MESSAGE])

    def test_bad_tool_calls(self):
        self.assertEqual(tools.run_tool(call("unknown")), "Unknown tool.")
        self.assertIn("JSON object", tools.run_tool(call("get_current_time", "[]")))
        self.assertIn("Could not run", tools.run_tool(call("get_current_time", "{")))

    def test_tool_schema_and_dispatch_match(self):
        self.assertEqual({t["function"]["name"] for t in tools.TOOLS},
                         set(tools.FUNCTION_NAME_TO_FUNCTION_MAP))

    def test_weather_city_encoded(self):
        with patch("httpx.get") as get:
            get.return_value.text = "  clear  "
            self.assertEqual(tools.get_city_weather("New Delhi"), "clear")
            get.assert_called_once_with("https://wttr.in/New%20Delhi?format=3", timeout=10)
            get.return_value.raise_for_status.assert_called_once()


if __name__ == "__main__":
    unittest.main()
