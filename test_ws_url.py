"""Offline check of the final WebSocket URL. Values are placeholders.

websockets is replaced by a stand-in, so nothing is installed or opened:

    python -m unittest
"""
import importlib
import os
import sys
import types
import unittest
from unittest import mock


def load(env):
    """main.py imported with exactly these env vars."""
    client = types.ModuleType("websockets.asyncio.client")
    client.connect = None
    fakes = {
        "websockets": types.ModuleType("websockets"),
        "websockets.asyncio": types.ModuleType("websockets.asyncio"),
        "websockets.asyncio.client": client,
    }
    with mock.patch.dict(sys.modules, fakes), mock.patch.dict(os.environ, env, clear=True):
        sys.modules.pop("main", None)
        main = importlib.import_module("main")
        return main.ws_url()


class WebSocketUrl(unittest.TestCase):
    def test_path_and_key(self):
        for path in ("truth_0a1b2c", "/truth_0a1b2c"):
            self.assertEqual(
                load({"TRUTH_WS_PATH": path, "TRUTH_WS_KEY": "ws-key"}),
                "wss://truth.1322.io/truth_0a1b2c?key=ws-key",
            )

    def test_the_complete_copy_url_value_is_used_as_it_is(self):
        url = "wss://truth.1322.io/truth_0a1b2c?key=copied"
        self.assertEqual(load({"WS_URL": url, "TRUTH_WS_KEY": "ws-key"}), url)

    def test_the_api_key_is_not_used(self):
        with self.assertRaises(SystemExit):
            load({"TRUTH_WS_PATH": "truth_0a1b2c", "TRUTH_API_KEY": "api-key"})


if __name__ == "__main__":
    unittest.main()
