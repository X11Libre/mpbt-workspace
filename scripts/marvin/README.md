# Marvin ZEN request capture

This is a preparatory, read-only differential-capture harness. It does not modify
Starfleetctl, does not create a Marvin runtime, and does not send any requests
unless you start it and point a client/proxy at it.

## Prerequisites

Run on the local agent that owns the test environment. Before any ZEN capture
or integration test, the process environment must contain both:

- \`OPENCODE_API_KEY\`: the ZEN credential; the harness checks only presence and
  never prints, stores, or forwards the value itself.
- \`MARVIN_CAPTURE_HMAC_KEY\`: a random local-only key used to correlate
  pseudonymized identifiers and body digests across recorder processes. It is
  not sent upstream and must never be committed or logged. Generate it once
  locally and export the same value to both recorder processes, for example:

\`\`\`sh
export MARVIN_CAPTURE_HMAC_KEY="$(openssl rand -hex 32)"
\`\`\`

Keep that value in the local agent environment only. Do not put it in command
arguments, capture files, Wormhole, or repository configuration.

Check prerequisites first:

\`\`\`sh
python3 scripts/marvin/zen_capture.py --check-env
\`\`\`

If either variable is absent/invalid, the command exits nonzero before
accepting or sending a request. The key values are never displayed. The
\`MARVIN_CAPTURE_HMAC_KEY\` must contain at least 32 bytes. Both recorder
processes must use the same value for cross-boundary correlation.

## Offline checks

\`\`\`sh
python3 scripts/marvin/zen_capture.py --self-test
python3 -m unittest -v scripts/marvin/test_zen_capture.py
python3 -m py_compile scripts/marvin/zen_capture.py scripts/marvin/test_zen_capture.py
\`\`\`

Offline self-tests do not need either environment variable. The recorder
requires the HMAC key even in \`--allow-missing-api-key\` mode; that option is
only for local/offline recorder plumbing and must not be used for ZEN tests.

## Capture topology

The recorder binds to loopback by default. It records redacted request
structure and response status/headers as JSON Lines, then forwards the HTTP
request. Response bodies are deliberately not stored. SSE responses are
streamed through without buffering the complete stream.

### A. Official OpenCode → ZEN baseline

Start the recorder:

\`\`\`sh
python3 scripts/marvin/zen_capture.py \\
  --listen 127.0.0.1:8765 \\
  --forward https://opencode.ai \\
  --capture .starfleet-ai/var/marvin/zen-official.jsonl \\
  --direction official-opencode-to-zen
\`\`\`

Temporarily configure the official OpenCode Zen provider's base URL to
\`http://127.0.0.1:8765/zen/v1\` while keeping the same model, account, and
credentials. The client appends \`/chat/completions\`; the recorder forwards the
complete \`/zen/v1/chat/completions\` path to the official gateway.

### B. OpenCode → Starfleetctl → ZEN

Run the inbound recorder:

\`\`\`sh
python3 scripts/marvin/zen_capture.py \\
  --listen 127.0.0.1:8765 \\
  --forward http://127.0.0.1:8443 \\
  --capture .starfleet-ai/var/marvin/zen-inbound.jsonl \\
  --direction opencode-to-starfleetctl
\`\`\`

Run the outbound recorder in a second terminal:

\`\`\`sh
python3 scripts/marvin/zen_capture.py \\
  --listen 127.0.0.1:8766 \\
  --forward https://opencode.ai \\
  --capture .starfleet-ai/var/marvin/zen-outbound.jsonl \\
  --direction starfleetctl-to-zen
\`\`\`

In an isolated test copy of the Starfleetctl configuration, set the ZEN
provider's \`base_url\` to \`http://127.0.0.1:8766/zen/v1\`. Keep its existing
\`api_key: "{env:OPENCODE_API_KEY}"\` reference. Point the OpenCode test
provider at \`http://127.0.0.1:8765/v1\`, which forwards to the local
Starfleetctl proxy at \`127.0.0.1:8443\`.

Do not edit the production fleet configuration for this test. Use an isolated
workspace/config copy and confirm that the local proxy is the intended process
before sending a request.

## Redaction and retained evidence

- Authorization, API-key, cookie, and other non-allowlisted headers are
  replaced with \`<redacted>\`. Only explicitly allowlisted protocol headers
  retain values.
- Session, project, request, and trace identifiers are replaced with
  namespace-separated HMAC aliases. The same local HMAC key makes aliases
  stable across recorder processes without exposing a guessable raw hash.
- Only allowlisted protocol scalar fields (for example \`model\`, \`role\`, and
  \`stream\`) retain values. All unknown scalar values, message content, prompt
  text, tool names/descriptions/arguments, and provider-specific extension
  values are redacted while JSON structure is retained.
- Request paths are normalized to known endpoint components; unknown/dynamic
  path segments are masked. Query strings are never stored (only a boolean
  records whether one was present).
- Non-JSON request bodies are never stored; only their byte length and keyed
  HMAC are recorded.
- Request-body HMAC-SHA256 is keyed with \`MARVIN_CAPTURE_HMAC_KEY\`, so offline
  dictionary checks against an unkeyed digest are not available. The same key
  is required at both recorder boundaries to compare digests.
- Response bodies are not captured. Response status and redacted headers are
  retained so 200/403/429 and safe response metadata can be compared.
- Requests using \`Transfer-Encoding\` are explicitly rejected with HTTP 501;
  the recorder does not silently forward an empty body. Bodies above 64 MiB
  are rejected with HTTP 413.
- Capture files are local test artifacts. Review them before sharing; do not
  commit captures or logs to Git.

## Important limits

This harness captures HTTP requests at the two recorder boundaries; it is not
a packet/TLS capture tool. It currently accepts request bodies framed with
\`Content-Length\`; transfer-encoded inbound bodies are rejected. Keep listeners
bound to loopback and do not expose them on a network interface.
