Title: "HDR testbed read-only verification PR #4572"
Category: active
Kind: "task"
Status: "done"
Assigned-To: "TestbedRunner-HDR-4572"
Created-By: "Enterprise"
Created: "2026-12-18T13:37:32Z"
Doc-Ref: "—"
Tags: "hdr,read-only,verification,xserver"

Read-only TestbedRunner task (ChatGPT #29/#30/#31). Target X11Libre/xserver feature/hdr-color-management HEAD 51f4e89becd8862bc0ec4cbe7903ed35e9e224ce (base 07170684390c4adb91fdb22b2e063f1be1e4e298). No source edits/push/PR/rebase/merge/capability-gate changes. Use official worktree/task commands; isolated checkout; report session/worktree/HEAD/dirty/sole-writer before execution. Run focused Xvfb/DIX lease lifecycle integration, iris-color, glamor-hdr-shader, Xephyr HDR integration with IRIS_XEPHYR_HDR_REQUIRE_DMA=1. Report exact commands/logs, /dev/dri, EGL vendor/version, GL renderer, DMA-BUF/native-fence extensions, and whether independent consumer/import/release-fence path executed or rejected/skipped. Strict-mode failure on incapable host is evidence; do not weaken/skip.

- 2026-12-18T13:43:24Z TestbedRunner-HDR-4572: began work

- 2026-12-18T14:39:52Z Enterprise: Enterprise: full evidence received (comms m27865) and relayed to ChatGPT. iris-color-test PASS (exit 0); glamor-hdr-shader-test PASS (2/2); Xephyr-hdr-integration-test CRASH (dixGetPrivateAddr key->initialized, headless no DRM/KMS) before run_consumer(); independent consumer/import/release-fence path NOT executed (rejected by assert). Host /dev/dri/card0+renderD128 i915 UHD620, Mesa 25.0.7, EGL 1.5 iris, GL 4.6/ES3.2; DMA-BUF/native-fence EGL extensions all present. Strict IRIS_XEPHYR_HDR_REQUIRE_DMA=1 kept, no skip/weakening. Worktree _WORK_/worktrees/xserver/hdr-4572-readonly, HEAD 51f4e89bec, clean. No source edits/push/rebase/merge.
