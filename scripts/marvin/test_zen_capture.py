import importlib.util
import os
import socket
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("zen_capture", Path(__file__).with_name("zen_capture.py"))
zen_capture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zen_capture)

TEST_KEY = b"marvin-capture-unit-test-key-0001"


class RedactionTests(unittest.TestCase):
    def test_auth_header_is_redacted(self):
        self.assertEqual(
            zen_capture.redact_headers([("Authorization", "Bearer do-not-store")], TEST_KEY)["Authorization"],
            "<redacted>",
        )

    def test_retry_headers_are_retained_for_error_classification(self):
        headers = zen_capture.redact_headers([
            ("Retry-After", "30"),
            ("x-ratelimit-remaining-requests", "0"),
        ], TEST_KEY)
        self.assertEqual(headers["Retry-After"], "30")
        self.assertEqual(headers["x-ratelimit-remaining-requests"], "0")

    def test_unknown_headers_are_redacted(self):
        self.assertEqual(
            zen_capture.redact_headers([("x-provider-private", "account-secret")], TEST_KEY)["x-provider-private"],
            "<redacted>",
        )

    def test_session_alias_is_stable_and_same_across_headers(self):
        headers = zen_capture.redact_headers([
            ("x-opencode-session-id", "session-private"),
            ("x-opencode-session", "session-private"),
        ], TEST_KEY)
        self.assertEqual(headers["x-opencode-session-id"], headers["x-opencode-session"])
        self.assertTrue(headers["x-opencode-session-id"].startswith("<session:"))

    def test_body_hmac_is_stable_and_keyed(self):
        body = b'{"messages":[{"content":"private"}]}'
        first = zen_capture.body_digest(body, TEST_KEY)
        self.assertEqual(first, zen_capture.body_digest(body, TEST_KEY))
        self.assertNotEqual(first, zen_capture.body_digest(body, b"different-secret-key-0123456789"))

    def test_identifier_alias_uses_secret_key(self):
        first = zen_capture.alias_identifier("guessable-id", "id", TEST_KEY)
        second = zen_capture.alias_identifier("guessable-id", "id", b"different-secret-key-0123456789")
        self.assertNotEqual(first, second)
        self.assertEqual(first, zen_capture.alias_identifier("guessable-id", "id", TEST_KEY))

    def test_project_id_is_aliased_and_tool_arguments_are_redacted(self):
        headers = zen_capture.redact_headers([("x-opencode-project", "private-project-id")], TEST_KEY)
        self.assertTrue(headers["x-opencode-project"].startswith("<project:"))
        result = zen_capture.redact_body(
            b'{"tool_calls":[{"function":{"name":"bash","arguments":"private command"}}]}'
        )
        self.assertEqual(
            result["tool_calls"][0]["function"]["arguments"],
            {"redacted": True, "kind": "string", "length": 15},
        )
        self.assertEqual(
            result["tool_calls"][0]["function"]["name"],
            {"redacted": True, "kind": "string", "length": 4},
        )

    def test_message_content_is_redacted_but_protocol_shape_is_kept(self):
        result = zen_capture.redact_body(
            b'{"model":"big-pickle","messages":[{"role":"user","content":"private prompt"}],"stream":true}'
        )
        self.assertEqual(result["model"], "big-pickle")
        self.assertEqual(result["messages"][0]["role"], "user")
        self.assertEqual(result["messages"][0]["content"], {
            "redacted": True, "kind": "string", "length": 14
        })
        self.assertIs(result["stream"], True)

    def test_unknown_string_fields_are_redacted(self):
        result = zen_capture.redact_body(b'{"future_provider_field":"sensitive-value"}')
        self.assertEqual(result["future_provider_field"], {
            "redacted": True, "kind": "string", "length": 15
        })

    def test_unknown_values_inside_allowlisted_arrays_are_redacted(self):
        result = zen_capture.redact_body(b'{"stop":["private stop sequence"]}')
        self.assertEqual(result["stop"][0], {
            "redacted": True, "kind": "string", "length": 21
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

    def test_path_segments_are_normalized(self):
        self.assertEqual(
            zen_capture.normalize_path("/zen/v1/models/private-model-id"),
            "/zen/v1/models/<segment>",
        )

    def test_missing_api_key_fails_without_exposing_value(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as raised:
                zen_capture.require_api_key()
        self.assertIn("OPENCODE_API_KEY is not set", str(raised.exception))
        self.assertNotIn("Bearer", str(raised.exception))

    def test_capture_key_requires_minimum_length(self):
        with patch.dict(os.environ, {"MARVIN_CAPTURE_HMAC_KEY": "too-short"}, clear=True):
            with self.assertRaises(SystemExit) as raised:
                zen_capture.capture_key()
        self.assertIn("at least 32 bytes", str(raised.exception))


class RequestValidationTests(unittest.TestCase):
    def test_chunked_request_is_rejected_without_forwarding(self):
        server = zen_capture.RecorderServer(("127.0.0.1", 0), zen_capture.RecorderHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            sock = socket.create_connection(server.server_address, timeout=2)
            sock.sendall(
                b"POST /chat/completions HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\n"
                b"Transfer-Encoding: chunked\r\n"
                b"Connection: close\r\n\r\n"
                b"4\r\ntest\r\n0\r\n\r\n"
            )
            response = sock.recv(4096)
            sock.close()
            self.assertIn(b"501", response)
            self.assertIn(b"transfer-encoded request bodies are not supported", response)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
