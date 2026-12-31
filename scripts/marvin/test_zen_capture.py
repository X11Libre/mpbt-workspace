import importlib.util
import os
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("zen_capture", Path(__file__).with_name("zen_capture.py"))
zen_capture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zen_capture)


class RedactionTests(unittest.TestCase):
    def test_auth_header_is_redacted(self):
        self.assertEqual(
            zen_capture.redact_headers([("Authorization", "Bearer do-not-store")])["Authorization"],
            "<redacted>",
        )

    def test_session_alias_is_stable_and_same_across_headers(self):
        headers = zen_capture.redact_headers([
            ("x-opencode-session-id", "session-private"),
            ("x-opencode-session", "session-private"),
        ])
        self.assertEqual(headers["x-opencode-session-id"], headers["x-opencode-session"])
        self.assertTrue(headers["x-opencode-session-id"].startswith("<session:"))

    def test_project_id_is_aliased_and_tool_arguments_are_redacted(self):
        headers = zen_capture.redact_headers([("x-opencode-project", "private-project-id")])
        self.assertTrue(headers["x-opencode-project"].startswith("<session:"))
        result = zen_capture.redact_body(
            b'{"tool_calls":[{"function":{"name":"bash","arguments":"private command"}}]}'
        )
        self.assertEqual(
            result["tool_calls"][0]["function"]["arguments"],
            {"redacted": True, "kind": "string", "length": 14},
        )

    def test_message_content_is_redacted_but_shape_is_kept(self):
        result = zen_capture.redact_body(
            b'{"model":"big-pickle","messages":[{"role":"user","content":"private prompt"}]}'
        )
        self.assertEqual(result["model"], "big-pickle")
        self.assertEqual(result["messages"][0]["role"], "user")
        self.assertEqual(result["messages"][0]["content"], {
            "redacted": True, "kind": "string", "length": 14
        })

    def test_non_json_body_is_not_recorded(self):
        self.assertEqual(
            zen_capture.redact_body(b"private raw request"),
            {"redacted": True, "kind": "non-json", "length": 19},
        )

    def test_target_path_appends_to_base(self):
        self.assertEqual(
            zen_capture.target_path("/zen/v1", "/chat/completions?stream=true"),
            "/zen/v1/chat/completions?stream=true",
        )

    def test_missing_api_key_fails_without_exposing_value(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as raised:
                zen_capture.require_api_key()
        self.assertIn("OPENCODE_API_KEY is not set", str(raised.exception))
        self.assertNotIn("Bearer", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
