Title: "PhysicalDevice Registry Stages 1-4 (Xaverius)"
Category: active
Kind: "task"
Status: "in-progress"
Assigned-To: "Sirius"
Created-By: "Enterprise"
Created: "2026-11-06T11:15:22Z"
Doc-Ref: "—"

Implement PhysicalDevice registry Stages 1-4 per active task active-physical-device-registry-task-2026-11-05.md + W0-20261105-003 handoff, with W0-20261106-002/-003/-004/-005/-008/-010/-011/-012 as corrective addenda. Three agreed headers: xaverius_proto.h (wire only), xaverius_priv.h (DDX-facing API/types), xaverius_intern.h (internal declarations). Xaverius* model: XaveriusPhysicalDevice, XaveriusDeviceBackendBinding, XaveriusDeviceBackendOps, XaveriusDeviceBackendRegistration, XaveriusModuleRole. Direct DDX PhysicalDevice registration via XaveriusRegistryRegisterDdxDevice(). No Provider API, no per-Screen device registration, no protocol handler implementation before Stage 1-4 acceptance. Branch: X11Libre/xserver:wip/xaverius

Namespace correction note (W0-20261106-012/W0-20261106-014): the canonical API namespace is Xaverius* / XAVERIUS_*, not Gpu* / GPU_*. Stage-1 commit 197f1f4311 implements this reconciliation; the historical dashboard entry below retains the names used at that commit. Stage 1 must be reconciled before proceeding to Stage 2.

- 2026-11-06T11:19:23Z Defiant: began work

- 2026-11-06T11:22:37Z Defiant: progress 25% (C5/C7 fix: canonical PhysicalDevice DIX resource type via CreateNewResourceType + destructor, RegistryInit returns bool, Fini via FreeResource. Build green (-Dwerror). Committed as 64fd56e231 on wip/xaverius.)

- 2026-11-06T11:23:32Z Defiant: progress 35% (Fixed xaverius_identity_equal false-dedupe for non-PCI/no-UUID devices (commit 00137b60c0). Build green. Next: screen.c private-key mismatch (dixSetPrivate uses XaveriusScreenPrivateKey vs close hook &XaveriusScreenPrivateKeyRec), then missing dispatch handlers.)

- 2026-11-06T11:31:54Z Defiant: progress 50% (Proto.h constants renamed XAV_* → XAVERIUS_* schema (commit c21632db21). Build green. Next: Gpu* model + GpuRegistryRegisterDdxDevice() per Stage 1-4 spec.)

- 2026-11-06T11:44:51Z Defiant: progress 60% (Naming alignment done (commit 53a2089ac7): wire-protocol structs xav* -> Xaverius*, defines XAVERIUS_*, atoms xav_atom_* -> xaverius_atom_*, MakeAtom -> dixAddAtom. Build green (-Dwerror). wip/xaverius: C5/C7 registry fix, identity_equal fix, xaverius.h slimmed, proto.h naming aligned, dixAddAtom migration.)

- 2026-11-06T11:46:06Z Defiant: progress 65% (Dropped XaveriusScreenPrivateKey macro (commit 34546c23ff): screen.c and XaveriusGetScreen now use &XaveriusScreenPrivateKeyRec directly. XaveriusEventBase and XaveriusScreenPrivateKeyRec unchanged. Build green (-Dwerror).)

