#!/usr/bin/env python3
"""Redacting HTTP recorder/reverse proxy for OpenCode ↔ Starfleetctl ↔ ZEN tests.

Run one instance on each side of the Starfleetctl model proxy:
  # OpenCode -> recorder -> Starfleetctl
  python3 zen_capture.py --listen 127.0.0.1:8765 \
      --forward http://127.0.0.1:8443 --capture inbound.jsonl
  # Starfleetctl -> recorder -> ZEN (set zen-proxy base_url to
  # http://127.0.0.1:8766/zen/v1; recorder forwards the complete path)
  python3 zen_capture.py --listen 127.0.0.1:8766 \
      --forward https://opencode.ai --capture outbound.jsonl

The OPENCODE_API_KEY check is mandatory by default. It checks only presence and
never prints or records the value. Use --self-test for offline unit checks.
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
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
SENSITIVE_TEXT_KEYS = {
    "content", "prompt", "system", "instructions", "description",
    "text", "input_text", "output_text", "arguments", "args", "input", "output", "reasoning",
}
SESSION_HEADERS = {
    "x-opencode-session", "x-opencode-session-id", "x-opencode-parent-session-id", "x-opencode-project",
    "x-parent-session-id", "x-session-affinity", "x-session-id",
}
_ALIAS_LOCK = threading.Lock()
_SESSION_ALIASES: dict[str, str] = {}


def require_api_key() -> None:
    if not os.environ.get("OPENCODE_API_KEY", "").strip():
        raise SystemExit(
            "ERROR: OPENCODE_API_KEY is not set in this agent's environment. "
            "Export it before running ZEN integration tests; no request was sent."
        )


def alias_session(value: str) -> str:
    with _ALIAS_LOCK:
        if value not in _SESSION_ALIASES:
            digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]
            _SESSION_ALIASES[value] = f"<session:{digest}>"
        return _SESSION_ALIASES[value]


def redact_headers(headers) -> dict[str, str]:
    result = {}
    for key, value in headers:
        lower = key.lower()
        if lower in SECRET_HEADERS:
            result[key] = "<redacted>"
        elif lower in SESSION_HEADERS:
            result[key] = alias_session(value)
        else:
            result[key] = value
    return result


def redact_value(value, key: str = ""):
    lower = key.lower()
    if lower in SENSITIVE_TEXT_KEYS:
        if isinstance(value, str):
            return {"redacted": True, "kind": "string", "length": len(value)}
        if isinstance(value, list):
            return [redact_value(item) for item in value]
    if isinstance(value, dict):
        return {k: redact_value(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    return value


def redact_body(raw: bytes):
    if not raw:
        return {"empty": True}
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"redacted": True, "kind": "non-json", "length": len(raw)}
    return redact_value(parsed)


def target_path(base_path: str, incoming_path: str) -> str:
    """Append the incoming request path to the configured upstream base path."""
    base_path = base_path.rstrip("/")
    parsed = urlsplit(incoming_path)
    suffix = parsed.path or "/"
    path = (base_path + suffix) if base_path else suffix
    return path + (("?" + parsed.query) if parsed.query else "")


class RecorderHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("recorder: " + (fmt % args).split(" ")[0] + "\n")

    def _handle(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length else b""
        parsed = self.server.forward
        target = target_path(parsed.path, self.path)
        record = {
            "time_unix": time.time(),
            "direction": self.server.direction,
            "event": "request",
            "method": self.command,
            "path": urlsplit(self.path).path,
            "query_present": bool(urlsplit(self.path).query),
            "headers": redact_headers(self.headers.items()),
            "body": redact_body(body),
            "body_sha256": hashlib.sha256(body).hexdigest(),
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
                "path": urlsplit(self.path).path,
                "status": response.status,
                "headers": redact_headers(response_headers),
                "body_captured": False,
            }
            with self.server.capture_lock:
                with self.server.capture_path.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(response_record, sort_keys=True, separators=(",", ":")) + "\n")
            self.send_response(response.status, response.reason)
            has_length = response.length is not None
            for key, value in response_headers:
                if key.lower() not in HOP_BY_HOP and key.lower() != "content-length":
                    self.send_header(key, value)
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
    parser.add_argument("--check-env", action="store_true", help="check OPENCODE_API_KEY and exit")
    parser.add_argument("--self-test", action="store_true", help="run offline redaction tests and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        assert redact_headers([("Authorization", "Bearer secret")])["Authorization"] == "<redacted>"
        assert redact_body(b'{"model":"big-pickle","messages":[{"role":"user","content":"private"}]}') == {
            "model": "big-pickle",
            "messages": [{"role": "user", "content": {"redacted": True, "kind": "string", "length": 7}}],
        }
        assert target_path("/zen/v1", "/chat/completions?x=1") == "/zen/v1/chat/completions?x=1"
        assert alias_session("same") == alias_session("same")
        print("SELF-TEST PASS")
        return 0
    if args.check_env:
        require_api_key()
        print("OPENCODE_API_KEY is present (value not displayed).")
        return 0
    if not args.allow_missing_api_key:
        require_api_key()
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
