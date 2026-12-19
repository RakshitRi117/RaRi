"""Real stdio round trips with no provider keys or internet."""

import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Install requirements-mcp.txt")
class Servers(unittest.IsolatedAsyncioTestCase):
    async def test_servers(self):
        from code_snippets.mcp_client_test import inspect_server

        expected = {
            "utility": {"get_current_time", "get_user_city"},
            "weather": {"get_city_weather"},
            "knowledge": {"search_knowledge_base"},
        }
        for server, names in expected.items():
            with self.subTest(server=server):
                actual = await inspect_server(server, call=(server == "utility"))
                self.assertEqual(set(actual), names)
