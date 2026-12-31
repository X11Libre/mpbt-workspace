#!/usr/bin/env python3
"""Redacting HTTP recorder/reverse proxy for OpenCode ↔ Starfleetctl ↔ ZEN tests."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import http.client
import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "host",
}
SECRET_HEADERS = {
    "authorization", "proxy-authorization", "cookie", "set-cookie",
    "x-api-key", "api-key", "x-auth-token",
}
# Only protocol fields needed for request-shape comparison retain their values.
SAFE_HEADERS = {
    "accept", "content-type", "user-agent", "content-encoding",
    "x-opencode-client", "x-opencode-project", "x-opencode-session",
    "x-opencode-session-id", "x-opencode-parent-session-id",
    "x-parent-session-id", "x-session-affinity", "x-session-id",
    "x-opencode-request", "traceparent", "tracestate", "b3",
    "x-b3-traceid", "x-b3-spanid", "x-b3-sampled", "retry-after",
    "x-ratelimit-limit-requests", "x-ratelimit-remaining-requests",
    "x-ratelimit-reset-requests", "x-ratelimit-limit-tokens",
    "x-ratelimit-remaining-tokens", "x-ratelimit-reset-tokens",
    "openai-processing-ms",
}
IDENTIFIER_HEADER_NAMESPACES = {
    "x-opencode-project": "project",
    "x-opencode-session": "session",
    "x-opencode-session-id": "session",
    "x-opencode-parent-session-id": "session",
    "x-parent-session-id": "session",
    "x-session-affinity": "session",
    "x-session-id": "session",
    "x-opencode-request": "request",
    "traceparent": "trace",
    "tracestate": "trace",
    "b3": "trace",
    "x-b3-traceid": "trace",
    "x-b3-spanid": "trace",
}
SAFE_VALUE_KEYS = {
    "model", "role", "stream", "temperature", "top_p", "max_tokens",
    "max_completion_tokens", "tool_choice", "parallel_tool_calls", "n",
    "seed", "frequency_penalty", "presence_penalty", "stop",
    "response_format", "type", "index", "finish_reason", "service_tier",
    "reasoning_effort", "verbosity", "logprobs", "top_logprobs",
    "stream_options", "modalities", "audio", "cache_control",
}
MAX_REQUEST_BYTES = 64 * 1024 * 1024


def capture_key() -> bytes:
    value = os.environ.get("MARVIN_CAPTURE_HMAC_KEY", "")
    if len(value.encode("utf-8")) < 32:
        raise SystemExit(
            "ERROR: MARVIN_CAPTURE_HMAC_KEY must contain at least 32 bytes. "
            "Generate a local random value and export the same value to both recorder processes."
        )
    return value.encode("utf-8")


def require_api_key() -> None:
    if not os.environ.get("OPENCODE_API_KEY", "").strip():
        raise SystemExit(
            "ERROR: OPENCODE_API_KEY is not set in this agent's environment. "
            "Export it before running ZEN integration tests; no request was sent."
        )
    capture_key()


def alias_identifier(value: str, namespace: str, key: bytes | None = None) -> str:
    key = key if key is not None else capture_key()
    digest = hmac.new(key, (namespace + ":" + value).encode("utf-8"), hashlib.sha256).hexdigest()[:16]
    return f"<{namespace}:{digest}>"


def body_digest(raw: bytes, key: bytes | None = None) -> str:
    key = key if key is not None else capture_key()
    return hmac.new(key, raw, hashlib.sha256).hexdigest()


def redact_headers(headers, hmac_key: bytes | None = None) -> dict[str, str]:
    hmac_key = hmac_key if hmac_key is not None else capture_key()
    result = {}
    for header, value in headers:
        lower = header.lower()
        if lower in SECRET_HEADERS:
            result[header] = "<redacted>"
        elif lower in IDENTIFIER_HEADER_NAMESPACES:
            result[header] = alias_identifier(value, IDENTIFIER_HEADER_NAMESPACES[lower], hmac_key)
        elif lower in SAFE_HEADERS:
            result[header] = value
        else:
            result[header] = "<redacted>"
    return result


def _redacted_scalar(value):
    if isinstance(value, str):
        return {"redacted": True, "kind": "string", "length": len(value)}
    if isinstance(value, bool):
        return {"redacted": True, "kind": "boolean"}
    if isinstance(value, (int, float)):
        return {"redacted": True, "kind": "number"}
    if value is None:
        return {"redacted": True, "kind": "null"}
    return {"redacted": True, "kind": type(value).__name__}


def redact_value(value, key: str = ""):
    lower = key.lower()
    if isinstance(value, dict):
        return {k: redact_value(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    if lower in SAFE_VALUE_KEYS:
        return value
    # Unknown fields are not assumed safe. Preserve their type/shape, not values.
    return _redacted_scalar(value)


def redact_body(raw: bytes):
    if not raw:
        return {"empty": True}
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"redacted": True, "kind": "non-json", "length": len(raw)}
    if isinstance(parsed, dict):
        return {k: redact_value(v, k) for k, v in parsed.items()}
    return redact_value(parsed)


def target_path(base_path: str, incoming_path: str) -> str:
    """Append the incoming request path to the configured upstream base path."""
    base_path = base_path.rstrip("/")
    parsed = urlsplit(incoming_path)
    suffix = parsed.path or "/"
    path = (base_path + suffix) if base_path else suffix
    return path + (("?" + parsed.query) if parsed.query else "")


def normalize_path(path: str) -> str:
    """Retain known endpoint components; mask unknown/dynamic path segments."""
    known = {
        "v1", "zen", "chat", "completions", "responses", "messages",
        "models", "embeddings", "rerank",
    }
    parts = [part for part in path.split("/") if part]
    normalized = []
    for part in parts:
        if part in known or re.fullmatch(r"v[0-9]+", part):
            normalized.append(part)
        else:
            normalized.append("<segment>")
    return "/" + "/".join(normalized) if normalized else "/"


class RecorderHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        # Do not log request paths or client-supplied values.
        sys.stderr.write("recorder: request handled\n")

    def _reject(self, status: int, message: str):
        self.send_error(status, message)
        self.close_connection = True

    def _handle(self):
        transfer_encoding = self.headers.get("Transfer-Encoding", "")
        if transfer_encoding:
            self._reject(501, "transfer-encoded request bodies are not supported")
            return
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            self._reject(400, "invalid Content-Length")
            return
        if length < 0:
            self._reject(400, "invalid Content-Length")
            return
        if length > MAX_REQUEST_BYTES:
            self._reject(413, "request body too large")
            return

        body = self.rfile.read(length) if length else b""
        if len(body) != length:
            self._reject(400, "incomplete request body")
            return

        parsed = self.server.forward
        target = target_path(parsed.path, self.path)
        safe_path = normalize_path(urlsplit(self.path).path)
        key = capture_key()
        record = {
            "time_unix": time.time(),
            "direction": self.server.direction,
            "event": "request",
            "method": self.command,
            "path": safe_path,
            "query_present": bool(urlsplit(self.path).query),
            "headers": redact_headers(self.headers.items(), key),
            "body": redact_body(body),
            "body_hmac_sha256": body_digest(body, key),
            "body_bytes": len(body),
        }
        with self.server.capture_lock:
            with self.server.capture_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")

        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(parsed.hostname, parsed.port, timeout=self.server.timeout)
        outbound_headers = {
            k: v for k, v in self.headers.items()
            if k.lower() not in HOP_BY_HOP and k.lower() != "content-length"
        }
        outbound_headers["Content-Length"] = str(len(body))
        try:
            conn.request(self.command, target, body=body, headers=outbound_headers)
            response = conn.getresponse()
            response_headers = response.getheaders()
            response_record = {
                "time_unix": time.time(),
                "direction": self.server.direction,
                "event": "response",
                "method": self.command,
                "path": safe_path,
                "status": response.status,
                "headers": redact_headers(response_headers, key),
                "body_captured": False,
            }
            with self.server.capture_lock:
                with self.server.capture_path.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(response_record, sort_keys=True, separators=(",", ":")) + "\n")
            self.send_response(response.status, response.reason)
            has_length = response.length is not None
            for header, value in response_headers:
                if header.lower() not in HOP_BY_HOP and header.lower() != "content-length":
                    self.send_header(header, value)
            if has_length:
                self.send_header("Content-Length", str(response.length))
            else:
                self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            while True:
                chunk = response.read1(64 * 1024)
                if not chunk:
                    break
                if has_length:
                    self.wfile.write(chunk)
                else:
                    self.wfile.write(f"{len(chunk):X}\r\n".encode("ascii") + chunk + b"\r\n")
                self.wfile.flush()
            if not has_length:
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            try:
                self.send_error(502, "upstream request failed; inspect recorder stderr")
            except Exception:
                pass
            sys.stderr.write(f"recorder: upstream failure ({type(exc).__name__})\n")
        finally:
            conn.close()

    do_GET = _handle
    do_POST = _handle
    do_PUT = _handle
    do_PATCH = _handle
    do_DELETE = _handle
    do_OPTIONS = _handle


class RecorderServer(ThreadingHTTPServer):
    daemon_threads = True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--listen", default="127.0.0.1:8765", help="bind address (default: loopback)")
    parser.add_argument("--forward", help="upstream base URL, e.g. http://127.0.0.1:8443")
    parser.add_argument("--capture", default="zen-capture.jsonl", help="redacted JSONL output")
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--direction", default="request", help="label stored in capture records")
    parser.add_argument("--allow-missing-api-key", action="store_true",
                        help="offline/local-only mode; do not use for ZEN integration tests")
    parser.add_argument("--check-env", action="store_true", help="check required environment variables and exit")
    parser.add_argument("--self-test", action="store_true", help="run offline redaction tests and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        test_key = b"marvin-capture-self-test-key-0001"
        assert redact_headers([("Authorization", "Bearer secret")], test_key)["Authorization"] == "<redacted>"
        assert redact_headers([("x-opencode-session-id", "same")], test_key)["x-opencode-session-id"] == redact_headers([("x-opencode-session", "same")], test_key)["x-opencode-session"]
        assert redact_headers([("x-opencode-project", "same")], test_key)["x-opencode-project"] != redact_headers([("x-opencode-session", "same")], test_key)["x-opencode-session"]
        assert redact_body(b'{"model":"big-pickle","messages":[{"role":"user","content":"private"}]}')["model"] == "big-pickle"
        assert redact_body(b'{"model":"big-pickle","messages":[{"role":"user","content":"private"}]}') == {
            "model": "big-pickle",
            "messages": [{"role": "user", "content": {"redacted": True, "kind": "string", "length": 7}}],
        }
        assert target_path("/zen/v1", "/chat/completions?x=1") == "/zen/v1/chat/completions?x=1"
        assert normalize_path("/zen/v1/chat/completions/secret-id") == "/zen/v1/chat/completions/<segment>"
        print("SELF-TEST PASS")
        return 0
    if args.check_env:
        require_api_key()
        print("OPENCODE_API_KEY and MARVIN_CAPTURE_HMAC_KEY are present (values not displayed).")
        return 0
    if not args.allow_missing_api_key:
        require_api_key()
    else:
        capture_key()
    if not args.forward:
        parser.error("--forward is required unless --check-env or --self-test is used")

    host, sep, port_text = args.listen.rpartition(":")
    if not sep or not port_text.isdigit():
        parser.error("--listen must be HOST:PORT")
    forward = urlsplit(args.forward)
    if forward.scheme not in {"http", "https"} or not forward.hostname:
        parser.error("--forward must be an http:// or https:// URL")

    server = RecorderServer((host or "127.0.0.1", int(port_text)), RecorderHandler)
    server.forward = forward
    server.capture_path = Path(args.capture)
    server.capture_lock = threading.Lock()
    server.timeout = args.timeout
    server.direction = args.direction
    server.capture_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"recording on {host}:{port_text}; capture={server.capture_path}; upstream={forward.scheme}://{forward.hostname}{forward.path}",
          file=sys.stderr)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
