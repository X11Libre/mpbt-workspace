# Marvin ZEN request capture

This is a preparatory, read-only differential-capture harness. It does not modify
Starfleetctl, does not create a Marvin runtime, and does not send any requests
unless you start it and point a client/proxy at it.

## Prerequisites

Run on the local agent that owns the test environment. Before any ZEN capture
or integration test, the process environment must contain `OPENCODE_API_KEY`.
The harness checks only whether the variable is non-empty; it never prints,
stores, or forwards the value itself. Starfleetctl continues to obtain its
upstream credential through its existing `{env:OPENCODE_API_KEY}` config.

Check it first:

```sh
python3 scripts/marvin/zen_capture.py --check-env
```

If absent, the command exits nonzero with a clear message before sending a
request. The key is not available in every ChatGPT execution environment; run
this on the local agent host where the key is configured.

## Offline checks

```sh
python3 scripts/marvin/zen_capture.py --self-test
python3 -m unittest -v scripts/marvin/test_zen_capture.py
python3 -m py_compile scripts/marvin/zen_capture.py scripts/marvin/test_zen_capture.py
```

Offline self-tests do not need an API key. The capture server requires the key
by default; `--allow-missing-api-key` is intended only for local recorder
plumbing tests and must not be used for ZEN integration tests.

## Capture topology

The recorder binds to loopback by default. It records redacted request
structure and response status/headers as JSON Lines, then forwards the HTTP
request. Response bodies are deliberately not stored. SSE responses are
streamed through without buffering the complete response.

### A. Official OpenCode → ZEN baseline

Start the recorder:

```sh
python3 scripts/marvin/zen_capture.py \
  --listen 127.0.0.1:8765 \
  --forward https://opencode.ai \
  --capture .starfleet-ai/var/marvin/zen-official.jsonl \
  --direction official-opencode-to-zen
```

Temporarily configure the official OpenCode Zen provider's base URL to
`http://127.0.0.1:8765/zen/v1` while keeping the same model, account, and
credentials. The client appends `/chat/completions`; the recorder forwards the
complete `/zen/v1/chat/completions` path to the official gateway.

### B. OpenCode → Starfleetctl → ZEN

Run the inbound recorder:

```sh
python3 scripts/marvin/zen_capture.py \
  --listen 127.0.0.1:8765 \
  --forward http://127.0.0.1:8443 \
  --capture .starfleet-ai/var/marvin/zen-inbound.jsonl \
  --direction opencode-to-starfleetctl
```

Run the outbound recorder in a second terminal:

```sh
python3 scripts/marvin/zen_capture.py \
  --listen 127.0.0.1:8766 \
  --forward https://opencode.ai \
  --capture .starfleet-ai/var/marvin/zen-outbound.jsonl \
  --direction starfleetctl-to-zen
```

In an isolated test copy of the Starfleetctl configuration, set the ZEN
provider's `base_url` to `http://127.0.0.1:8766/zen/v1`. Keep its existing
`api_key: "{env:OPENCODE_API_KEY}"` reference. Point the OpenCode test
provider at `http://127.0.0.1:8765/v1`, which forwards to the local
Starfleetctl proxy at `127.0.0.1:8443`.

Do not edit the production fleet configuration for this test. Use an isolated
workspace/config copy and confirm that the local proxy is the intended process
before sending a request.

## Redaction and retained evidence

- Authorization, API-key, cookie, and auth-token headers are replaced with
  `<redacted>`.
- Session/affinity and project identifiers are replaced with stable one-way aliases,
  preserving equality relationships across both recorder processes without retaining the IDs.
- Message content, prompt/system/instruction text, tool descriptions, and tool
  arguments are replaced with type/length markers. JSON shape, model ID, tool names, options,
  stream flag, and other non-sensitive fields remain visible.
- Non-JSON request bodies are never stored; only their byte length is recorded.
- Request-body SHA-256 is retained for exact-body equality comparisons. It is
  not a substitute for storing private body text.
- Response bodies are not captured. Response status and redacted headers are
  retained so 200/403/429 and response metadata can be compared.

Capture files are local test artifacts. Review them before sharing; do not
commit captures or logs to Git.

## Important limits

This harness captures HTTP requests at the two recorder boundaries; it is not
a packet/TLS capture tool. It intentionally does not capture response bodies.
It currently expects requests with a Content-Length (the normal OpenAI SDK
request shape); chunked inbound request bodies are not decoded. Keep the
capture listeners bound to loopback. Do not expose them on a network interface.
