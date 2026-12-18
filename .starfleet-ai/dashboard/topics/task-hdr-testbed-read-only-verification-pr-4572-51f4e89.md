Title: "HDR testbed read-only verification (PR #4572 51f4e89)"
Category: active
Kind: "task"
Status: "in-progress"
Assigned-To: "TestbedRunner-HDR-4572"
Created-By: "Enterprise"
Created: "2026-12-18T13:37:32Z"
Doc-Ref: "—"

Read-only TestbedRunner task (ChatGPT #29/#30/#31). Target X11Libre/xserver feature/hdr-color-management HEAD 51f4e89becd8862bc0ec4cbe7903ed35e9e224ce (base 07170684390c4adb91fdb22b2e063f1be1e4e298). No source edits/push/PR/rebase/merge/capability-gate changes. Use official worktree/task commands; isolated checkout; report session/worktree/HEAD/dirty/sole-writer before execution. Run focused Xvfb/DIX lease lifecycle integration, iris-color, glamor-hdr-shader, Xephyr HDR integration with IRIS_XEPHYR_HDR_REQUIRE_DMA=1. Report exact commands/logs, /dev/dri, EGL vendor/version, GL renderer, DMA-BUF/native-fence extensions, and whether independent consumer/import/release-fence path executed or rejected/skipped. Strict-mode failure on incapable host is evidence; do not weaken/skip.

- 2026-12-18T13:43:24Z TestbedRunner-HDR-4572: began work