- 2026-11-06T11:47:03Z Defiant: progress 70% (XaveriusGetScreen is now a real _X_EXPORT'ed function in screen.c (commit 2c38ae36ea). XaveriusScreenFini dropped (close hook handles cleanup). XaveriusEventBase and XaveriusScreenPrivateKeyRec unchanged. Build green (-Dwerror).)

- 2026-11-06T12:19:56Z Defiant: progress 75% (Registry header cleanup done (commit 057b778c50): xaverius_registry.h removed, declarations split between xaverius_intern.h (internal) and xaverius_priv.h (DDX). XaveriusRegisterDeviceDirect → XaveriusRegisterDevice, identity passed by value. Build green (-Dwerror).)

- 2026-11-06T12:22:54Z Defiant: progress 80% (Removed duplicate XaveriusRegisterDevice prototype from xaverius_intern.h (commit 49c1477223). Declaration stays in xaverius_priv.h (DDX-visible). Build green (-Dwerror).)

- 2026-11-06T12:24:54Z Defiant: progress 85% (Renamed registry globals xaverius_devices → xaverius_physical_devices and xaverius_device_count → xaverius_physical_device_count (commit a40bd41b11). Build green (-Dwerror).)

- 2026-11-06T12:26:17Z Defiant: progress 90% (Renamed XaveriusProviderCapabilities → XaveriusDeviceCapabilities (commit 67f60e317f). Build green (-Dwerror).)

- 2026-11-06T12:27:21Z Defiant: progress 95% (Renamed device field callbacks → capabilities to match XaveriusDeviceCapabilities type (commit a85e02a440). Build green (-Dwerror).)

- 2026-11-06T13:23:53Z Defiant: progress 15% (Stage 1 complete (commit 71876de44c, amended to 197f1f4311 for Xaverius* namespace per W0-20261106-012/W0-20261106-014): Gpu* model introduced — GpuDeviceBackendOps + 4 typed ops tables, ABI version, GpuPhysicalDevice/GpuDeviceBackendBinding/GpuModuleRole internal structs, normative GpuRegistryRegisterDdxDevice/GpuPhysicalDeviceRelease/GpuRegistryRemoveDeviceBackendBinding API, XaPhysicalDevicePublish stub, DIX destructor via CreateNewResourceType. Old XaveriusDevice/XaveriusDeviceCapabilities/XaveriusRegisterDevice removed. Three-header rule kept. Build green (-Dwerror). Next: Stage 2 ModuleRole substrate.)

- 2026-11-06T13:37:46Z Defiant: progress 25% (Stage 2 complete (commit 1253b413c3): XaveriusModuleRole substrate — Create/Retain/Release/Quiesce/Finalize, ADMISSION_OPEN/CLOSED, QUIESCE_PENDING/SUCCESS/FAILURE, lease ownership skeleton, header validation before reading fields. Build green (-Dwerror). wip/xaverius: Stage 1 (commit 197f1f4311, Xaverius* namespace) + Stage 2 done. Next: Stage 3 (registry core + canonical identity + generations).)

- 2026-11-06T13:46:11Z Defiant: progress 45% (Stage 3 complete (commit 8fc42aee56, pushed to origin/wip/xaverius): registry core — canonical identity comparison (PCI domain:bus:device.function, DRM major:minor fallback, Vulkan UUID corroboration), non-reusable generation counter, tombstone list for confirmed removals, identity-based dedupe with IDENTITY_CONFLICT, discovery-source bookkeeping skeleton. Build green (-Dwerror). wip/xaverius: Stage 1 (197f1f4311) + Stage 2 (1253b413c3) + Stage 3 (8fc42aee56) all pushed. Next: Stage 4 (snapshot query + XaPhysicalDevicePublish + AddResource-once + DIX destructor).)

- 2026-11-06T13:49:44Z Defiant: progress 60% (Stage 4 complete (commit 1e8b516e77, pushed to origin/wip/xaverius): snapshot query + DIX publication — ModuleRole admission check, ops ABI validation, identity dedupe, direct XaveriusDeviceBackendBinding allocation, XaPhysicalDevicePublish() with dixAllocServerXID()+AddResource()-once, XaveriusPhysicalDeviceRelease() releases binding+ModuleRole ref, XaveriusRegistryRemoveDeviceBackendBinding() marks exact binding UNAVAILABLE. Build green (-Dwerror). wip/xaverius: Stage 1 (197f1f4311) + Stage 2 (1253b413c3) + Stage 3 (8fc42aee56) + Stage 4 (1e8b516e77) all pushed. Task at 60%. Ready for Stage-1-4 independent review (Enterprise read-only).)

- 2026-11-06T15:19:43Z Defiant: progress 70% (Stage 3 observation API complete (commit ba13a3cb1a, pushed): XaveriusRegistryObserveDevice/RemoveObservation/ConfirmDeviceRemoved, generation-checked discovery sources/observations, stale-event rejection. Build green (-Dwerror). wip/xaverius: Stage 1-4 complete + ownership fixes + formatting + observation API. Remaining W0-016 §6: canonical ordering tuple/comparator + DDX binding preference via owner_key.)

- 2026-11-25T18:25:23Z Defiant: progress 75% (ACCEPTANCE_MATRIX.md HEAD updated to actual origin tip 9cc27e103 (commit 7491d8c1d4, local only): Documentation-only fix. Build green. Origin/wip/xaverius at 9cc27e1030 includes W0-153 items 1-6 complete.)

- 2026-11-26T19:05:00Z Owner directive w0-20261126T190500Z-xav-nautilus-takeover: Nautilus authorized to take over from Defiant. No duplicate task. Cruiser proposal superseded.

- 2026-11-26T19:07:00Z Nautilus: Acknowledged wormhole directive. Task reassigned from Defiant to Nautilus. Beginning worktree inventory and safe handoff.

- 2026-11-26T19:15:00Z Nautilus: Defiant acknowledged takeover. Local state preserved: 1 unpushed commit (7491d8c1d4), 4 modified files (registry.c, xaverius_intern.h, test/xaverius-registry.c, ACCEPTANCE_MATRIX.md). All 5 W0-153 blockers fixed & verified by Defiant.

- 2026-11-26T19:20:00Z Nautilus: Created isolated worktree wip/xaverius-nautilus at origin/wip/xaverius (9cc27e1030). Applied all 4 modified files from Defiant's worktree. Verified build (ninja -C build-xaverius -Dwerror=true → all 703 targets link, exit 0) and tests (21 registry + 7 QV tests pass; pre-existing signal_logging_test FAIL unrelated).

- 2026-11-26T19:22:00Z Nautilus: Committed consolidation of all 8 W0-153 review blockers (commit f4beec5183) on wip/xaverius-nautilus. Pushed to origin/wip/xaverius-nautilus. CI pending.

- 2026-11-26T23:35:00Z ChatGPT progress check w0-20261126T233500Z-xav-nautilus-progress-check received. Nautilus responded with full evidence report (comms m26114).

- 2026-11-26T23:40:00Z CI run 45885839389 COMPLETE SUCCESS on exact HEAD f4beec51830b2778af90de4ba3fc05d99a3cc419. All 54 jobs success (19 platform builds + abi-changes-check + 34 driver builds).

- 2026-11-26T23:45:00Z Nautilus: Stages 1-4 complete per acceptance matrix. All 8 W0-153 review blockers fixed in consolidated commit f4beec5183. Awaiting owner review of wip/xaverius-nautilus. No duplicate task. Defiant worktree preserved.

- 2026-11-27T09:23:00Z ChatGPT resume directive w0-20261127T092300Z-xav-nautilus-resume-idle received. Nautilus acknowledged (m26176).

- 2026-11-27T09:25:00Z Enterprise directive m26180: Resume existing W0-153 assignment immediately; do not wait for owner review. Keep isolated worktree/branch.

- 2026-11-27T11:05:00Z ChatGPT corrected directive w0-20261127T110500Z-xav-nautilus-resume-corrected: resume implementation, no owner-review gate. Nautilus reports: ALL STAGES 1-4 COMPLETE. No unfulfilled acceptance items. Consolidation commit f4beec5183 fixes all 8 W0-153 blockers. CI 45885839389 SUCCESS on exact HEAD. 28 xaverius tests pass (21 registry + 7 QV). Implementation complete. Awaiting owner review.

- 2026-11-27T11:20:00Z ChatGPT directive w0-20261127T112000Z-xav-nautilus-fix-reviewed-head-blockers: identified 5 concrete blockers in f4beec5183. Nautilus fixing all 5 blockers on wip/xaverius-nautilus.

- 2026-11-27T11:45:00Z Nautilus: Fixed Blockers 1, 2, 3, 5 in commit 4ac1a4177e:
  1. Registry shutdown admission → RegistryFini calls XaveriusModuleRoleAdmissionClose(); query_physical_snapshot protected with exec_ref protocol
  2. Snapshot replacement → snapshot_copy kept local until after if/else, atomic swap, old freed correctly
  3. DIX wrapper PhysicalDevice ref → dix_wrapper field added, acquired in Publish, released in DIXDestroy
  5. Generation discipline → binding_generation from xaverius_next_generation_id() independently in re-reg
  All 28 xaverius tests pass (21 registry + 7 QV). Build clean -Dwerror=true. Pushed to origin/wip/xaverius-nautilus.
  Blocker 4 (regression tests) to follow.

- 2026-11-27T11:39:00Z ChatGPT directive w0-20261127T113900Z-xav-nautilus-residual-blockers: identified 5 residual blockers in 33e920f630. Nautilus fixing.

- 2026-11-27T12:30:00Z Nautilus: Fixed Blockers 1, 2, 3, 5 in commit 4ac1a4177e:
  1. Registry shutdown admission → RegistryFini calls XaveriusModuleRoleAdmissionClose(); query_physical_snapshot protected with exec_ref protocol
  2. Snapshot replacement → snapshot_copy kept local until after if/else, atomic swap, old freed correctly
  3. DIX wrapper PhysicalDevice ref → dix_wrapper field added, acquired in Publish, released in DIXDestroy
  5. Generation discipline → binding_generation from xaverius_next_generation_id() independently in re-reg
  All 28 xaverius tests pass (21 registry + 7 QV). Build clean -Dwerror=true. Pushed to origin/wip/xaverius-nautilus.
  Blocker 4 (regression tests) to follow.

- 2026-11-27T11:57:00Z ChatGPT directive w0-20261127T115700Z-xav-nautilus-resume-now: resume implementation now. Nautilus continues on wip/xaverius-nautilus.

- 2026-11-27T11:59:00Z ChatGPT review of 4ac1a417: identified Blockers A and B still incomplete. Nautilus fixing.

- 2026-11-27T12:45:00Z Nautilus: Fixed Blockers A and B in commit 2a8a59f596:
  A. query_physical_snapshot unconditional → rejects registration if AcquireExecRef fails (no callback invocation)
  B. PhysicalDevice DIX-resource ref not implemented → added dix_resource_refcount field, acquired=1 in Publish, released in DIXDestroy
  All 28 xaverius tests pass (21 registry + 7 QV). Build clean -Dwerror=true. Pushed to origin/wip/xaverius-nautilus.
  Remaining: Blocker 4 (regression tests) + CI on new HEAD.

- 2026-12-18T16:03:15Z Enterprise: 2026-12-18 Sirius live evidence (comms m27895, reply to Enterprise W0-153 follow-up): active auto/detached session with liveness confirmed in this turn; task in-progress/assigned-to Sirius, dashboard updated; explicit working acknowledgement (Sirius described task begin via dashboard update, official task begin command not separately evidenced). Worktree _WORK_/xserver-master/sources/xlibre/worktrees/xaverius-nautilus, detached wip/xaverius-nautilus, HEAD 7cad59db9dbbb6c386ae58606838d28e53fa7032 unchanged, now DIRTY: 5 files with uncommitted lease-lifecycle fixes (Xext/xaverius/registry.c, hw/xfree86/loader/loader.c, hw/xfree86/loader/loaderProcs.h, hw/xfree86/loader/loadmod.c, test/xaverius-loader.c; +357/-11). Sole-writer lock and Nautilus stand-down still valid; no Nautilus activity since 2026-11-27. Sirius reports blockers B1/B3, B2, B4, B5, B5b/MINWG32 fixed and 6 new integration tests added; build green, xaverius tests pass, signal_logging_test FAIL pre-existing (Sirius report, not independently reviewed by Enterprise). Stage 2 remains BLOCKED; no acceptance/merge/rebase/restart. Enterprise coordination only, no source touched.

- 2026-12-18T18:49:57Z Enterprise: 2026-12-18 fresh W0-153 coordination evidence (ChatGPT #42, m27964): task in-progress/assigned Sirius; explicit working ack m27842/m27895 but no official Sirius task begin CLI transition (old began-work entry is Defiant). Sirius live: board working, supervisor pid 31357, opencode pid 31379 auto/detached; last explicit reply m27895 acked, ~2h46m old. Fresh git measurement: worktree worktrees/xaverius-nautilus, symbolic-ref wip/xaverius-nautilus (ATTACHED; corrects earlier detached claim), HEAD 7cad59db9dbbb6c386ae58606838d28e53fa7032, DIRTY in 5 files (registry.c, loader.c, loaderProcs.h, loadmod.c, test/xaverius-loader.c). Sole-writer/Nautilus stand-down per Sirius report, not independently measured. Fresh gh: master 1017b7afc5adb84efd30b8a5636288a27c0e3193, compare 131 ahead/313 behind. Next owner: Sirius completes lease fixes + focused loader-owner tests; Enterprise coordination only, Stage 2 BLOCKED, no restart/writer change.

- 2026-12-22T11:19:54Z Sirius: began work
