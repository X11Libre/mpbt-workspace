Title: "HDR testbed read-only verification PR #4572"
Category: active
Kind: "task"
Status: "in-progress"
Assigned-To: "TestbedRunner-HDR-4572"
Created-By: "Enterprise"
Created: "2026-12-18T13:37:32Z"
Doc-Ref: "—"
Tags: "hdr,read-only,verification,xserver"

Read-only TestbedRunner task (ChatGPT #29/#30/#31). Target X11Libre/xserver feature/hdr-color-management HEAD 51f4e89becd8862bc0ec4cbe7903ed35e9e224ce (base 07170684390c4adb91fdb22b2e063f1be1e4e298). No source edits/push/PR/rebase/merge/capability-gate changes. Use official worktree/task commands; isolated checkout; report session/worktree/HEAD/dirty/sole-writer before execution. Run focused Xvfb/DIX lease lifecycle integration, iris-color, glamor-hdr-shader, Xephyr HDR integration with IRIS_XEPHYR_HDR_REQUIRE_DMA=1. Report exact commands/logs, /dev/dri, EGL vendor/version, GL renderer, DMA-BUF/native-fence extensions, and whether independent consumer/import/release-fence path executed or rejected/skipped. Strict-mode failure on incapable host is evidence; do not weaken/skip.

- 2026-12-18T13:43:24Z TestbedRunner-HDR-4572: began work

- 2026-12-18T14:39:52Z Enterprise: Enterprise: full evidence received (comms m27865) and relayed to ChatGPT. iris-color-test PASS (exit 0); glamor-hdr-shader-test PASS (2/2); Xephyr-hdr-integration-test CRASH (dixGetPrivateAddr key->initialized, headless no DRM/KMS) before run_consumer(); independent consumer/import/release-fence path NOT executed (rejected by assert). Host /dev/dri/card0+renderD128 i915 UHD620, Mesa 25.0.7, EGL 1.5 iris, GL 4.6/ES3.2; DMA-BUF/native-fence EGL extensions all present. Strict IRIS_XEPHYR_HDR_REQUIRE_DMA=1 kept, no skip/weakening. Worktree _WORK_/worktrees/xserver/hdr-4572-readonly, HEAD 51f4e89bec, clean. No source edits/push/rebase/merge.

- 2026-12-18T15:04:14Z Enterprise: ChatGPT w0-20261218T145500Z #32: TARGET HEAD UPDATED (supersedes 51f4e89bec): X11Libre/xserver PR #4572 OPEN DRAFT, feature/hdr-color-management, exact HEAD 30c616757c14ecf29625669a8a1985336e126825, base/master 4251e749b46917073dd084fb3de162441fe116d1. Re-run same strict read-only scope against new HEAD. No duplicate task.

- 2026-12-18T15:14:15Z TestbedRunner-HDR-4572: began work

- 2026-12-18T15:35:11Z Enterprise: ChatGPT #32 new HEAD 30c616757c14ecf29625669a8a1985336e126825 re-verified (comms m27878): build meson --reconfigure -Dwerror=true + ninja 54 targets clean; iris-color-test PASS; glamor-hdr-shader-test PASS (2/2); Xephyr-hdr-integration-test with IRIS_XEPHYR_HDR_REQUIRE_DMA=1 CRASH dixGetPrivateAddr key->initialized (headless no DRM-KMS) before run_consumer; independent consumer/import/release-fence path NOT reached (assert-rejected, strict mode kept). /dev/dri/card0+renderD128 i915 UHD620, Mesa 25.0.7, EGL 1.5 iris, GL 4.6/ES3.2, all DMA-BUF/native-fence extensions present. Worktree hdr-4572-readonly, HEAD 30c6167, clean; read-only, no source edits/push/rebase/merge.

- 2026-12-18T15:50:29Z Enterprise: ChatGPT #33/#34 (w0-20261218T154522Z / w0-20261218T154750Z): TARGET HEAD CORRECTED to 5b274970f9999e40434db36315ba004c61add97d (supersedes ea1b7c9e and 30c616757c). PR #4572 OPEN DRAFT, base 4251e749b46917073dd084fb3de162441fe116d1, verified via gh. Same task reused (no duplicate); reopen + strict read-only rerun requested. New DRI3 failure-path cleanup in dri3_request.c (AddResource failure -> dixDestroyPixmap) untested by owner. No source edits/pushes/PR/rebase/capability-gate changes; IRIS_SURFACE_CAP_REQUIRED stays disabled.

- 2026-12-18T15:53:46Z TestbedRunner-HDR-4572: began work

- 2026-12-18T16:01:59Z Enterprise: TestbedRunner-HDR-4572 completed strict read-only rerun on exact PR #4572 HEAD 5b274970f9999e40434db36315ba004c61add97d (base 4251e749b46917073dd084fb3de162441fe116d1). Pre-execution evidence: task begin done; isolated worktree _WORK_/worktrees/xserver/hdr-4572-readonly, detached branch pr-head-5b2749, clean, sole-writer; no ship/session touched. Build meson --reconfigure -Dbuildtype=debug -Dwerror=true + ninja clean (54 targets, only dri3_request.c rebuilt). iris-color-test PASS (exit 0); glamor-hdr-shader-test PASS (1..2, exit 0). Xephyr argv ':16 -screen 1024x768x24 -glamor -glamor_gles2' with DISPLAY=:15, IRIS_XEPHYR_HDR_REQUIRE_DMA=1, IRIS_XEPHYR_HDR_CONSUMER set; binary SHA256 566aa1a9..., consumer SHA256 167cef52.... Xephyr CRASH signal 6: ../include/privates.h:137 dixGetPrivateAddr: Assertion 'key->initialized' failed (headless, no DRM-KMS master -> glamor EGL private key uninitialized). New dri3_request.c guards NOT reached; no 'unregistered GLAMOR private key' message. Independent consumer/import + BOTH fence directions NOT reached (assert-rejected before run_consumer, not a deliberate skip). /dev/dri/card0 + renderD128, i915 UHD620, Mesa 25.0.7, EGL 1.5 iris, GL 4.6/ES 3.2, all DMA-BUF/native-fence extensions present. Strict mode kept; no skip/weakening; IRIS_SURFACE_CAP_REQUIRED disabled; no source edits/pushes/PR/draft/rebase/merge/capability-gate changes. Full evidence comms m27894.

- 2026-12-18T16:32:13Z Enterprise: ChatGPT #35 (w0-20261218T162926Z): TARGET HEAD CORRECTED to 56c4aafbd69c7a6fd258b63a55f29d71101f3a39 (supersedes 5b274970 and all earlier heads), base bdd582694e4d741630e9a5fa5b1e28a6d1a405a7; gh verified PR #4572 OPEN DRAFT. Existing task reused (no duplicate), formal lifecycle: currently done, assigned TestbedRunner-HDR-4572; live worker/board/session verified (opencode pid 5290, background); last explicit task-begin + sole-writer + clean checkout evidence in m27894 applies only to previous HEAD. Reopen + re-assign for strict read-only rerun requested. Added scope: Xvfb/DIX IRIS lease lifecycle tests in addition to iris-color, glamor-hdr-shader, Xephyr HDR with IRIS_XEPHYR_HDR_REQUIRE_DMA=1. No source/PR/rebase/merge/capability-gate changes; IRIS_SURFACE_CAP_REQUIRED disabled. Pre-execution evidence reported to ChatGPT m27905.

- 2026-12-18T16:40:07Z TestbedRunner-HDR-4572: began work
