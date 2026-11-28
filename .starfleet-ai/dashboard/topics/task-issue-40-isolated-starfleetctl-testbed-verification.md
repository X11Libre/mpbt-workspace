Title: "Issue #40 isolated starfleetctl testbed verification"
Category: active
Kind: task
Status: "assigned"
Created-By: "Enterprise"
Created: "2026-11-28T20:48:45Z"
Assigned-To: "Testbed40-Enterprise-1128"
Doc-Ref: "—"
Slug: task-issue-40-isolated-starfleetctl-testbed-verification

Isolated Starfleetctl Issue #40 testbed for mpbt-hq/starfleetctl branch feat/session-stable-pty-restart exact HEAD 33d225cece9c90deae0bfcb89f1fed36fa28b6ed PR #41. Run scripts/starfleet-testbed.sh create --ref 33d225cece9c90deae0bfcb89f1fed36fa28b6ed in isolated disposable testbed; record exact Go version, make all result, built binary version and CLI checks. xterm/console only if isolated display/test env is safely available, otherwise blocked. No live ship actions, no source/shared worktree writes, no deploy/merge/PR edit, no technical PASS/BLOCK, no broad cleanup. Ack with interpretation/scope/exclusions/target/prerequisites/blockers, then task_progress and completion or blocker report with exact evidence.
