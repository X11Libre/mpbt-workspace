Title: "HDR (High Dynamic Range) display support"
Category: active
Status: "**PR #4572 HEAD 51f4e89becd8862bc0ec4cbe7903ed35e9e224ce is one signed-off commit directly on master 07170684390c4adb91fdb22b2e063f1be1e4e298 (1 ahead / 0 behind, 61 paths), open/Draft/mergeable. Exact-head Build X servers run #50306429788 is complete: 29 successful jobs, 1 expected Draft skip, 0 failures; all jobs completed including input-elographics and video-apm. Ubuntu standard/Debug 49/49, no-GBM 48/48; Xvfb IRIS lifecycle, iris-color, glamor-hdr-shader TAP and strict Xephyr fail-closed checks pass. The Xvfb integration test includes real ClientStateRetained/Gone outstanding-lease teardown and injected partial WriteFdToClient failure. Hosted llvmpipe lacks DMA-BUF/native-fence support, so independent-process interop remains untested. Real GPU/EGL DMA-BUF/fence and compositor interoperability plus VKMS/hardware lifecycle coverage remain open. Capability gate closed.**"
Doc-Ref: "Discussion `X11Libre/misc#251`; external WIP fork `cepelinas9000/xserver@wip/x11hdrV2`; branch `wip/hdr-prep` **pushed to `X11Libre/xserver`** (https://github.com/X11Libre/xserver/tree/wip/hdr-prep), tracked locally in agent clone `_WORK_/xserver-master/agent/hdr-prep/xserver` (remote `cepelinas` added there for fetching his branches; extraction base was master commit `cb5f2cd67e`, Feb 17 2026, 871 commits behind current master when analyzed)"
Migrated-From: 8cf8692b9f0057ffe44e793b35bcf7329da83d3f
Slug: hdr-display-support

Praetor 2do, 2026-07-01, continued 2026-07-01/07-02: "look at his branches, what exactly he did, pull out prep pieces as
separate PRs." **What's actually in `wip/x11hdrV2`:** one giant unsplit commit ("Reworked X11 HDR", 271 files / +46.5k
lines) against a Feb-17 master base. The huge line count is misleading — **~44k of those lines are the vendored `cglm`
MIT-licensed C math library** (`glamor/hdrext/cglm/`, ~150 header files, wholesale drop-in, not a system dep) plus a
stray `.gdb_history` debug artifact that must never be carried over. The real HDR code is concentrated in
`glamor/hdrext/` (new subdir: `hdrext.c/.h`, shader sources, a draft wire-protocol doc `HDRProto.txt` mirroring Vulkan
structs over X11, `applyvulkanproperties.c`), the **modesetting** driver (`driver.c`, `drmmode_display.c`/`.h`,
`drmmode_bo.c`/`.h` — DRM connector colorspace/HDR-metadata property plumbing), deep **glamor** shader/program
refactoring (`glamor_program.c`, `glamor_render.c`, `glamor_text.c`, etc. — new colorimetry-aware shader variants per
draw op), and EDID/DDC extended-block parsing. **Extracted into `wip/hdr-prep` (2 commits, build-verified `meson setup`
+ `ninja hw/vfb/Xvfb test/tests`, unit test passes via `XLIBRE_TEST=ddc_tests`):** (1) `xfree86: ddc: parse CTA-861-G
HDR static metadata + colorimetry data blocks` — new `xf86DoInterpretHDRMetadata()` walking the EDID CTA extension's
Colorimetry (tag 5) and HDR Static Metadata (tag 6) data blocks into a new tail-appended `xf86Monitor::hdr` field, with
a dedicated unit test (`test/ddc-tests.c`) using 4 real captured hardware EDIDs (Samsung Q800T, MSI MAG321CURV, HP 27
QD, QEMU-virtual-as-negative-case) — this is exactly the "clean extended-EDID-parsing prerequisite" metux asked for back
in January (superseding/complementing the earlier #1881→#1933/#1934/#1935 DDC EDID entry-point work, which didn't cover
CTA HDR/colorimetry blocks). (2) `test: add XLIBRE_TEST env var to select which unit test suites run` — a small, fully
HDR-unrelated test-harness dev-QoL improvement found incidentally in the same commit. Both commits keep cepelinas9000
(`Tautvis <gtautvis@gmail.com>`) as `--author`, with a light typo/whitespace cleanup pass (e.g. `tf_hlf`→`tf_hlg`,
`tradinional`→`traditional`) noted in the commit body — logic untouched. **Why the rendering pipeline itself was NOT
extracted as "prep":** it's genuinely inseparable from the full feature (glamor shader/struct plumbing only makes sense
wired end-to-end), and it surfaces several real design/ABI concerns that need a praetor/upstream call, not a quiet
fixup: (a) `include/misc.h` bumps `MAXFORMATS` 8→10 with cepelinas's own comment *"XXXX breaking ABI XXXX"* — a genuine,
self-admitted ABI break (grows a fixed array inside `ScreenInfo`/related structs); (b) `dix/dispatch.c`+`dix/tables.c`
repurpose core protocol **opcode 125** (previously `ProcBadRequest`) for a "latch visual/depth for this client" hack
(`XXXProcLatchUnlatchVisual`, triggered by sending a sentinel-valued `xCreateWindowReq`-shaped packet) to work around
Vulkan WSI blindly copying the parent window's visual — bypasses the extension mechanism entirely, likely to draw strong
review pushback; (c) `include/glamor.h` bumps the minimum required OpenGL core profile from 3.1 to **4.6** with the
comment *"I didn't check which minimum version required"* — a potentially serious HW-compatibility regression if it ever
landed as-is; (d) additive-only (tail-appended, lower-risk per our ABI precedent) new fields on
`ScreenRec`/`ScrnInfoRec` (the latter correctly placed *after* the existing `reserved*` padding arrays — the one part of
the patch that shows real ABI awareness) plus `GCRec`/`PictureRec`/`ClientRec`, and a new `HDRColor` visual class
constant (`include/colormap.h`, value 6) that doesn't exist in the core X11 protocol; (e) glamor and the whole `hdrext/`
subtree gain a **new build dependency on Vulkan headers** (`#include <vulkan/vulkan.h>` in `hdrext.h`) that isn't
currently a server-side dependency anywhere. None of (a)-(e) are prep-extractable — they need to be resolved as part of
a real design pass on the feature itself. **Other prior-session findings still stand:** `wip/x11hdr`(v1)/`wip/x11hdrV2`
progression, the `__X11HDR_SDR_PARAMS` per-window property, the `VK_xlibre_layer` companion repo, the open PQ-vs-HLG /
per-window-colorspace design threads, the TimothyLottes 8-bit-passthrough objection, and the
`HaplessIdiot`-authored-posts caution — see git history of this row for the full writeup. **Next step:** praetor review
of the two `wip/hdr-prep` commits (pushed as a plain branch, not a PR, per "erstmal in Ruhe anschauen" — deliberately
not opening a PR until reviewed); separately, a praetor/cepelinas conversation on (a)-(e) above before any of the actual
pipeline work is prep-extractable. **2026-07-02: full reconstruction built, local-only, not yet pushed — branch
`wip/hdr-full`** in the same agent clone, one commit on top of `wip/hdr-prep`, reconstructing everything else from
`wip/x11hdrV2` (i.e. what his branch would look like rebased onto the two prep commits + current master) — kept as
faithful as possible, none of (a)-(e) fixed. Needed hand-adaptation for ~870 commits of drift since his Feb-17 base: the
`Xext/<ext>/` reorg (`composite/`→`Xext/composite/`, `dri3/`→`Xext/dri3/`), `dixstruct.h`/`scrnintstr.h` struct fields
re-anchored to the true tail (both structs grew new trailing members upstream since Feb — `saveSets`, an `xfixes`
block), and `glamor_egl.c`'s depth→format helper (renamed/reshaped by the unrelated DRM_FORMAT/GBM_FORMAT consolidation,
issue #2142/PR #2296) — his `bpp`-aware HDR format special-casing was ported onto the new function shape. Dropped the
stray `glamor/hdrext/tests/.gdb_history` debug artifact for good. **Build-verified clean from scratch** (`meson setup
-Dxorg=true -Dtests=false` + full `ninja`, 684/684 targets: `Xorg`, `Xnest`, `Xvfb`, `modesetting_drv.so`,
`libglamoregl.so`, `libglx.so`) — checked `libglamoregl.so`/`modesetting_drv.so`/`libglx.so` for the known
double-compile-into-two-loaded-modules hazard (see "static lib linked into two loadable modules" in `AGENTS.md`): clean,
`HDRExtensionInit` only appears in `libglamoregl.so`. `-Dtests=false` was needed because `glamor/hdrext/tests/` pulls in
`criterion`, unavailable/not installable (no root) in this sandbox — cepelinas's own unit tests are therefore **not yet
verified**, only the main build. **Found a real bug while reconstructing** (left in, not fixed, per "faithful
reproduction" — flagging instead): `drmmode_output_get_modes()` in `drmmode_display.c` has `if (mon && edid_blob->length
> 128)\n mon->flags|= ...;\n xf86DoInterpretHDRMetadata(mon);` — missing braces mean the HDR-metadata call is **not
actually guarded by the `if`**, so it runs even when `xf86InterpretEDID()` returned NULL for a malformed EDID, and
`xf86DoInterpretHDRMetadata()` dereferences unconditionally — a likely NULL-deref crash on a bad EDID. Caught by GCC's
`-Wmisleading-indentation` while building the modesetting driver.


## 2026-11-26 live-state refresh

Verified against current GitHub state:

- X11Libre/xserver master HEAD at inspection: 8f47e0e2dd7a9f2dec43acffb2cf0f80b68e5b8e.
- PR [#3216](https://github.com/X11Libre/xserver/pull/3216) is merged (2026-08-24; merge commit 2d72f9e1921a6a0f8d975845c07d7040f6fa8379). Its CTA-861-G Colorimetry (extended tag 5) and HDR Static Metadata (extended tag 6) parsing, xf86Monitor::hdr data and test/ddc-tests.c are present on master.
- xf86DoInterpretHDRMetadata() is declared and implemented, but current code search finds only its declaration, definition and calls from test/ddc-tests.c. There is no production call from the DDC or modesetting EDID path. The old placeholder comment in interpret_edid.c remains. Thus the parser is merged but not integrated into normal server operation.
- No HDR_OUTPUT_METADATA property/API implementation was found in the current X11Libre/xserver source search.
- Remote wip/hdr-prep currently points at 34ad4284c98c8eb3bf049bc762382effb194a14d; it is stale/diverged (2 commits ahead, 587 behind master) and must not be used as a current base without reconciliation.
- The prior wip/hdr-full reconstruction was recorded as local-only on 2026-07-02. No corresponding remote branch exists in X11Libre/xserver now, so it cannot be resumed from the public remote as-is.
- External PoC cepelinas9000/xserver:wip/x11hdrV2 remains at 159a6f484a2a92769787995198f38d80208ec59b (2026-03-14), a single 271-file / +46.5k-line commit against an old base. Its own commit message calls it rough and reports incomplete glamor operation coverage, dark windows and artifacts. Treat as design/source reference only, not a merge candidate.

### Confirmed blockers and design gates

1. **Client protocol:** the PoC repurposes core opcode 125 for a private visual/depth latch. Reject this approach. Design a versioned X extension with explicit capability discovery and request/reply semantics. Define whether colorimetry/transfer metadata attaches to windows, pixmaps or both, inheritance, validation, lifetime and redraw behavior.
2. **RandR/output contract:** define output colorspace selection, HDR static metadata submission, connector capability discovery, hotplug/reconfiguration and SDR fallback. The PoC itself notes its RandR switching support is missing.
3. **Compositing correctness:** the PoC only supports selected glamor operations and reports artifacts/dark windows. Define the complete rendering contract across Render/composite, copy, text, GL/Vulkan clients, and fallback paths. No partial path may silently misrender HDR/SDR content.
4. **Compatibility:** do not accept the PoC's ABI-breaking MAXFORMATS growth, undocumented OpenGL 4.6 minimum, or mandatory Vulkan-header dependency as-is. Keep the existing GL baseline and make any optional backend/build/runtime enablement explicit.
5. **EDID integration safety:** integrate the existing parser only with a non-NULL, complete EDID object. The old local-only reconstruction had a missing-braces path that could call the parser with NULL; explicitly test malformed/short EDID and no-HDR EDID cases.
6. **Validation:** retain the existing captured-EDID tests; add DDC/modesetting integration tests, RandR property/protocol tests, rendering tests for all supported glamor paths, and SDR regression tests. Build both with the feature disabled and enabled.

### Recommended next sequence

- First write/agree a compact normative HDR design: client metadata model, output/RandR contract, color pipeline, fallback/compatibility and security/lifetime rules.
- Then extract only the safe EDID runtime integration as a separate small change, with malformed-EDID tests and no display behavior change.
- Implement output/RandR capability and metadata plumbing next, behind an explicit feature gate.
- Implement the glamor color pipeline end-to-end only after the protocol and output semantics are stable. Do not revive the full PoC as one giant patch.
- Reconstruct the old local-only wip/hdr-full only if its actual patch/commit can be recovered; otherwise use the external PoC plus the old analysis as references and build a fresh branch from current master.


### Design references and unresolved protocol decisions (refreshed 2026-11-26)

Relevant prior design discussion:
- X11Libre organization discussion #251 (Color Management & HDR): https://github.com/orgs/X11Libre/discussions/251
- X11Libre issue #250: https://github.com/X11Libre/misc/issues/250
- Historical X.Org DeepColor extension RFC: https://groups.google.com/g/xorg-devel/c/JmhOVTpZcs8
- Wayland color-management protocol concepts: https://wayland.freedesktop.org/docs/book/Color.html
- Linux DRM/KMS color and HDR output properties: https://docs.kernel.org/gpu/drm-kms.html

Do not simply copy Wayland code or the old DeepColor proposal. Reuse concepts where useful while keeping XLibre's protocol and implementation independent. The historical DeepColor discussion is useful because it explicitly considered API-agnostic drawable metadata and compositor capability discovery; later discussion raised compatibility concerns with adding a new core visual class.

Before implementation, resolve these questions explicitly:
- Pixel representation: is the first supported target packed 10-bpc RGB within the existing 32-bit pixel model, or is FP16 RGBA a required first-class format? Do not conflate bit depth with colorimetry or HDR transfer functions.
- Metadata scope: static image description attached to a window/pixmap versus dynamic/content metadata associated with a presented frame. A single mutable window property is not automatically sufficient for all content.
- Transfer functions: define PQ and HLG support, their reference/peak luminance semantics, and SDR/scRGB conversion. The prior discussion contains competing preferences; no default is approved yet.
- Mixed-client composition: specify how SDR, wide-gamut SDR and HDR surfaces are converted into a common blending space and how the composed output metadata is selected.
- Output policy: define RandR output colorspace and bit-depth selection separately from the KMS HDR_OUTPUT_METADATA blob, which describes the final composed output. The kernel KMS documentation assigns userspace responsibility for blending/tone-mapping mixed layers and supplying final metadata.
- Legacy path: preserve existing 8-bit direct/low-overhead presentation when no color conversion is requested. HDR must not silently force every client through a compositor or Vulkan layer.
- Hardware acceleration: use DRM color-pipeline/overlay capabilities opportunistically, but retain a correct shader/software composition fallback; do not make optional hardware planes a correctness prerequisite.

Suggested first milestone is deliberately narrow: integrate EDID capability discovery into the live output path and expose read-only capabilities, without enabling HDR signaling or changing rendering. This provides a safe, testable base before any client protocol or output-mode switching is added.


### Proposed implementation baseline (discussion draft; not normative yet)

Keep source-image description and output signaling separate:

- **Source image description:** immutable, versioned description of primaries, white point, transfer function, reference white and luminance range. Associate it with a drawable/window for static content semantics. If dynamic metadata is needed, attach it to a frame/presentation transaction rather than racing mutable window properties.
- **Output description:** separate per-output capabilities and selected output mode/colorspace/bit depth. Read sink capabilities from EDID; select an output encoding only when the sink and DRM driver support it.
- **Composition:** convert source content into a common linear-light working space before blending. Tone-map mixed SDR/HDR or mismatched peak luminance deliberately; then encode the final composed frame for the output. Do not blend PQ/HLG encoded samples directly.
- **KMS handoff:** modesetting submits the final composed frame's metadata through the DRM connector HDR_OUTPUT_METADATA blob and sets supported Colorspace/max_bpc properties. Do not copy the monitor's EDID static metadata blob straight to HDR_OUTPUT_METADATA: one describes sink capability, the other describes the outgoing composed frame.
- **Compatibility:** preserve the current 8-bit direct path when no color transform is required. Avoid mandatory Vulkan, a forced external compositor, a new core visual class, or a global GL 4.6 minimum.

Recommended format strategy (requires owner approval): start with existing packed 10:10:10:2 / 30-bit TrueColor-compatible output where supported; use floating-point intermediate buffers internally when available. Treat client-visible FP16 RGBA as a later capability, not a prerequisite for first HDR10 output. PQ is a practical first transfer-function target because of display support; define HLG semantics in the model rather than silently treating it as PQ.

Suggested milestones:

0. Read-only EDID capability integration and diagnostics; no modeset or rendering behavior changes.
1. Explicit experimental output mode behind a runtime option; negotiate DRM Colorspace/max_bpc and HDR_OUTPUT_METADATA, with safe disable/rollback and SDR fallback.
2. Versioned client color-description API and mixed SDR/HDR source conversion; no core protocol opcode reuse.
3. Complete glamor path coverage, dynamic metadata where needed, advanced formats and optional hardware color-pipeline/plane offload.

Each milestone needs tests for no-HDR EDID, malformed/short EDID, unsupported KMS properties, hotplug, SDR-only clients, mixed SDR/HDR, and unchanged legacy 8-bit pass-through.


## 2026-11-26 — dedicated HDR session owner decisions

The owner approved these design directions; see `metux/wormhole-0:master/X11LIBRE_HDR_COLOR_MANAGEMENT_SPEC.md` sections 24–25 for the detailed rationale and remaining open items:

- Common compositor working space: linear BT.2020 / D65, output-independent, neutral RGB 1.0 = 203 cd/m².
- Negotiated compositor handoff: RGBA FP16, linear premultiplied alpha; capability negotiation and a valid fallback remain mandatory.
- Unmanaged legacy windows: implicit sRGB/D65 source profile. In the HDR color-managed composition path, the session-wide configurable `LegacySDRReferenceWhite` defaults to 203 cd/m² so SDR graphics white is anchored to HDR reference white. 80 or 100 cd/m² remain user/session-configurable alternatives.
- The legacy reference-white setting is never per-output; explicit Color Descriptions override it.
- Exact configuration interface/range, HLG absolute-luminance assumptions, non-finite FP policy and wire ABI remain open. Chromatic adaptation is owner-decided in section 26. No Xserver implementation is authorized by these design decisions.

The earlier suggested format strategy in this tracker predates owner approval of the negotiated FP16 compositor handoff and should be read as historical discussion, not as the current owner-approved direction.


### 2026-11-26 — chromatic adaptation decisions approved

Owner approval received for all three v1 decisions:
- Fixed ICC linear Bradford for relative-colorimetric RGB sources whose white point differs from D65.
- Full adaptation only; no partial-adaptation control or per-window/per-output CAT selector.
- Explicit, versioned distinction between relative-colorimetric RGB and absolute-colorimetric XYZ / already-adapted PCS semantics, preventing double adaptation.

The approved source pipeline and validation requirements are recorded in spec section 26 and durable decision `metux/wormhole-0/decisions/2026-11-26--hdr-linear-bradford-and-source-semantics.md`. The spec and project context now mark these decisions as approved.
<<<<<<< HEAD

Remaining design work: validation tolerances and canonical white-point precision, HLG luminance semantics, and non-finite FP16 handling. Owner has approved parametric Color Descriptions only in v1; arbitrary ICC profiles/CMM integration are deferred. No Xserver implementation changed and no wire ABI is frozen.


### 2026-11-26 — v1 Color Description scope and no-compositor output proposal

**Owner-approved scope:** v1 supports parametric Color Descriptions only (primaries, white point, transfer function, luminance/reference-white semantics and relative/absolute interpretation). Arbitrary ICC profile ingestion and general-purpose CMM integration are deferred beyond v1. Specification section 26.6 records the decision.

**New design proposal (not yet approved):** when no compositor is active, convert the final desktop image independently per output, preferably through per-CRTC DRM/KMS color-pipeline blocks; otherwise use output-specific GPU scanout buffers, with a safe SDR fallback. This must remain separate from per-window conversion into the common compositor working space. Multi-output behavior, source-semantic limitations, Present/direct-scanout and overlay/cursor/video-plane handling need investigation. See specification section 27.

### 2026-11-26 — modesetting audit and NVIDIA compatibility gate

X11Libre/xserver master was refreshed at `bb06f6ddca766c41c81494ae228c11e53df59590`. The current modesetting DDX has CRTC `GAMMA_LUT`, `GAMMA_LUT_SIZE` and `CTM` handling, but no `DEGAMMA_LUT` in its CRTC property model. Its 1D RGB gamma LUT is enabled only when the kernel reports a usable size (default policy up to 4096 entries, overridable with `UseGammaLUT`); otherwise it uses the legacy DRM CRTC gamma call. CTM is separate 3x3 state. This is not a full HDR pipeline.

Present checks format/modifier support across all active CRTCs before flipping; hardware cursor programming is separate, and sprite/overlay visibility affects flip eligibility. Shared screen-pixmap and per-CRTC scanout behavior still needs deeper multi-output/PRIME/clone testing.

**Owner requirement:** proprietary NVIDIA Xorg driver must not be broken; it does not have to support HDR. Keep HDR opt-in and runtime capability-gated, preserve legacy SDR/X11 behavior when unsupported, avoid mandatory new driver callbacks or unreviewed public driver ABI changes, and keep DRM/GBM/Vulkan requirements out of generic DIX/core. Do not raise the global OpenGL baseline. Legacy Composite/Damage/Present/DRI3/RandR gamma and scanout semantics must remain unchanged unless the new contract is negotiated.

The proprietary NVIDIA DDX is external to X11Libre/xserver and was not inspected/tested. Treat it as a required compatibility test target, not as verified. Detailed findings/test gates are in spec section 28; durable decision: `metux/wormhole-0/decisions/2026-11-26--hdr-driver-compatibility-and-nvidia.md`. No Xserver code changed; no implementation authorized.


Additional multi-CRTC finding: modesetting's ordinary screen pixmap uses a shared front buffer; each CRTC has its own scanout origin, and PRIME can select per-CRTC scanout pixmaps. KMS gamma-LUT/CTM state is CRTC-scoped, so cloned connectors on one CRTC share it; independent connector transforms cannot be assumed. Hardware cursor operations are separate. Present requires candidate format/modifier support across every active CRTC. Do not make FP16 the mandatory screen-pixmap format. See spec section 28.7.


### 2026-11-26 — ScreenRec private operations / NVIDIA ABI audit

Owner preference: add future HDR screen/backend operations through DIX private state, not by extending ScreenRec. Use a core-owned key of the existing PRIVATE_SCREEN type and a core-owned private record with a copied, versioned optional ops table. `ScreenRec.devPrivate` is the legacy single DDX pointer and must not be overwritten; `devPrivates` is the DIX-managed key store. Do not add a DevPrivateType / change PRIVATE_LAST because `screenSpecificPrivates[PRIVATE_LAST]` is embedded in ScreenRec and affects its layout. `dixRegisterPrivateKey()` handles existing regular and GPU screens via `fixupScreens()`.

NVIDIA compatibility is particularly sensitive: CONFIG_LEGACY_NVIDIA_PADDING adds `reserved_for_nvidia_470_and_390` at a fixed ScreenRec position; Meson option `legacy_nvidia_padding` controls it; Video ABI is 28.1 with padding vs 28.0 without; LoaderGetABIVersion reports NVIDIA ABI 25.2 under the compatibility configuration. `dix/pixmap.c` initializes the field NULL. Preserve the padding, field position, initialization and loader logic. `legacy_nvidia_340x` is a separate old-entrypoint option. Proprietary NVIDIA need not implement HDR; no registration must mean legacy SDR operation.

See spec section 29 and durable decision `metux/wormhole-0/decisions/2026-11-26--hdr-screen-private-ops-and-nvidia-abi.md`. Source base `X11Libre/xserver:master` at `3132e4b7997b525d046e727c1db6656d14b5bc20`. No source code changed; no implementation authorized.


## 2026-11-26 — Core / DDX / Glamor interface design

Xserver `master` was rechecked at `3132e4b7997b525d046e727c1db6656d14b5bc20`. Glamor uses its own `PRIVATE_SCREEN` state and X-depth-derived pixmap/FBO formats; its current DRI3 export is tied to `PixmapPtr`. Desktop GL 2.1 / GLES 2.0 remain the current initialization baselines, so FP16 FBO renderability and shader precision require runtime probes.

A design proposal was added to `metux/wormhole-0:master/X11LIBRE_HDR_COLOR_MANAGEMENT_SPEC.md`, section 30 (commit `e845da71c89f60ddf10526bb3065594ce6753427`), and summarized in `X11LIBRE_HDR_PROJECT_CONTEXT.md` (commit `5e47282ff3cac80dc416c451b77d76c12f3b3156`).

Key direction:
- DIX/core owns policy, per-window source/transformed generations and negotiation.
- A core-owned optional versioned per-screen provider is attached through existing `PRIVATE_SCREEN` state; no ScreenRec/DevPrivateType changes.
- The first in-tree provider may be modesetting only and delegates GPU transformation to Glamor.
- Glamor uses a separate opaque FP16 color-buffer object, not a fake X pixmap depth.
- Buffer transport and synchronization are backend capabilities; DRI3 is not the color semantics API.
- Runtime-probe FP16 FBO, shader precision, import/export, dimensions and end-to-end synchronization without raising the GL baseline.
- Legacy Composite/SDR behavior remains unchanged unless the versioned handoff is explicitly negotiated. NVIDIA need not register or support HDR.
- No Xserver code changed; implementation remains unauthorized. Exact provider API, transport/wire contract, source-path coverage, tiling and failure transitions remain open.


Follow-up source audit of modesetting `driver.c` at Xserver HEAD `3132e4b7997b525d046e727c1db6656d14b5bc20`:
- modesetting loads the Glamor EGL module dynamically with `xf86LoadSubModule()` and resolves symbols with `LoaderSymbolFromModule()`; per-screen function pointers are stored in `modesettingRec`.
- HDR helpers must be optional symbols, resolved separately. Existing `glamor_gbm` is not proof of FP16 renderability/export or compositor synchronization.
- The provider must quiesce/unregister in the early modesetting `CloseScreen()` path before BO/GBM teardown and before the wrapped Glamor close chain; no callbacks may survive `FreeScreen()`.
- Missing helper symbols or failed feature probes mean HDR unavailable, not DDX initialization failure.

Detailed lifecycle constraints are in spec section 30.9, follow-up commit `02770890c38c71304c04330e7cf08f79478af6c6`. No Xserver source changes.


Owner clarification: modesetting DDX and Glamor module are always built and deployed together from the same codebase. Therefore their internal HDR helper interface is a same-build interface, not an independently versioned optional module ABI. Required helper symbols can be resolved as part of the paired module contract; missing symbols mean a broken/mismatched installation, not normal runtime HDR unavailability. No optional-symbol compatibility shim is needed. Runtime HDR remains optional per screen based on FP16/shader/export/synchronization probes. Generic core remains Glamor-independent; NVIDIA remains legacy SDR unless it separately implements a provider. Specification update: `metux/wormhole-0` commit `49303af27f6e059caebfce1c36da15769a1f963b`; project-context update commit `c62da5fae17b59e2e9ee8143318fe3d580343fbc`.


Follow-up design review (Xserver master `3132e4b7997b525d046e727c1db6656d14b5bc20`): Glamor's EGL private state owns the EGL context and GBM device; modesetting borrows that same GBM device via `glamor_egl_get_gbm_device()`. Glamor already has DMA-BUF export paths and `glamor_egl_flush_fence_fd()` for producer native-fence export. Recommended split: core tracks logical generations only; modesetting owns the optional per-screen provider/orchestration; Glamor owns opaque FP16 physical buffers (GBM BO/EGLImage/texture/FBO), export and fence import/wait; the negotiated Composite extension transports FDs and compositor release. Do not duplicate GBM allocation in modesetting, require scanout usage for compositor-only buffers, or treat existing DRI3 syncobj support as proof of the new sync contract. Descriptor must include FourCC/modifier/dimensions/per-plane FD/stride/offset. Exact FP16 DRM format and both fence directions remain to be tested. Spec section 30.10 committed as `5cb70e943dd77d791e96162d85dc8b1dd1b0a1be`; project context commit `b53f89914a526bdcc91dc2184a5ef5dd650d7b69`. No Xserver source changes or implementation authorization.


FP16 DMA-BUF format candidate: `DRM_FORMAT_ABGR16161616F` (little-endian A:B:G:R 16-bit float components, yielding R/G/B/A component order in memory) is a candidate for the agreed RGBA FP16 handoff. It is not yet fixed: GL renderability, GBM allocation/modifier support, export, compositor import and alpha/channel interpretation must be verified; big-endian and alternative formats remain open. Spec commit `1e7ce056f3277694bd1c2841c048467641e893e9`; context commit `a128a086cdee0c014b40a4994824c029496c75aa`.


Buffer-generation / synchronization follow-up: Specification section 30.11 now separates immutable logical content generations from reusable physical Glamor allocations. A published buffer remains leased until the compositor returns exactly one generation-correlated release fence; Glamor imports it and queues a GPU wait in the same serialized context before reuse. No reuse on timeout, disconnect, missing release, stale/duplicate release or fence-import failure; quarantine/orphan instead. Bounded pools and Damage coalescing avoid blocking the Xserver event loop. V1 proposal uses fresh full-window destinations and defers partial updates/copy-forward. Provider API must distinguish release-fence ordering, pool reuse, terminal destruction and provider quiesce. Detailed lifecycle review used Xserver master `f6df545643f02d04d06ac08f7c81f4da05f7c4cc`; final cross-check refreshed current master to `ee4791f92516141a45b9014aaab7d0eff6afdd3a` and confirmed the relevant Glamor fence helper and modesetting integration unchanged; another refresh to Xserver master `31f845bec4425e1b2048c7763497d752dfe05352` confirmed the same; a further Xserver master refresh to `514357ad2bdb06689f615f87936d60d13cb9a653` again found those integration points unchanged. Spec commit `cb454408f839cd91db312d97ebcf2214e74f98c5`; context commit `0954bbfc05fdfcded0563c47aee0d667a4a707f4`. No Xserver source changes or implementation authorization.


### 2026-11-26 — Composite handoff / provider API follow-up

Xserver master source rechecked at d96a26a11ca6ddc53050f4a96dd0becee9858077. CompositeNameWindowPixmap retains the exact current PixmapPtr; its NameWindowPixmap hook does not replace the named resource. DRI3 provides a useful local Xtrans FD-passing pattern (SetReqFds/ReadFdFromClient and WriteFdToClient) but rejects non-local clients and imports buffers as ordinary pixmaps. It must not become the HDR color contract or a mandatory generic-core dependency.

Spec section 30.12 now proposes a separate versioned extension with BufferReady (no FDs), AcquireBuffer reply (DMA-BUF plane FDs plus producer fence), and ReleaseBuffer request (generation-correlated release fence or explicit NO_USE). The internal provider API is split into async transform submit/collect, export, release-fence import/queue-wait, pool reuse, destruction and quiesce. This is still a design proposal; extension naming, wire layout, compositor authority, XCB FD support, security and failure semantics remain open.

No Xserver code changed; implementation remains unauthorized.

### 2026-11-26 — XCB FD transport verification

X11Libre/mirror.fdo.libxcb master `aa7f3256060451ad65a38feeccf792f44181a4e0`: generated bindings mark FD-bearing replies with `XCB_REQUEST_REPLY_FDS`; libxcb reads the FD count from reply `pad0`, appends descriptors after the reply payload and exposes them through generated `*_reply_fds()` accessors. Request-side `<fd>` fields generate `xcb_send_request_with_fds()`. Received FDs are caller-owned and must be closed before freeing the reply. FD passing is conditional on `HAVE_SENDMSG`; current `XCB_MAX_PASS_FD` is 16 (implementation detail, not wire ABI).

Spec section 30.13 proposes a v1 cap of four DMA-BUF object FDs plus one producer fence, and one release fence or zero for NO_USE. Protocol XML and generated bindings are required; raw XCB requests without the reply-FD flag are unsafe. Client-side FD support is a build prerequisite, not something the server can infer from its own capability query.

Concrete XML schema, runtime transport matrix and compositor interoperability remain open. No Xserver code changes.

### 2026-11-26 — Composite redirect ownership audit

Xserver master `9f1d28b59b6af78033b7f0d0c170935308de046f`: Composite ownership is per-window. Only one manual redirect client is allowed per window; automatic redirect registrations can coexist. `CompositeRedirectSubwindows` creates per-child registrations and tracks future children through a parent resource.

Spec section 30.14 proposes an exclusive HDR compositor claim per screen plus a per-window check that the same client owns manual Composite redirection. Automatic redirection is excluded from v1. PanoramiX/Xinerama mapping and Composite-private helper lifecycle remain open. No Xserver code changes.

### 2026-11-26 — PanoramiX/Xinerama scope

Xserver master `9f1d28b59b6af78033b7f0d0c170935308de046f`: Composite redirects fan out across underlying screens when the PanoramiX path is active; CompositeNameWindowPixmap returns a PanoramiXRes containing one physical pixmap per screen. This differs from RandR multi-output on one ScreenRec.

Spec section 30.15 proposes v1 to support normal ScreenRec/RandR and explicitly report unsupported handoff while Composite PanoramiX/Xinerama is active. Existing Composite fallback remains unchanged. Future aggregate multi-screen generation/lease bundle is open.

### 2026-11-26 — Provisional v1 protocol matrix

Spec section 30.16 drafts the request/reply/event matrix: QueryVersion, QueryCapabilities, AcquireCompositor, ReleaseCompositor, SubscribeWindow, UnsubscribeWindow, AcquireBuffer, ReleaseBuffer; events BufferReady, BufferInvalidated and StreamError. Frame races use explicit extension statuses; X errors remain for malformed IDs/values, access and allocation. The matrix is not a wire ABI; XML schema, field widths, opcodes and generated binding tests remain open.

### 2026-11-26 — XCB protocol-schema mapping

HDR spec section 30.17 now maps the provisional handoff to xcb-proto conventions verified against `gitlab-freedesktop-mirrors/xcbproto:master` (`c70aba5cc6ae87757111dac737fc814b3605f0d4`) and DRI3 XML. It proposes a client-owned CMCONTEXT resource, per-screen epoch, counted FD lists, first-byte reply `nfd`, and XGE for generation-correlated notifications. FD-less transports remain explicitly unsupported. Exact XML/layout, Xtrans validation and generated binding/runtime tests remain open. No implementation or tests were run.

### 2026-11-26 — Xtrans FD transport audit

HDR spec section 30.18 records a critical new blocker from current Xserver master `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`: Xtrans FD passing is available only on `local`/`unix` domain sockets; TCP/INET/INET6 explicitly reject FD operations. `SetReqFds()` manages only the remaining expected count; it does not expose the actual per-request ancillary FD count (see the correction below). More importantly, `appendFd()` can fail allocation while `_XSERVTransSocketSendFd()` still returns success; `WriteFdToClient()` can therefore falsely indicate a queued FD. Reliable handoff requires an Xtrans API fix with failure/ownership semantics and transport tests. No code/tests changed.

### 2026-11-26 — Correction: request-scoped ancillary FD accounting

HDR spec section 30.19 corrects the strict-count detail: `ClientRec.req_fds` is only the remaining expected FD counter, not the actual received count. Xtrans currently queues ancillary FDs connection-wide without request-boundary association. Extension-level checking alone cannot reject excess FDs safely. Reliable handoff requires Xtrans to associate ancillary descriptors with exact X request byte boundaries, expose and validate actual per-request counts, reject extras, and propagate both receive- and send-side queue allocation failures. No code/tests changed.

### 2026-11-26 — FD marker offsets / output ordering

HDR spec section 30.20 adds the detailed Xtrans/libxcb framing review. Linux `unix(7)` documents SCM_RIGHTS as a SOCK_STREAM barrier, allowing Xtrans to record the FD marker at `stream_read_offset + recvmsg_bytes - 1` when the client attaches FDs to the first byte of an X request. The server parser must correlate absolute marker offsets with request boundaries because `ReadRequestFromClient()` reads ahead and retains pipelined bytes. The current receive path ignores `MSG_CTRUNC` and does not propagate FD-queue allocation failures.

A second issue was found on both output paths: Xserver `WriteFdToClient()` binds FDs to the next transport write, which may begin with earlier buffered output; libxcb `send_fds()` queues FDs without flushing `out.queue`, and a later `sendmsg()` may start with earlier requests. Require byte-offset/reply-segment-aware FD ordering and regression tests before using the existing helpers for HDR. Linux AF_UNIX is the initial candidate transport; other platforms need verification. No code/XML/tests changed.

### 2026-11-26 — Proposed transport/API contract

HDR spec section 30.21 now proposes an internal transport contract and ordered implementation sequence. Receive-side Xtrans returns FD groups with absolute marker offsets and rejects malformed/truncated ancillary data; DIX validates each marker against the exact first byte and declared FD count of one request. Server output binds FD groups to exact reply byte offsets/segments rather than the next transport write. libxcb must drain preceding buffered requests and atomically stage the FD group with its request. Keep helpers private/additive, preserve legacy DRI3/NVIDIA ABI, and fail closed to SDR. No implementation or tests run.

## 2026-11-26 — SCM_RIGHTS regression PRs and framing correction

- Xserver master remains `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`.
- PR [#4230](https://github.com/X11Libre/xserver/pull/4230) adds Linux AF_UNIX framing tests. Its first CI run failed because `test/tests.h` declared `xtrans_fd_test()` twice. Removed the duplicate in commit `6d8ee1bcdf6a261c84690a2a485fdec2be048d84`; exact-head workflow run `45874014274` was pending at the latest refresh, so CI is not yet green.
- PR [#4231](https://github.com/X11Libre/xserver/pull/4231) rejects `MSG_CTRUNC` and closes the FDs delivered in the truncated control buffer. Its build jobs were green except Solaris still running; `Check Signed-Off-By` failed with GitHub `Resource not accessible by integration`. Treat that as a permission/infrastructure failure, not as a verified sign-off failure. PR remains Draft/open.
- The #4230 socketpair test demonstrates `recvmsg()` returning ordinary bytes before an FD-bearing `sendmsg()` together with the entire FD-bearing payload. This disproves the section 30.20 marker formula `read_offset + nbytes - 1`. The HDR design draft now has section 30.22 explicitly superseding that formula; no replacement request-boundary association strategy is approved.
- Further source review confirms `appendFd()` still silently drops descriptors on allocation failure, while receive/send callers ignore the failure. This can leave a partial receive queue or report a send as successful. It is not fixed by #4231 and needs its own scoped regression-tested follow-up.
- No HDR wire protocol/XML or rendering implementation has been started.

### 2026-11-26 — DRI3 FD-passing compatibility review

Owner pointed out that DRI has used FD passing successfully for years. Audited Xserver master d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89: DRI3 uses the established connection-wide FIFO. Xtrans appends descriptors received through recvmsg(); DRI3 declares expected counts via SetReqFds(N) and consumes descriptors in order via ReadFdFromClient(). Replies queue FDs via WriteFdToClient() immediately before X_SEND_REPLY_SIMPLE(), and Xtrans attaches them to the next socket write.

Conclusion: lack of exact byte offsets in a batched recvmsg() does not itself break the established DRI3 flow. HDR should preserve the FIFO contract and should not require byte-offset tracking or a replacement transport API without a demonstrated need. Section 30.23 of the HDR spec records this corrected direction.

Remaining hardening: SetReqFds() logs mismatches but overwrites the expected counter; appendFd() can fail allocation while callers still report success; receive queue has no group boundaries; test output ordering when an earlier write remains buffered after EAGAIN before a later FD-bearing reply. Plan is additive compatibility-preserving fixes and focused tests, not replacing the DRI3 path. No Xserver implementation/XML changed.


## 2026-11-26 — Xtrans FD queue allocation failure follow-up

Draft Xserver PR [#4232](https://github.com/X11Libre/xserver/pull/4232), branch `fix/xtrans-fd-queue-allocation-failure`, head `401caa60a35ccb18ce7072528b34b754f7d6d031`:

- `appendFd()` propagates `ENOMEM` and does not close the caller's FD on failed queueing; send path propagates the failure.
- Receive-side append failure closes all descriptors in the failed/remaining ancillary group and the already queued receive FIFO, then returns an error.
- Added Linux tests through actual Xtrans local transport APIs with linker-wrapped `malloc()` failure injection.
- Initial workflow 45881893934 failed compilation because `__wrap_malloc` lacked a prior prototype under `-Wmissing-prototypes`; added the prototype in commit `f8d278e9711f3a3750d802cb5e5a7855ae514d9f`. A fresh exact-head run had not appeared at last check. No local build/test claimed; draft pending fresh CI and review.
- Shares `os/Xtranssock.c` with PR #4231, so coordinate rebase/merge ordering.


## 2026-11-26 — Signed-Off-By workflow permission follow-up

- Diagnosed `Resource not accessible by integration` in the sign-off action: action logs enumerate commits, then fail while trying to post a comment for unsigned commits. The action source uses the Pull Requests API and `issues.createComment()`.
- Draft Xserver PR [#4233](https://github.com/X11Libre/xserver/pull/4233), branch `ci/fix-signoff-action-permissions`, adds narrowly scoped `pull-requests: write` to the sign-off job only.
- Workflow run 45882365691 queued at last check. The PR itself is unsigned; expected action behavior after permission fix is to report DCO, not silently pass.
- #4230–#4232 must be rerun after #4233 and all commits must carry valid Signed-off-by trailers before merge.


## 2026-11-26 — DCO sign-off and replacement PRs

Owner explicitly authorized DCO sign-off in their name. Verified existing Xserver signed commits and used:

`Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>`

To avoid rewriting existing branches/force-pushing, created one-commit replacements with identical Git trees and the same master parent:

- #4230 → [#4234](https://github.com/X11Libre/xserver/pull/4234), head `ec8356ff43d5f5674983238bbb7cb7d62ff71a9a`
- #4231 → [#4235](https://github.com/X11Libre/xserver/pull/4235), head `6499dc22620a0378c76a083a7c0afa028060eead`
- #4232 → [#4236](https://github.com/X11Libre/xserver/pull/4236), head `e73f28888e3c6070ed6d208af5bd3eb557f29ae9`
- #4233 → [#4237](https://github.com/X11Libre/xserver/pull/4237), head `d9bdcdd8a505dfc7586ed057993211232dc070c7`

Each replacement has exactly one commit, API-verified author/committer `Enrico Weigelt <info@metux.net>`, and the DCO trailer. CI was queued on all exact heads. Original PRs remain open until replacement CI and DCO checks pass. No local build/test claimed.


### 2026-11-26 — Xtrans PR branch consolidation and Alpine linker fix

- Per owner instruction, consolidated the signed-off work on the original PRs #4230–#4233; no replacement PRs remain active. Each original branch is now a single commit based on Xserver master `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89` and carries the authorized DCO trailer.
- Current heads / exact-head CI runs:
  - #4230 `8aaa71ad6d424e987ab5880fd97c6fd86b30f2f6` / `45888660431` queued.
  - #4231 `dfe2e77d4c832ac00820fd2f231b85c024d0eede` / `45888664565` queued.
  - #4232 `c50bd2aa6b4f12f9fd153613f78a5b037c7cbac9` / `45888560671` queued.
  - #4233 `2c65e302c47d6edddb8296cd1321e7354f1f851a` / `45888669984` queued.
- Closed #4234–#4237 as superseded, not merged. The original PRs #4230–#4233 remain open.
- Fixed the Alpine/musl link failure seen on the prior #4236 exact head by marking the malloc wrapper default-visible. Previous failure was: hidden `__wrap_malloc` referenced by DSO. The fix is pending exact-head CI; do not claim validated yet.
- The Signed-Off-By job passed on former replacement #4234 run `45883291726`. Current original PR exact-head runs are queued.
- No Xserver local build/test was run; no PR merged. Continue to inspect full CI matrices and review all diffs before recommending merge.


### 2026-11-26 — Deep review, live MSG_CTRUNC test, and stacked PR ordering

- Exact-head CI for #4230 (`45888660431`) and #4233 (`45888669984`) completed with 18 successful jobs, 7 workflow-skipped jobs, and no failures. Their DCO checks passed. #4230's Ubuntu `xserver:unit` passed. Previous exact heads of #4231 (`45888664565`) and #4232 (`45888560671`) also had 18 successful / 7 skipped jobs, including Alpine and DCO, but those heads have since been extended.
- Added live Xtrans MSG_CTRUNC regression to #4231. It sends 129 FDs through a real local Xtrans connection against the 128-FD receive control buffer, expects `EMSGSIZE`, and checks that no received FD remains open. Current head `d515dc6959b28fa2f2c25c8259c48e80bfc54a79`; exact-head run `45904081384` is in progress, with DCO already successful.
- Moved #4232's allocation-test registration/prototype after `xkb_test` to avoid same-gap conflicts with #4230. #4231 registers its test after `ddc_tests`; #4230 remains after `xfree86_test`. Meson source insertions also have distinct anchors.
- Stacked #4232 on #4231: base branch `fix/xtrans-reject-truncated-fd-groups` at `d515dc6...`; current head `f3c106b9960d20cbe31ef4c854e0f5b9d6f47ca7`. The #4232 diff now contains only the allocation-failure delta. Exact-head run `45904354611` is pending.
- #4230 current head `8aaa71ad6d424e987ab5880fd97c6fd86b30f2f6`; #4233 current head `2c65e302c47d6edddb8296cd1321e7354f1f851a`. All remain open/draft; no merge.
- Note seven skipped jobs are Arch, macOS, Cygwin, image/dependency and release jobs: report only that all executed jobs are green, not that every possible platform was exercised. GitHub API `verification=false/unsigned` means no GPG signature; it is separate from the DCO trailer, which the check action recognizes.

### Follow-up — FreeBSD portability fix (2026-11-26)

- Run 45904081384 for #4231 failed on FreeBSD while compiling test/xtrans-fd-trunc.c: NULL was undeclared because stddef.h was inside the Linux-only guard. Moved stddef.h to the unconditional includes.
- Current #4231 head: 60a22b75864952817bd1589deac81571574ce5a7; exact-head run 45904923410 pending.
- Rebased stacked #4232 onto that corrected #4231 head. Current #4232 head: b8febd859ebffb83e5a1964d411eaafb92bf008b; exact-head run 45904977771 pending.
- Earlier heads are superseded. No PR merged; do not treat prior green runs as current-head validation.

### Follow-up — allocation-test portability and pending CI

- Moved stddef.h in test/xtrans-fd-alloc.c outside LDWRAP_TESTS, because its NULL sentinel is unconditional even when linker-wrap tests are disabled.
- Current #4232 head: e82644d98e58ade396950172ddbd341463ac6f16; parent #4231 current head 60a22b75864952817bd1589deac81571574ce5a7; CI run 45905193967 pending.
- #4231 current head remains 60a22b75864952817bd1589deac81571574ce5a7; CI run 45904923410 pending.
- Earlier #4232 head b8febd... is superseded. No PR merged.

### Stacking cleanup — #4232 allocation-only diff

- Made test/xtrans-fd-trunc.c byte-identical between #4231 base and #4232 head; the #4232 patch now lists exactly five allocation-only files.
- Current #4232 head 2429f7f00860501602a86452f59b037895a0c925, parent #4231 head 60a22b75864952817bd1589deac81571574ce5a7; run 45905471008 pending.
- #4231 head 60a22b75864952817bd1589deac81571574ce5a7; run 45904923410 pending.
- No merges. After #4231 merges, rebase/retarget #4232 to updated master and rerun CI.


## 2026-11-27 — Current HDR transport refresh

This refresh supersedes the older marker-offset proposal in the 2026-11-26 notes. The normative correction is in wormhole-0 master section 30.22; the current request-bounded candidate is in section 30.27. Do not use the former formula based on recvmsg() byte count.

### Receive-side candidate

A standalone Linux AF_UNIX/SOCK_STREAM experiment and the registered Xserver regression in PR #4230 show that a receiver positioned at an X request boundary can read only the current header (including a partial header) and receive the FD group with the first header read. Later header/body reads do not receive that group. Candidate HDR-only strategy: after a compositor-acquisition round-trip barrier, disable request read-ahead for negotiated HDR clients, expose per-read FD counts from Xtrans, parse the request length including BIG-REQUESTS, then read exactly the remaining request body. Validate the declared FD count against the group received during the header read; reject FDs arriving during body reads. Keep the existing FIFO ownership/consumption model and leave legacy DRI3 input behavior unchanged. This is not implemented in the Xserver parser or libxcb and is not an approved wire ABI.

### Output-side blocker

The output path remains unresolved. WriteFdToClient queues FDs for the next transport write; FlushClient may begin with earlier buffered bytes after EAGAIN, so a later FD-bearing reply could attach to an older event/reply. Candidate HDR-only mitigation: flush all prior output before queueing an FD group, ensure reply-buffer capacity before queueing, then queue the group and write the reply; if prior output remains pending after EAGAIN, return a retryable BUSY/WOULD_BLOCK result without queueing the FD. This needs a dedicated DIX-level backpressure regression and proof that partial writes preserve the reply/FD association. Do not change the legacy DRI3 WriteFdToClient path until that test exists.

### Current Xserver transport PRs

- [#4230](https://github.com/X11Libre/xserver/pull/4230) head 4fb7f5e73eb9944797ab9b9e5ae50d6a2fbc37f6: Linux AF_UNIX framing, multi-marker, MSG_CTRUNC and request-bounded partial-header tests. The bounded-read test is registered. Exact-head runs 45915160161 and 45915153363 are pending.
- [#4231](https://github.com/X11Libre/xserver/pull/4231) head fd0443f1d0e79fcaf2eb3f30b43963e5edbc5a32: reject MSG_CTRUNC, close all received FDs and fail with EMSGSIZE. Both exact-head runs are green: 45912011180 (20 passed, 5 skipped) and 45912016553 (18 passed, 7 skipped); DCO passed.
- [#4232](https://github.com/X11Libre/xserver/pull/4232) head b0174238f714c077574d8948e1382bebc74354e5, stacked on #4231: propagate allocation errors, add atomic SendFds/WriteFdsToClient group queueing, and fix DRI3 BuffersFromPixmap so multi-plane FDs are queued all-or-nothing. Exact-head runs 45915525711 and 45915520647 are queued. An intermediate head had a SendFd/SendFds dispatch mismatch; current head fixes it.
- All three remain Draft, unreviewed and unmerged. #4232 must be retargeted/rebased after #4231 merges. No local Xserver build/test has been run.

### Scope boundary

This HDR session has not implemented the HDR wire protocol/XML, request parser, libxcb changes, output metadata, or rendering pipeline. The work above is transport regression/hardening plus a candidate framing strategy. Keep the already-approved linear BT.2020/D65 working space, FP16 premultiplied compositor handoff and 203 cd/m² neutral reference white separate from these still-open transport and ABI decisions.


## 2026-11-27 — Per-read FD group validation

The request-bounded candidate now has an additional required validation point: a flat FIFO cannot distinguish two separate SCM_RIGHTS groups if they arrive on successive partial reads of one request header. Xserver PR #4232 now adds the private _XSERVTransGetLastReadFdCount() getter, reset on every read, plus a live Xtrans regression observing counts 0, 2, 1, 0 across an ordinary request, a two-FD first header group, a second one-FD partial-header group, and the body. The Xserver parser must use this signal: accept a nonzero group only on the first read at the request boundary; reject any later nonzero read during the rest of the header or body. The new Xserver #4230 regression sends two one-FD groups on successive two-byte header fragments and verifies that the kernel delivers them on separate recvmsg() calls. Current #4230 head is 51b4086038600c50463fd76f530dc48d718a0a88, with exact-head CI runs 45915160161 and 45915153363 pending.


## 2026-11-27 — Xtrans per-read FD count API

Xserver PR #4232 now includes _XSERVTransGetLastReadFdCount(), which reports the number of descriptors received during the immediately preceding Xtrans read. The count resets on every read and is cleared on read failure. Its live test verifies 0, 2, 1, 0 for an ordinary request, a two-FD group on the first partial header read, a second one-FD group on a later partial header read, and the body. This supplies the transport-side signal required by the HDR request-bounded candidate; the Xserver request parser still needs to use it and disable read-ahead for negotiated HDR clients.


## 2026-11-27 — ReadRequestFromClient parser integration point

Current Xserver master os/io.c:ReadRequestFromClient() computes needed and gotnow for the xReq header, BIG-REQUESTS extension header and full request, but its transport read currently asks for all remaining input-buffer capacity (oci->size - oci->bufcnt), which permits read-ahead into subsequent requests.

For negotiated HDR clients only, make the first positive read of every request exactly one byte to isolate the FD group attached to the request's first byte. A four-byte initial header read could coalesce groups attached to successive partial-header fragments, and the per-read getter cannot distinguish them. After that one-byte probe, cap each read to needed - gotnow. Track request_read_index and accumulated request_fd_count in private ConnectionInput/OsComm state: after each positive read, call _XSERVTransGetLastReadFdCount(); accept a nonzero count only on the one-byte first read, and reject any later nonzero read (including later partial header fragments or the body). After the full request is assembled, expose the accumulated count to the HDR handler for comparison with the request-declared count before it consumes the FIFO.

Enable this mode only after the compositor-acquisition round-trip barrier, and reject enabling it if bytes beyond the negotiation request are already buffered. EAGAIN/zero-byte reads do not advance request_read_index. Existing BIG-REQUESTS parsing remains authoritative. Legacy DRI3 and ordinary clients keep the existing read-ahead behavior. This is the next parser implementation task; it is not included in the current Xserver PRs.


## 2026-11-27 — Current implementation checkpoint

- Xserver master: `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`.
- Xtrans hardening/test PRs #4230–#4233 have green exact-head CI on all executed jobs; all remain Draft/open/unmerged. #4232 is stacked on #4231.
- Draft PR [#4240](https://github.com/X11Libre/xserver/pull/4240) proposes milestone 0 only: length-aware EDID parsing, bounds-safe extension walkers, complete-extension validation, normal modesetting/full-DDC integration and malformed/truncated-input tests. Head: `ff89fbe00aa56b3c80ef3382f83b17f40fff4f50`.
- #4240 exact-head CI run `45994542211` is queued. No local build/test was run.
- No HDR output signaling, client protocol/XML, request parser or rendering behavior is implemented. No PR has been merged.


### 2026-11-27 — One-byte request-boundary probe

A four-byte first header read could coalesce ancillary groups attached to successive partial-header writes. The HDR-only candidate therefore requires a one-byte first positive read at every request boundary. Xserver #4230's request-bounded and multiple-groups tests now model the one-byte probe; #4232's per-read count test uses reads 1, 1, 2, 4 and expects counts 0, 2, 1, 0.

- #4230 current head `5bc5fc17afa4dc559f314baa4d3d0b9e11e33b96`, run `45995093049` queued.
- #4232 current head `d0cf2465da15f2fdc3ca9fc41dd98da44d90b86a`, stacked on #4231 head `fd0443f1d0e79fcaf2eb3f30b43963e5edbc5a32`; exact-head CI not yet registered.
- Previous green runs refer to earlier heads. No local build/test or merge is claimed.


### 2026-11-27 superseding correction — no one-byte probe

A Linux socketpair check showed that a four-byte recvmsg() buffer stops at the first SCM_RIGHTS sendmsg() boundary: two consecutive two-byte FD-bearing sendmsg() payloads are returned on separate reads, each with its own group. The earlier one-byte-probe note is superseded. The candidate needs request-bounded reads (no read-ahead across request boundaries), not a one-byte probe. The Xtrans regressions now use four-byte read requests and verify that two-byte ancillary groups arrive separately.

- #4230 current head `afa92c9ebf26d4faf8be20bee70842767124b82b`, run `45995722324` queued.
- #4232 current head `b5387cf06a6614ee58e6608ec15e60680eeb1cdb`, exact-head CI run `45995831968` queued.


### 2026-11-27 — Legacy EDID parser compatibility

#4240's first Ubuntu run caught a legacy-API compatibility regression: xf86InterpretEEDID() has no length parameter and existing callers pass complete multi-block EDID buffers. The size-aware walkers now treat rawDataLen == 0 as legacy/unknown length and preserve that pointer-only contract; xf86ParseEDID() retains actual-length bounds. The legacy API is documented as requiring all advertised blocks. Current #4240 head `da9116cab956ea81d6b78c2fc6172741eb0f8377`, exact-head run `45996097202` pending.


## 2026-11-27 13:30Z — HDR live checkpoint

Durable technical handoff refreshed in `metux/wormhole-0:master/X11LIBRE_HDR_PROJECT_CONTEXT.md` (checkpoint commit `fbfec445778b78b5832943342e6b3ff0fb760fa5`). This file is the detailed technical handoff; update it after each material HDR milestone so session restarts do not depend on chat memory.

Live `X11Libre/xserver:master`: `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`.

Exact current PR heads and CI:
- #4230 `afa92c9ebf26d4faf8be20bee70842767124b82b`, run `45995722324` in progress.
- #4231 `fd0443f1d0e79fcaf2eb3f30b43963e5edbc5a32`, run `45912016553` success.
- #4232 `b5387cf06a6614ee58e6608ec15e60680eeb1cdb`, run `45995831968` in progress; stacked on #4231.
- #4233 `2c65e302c47d6edddb8296cd1321e7354f1f851a`, run `45888669984` success.
- #4240 `da9116cab956ea81d6b78c2fc6172741eb0f8377`, run `45996097202` queued.

All five remain Draft/open/unmerged. #4240's six-file patch received a focused source review; no confirmed new blocker was established. Its exact-head CI remains pending and no local build/test was run. See the Wormhole handoff for review details and next steps.

The superseding receive-side conclusion remains: no one-byte probe; exact request-bounded reads and no read-ahead across request boundaries. Output-side FD ordering under buffered output/EAGAIN remains unresolved. No HDR wire ABI, parser integration, KMS signaling or rendering implementation has been authorized or completed.

- Exact configuration interface/range, chromatic adaptation, HLG absolute-luminance assumptions, non-finite FP policy and wire ABI remain open. No Xserver implementation is authorized by these design decisions.

The earlier suggested format strategy in this tracker predates owner approval of the negotiated FP16 compositor handoff and should be read as historical discussion, not as the current owner-approved direction.


### 2026-11-26 — chromatic adaptation decisions approved

Owner approval received for all three v1 decisions:
- Fixed ICC linear Bradford for relative-colorimetric RGB sources whose white point differs from D65.
- Full adaptation only; no partial-adaptation control or per-window/per-output CAT selector.
- Explicit, versioned distinction between relative-colorimetric RGB and absolute-colorimetric XYZ / already-adapted PCS semantics, preventing double adaptation.

The approved source pipeline and validation requirements are recorded in spec section 26. The spec and project context now mark these decisions as approved.
=======
>>>>>>> 89091ef0c8 (docs: link durable HDR chromatic adaptation decision)

Remaining design work: validation tolerances and canonical white-point precision, HLG luminance semantics, and non-finite FP16 handling. Owner has approved parametric Color Descriptions only in v1; arbitrary ICC profiles/CMM integration are deferred. No Xserver implementation changed and no wire ABI is frozen.


### 2026-11-26 — v1 Color Description scope and no-compositor output proposal

**Owner-approved scope:** v1 supports parametric Color Descriptions only (primaries, white point, transfer function, luminance/reference-white semantics and relative/absolute interpretation). Arbitrary ICC profile ingestion and general-purpose CMM integration are deferred beyond v1. Specification section 26.6 records the decision.

**New design proposal (not yet approved):** when no compositor is active, convert the final desktop image independently per output, preferably through per-CRTC DRM/KMS color-pipeline blocks; otherwise use output-specific GPU scanout buffers, with a safe SDR fallback. This must remain separate from per-window conversion into the common compositor working space. Multi-output behavior, source-semantic limitations, Present/direct-scanout and overlay/cursor/video-plane handling need investigation. See specification section 27.

### 2026-11-26 — modesetting audit and NVIDIA compatibility gate

X11Libre/xserver master was refreshed at `bb06f6ddca766c41c81494ae228c11e53df59590`. The current modesetting DDX has CRTC `GAMMA_LUT`, `GAMMA_LUT_SIZE` and `CTM` handling, but no `DEGAMMA_LUT` in its CRTC property model. Its 1D RGB gamma LUT is enabled only when the kernel reports a usable size (default policy up to 4096 entries, overridable with `UseGammaLUT`); otherwise it uses the legacy DRM CRTC gamma call. CTM is separate 3x3 state. This is not a full HDR pipeline.

Present checks format/modifier support across all active CRTCs before flipping; hardware cursor programming is separate, and sprite/overlay visibility affects flip eligibility. Shared screen-pixmap and per-CRTC scanout behavior still needs deeper multi-output/PRIME/clone testing.

**Owner requirement:** proprietary NVIDIA Xorg driver must not be broken; it does not have to support HDR. Keep HDR opt-in and runtime capability-gated, preserve legacy SDR/X11 behavior when unsupported, avoid mandatory new driver callbacks or unreviewed public driver ABI changes, and keep DRM/GBM/Vulkan requirements out of generic DIX/core. Do not raise the global OpenGL baseline. Legacy Composite/Damage/Present/DRI3/RandR gamma and scanout semantics must remain unchanged unless the new contract is negotiated.

The proprietary NVIDIA DDX is external to X11Libre/xserver and was not inspected/tested. Treat it as a required compatibility test target, not as verified. Detailed findings/test gates are in spec section 28; durable decision: `metux/wormhole-0/decisions/2026-11-26--hdr-driver-compatibility-and-nvidia.md`. No Xserver code changed; no implementation authorized.


Additional multi-CRTC finding: modesetting's ordinary screen pixmap uses a shared front buffer; each CRTC has its own scanout origin, and PRIME can select per-CRTC scanout pixmaps. KMS gamma-LUT/CTM state is CRTC-scoped, so cloned connectors on one CRTC share it; independent connector transforms cannot be assumed. Hardware cursor operations are separate. Present requires candidate format/modifier support across every active CRTC. Do not make FP16 the mandatory screen-pixmap format. See spec section 28.7.


### 2026-11-26 — ScreenRec private operations / NVIDIA ABI audit

Owner preference: add future HDR screen/backend operations through DIX private state, not by extending ScreenRec. Use a core-owned key of the existing PRIVATE_SCREEN type and a core-owned private record with a copied, versioned optional ops table. `ScreenRec.devPrivate` is the legacy single DDX pointer and must not be overwritten; `devPrivates` is the DIX-managed key store. Do not add a DevPrivateType / change PRIVATE_LAST because `screenSpecificPrivates[PRIVATE_LAST]` is embedded in ScreenRec and affects its layout. `dixRegisterPrivateKey()` handles existing regular and GPU screens via `fixupScreens()`.

NVIDIA compatibility is particularly sensitive: CONFIG_LEGACY_NVIDIA_PADDING adds `reserved_for_nvidia_470_and_390` at a fixed ScreenRec position; Meson option `legacy_nvidia_padding` controls it; Video ABI is 28.1 with padding vs 28.0 without; LoaderGetABIVersion reports NVIDIA ABI 25.2 under the compatibility configuration. `dix/pixmap.c` initializes the field NULL. Preserve the padding, field position, initialization and loader logic. `legacy_nvidia_340x` is a separate old-entrypoint option. Proprietary NVIDIA need not implement HDR; no registration must mean legacy SDR operation.

See spec section 29 and durable decision `metux/wormhole-0/decisions/2026-11-26--hdr-screen-private-ops-and-nvidia-abi.md`. Source base `X11Libre/xserver:master` at `3132e4b7997b525d046e727c1db6656d14b5bc20`. No source code changed; no implementation authorized.


## 2026-11-26 — Core / DDX / Glamor interface design

Xserver `master` was rechecked at `3132e4b7997b525d046e727c1db6656d14b5bc20`. Glamor uses its own `PRIVATE_SCREEN` state and X-depth-derived pixmap/FBO formats; its current DRI3 export is tied to `PixmapPtr`. Desktop GL 2.1 / GLES 2.0 remain the current initialization baselines, so FP16 FBO renderability and shader precision require runtime probes.

A design proposal was added to `metux/wormhole-0:master/X11LIBRE_HDR_COLOR_MANAGEMENT_SPEC.md`, section 30 (commit `e845da71c89f60ddf10526bb3065594ce6753427`), and summarized in `X11LIBRE_HDR_PROJECT_CONTEXT.md` (commit `5e47282ff3cac80dc416c451b77d76c12f3b3156`).

Key direction:
- DIX/core owns policy, per-window source/transformed generations and negotiation.
- A core-owned optional versioned per-screen provider is attached through existing `PRIVATE_SCREEN` state; no ScreenRec/DevPrivateType changes.
- The first in-tree provider may be modesetting only and delegates GPU transformation to Glamor.
- Glamor uses a separate opaque FP16 color-buffer object, not a fake X pixmap depth.
- Buffer transport and synchronization are backend capabilities; DRI3 is not the color semantics API.
- Runtime-probe FP16 FBO, shader precision, import/export, dimensions and end-to-end synchronization without raising the GL baseline.
- Legacy Composite/SDR behavior remains unchanged unless the versioned handoff is explicitly negotiated. NVIDIA need not register or support HDR.
- No Xserver code changed; implementation remains unauthorized. Exact provider API, transport/wire contract, source-path coverage, tiling and failure transitions remain open.


Follow-up source audit of modesetting `driver.c` at Xserver HEAD `3132e4b7997b525d046e727c1db6656d14b5bc20`:
- modesetting loads the Glamor EGL module dynamically with `xf86LoadSubModule()` and resolves symbols with `LoaderSymbolFromModule()`; per-screen function pointers are stored in `modesettingRec`.
- HDR helpers must be optional symbols, resolved separately. Existing `glamor_gbm` is not proof of FP16 renderability/export or compositor synchronization.
- The provider must quiesce/unregister in the early modesetting `CloseScreen()` path before BO/GBM teardown and before the wrapped Glamor close chain; no callbacks may survive `FreeScreen()`.
- Missing helper symbols or failed feature probes mean HDR unavailable, not DDX initialization failure.

Detailed lifecycle constraints are in spec section 30.9, follow-up commit `02770890c38c71304c04330e7cf08f79478af6c6`. No Xserver source changes.


Owner clarification: modesetting DDX and Glamor module are always built and deployed together from the same codebase. Therefore their internal HDR helper interface is a same-build interface, not an independently versioned optional module ABI. Required helper symbols can be resolved as part of the paired module contract; missing symbols mean a broken/mismatched installation, not normal runtime HDR unavailability. No optional-symbol compatibility shim is needed. Runtime HDR remains optional per screen based on FP16/shader/export/synchronization probes. Generic core remains Glamor-independent; NVIDIA remains legacy SDR unless it separately implements a provider. Specification update: `metux/wormhole-0` commit `49303af27f6e059caebfce1c36da15769a1f963b`; project-context update commit `c62da5fae17b59e2e9ee8143318fe3d580343fbc`.


Follow-up design review (Xserver master `3132e4b7997b525d046e727c1db6656d14b5bc20`): Glamor's EGL private state owns the EGL context and GBM device; modesetting borrows that same GBM device via `glamor_egl_get_gbm_device()`. Glamor already has DMA-BUF export paths and `glamor_egl_flush_fence_fd()` for producer native-fence export. Recommended split: core tracks logical generations only; modesetting owns the optional per-screen provider/orchestration; Glamor owns opaque FP16 physical buffers (GBM BO/EGLImage/texture/FBO), export and fence import/wait; the negotiated Composite extension transports FDs and compositor release. Do not duplicate GBM allocation in modesetting, require scanout usage for compositor-only buffers, or treat existing DRI3 syncobj support as proof of the new sync contract. Descriptor must include FourCC/modifier/dimensions/per-plane FD/stride/offset. Exact FP16 DRM format and both fence directions remain to be tested. Spec section 30.10 committed as `5cb70e943dd77d791e96162d85dc8b1dd1b0a1be`; project context commit `b53f89914a526bdcc91dc2184a5ef5dd650d7b69`. No Xserver source changes or implementation authorization.


FP16 DMA-BUF format candidate: `DRM_FORMAT_ABGR16161616F` (little-endian A:B:G:R 16-bit float components, yielding R/G/B/A component order in memory) is a candidate for the agreed RGBA FP16 handoff. It is not yet fixed: GL renderability, GBM allocation/modifier support, export, compositor import and alpha/channel interpretation must be verified; big-endian and alternative formats remain open. Spec commit `1e7ce056f3277694bd1c2841c048467641e893e9`; context commit `a128a086cdee0c014b40a4994824c029496c75aa`.


Buffer-generation / synchronization follow-up: Specification section 30.11 now separates immutable logical content generations from reusable physical Glamor allocations. A published buffer remains leased until the compositor returns exactly one generation-correlated release fence; Glamor imports it and queues a GPU wait in the same serialized context before reuse. No reuse on timeout, disconnect, missing release, stale/duplicate release or fence-import failure; quarantine/orphan instead. Bounded pools and Damage coalescing avoid blocking the Xserver event loop. V1 proposal uses fresh full-window destinations and defers partial updates/copy-forward. Provider API must distinguish release-fence ordering, pool reuse, terminal destruction and provider quiesce. Detailed lifecycle review used Xserver master `f6df545643f02d04d06ac08f7c81f4da05f7c4cc`; final cross-check refreshed current master to `ee4791f92516141a45b9014aaab7d0eff6afdd3a` and confirmed the relevant Glamor fence helper and modesetting integration unchanged; another refresh to Xserver master `31f845bec4425e1b2048c7763497d752dfe05352` confirmed the same; a further Xserver master refresh to `514357ad2bdb06689f615f87936d60d13cb9a653` again found those integration points unchanged. Spec commit `cb454408f839cd91db312d97ebcf2214e74f98c5`; context commit `0954bbfc05fdfcded0563c47aee0d667a4a707f4`. No Xserver source changes or implementation authorization.


### 2026-11-26 — Composite handoff / provider API follow-up

Xserver master source rechecked at d96a26a11ca6ddc53050f4a96dd0becee9858077. CompositeNameWindowPixmap retains the exact current PixmapPtr; its NameWindowPixmap hook does not replace the named resource. DRI3 provides a useful local Xtrans FD-passing pattern (SetReqFds/ReadFdFromClient and WriteFdToClient) but rejects non-local clients and imports buffers as ordinary pixmaps. It must not become the HDR color contract or a mandatory generic-core dependency.

Spec section 30.12 now proposes a separate versioned extension with BufferReady (no FDs), AcquireBuffer reply (DMA-BUF plane FDs plus producer fence), and ReleaseBuffer request (generation-correlated release fence or explicit NO_USE). The internal provider API is split into async transform submit/collect, export, release-fence import/queue-wait, pool reuse, destruction and quiesce. This is still a design proposal; extension naming, wire layout, compositor authority, XCB FD support, security and failure semantics remain open.

No Xserver code changed; implementation remains unauthorized.

### 2026-11-26 — XCB FD transport verification

X11Libre/mirror.fdo.libxcb master `aa7f3256060451ad65a38feeccf792f44181a4e0`: generated bindings mark FD-bearing replies with `XCB_REQUEST_REPLY_FDS`; libxcb reads the FD count from reply `pad0`, appends descriptors after the reply payload and exposes them through generated `*_reply_fds()` accessors. Request-side `<fd>` fields generate `xcb_send_request_with_fds()`. Received FDs are caller-owned and must be closed before freeing the reply. FD passing is conditional on `HAVE_SENDMSG`; current `XCB_MAX_PASS_FD` is 16 (implementation detail, not wire ABI).

Spec section 30.13 proposes a v1 cap of four DMA-BUF object FDs plus one producer fence, and one release fence or zero for NO_USE. Protocol XML and generated bindings are required; raw XCB requests without the reply-FD flag are unsafe. Client-side FD support is a build prerequisite, not something the server can infer from its own capability query.

Concrete XML schema, runtime transport matrix and compositor interoperability remain open. No Xserver code changes.

### 2026-11-26 — Composite redirect ownership audit

Xserver master `9f1d28b59b6af78033b7f0d0c170935308de046f`: Composite ownership is per-window. Only one manual redirect client is allowed per window; automatic redirect registrations can coexist. `CompositeRedirectSubwindows` creates per-child registrations and tracks future children through a parent resource.

Spec section 30.14 proposes an exclusive HDR compositor claim per screen plus a per-window check that the same client owns manual Composite redirection. Automatic redirection is excluded from v1. PanoramiX/Xinerama mapping and Composite-private helper lifecycle remain open. No Xserver code changes.

### 2026-11-26 — PanoramiX/Xinerama scope

Xserver master `9f1d28b59b6af78033b7f0d0c170935308de046f`: Composite redirects fan out across underlying screens when the PanoramiX path is active; CompositeNameWindowPixmap returns a PanoramiXRes containing one physical pixmap per screen. This differs from RandR multi-output on one ScreenRec.

Spec section 30.15 proposes v1 to support normal ScreenRec/RandR and explicitly report unsupported handoff while Composite PanoramiX/Xinerama is active. Existing Composite fallback remains unchanged. Future aggregate multi-screen generation/lease bundle is open.

### 2026-11-26 — Provisional v1 protocol matrix

Spec section 30.16 drafts the request/reply/event matrix: QueryVersion, QueryCapabilities, AcquireCompositor, ReleaseCompositor, SubscribeWindow, UnsubscribeWindow, AcquireBuffer, ReleaseBuffer; events BufferReady, BufferInvalidated and StreamError. Frame races use explicit extension statuses; X errors remain for malformed IDs/values, access and allocation. The matrix is not a wire ABI; XML schema, field widths, opcodes and generated binding tests remain open.

### 2026-11-26 — XCB protocol-schema mapping

HDR spec section 30.17 now maps the provisional handoff to xcb-proto conventions verified against `gitlab-freedesktop-mirrors/xcbproto:master` (`c70aba5cc6ae87757111dac737fc814b3605f0d4`) and DRI3 XML. It proposes a client-owned CMCONTEXT resource, per-screen epoch, counted FD lists, first-byte reply `nfd`, and XGE for generation-correlated notifications. FD-less transports remain explicitly unsupported. Exact XML/layout, Xtrans validation and generated binding/runtime tests remain open. No implementation or tests were run.

### 2026-11-26 — Xtrans FD transport audit

HDR spec section 30.18 records a critical new blocker from current Xserver master `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`: Xtrans FD passing is available only on `local`/`unix` domain sockets; TCP/INET/INET6 explicitly reject FD operations. `SetReqFds()` manages only the remaining expected count; it does not expose the actual per-request ancillary FD count (see the correction below). More importantly, `appendFd()` can fail allocation while `_XSERVTransSocketSendFd()` still returns success; `WriteFdToClient()` can therefore falsely indicate a queued FD. Reliable handoff requires an Xtrans API fix with failure/ownership semantics and transport tests. No code/tests changed.

### 2026-11-26 — Correction: request-scoped ancillary FD accounting

HDR spec section 30.19 corrects the strict-count detail: `ClientRec.req_fds` is only the remaining expected FD counter, not the actual received count. Xtrans currently queues ancillary FDs connection-wide without request-boundary association. Extension-level checking alone cannot reject excess FDs safely. Reliable handoff requires Xtrans to associate ancillary descriptors with exact X request byte boundaries, expose and validate actual per-request counts, reject extras, and propagate both receive- and send-side queue allocation failures. No code/tests changed.

### 2026-11-26 — FD marker offsets / output ordering

HDR spec section 30.20 adds the detailed Xtrans/libxcb framing review. Linux `unix(7)` documents SCM_RIGHTS as a SOCK_STREAM barrier, allowing Xtrans to record the FD marker at `stream_read_offset + recvmsg_bytes - 1` when the client attaches FDs to the first byte of an X request. The server parser must correlate absolute marker offsets with request boundaries because `ReadRequestFromClient()` reads ahead and retains pipelined bytes. The current receive path ignores `MSG_CTRUNC` and does not propagate FD-queue allocation failures.

A second issue was found on both output paths: Xserver `WriteFdToClient()` binds FDs to the next transport write, which may begin with earlier buffered output; libxcb `send_fds()` queues FDs without flushing `out.queue`, and a later `sendmsg()` may start with earlier requests. Require byte-offset/reply-segment-aware FD ordering and regression tests before using the existing helpers for HDR. Linux AF_UNIX is the initial candidate transport; other platforms need verification. No code/XML/tests changed.

### 2026-11-26 — Proposed transport/API contract

HDR spec section 30.21 now proposes an internal transport contract and ordered implementation sequence. Receive-side Xtrans returns FD groups with absolute marker offsets and rejects malformed/truncated ancillary data; DIX validates each marker against the exact first byte and declared FD count of one request. Server output binds FD groups to exact reply byte offsets/segments rather than the next transport write. libxcb must drain preceding buffered requests and atomically stage the FD group with its request. Keep helpers private/additive, preserve legacy DRI3/NVIDIA ABI, and fail closed to SDR. No implementation or tests run.

## 2026-11-26 — SCM_RIGHTS regression PRs and framing correction

- Xserver master remains `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`.
- PR [#4230](https://github.com/X11Libre/xserver/pull/4230) adds Linux AF_UNIX framing tests. Its first CI run failed because `test/tests.h` declared `xtrans_fd_test()` twice. Removed the duplicate in commit `6d8ee1bcdf6a261c84690a2a485fdec2be048d84`; exact-head workflow run `45874014274` was pending at the latest refresh, so CI is not yet green.
- PR [#4231](https://github.com/X11Libre/xserver/pull/4231) rejects `MSG_CTRUNC` and closes the FDs delivered in the truncated control buffer. Its build jobs were green except Solaris still running; `Check Signed-Off-By` failed with GitHub `Resource not accessible by integration`. Treat that as a permission/infrastructure failure, not as a verified sign-off failure. PR remains Draft/open.
- The #4230 socketpair test demonstrates `recvmsg()` returning ordinary bytes before an FD-bearing `sendmsg()` together with the entire FD-bearing payload. This disproves the section 30.20 marker formula `read_offset + nbytes - 1`. The HDR design draft now has section 30.22 explicitly superseding that formula; no replacement request-boundary association strategy is approved.
- Further source review confirms `appendFd()` still silently drops descriptors on allocation failure, while receive/send callers ignore the failure. This can leave a partial receive queue or report a send as successful. It is not fixed by #4231 and needs its own scoped regression-tested follow-up.
- No HDR wire protocol/XML or rendering implementation has been started.

### 2026-11-26 — DRI3 FD-passing compatibility review

Owner pointed out that DRI has used FD passing successfully for years. Audited Xserver master d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89: DRI3 uses the established connection-wide FIFO. Xtrans appends descriptors received through recvmsg(); DRI3 declares expected counts via SetReqFds(N) and consumes descriptors in order via ReadFdFromClient(). Replies queue FDs via WriteFdToClient() immediately before X_SEND_REPLY_SIMPLE(), and Xtrans attaches them to the next socket write.

Conclusion: lack of exact byte offsets in a batched recvmsg() does not itself break the established DRI3 flow. HDR should preserve the FIFO contract and should not require byte-offset tracking or a replacement transport API without a demonstrated need. Section 30.23 of the HDR spec records this corrected direction.

Remaining hardening: SetReqFds() logs mismatches but overwrites the expected counter; appendFd() can fail allocation while callers still report success; receive queue has no group boundaries; test output ordering when an earlier write remains buffered after EAGAIN before a later FD-bearing reply. Plan is additive compatibility-preserving fixes and focused tests, not replacing the DRI3 path. No Xserver implementation/XML changed.


## 2026-11-26 — Xtrans FD queue allocation failure follow-up

Draft Xserver PR [#4232](https://github.com/X11Libre/xserver/pull/4232), branch `fix/xtrans-fd-queue-allocation-failure`, head `401caa60a35ccb18ce7072528b34b754f7d6d031`:

- `appendFd()` propagates `ENOMEM` and does not close the caller's FD on failed queueing; send path propagates the failure.
- Receive-side append failure closes all descriptors in the failed/remaining ancillary group and the already queued receive FIFO, then returns an error.
- Added Linux tests through actual Xtrans local transport APIs with linker-wrapped `malloc()` failure injection.
- Initial workflow 45881893934 failed compilation because `__wrap_malloc` lacked a prior prototype under `-Wmissing-prototypes`; added the prototype in commit `f8d278e9711f3a3750d802cb5e5a7855ae514d9f`. A fresh exact-head run had not appeared at last check. No local build/test claimed; draft pending fresh CI and review.
- Shares `os/Xtranssock.c` with PR #4231, so coordinate rebase/merge ordering.


## 2026-11-26 — Signed-Off-By workflow permission follow-up

- Diagnosed `Resource not accessible by integration` in the sign-off action: action logs enumerate commits, then fail while trying to post a comment for unsigned commits. The action source uses the Pull Requests API and `issues.createComment()`.
- Draft Xserver PR [#4233](https://github.com/X11Libre/xserver/pull/4233), branch `ci/fix-signoff-action-permissions`, adds narrowly scoped `pull-requests: write` to the sign-off job only.
- Workflow run 45882365691 queued at last check. The PR itself is unsigned; expected action behavior after permission fix is to report DCO, not silently pass.
- #4230–#4232 must be rerun after #4233 and all commits must carry valid Signed-off-by trailers before merge.


## 2026-11-26 — DCO sign-off and replacement PRs

Owner explicitly authorized DCO sign-off in their name. Verified existing Xserver signed commits and used:

`Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>`

To avoid rewriting existing branches/force-pushing, created one-commit replacements with identical Git trees and the same master parent:

- #4230 → [#4234](https://github.com/X11Libre/xserver/pull/4234), head `ec8356ff43d5f5674983238bbb7cb7d62ff71a9a`
- #4231 → [#4235](https://github.com/X11Libre/xserver/pull/4235), head `6499dc22620a0378c76a083a7c0afa028060eead`
- #4232 → [#4236](https://github.com/X11Libre/xserver/pull/4236), head `e73f28888e3c6070ed6d208af5bd3eb557f29ae9`
- #4233 → [#4237](https://github.com/X11Libre/xserver/pull/4237), head `d9bdcdd8a505dfc7586ed057993211232dc070c7`

Each replacement has exactly one commit, API-verified author/committer `Enrico Weigelt <info@metux.net>`, and the DCO trailer. CI was queued on all exact heads. Original PRs remain open until replacement CI and DCO checks pass. No local build/test claimed.


### 2026-11-26 — Xtrans PR branch consolidation and Alpine linker fix

- Per owner instruction, consolidated the signed-off work on the original PRs #4230–#4233; no replacement PRs remain active. Each original branch is now a single commit based on Xserver master `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89` and carries the authorized DCO trailer.
- Current heads / exact-head CI runs:
  - #4230 `8aaa71ad6d424e987ab5880fd97c6fd86b30f2f6` / `45888660431` queued.
  - #4231 `dfe2e77d4c832ac00820fd2f231b85c024d0eede` / `45888664565` queued.
  - #4232 `c50bd2aa6b4f12f9fd153613f78a5b037c7cbac9` / `45888560671` queued.
  - #4233 `2c65e302c47d6edddb8296cd1321e7354f1f851a` / `45888669984` queued.
- Closed #4234–#4237 as superseded, not merged. The original PRs #4230–#4233 remain open.
- Fixed the Alpine/musl link failure seen on the prior #4236 exact head by marking the malloc wrapper default-visible. Previous failure was: hidden `__wrap_malloc` referenced by DSO. The fix is pending exact-head CI; do not claim validated yet.
- The Signed-Off-By job passed on former replacement #4234 run `45883291726`. Current original PR exact-head runs are queued.
- No Xserver local build/test was run; no PR merged. Continue to inspect full CI matrices and review all diffs before recommending merge.


### 2026-11-26 — Deep review, live MSG_CTRUNC test, and stacked PR ordering

- Exact-head CI for #4230 (`45888660431`) and #4233 (`45888669984`) completed with 18 successful jobs, 7 workflow-skipped jobs, and no failures. Their DCO checks passed. #4230's Ubuntu `xserver:unit` passed. Previous exact heads of #4231 (`45888664565`) and #4232 (`45888560671`) also had 18 successful / 7 skipped jobs, including Alpine and DCO, but those heads have since been extended.
- Added live Xtrans MSG_CTRUNC regression to #4231. It sends 129 FDs through a real local Xtrans connection against the 128-FD receive control buffer, expects `EMSGSIZE`, and checks that no received FD remains open. Current head `d515dc6959b28fa2f2c25c8259c48e80bfc54a79`; exact-head run `45904081384` is in progress, with DCO already successful.
- Moved #4232's allocation-test registration/prototype after `xkb_test` to avoid same-gap conflicts with #4230. #4231 registers its test after `ddc_tests`; #4230 remains after `xfree86_test`. Meson source insertions also have distinct anchors.
- Stacked #4232 on #4231: base branch `fix/xtrans-reject-truncated-fd-groups` at `d515dc6...`; current head `f3c106b9960d20cbe31ef4c854e0f5b9d6f47ca7`. The #4232 diff now contains only the allocation-failure delta. Exact-head run `45904354611` is pending.
- #4230 current head `8aaa71ad6d424e987ab5880fd97c6fd86b30f2f6`; #4233 current head `2c65e302c47d6edddb8296cd1321e7354f1f851a`. All remain open/draft; no merge.
- Note seven skipped jobs are Arch, macOS, Cygwin, image/dependency and release jobs: report only that all executed jobs are green, not that every possible platform was exercised. GitHub API `verification=false/unsigned` means no GPG signature; it is separate from the DCO trailer, which the check action recognizes.

### Follow-up — FreeBSD portability fix (2026-11-26)

- Run 45904081384 for #4231 failed on FreeBSD while compiling test/xtrans-fd-trunc.c: NULL was undeclared because stddef.h was inside the Linux-only guard. Moved stddef.h to the unconditional includes.
- Current #4231 head: 60a22b75864952817bd1589deac81571574ce5a7; exact-head run 45904923410 pending.
- Rebased stacked #4232 onto that corrected #4231 head. Current #4232 head: b8febd859ebffb83e5a1964d411eaafb92bf008b; exact-head run 45904977771 pending.
- Earlier heads are superseded. No PR merged; do not treat prior green runs as current-head validation.

### Follow-up — allocation-test portability and pending CI

- Moved stddef.h in test/xtrans-fd-alloc.c outside LDWRAP_TESTS, because its NULL sentinel is unconditional even when linker-wrap tests are disabled.
- Current #4232 head: e82644d98e58ade396950172ddbd341463ac6f16; parent #4231 current head 60a22b75864952817bd1589deac81571574ce5a7; CI run 45905193967 pending.
- #4231 current head remains 60a22b75864952817bd1589deac81571574ce5a7; CI run 45904923410 pending.
- Earlier #4232 head b8febd... is superseded. No PR merged.

### Stacking cleanup — #4232 allocation-only diff

- Made test/xtrans-fd-trunc.c byte-identical between #4231 base and #4232 head; the #4232 patch now lists exactly five allocation-only files.
- Current #4232 head 2429f7f00860501602a86452f59b037895a0c925, parent #4231 head 60a22b75864952817bd1589deac81571574ce5a7; run 45905471008 pending.
- #4231 head 60a22b75864952817bd1589deac81571574ce5a7; run 45904923410 pending.
- No merges. After #4231 merges, rebase/retarget #4232 to updated master and rerun CI.


## 2026-11-27 — Current HDR transport refresh

This refresh supersedes the older marker-offset proposal in the 2026-11-26 notes. The normative correction is in wormhole-0 master section 30.22; the current request-bounded candidate is in section 30.27. Do not use the former formula based on recvmsg() byte count.

### Receive-side candidate

A standalone Linux AF_UNIX/SOCK_STREAM experiment and the registered Xserver regression in PR #4230 show that a receiver positioned at an X request boundary can read only the current header (including a partial header) and receive the FD group with the first header read. Later header/body reads do not receive that group. Candidate HDR-only strategy: after a compositor-acquisition round-trip barrier, disable request read-ahead for negotiated HDR clients, expose per-read FD counts from Xtrans, parse the request length including BIG-REQUESTS, then read exactly the remaining request body. Validate the declared FD count against the group received during the header read; reject FDs arriving during body reads. Keep the existing FIFO ownership/consumption model and leave legacy DRI3 input behavior unchanged. This is not implemented in the Xserver parser or libxcb and is not an approved wire ABI.

### Output-side blocker

The output path remains unresolved. WriteFdToClient queues FDs for the next transport write; FlushClient may begin with earlier buffered bytes after EAGAIN, so a later FD-bearing reply could attach to an older event/reply. Candidate HDR-only mitigation: flush all prior output before queueing an FD group, ensure reply-buffer capacity before queueing, then queue the group and write the reply; if prior output remains pending after EAGAIN, return a retryable BUSY/WOULD_BLOCK result without queueing the FD. This needs a dedicated DIX-level backpressure regression and proof that partial writes preserve the reply/FD association. Do not change the legacy DRI3 WriteFdToClient path until that test exists.

### Current Xserver transport PRs

- [#4230](https://github.com/X11Libre/xserver/pull/4230) head 4fb7f5e73eb9944797ab9b9e5ae50d6a2fbc37f6: Linux AF_UNIX framing, multi-marker, MSG_CTRUNC and request-bounded partial-header tests. The bounded-read test is registered. Exact-head runs 45915160161 and 45915153363 are pending.
- [#4231](https://github.com/X11Libre/xserver/pull/4231) head fd0443f1d0e79fcaf2eb3f30b43963e5edbc5a32: reject MSG_CTRUNC, close all received FDs and fail with EMSGSIZE. Both exact-head runs are green: 45912011180 (20 passed, 5 skipped) and 45912016553 (18 passed, 7 skipped); DCO passed.
- [#4232](https://github.com/X11Libre/xserver/pull/4232) head b0174238f714c077574d8948e1382bebc74354e5, stacked on #4231: propagate allocation errors, add atomic SendFds/WriteFdsToClient group queueing, and fix DRI3 BuffersFromPixmap so multi-plane FDs are queued all-or-nothing. Exact-head runs 45915525711 and 45915520647 are queued. An intermediate head had a SendFd/SendFds dispatch mismatch; current head fixes it.
- All three remain Draft, unreviewed and unmerged. #4232 must be retargeted/rebased after #4231 merges. No local Xserver build/test has been run.

### Scope boundary

This HDR session has not implemented the HDR wire protocol/XML, request parser, libxcb changes, output metadata, or rendering pipeline. The work above is transport regression/hardening plus a candidate framing strategy. Keep the already-approved linear BT.2020/D65 working space, FP16 premultiplied compositor handoff and 203 cd/m² neutral reference white separate from these still-open transport and ABI decisions.


## 2026-11-27 — Per-read FD group validation

The request-bounded candidate now has an additional required validation point: a flat FIFO cannot distinguish two separate SCM_RIGHTS groups if they arrive on successive partial reads of one request header. Xserver PR #4232 now adds the private _XSERVTransGetLastReadFdCount() getter, reset on every read, plus a live Xtrans regression observing counts 0, 2, 1, 0 across an ordinary request, a two-FD first header group, a second one-FD partial-header group, and the body. The Xserver parser must use this signal: accept a nonzero group only on the first read at the request boundary; reject any later nonzero read during the rest of the header or body. The new Xserver #4230 regression sends two one-FD groups on successive two-byte header fragments and verifies that the kernel delivers them on separate recvmsg() calls. Current #4230 head is 51b4086038600c50463fd76f530dc48d718a0a88, with exact-head CI runs 45915160161 and 45915153363 pending.


## 2026-11-27 — Xtrans per-read FD count API

Xserver PR #4232 now includes _XSERVTransGetLastReadFdCount(), which reports the number of descriptors received during the immediately preceding Xtrans read. The count resets on every read and is cleared on read failure. Its live test verifies 0, 2, 1, 0 for an ordinary request, a two-FD group on the first partial header read, a second one-FD group on a later partial header read, and the body. This supplies the transport-side signal required by the HDR request-bounded candidate; the Xserver request parser still needs to use it and disable read-ahead for negotiated HDR clients.


## 2026-11-27 — ReadRequestFromClient parser integration point

Current Xserver master os/io.c:ReadRequestFromClient() computes needed and gotnow for the xReq header, BIG-REQUESTS extension header and full request, but its transport read currently asks for all remaining input-buffer capacity (oci->size - oci->bufcnt), which permits read-ahead into subsequent requests.

For negotiated HDR clients only, make the first positive read of every request exactly one byte to isolate the FD group attached to the request's first byte. A four-byte initial header read could coalesce groups attached to successive partial-header fragments, and the per-read getter cannot distinguish them. After that one-byte probe, cap each read to needed - gotnow. Track request_read_index and accumulated request_fd_count in private ConnectionInput/OsComm state: after each positive read, call _XSERVTransGetLastReadFdCount(); accept a nonzero count only on the one-byte first read, and reject any later nonzero read (including later partial header fragments or the body). After the full request is assembled, expose the accumulated count to the HDR handler for comparison with the request-declared count before it consumes the FIFO.

Enable this mode only after the compositor-acquisition round-trip barrier, and reject enabling it if bytes beyond the negotiation request are already buffered. EAGAIN/zero-byte reads do not advance request_read_index. Existing BIG-REQUESTS parsing remains authoritative. Legacy DRI3 and ordinary clients keep the existing read-ahead behavior. This is the next parser implementation task; it is not included in the current Xserver PRs.


## 2026-11-27 — Current implementation checkpoint

- Xserver master: `d439c01fef4c8dcb3a0d05471e3edb0eb00f6f89`.
- Xtrans hardening/test PRs #4230–#4233 have green exact-head CI on all executed jobs; all remain Draft/open/unmerged. #4232 is stacked on #4231.
- Draft PR [#4240](https://github.com/X11Libre/xserver/pull/4240) proposes milestone 0 only: length-aware EDID parsing, bounds-safe extension walkers, complete-extension validation, normal modesetting/full-DDC integration and malformed/truncated-input tests. Head: `ff89fbe00aa56b3c80ef3382f83b17f40fff4f50`.
- #4240 exact-head CI run `45994542211` is queued. No local build/test was run.
- No HDR output signaling, client protocol/XML, request parser or rendering behavior is implemented. No PR has been merged.


### 2026-11-27 — One-byte request-boundary probe

A four-byte first header read could coalesce ancillary groups attached to successive partial-header writes. The HDR-only candidate therefore requires a one-byte first positive read at every request boundary. Xserver #4230's request-bounded and multiple-groups tests now model the one-byte probe; #4232's per-read count test uses reads 1, 1, 2, 4 and expects counts 0, 2, 1, 0.

- #4230 current head `5bc5fc17afa4dc559f314baa4d3d0b9e11e33b96`, run `45995093049` queued.
- #4232 current head `d0cf2465da15f2fdc3ca9fc41dd98da44d90b86a`, stacked on #4231 head `fd0443f1d0e79fcaf2eb3f30b43963e5edbc5a32`; exact-head CI not yet registered.
- Previous green runs refer to earlier heads. No local build/test or merge is claimed.


### 2026-11-27 superseding correction — no one-byte probe

A Linux socketpair check showed that a four-byte recvmsg() buffer stops at the first SCM_RIGHTS sendmsg() boundary: two consecutive two-byte FD-bearing sendmsg() payloads are returned on separate reads, each with its own group. The earlier one-byte-probe note is superseded. The candidate needs request-bounded reads (no read-ahead across request boundaries), not a one-byte probe. The Xtrans regressions now use four-byte read requests and verify that two-byte ancillary groups arrive separately.

- #4230 current head `afa92c9ebf26d4faf8be20bee70842767124b82b`, run `45995722324` queued.
- #4232 current head `b5387cf06a6614ee58e6608ec15e60680eeb1cdb`, exact-head CI run `45995831968` queued.


### 2026-11-27 — Legacy EDID parser compatibility

#4240's first Ubuntu run caught a legacy-API compatibility regression: xf86InterpretEEDID() has no length parameter and existing callers pass complete multi-block EDID buffers. The size-aware walkers now treat rawDataLen == 0 as legacy/unknown length and preserve that pointer-only contract; xf86ParseEDID() retains actual-length bounds. The legacy API is documented as requiring all advertised blocks. Current #4240 head `da9116cab956ea81d6b78c2fc6172741eb0f8377`, exact-head run `45996097202` pending.


## 2026-11-27 13:45Z — Output-side FD ordering audit

The detailed source audit is recorded in `metux/wormhole-0:master/X11LIBRE_HDR_PROJECT_CONTEXT.md` and spec section 30.28 (spec commit `44cb4ad97f17d65190a5d1814fca15fd5877795a`). Confirmed source-level hazard in Xserver `os/io.c`: `WriteFdToClient()` queues FDs for the next transport write, while `dixWriteToClient()` appends reply bytes behind any existing output and `FlushClient()` writes from the beginning of that buffer. EAGAIN retains pending bytes in `oc->output` while returning 0. Thus a later FD-bearing reply can be associated with older pending output. No dynamic regression or code fix yet; the design note requires tests for EAGAIN, partial sends, callbacks/reentrancy, allocation failure and teardown. No implementation authorized by this design update.


## 2026-11-27 14:00Z — Xtrans send-path confirmation

Xserver `os/Xtranssock.c` source inspection confirms the queued FD list is attached to the next `_XSERVTransSocketWrite()` via `sendmsg()`; EAGAIN before a positive write retains the list, while any positive short write consumes it. This confirms the buffered-output association hazard described in spec section 30.29. Detailed handoff updated in `metux/wormhole-0:master/X11LIBRE_HDR_PROJECT_CONTEXT.md` (commit `64225266e71507dd56f204758b4b090caf4dde35`). Still no dynamic DIX regression or implementation change.

CI exact heads unchanged: #4230 run 45995722324 in progress; #4232 run 45995831968 in progress; #4240 run 45996097202 queued. #4231 and #4233 remain green. All PRs remain Draft/open/unmerged.


## 2026-11-27 14:15Z — Existing queued-FD reply callers

Current-master inventory found queued-FD replies in DRI3, RandR leases and MIT-SHM. They all queue with `WriteFdToClient()` before emitting their corresponding reply. Spec section 30.30 records the exact call-site inventory (Wormhole spec commit `8797047bf040aca527b0e61376a72bd3a0b145d3`). This confirms existing protocols depend on the generic next-write contract; it does not yet prove a runtime backpressure failure. No generic behavior changes are authorized by this HDR work.

Next: build a deterministic DIX-level regression for pending ordinary output + EAGAIN + FD-bearing reply, including retries, short writes, reentrancy and teardown. No such test or implementation exists yet. Detailed handoff updated in `metux/wormhole-0:master/X11LIBRE_HDR_PROJECT_CONTEXT.md` (commit `9d5d9928a945c74d0f3685695f11af4a575f6e94`).


## 2026-11-27 14:15Z — Owner scope review: Xtrans PRs narrowed

Detailed handoff and rationale are recorded in `metux/wormhole-0:master/X11LIBRE_HDR_PROJECT_CONTEXT.md` (checkpoint commit `fe1cb7131d1e125f290e879b86f3c312c3ccde37`) and spec section 30.31 (commit `97daf3b47375ae31a7705b504f5e5dd180e8fdc7`).

- #4231 rebased onto Xserver master `21d70661f216140a6080882b01d2d7bbf20191e4`, head `4bb84c5e5fa9e9dc60a113d3c60149205a269fa7`. This is a general `MSG_CTRUNC` fail-closed fix plus a live test, not merely a test. Useful generic hardening, not required for compliant small HDR FD groups.
- #4232 narrowed to receive-side HDR prerequisite only, head `6ef3a93ef2a0b43d4fc9d77bf9342143d8d12a37`: per-read FD count, receive queue OOM cleanup/failure, registered regression tests and active malloc wrapping. Removed SendFds/atomic batch queue/WriteFdsToClient/DRI3 batch conversion. Outbound send error handling deferred due DRI3 multi-FD ownership/atomicity and unresolved HDR output transport.
- Original #4232 allocation test was not in Meson or test runner and malloc wrapping was not enabled; current head fixes both. Prior green run `45995831968` on superseded head does not validate the current test.
- #4233 rebased by owner onto current master, head `d42037bb87537b3592a65eb897e0e08d430a04a2`; one job-scoped permission change; run `46011658495` queued.
- Current exact-head CI: #4231 run `46012395834` queued; #4232 run `46013405746` queued; #4233 run `46011658495` queued. All PRs remain Draft/open/unmerged.
- #4230 and #4240 still based on old master `d439c01f...`; rebase and refresh CI before merge consideration.


## 2026-11-27 14:20Z — #4232 unstacked from #4231

Correction to the previous tracker checkpoint: #4232 is now based directly on current Xserver master and is independent of #4231.

- #4231: head `4bb84c5e5fa9e9dc60a113d3c60149205a269fa7`, base master `21d70661f216140a6080882b01d2d7bbf20191e4`, exact CI run `46012395834` queued.
- #4232: head `466677ef815294c1a43f56a02def3b02e70c3217`, same master base, exact CI run `46013779628` pending. Only receive-side count/OOM handling and registered tests; no MSG_CTRUNC fix, no send API/batch queue, no DRI3 batch changes.
- #4233: head `d42037bb87537b3592a65eb897e0e08d430a04a2`, same master base, exact CI run `46011658495` queued.
- All remain Draft/open/unmerged. Detailed correction is in Wormhole handoff commit `8e68af50ca5751cd825982a948a77d7e7f91272d` and spec section 30.32 (commit `9da1b7071f6b745a1783f4b8a6ffdbab2cbf8fdd`).


## 2026-11-27 14:25Z — DIX failure-path confirmation

Current master `21d70661f216140a6080882b01d2d7bbf20191e4` `os/io.c:ReadRequestFromClient()` treats only would-block as a normal yield; any other negative Xtrans read is fatal. Thus #4231's `EMSGSIZE` and #4232's `ENOMEM` abort request reading instead of allowing a partial FD queue to contaminate later requests. Recorded in spec §30.33 (Wormhole commit `2dc22092581712b796524a70b251549374d7ba58`) and project context commit `0881e64b5c15b608ce5a190e33bed99a10d2f63c`. Source inspection only; no local build/runtime test.


## 2026-11-27 15:03Z — Xtrans FD cleanup and style review

- Applied owner-wide Xserver C conventions to new #4231/#4232 code: variables near first use where practical, braced control flow, return type and function name on one line. Durable decision: `metux/wormhole-0:master/decisions/2026-11-27--xserver-coding-style.md`.
- Xserver master is `325ba5ebb80ed97bb5387ec7b6f69d38bc40f8bb`. Both PR branches are single-commit branches based directly on it.
- #4231 head `6cd70b3a33f0b934f1dc492b158b3fa91ea0fa3e`: `MSG_CTRUNC` path closes descriptors from the truncated control buffer and also clears/closes any previously queued receive FDs. Regression seeds a pre-existing queued FD and verifies it is closed. Exact-head CI run `46022322395` pending.
- #4232 head `909a70fd4b4d03a29a60edeb24dd26cff290b31b`: `appendFd()` is now used only by `_XSERVTransSocketSendFd()`; receive queue uses `appendRecvFd()` for explicit allocation-failure reporting. Added a test for local Xtrans connection-close cleanup of unconsumed received FDs. Exact-head CI run `46022152207` pending.
- Reviewed the distinct DIX request-end cleanup: `ReadRequestFromClient()` drains remaining `client->req_fds` through `ReadFdFromClient()` and closes them. That path remains unchanged and is source-reviewed only; the new regression covers Xtrans connection teardown.
- Both PRs remain Draft/open/unmerged. No local build/test claimed.


## 2026-11-27 15:16Z — Remaining HDR/Xtrans PRs rebased

Current Xserver master is `325ba5ebb80ed97bb5387ec7b6f69d38bc40f8bb`.

- #4230 head `ac72f4d7dcfdfc6a6e4d2922a28e2cc3db4e3cdb`, run `46023298662` pending; new test code updated to owner-wide C style.
- #4231 head `6cd70b3a33f0b934f1dc492b158b3fa91ea0fa3e`, run `46022322395` queued/in progress; truncation error now also clears prior queued FDs.
- #4232 head `909a70fd4b4d03a29a60edeb24dd26cff290b31b`, run `46022152207` queued/in progress; receive OOM cleanup plus connection-close regression; appendFd remains send-only.
- #4240 head `2019df16d73b7061a8fff8b2791803e5ec355bad`, run `46023127915` queued; EDID length-aware parser integration retained and style fixes applied. It appends rawDataLen to public xf86Monitor, so inspect ABI-check result.
- All remain Draft/open/unmerged; no local build/test claimed. Spec section 30.35 and Wormhole project context contain the full checkpoint.


## 2026-11-27 15:19Z — #4231 test correction after first CI failure

- #4231 head is now `6e7a8004d053534578e5d976b4e91d45c395b3c5`, based on current master `325ba5ebb80ed97bb5387ec7b6f69d38bc40f8bb`.
- First exact-head run `46022322395` failed its Ubuntu unit test because the generic `send_fds()` test helper used the full 129-FD control length even for the one-FD seed message. Corrected it to use `CMSG_SPACE(count * sizeof(int))`.
- New exact-head runs `46023742549` and `46023735465` pending. Previous failure is superseded but no green claim yet.
- #4232 run `46022152207`, #4230 run `46023298662`, and #4240 run `46023127915` still pending/in progress. All remain Draft/open/unmerged.


2026-11-27 18:00Z owner priority update: Resume HDR as the active priority; make Xserver-core changes only when demonstrably required by HDR. The SCM_RIGHTS marker-offset formula is invalid because a coalesced recvmsg() byte count does not locate the ancillary marker (spec §30.22). #4230 transport tests, #4231 generic MSG_CTRUNC hardening and #4232 per-read FD-count/OOM handling are parked as low-priority separate work; preserve DRI3 FIFO and do not implement generic Xtrans/DIX changes absent a concrete HDR protocol requirement.

Current Xserver master: 9b99e420eab37f57ac69a733d809782ed99791fe. Stage-0 PR #4240 rebased onto master as one signed-off commit, head 865d56ccb91e7c202f6a4b8930a1e9493c52fe74; branch feature/edid-hdr-bounded-capabilities. Compare verified exactly six intended EDID/DDC/modesetting/test files, no unrelated master changes reverted. New exact-head CI runs 46045249263 and 46045246277 are queued. PR remains Draft/open; no merge or local build/test claimed. This is read-only EDID/CTA/HDR sink capability parsing only. Next: poll exact-head CI, then continue Stage-1 output capability/mode design; RandR/output policy remains an owner decision gate.


2026-11-27 18:10Z Stage-1 source audit: current modesetting generic RandR property path ignores all DRM blob properties (so HDR_OUTPUT_METADATA is omitted), and range/enum setters use drmModeConnectorSetProperty rather than an atomic transaction while ignoring the ioctl return code. The dedicated atomic connector property table currently registers only CRTC_ID; no Colorspace, max-bpc or HDR metadata property is committed. A correct HDR path therefore needs DDX-local atomic state/blob handling, but implementation is blocked on the owner's RandR output-configuration and compositor final-frame metadata decisions (§9.2/§9.3). No code changed. PR #4240 exact head 865d56ccb91e7c202f6a4b8930a1e9493c52fe74 has runs 46045249263 and 46045246277 active; ABI check still in progress at last poll.


## 2026-11-28 — HDR transport and Go testbed owner decision

- Owner directs HDR to use the established DRI3 FD contract exactly: Xtrans FIFO, `SetReqFds()` / `ReadFdFromClient()`, and `WriteFdToClient()` before replies. No HDR-only bounded reads, per-read counts, flush/retry logic, or additional transport hardening/tests. The source-level scenario in spec §30.41 is explicitly not an HDR blocker; spec §30.42 supersedes it.
- XCB/xcbproto is deferred. Protocol experiments and test programs belong in `X11Libre/go-x11proto`, all in Go. Current `master` is `e2c8cbf10b6d402978ed5d31ea6b9af3993e353e`; the Go connection has no SCM_RIGHTS support yet.
- The documented `staging` branch is absent from the live branch list. Creating it through the available GitHub integration was rejected with HTTP 403. No code was changed. Await branch restoration or owner authorization to work on another branch.
- Stage-0 EDID PR #4240 remains Draft/open pending owner merge decision; latest exact-head CI for `cb8226e...` had all executed required jobs green, with three optional platform jobs skipped.


## 2026-11-30 — HDR continuation: Go FD receive path

- Xserver master is `ecdf3f47c4ebdeb9d0430ec3259383fdd64326b8`.
- Stage-0 EDID integration PR [#4240](https://github.com/X11Libre/xserver/pull/4240) remains Draft/open at head `6ceb203033a8e5f344e8bd77a6679a640e672752`, based directly on current master. Exact-head run `46414221203` (#21792) passed all required build, unit/ASan, ABI, Valgrind/pyxtest, driver/platform and DCO jobs; Arch, Cygwin and macOS were skipped. PR body updated to cite this exact head. No merge authorization given.
- In `X11Libre/go-x11proto`, PR #7 is merged. Master is `af7e568c1df0828f8198f743a50657642119bbc3`; its exact-head CI was green.
- New Draft PR [#11](https://github.com/X11Libre/go-x11proto/pull/11), branch `feat/unix-fd-receive`, current head `ec459b6d5eef96d4e3a1ab5d73f438b65214c112`, adds server-to-client SCM_RIGHTS reception through a DRI-style connection FIFO and public `X11Conn.ReadFDs(count)`. No request/reply association or extra HDR transport guarantees are introduced. Tests include multi-FD groups, FIFO ordering, synthetic reply delivery through `readLoop`, insufficient/invalid counts, and connection-close cleanup.
- Exact-head push CI run `46482242765` and PR CI run `46482260821` are queued. Previous superseded heads had unit and XTS jobs passing; lint failed only because of extra blank lines, corrected in current head. Keep PR #11 Draft until exact-head CI and review finish; do not merge without explicit owner approval.
- The documented `staging` branch remains absent. A dedicated branch was created from current master after the owner's instruction to continue testbed work; master itself was not modified.
- Continue Go-only protocol/testbed work; XCB/xcbproto remains deferred. Do not freeze or implement the HDR wire ABI until owner decisions for source-description attachment (§6.3), compositor opt-in/fallback (§10), RandR output mode configuration (§9.2), and final composed-frame metadata authority (§9.3) are resolved. Keep Xserver-core changes limited to demonstrably necessary HDR work and use existing DRI3/Xtrans FD FIFO unchanged.


### 2026-11-30 18:20Z — Go FD receive exact-head push CI

PR #11 head `ec459b6d5eef96d4e3a1ab5d73f438b65214c112` remains Draft/open, one commit and four files. Exact-head push run `46482242765` completed green: build, gofmt, go vet, unit tests and XTS against Xvfb and Xephyr all passed. Exact-head PR-triggered run `46482260821` remains queued. Do not mark ready or merge until that run completes and the owner reviews/approves the change.


### 2026-11-30 18:22Z — Go FD receive PR fully green

PR #11 head `ec459b6d5eef96d4e3a1ab5d73f438b65214c112` remains Draft/open, one commit, four files. Both exact-head push run `46482242765` and PR run `46482260821` completed green: build, gofmt, go vet, unit tests, XTS against Xvfb and XTS against Xephyr. Implementation reviewed; keep Draft until explicit owner decision to move to review/merge. No merge performed.


## 2026-12-01 live checkpoint

- Xserver master: `ecdf3f47c4ebdeb9d0430ec3259383fdd64326b8`.
- PR #4240 is open, Ready for review (not merged), exact head `9fb16af55f5a659ac5b501ae25c78088794cc9e9`; exact-head CI #21847 passed all required jobs, with Arch/macOS/Cygwin skipped.
- Integration branch `feature/hdr-color-management` is based on current master and carries the same patch/tree in one `PR #4240:` commit `3bbf57e3d2ce983167d1b006f59d8a3bafc3af45` (1 ahead, 0 behind).
- go-x11proto PR #13 (SysV MIT-SHM XTS) is merged at `b4fce22c163fc90ed651d52960d13ac94626903a`. PR #12 remains Draft at `e341f0e6e18e66441e056581fca1b72fbc3f6f71`, exact-head CI run #408 passed, but its branch is one commit behind master and should be rebased before further review.
- Present/KMS source audit and multi-CRTC partial-submit findings are recorded in Wormhole master spec §30.45, commit `acd103647163124b9968b403e9fbd1f35f34581f`. The unresolved owner choice is single-active-CRTC v1, independent per-CRTC partial outcomes, or one multi-CRTC atomic request. No source/ABI implementation was made.

## 2026-12-01 owner-decision synchronization

- Wormhole is the shared noticeboard, not a PR workflow. Wormhole PRs #4/#5 were closed unmerged after their content was migrated directly to metux/wormhole-0:master; future design changes go directly to master files.
- Owner-approved output API direction: typed, versioned Color Management requests for output colorspace/EOTF/component depth; RandR remains mode/geometry and read-only capability/effective-state visibility. Exact wire ABI remains open.
- Owner-approved final-frame metadata authority: negotiated color-managed compositor supplies final composed-frame metadata; Xserver validates and binds it atomically to the physical KMS presentation. Dynamic metadata deferred from v1; mixed SDR/HDR aggregation remains open.
- Wormhole master spec sections: §30.45 authority, §30.46 Present companion proposal, §30.47 Present/TearFree audit, §30.48 conservative fail-closed v1 candidate, §30.49 detailed multi-CRTC partial failure.
- go-x11proto PR #13 is merged at b4fce22c163fc90ed651d52960d13ac94626903a. PR #12 remains Draft; its updated doc head is 2d526d10069189c1d13c32c2efc922d6ebf70f67, but branch is one commit behind master and requires rebase plus fresh exact-head CI.
- Owner decision completed: metadata-bearing Present v1 is restricted to exactly one active CRTC. More than one active CRTC is rejected/skipped before submission; cloned connectors sharing one CRTC may be eligible. Retain direct-flip-only, atomic-KMS-only, no copy/TearFree metadata path, and no untagged fallback. Ordinary non-metadata Present remains unchanged. This policy does not itself authorize Xserver implementation.

Normative record: `metux/wormhole-0:master/X11LIBRE_HDR_COLOR_MANAGEMENT_SPEC.md` §§30.49–30.50 and `decisions/2026-12-01--hdr-single-crtc-present-v1.md`.

## 2026-12-01 — Present v1 policy approved

The owner approved the single-active-CRTC gate for metadata-bearing Present v1. The decision is recorded in Wormhole master. The code-level Present/modesetting plan and asynchronous-abort blocker are now recorded in spec §30.51. No Xserver source or ABI change has been made.


### 2026-12-01 — Present v1 implementation audit

Wormhole spec §30.51 now records the source-level plan. Current Present core
falls back from failed direct flip to copy and possibly TearFree fake-flip;
metadata-bearing requests therefore need Skip gates for both initially
flip-ineligible vblanks and DDX direct-flip rejection. Reuse
`present_vblank_scrap()` plus `present_execute_post()` after acquire-fence
readiness and before copy/fake-flip/KMS work.

Modesetting's `xf86_crtc_on()` predicate (enabled + DPMS On) matches the
CRTC fan-out loop. The exact-one-CRTC gate should be checked in the metadata
Present callback and rechecked immediately before the first
`queue_flip_on_crtc()` call. Keep `present_screen_info` layout unchanged;
use internal immutable vblank metadata and DDX-owned copy/blob lifetime.

Abort-path refinement: synchronous `ms_do_pageflip()` failure is the
safe future Skip point (Present still owns the vblank). A later
`ms_present_flip_abort()` is only DDX queue-bookkeeping cancellation and
does not prove KMS did not accept/complete the flip. Do not report Skip/Idle or
release scanout resources from it until a queue-retirement/reconciliation
protocol is designed. See Wormhole spec §30.51. No Xserver source or ABI
change has been made.


Implementation gate clarification: the one-shot companion request in Wormhole
spec §30.46 remains a proposal; exact wire fields and compositor authorization
are not approved. Also, a modesetting DDX queue abort is not proof that KMS did
not accept/complete a pageflip. The spec §30.51 audit therefore forbids
translating `ms_present_flip_abort()` directly into Present Skip/Idle or
releasing scanout resources. The next code work depends on resolving the
metadata association API and a safe DDX queue-retirement/reconciliation model.


### 2026-12-01 — Present metadata association direction approved

Owner approved the API direction now recorded in Wormhole master spec §30.46 and decision `decisions/2026-12-01--hdr-present-metadata-association-direction.md`:

- Separate Color Management companion request; existing Present wire protocol unchanged.
- Pair bounded typed v1 static final-frame metadata with the following `PresentPixmap` using target Window + exact `CARD32` serial.
- One pending record per client; consume once; mismatch fails closed and discards; reject a second armed request; clear on disconnect and Window destruction/reuse.
- After pairing, bind immutable metadata to the server's unique internal Present event/frame identity.
- This is direction-only approval. Exact wire fields/encoding, version/opcode, errors, compositor authorization/negotiation, generation handling and implementation remain open.

Next design blocker is a safe modesetting DDX pageflip queue retirement/reconciliation model. An asynchronous queue-abort callback is not proof KMS rejected/did not complete a submitted flip; it must not trigger Present Skip/Idle or release pixmap/metadata/blob resources prematurely. Preserve the v1 boundaries in spec §§30.50–30.51. No Xserver code or ABI changes have been made.


### 2026-12-01 — Accepted pageflip queue-retirement audit

Wormhole spec §30.52 now records a deeper source audit against Xserver master `ecdf3f47c4ebdeb9d0430ec3259383fdd64326b8`:

- Vblank queueing marks `kernel_queued`; accepted modesetting pageflips currently do not.
- During `ms_vblank_close_screen()`, an accepted pageflip can therefore be removed immediately by `ms_drm_abort_scrn()`, invoking `ms_pageflip_abort()` even though KMS may still apply it.
- Merely setting `kernel_queued` is insufficient because aborted entries skip their normal handler on later DRM event delivery. A separate physical-retirement callback/state owner is needed.
- The DRM event confirms the new frame became scanout; that frame remains current until a later confirmed commit/disable transition. Screen regeneration cannot discard its lifetime state.
- `ms_drain_drm_events()` is not a simple fix: it waits on the global queue and must account for vblank entries, disabled CRTCs and lost events.

No source changes or implementation authorization. Next design task: separate logical Present cancellation from accepted KMS submission and current-scanout lifetimes, with bounded screen-generation/device-loss/missing-event behavior. See Wormhole spec §30.52.


### 2026-12-01 — DRM atomic-state reference ownership refinement

Wormhole spec §30.53 audits Linux master `19cc08c1a6a650f8e54c0461ff198be6448f425d`:

- Generic DRM connector atomic handling for `HDR_OUTPUT_METADATA` references the property blob in connector state. The userspace blob ID can be destroyed after successful commit without clearing the active metadata.
- Plane state references the framebuffer while it is active. Atomic state retains old/new state references through commit/flip completion.
- A successful nonblocking commit return means accepted, not scanout complete.
- Kernel FB/blob references are distinct from Xserver Present/client ownership. Present Idle/release must not be sent while the pixmap may still be scanned out. The flip event makes the new frame current; a later confirmed replacement retires it for reuse.

The DDX need not necessarily retain the userspace blob ID for the entire scanout interval, but must track effective metadata as needed and preserve Present pixmap ownership until safe reuse. The accepted-event queue retirement blocker remains. No Xserver code/ABI change.


### 2026-12-01 — Candidate static final-frame metadata value

Wormhole spec §30.54 now contains a proposal (not approved) for a bounded v1
value semantically matching CTA-861 Static Metadata Type 1 / DRM
`hdr_metadata_infoframe`: EOTF, RGB mastering primaries, mastering white point,
max/min mastering luminance, MaxCLL and MaxFALL. Candidate fixed-point units
mirror Linux UAPI semantics, but the X extension must define its own stable
enums and field encoding rather than exposing DRM structs.

Owner review remains required for zero/unspecified semantics, range and
cross-field validation, EOTF match with committed output configuration,
configuration-generation protection, and Type 1-only v1 scope. No field schema
or wire encoding has been approved.


## 2026-12-01 — Physical retirement architecture approved and implemented as candidate

Owner approved both open §30.84 items: independent entity-owned physical event
lookup and entity-owned per-CRTC current-scanout state. The live DRM CRTC/plane
queries remain as an additional conservative retirement check.

Current implementation:
- Xserver repo: `X11Libre/xserver`
- Branch: `feature/hdr-color-management`
- HEAD: `9687a6f15373145c085a05ef36ed64b44d2ee821`
- Compare: 38 ahead / 0 behind master
- PR #4240: untouched; team review continues independently.

The entity ledger now matches physical events by DRM stream ID + sequence,
without relying on `ms_drm_queue` or `ms_flipdata`. The logical queue is
generation-scoped and is discarded on generation reset; accepted physical
records survive. Per-CRTC current scanout is seeded on attach, updated on
physical pageflip completion, refreshed after synchronous modeset/DPMS/disable,
and invalidated on stream change. Retired FBs are stream-scoped and remain
quarantined when completion or query safety is uncertain.

Unit coverage was extended for pending target protection before latch,
physical completion after logical cancellation, stream/sequence mismatches,
accepted-only completion, and current-scanout guards. Existing logical
multi-CRTC completion tests remain registered. **No build or test execution
has been performed; no CI run is available.** VKMS/hardware integration cases
remain outstanding, including query failure, event loss, reattachment with
pending submissions, TearFree/rotation teardown and cursor lifetime.

Durable owner decision and implementation checkpoint:
- `metux/wormhole-0:master/decisions/2026-12-01--hdr-ddx-physical-retirement-ledger.md`
- Wormhole master spec §30.91 and HDR context §30.91
- Wormhole master commit `bb6517cc7a85fe59675ae2ea10b2934cffd19cdb`

This is an approved architecture and an implementation candidate, not merge
approval. Next: obtain a real build and run the registered Xorg unit suite,
then add/run VKMS or hardware integration coverage before considering merge.


### 2026-12-01 — CI findings and late-event scanout reconciliation

Current Xserver branch HEAD:
- feature/hdr-color-management: 4face90eada476203efefde47290a929dfe4a3ab
- 41 ahead / 0 behind master
- Exact-head push workflow: 46709726276 (pending/in progress at checkpoint).

CI caught and fixes applied:
- 9687a6f: test file lacked <stddef.h> for NULL. Fixed in 7296c09;
  Alpine build passed on that intermediate commit.
- 76a16f6: RHEL 9/10 -Werror=unused-variable in
  drmmode_shadow_fb_destroy(). Removed both unused locals in 4face90.

Physical completion now queries the CRTC's observed current FB on the event,
rather than writing the event's historical target FB into current scanout.
This prevents a late event from overwriting a newer synchronous modeset.
Query failure invalidates the per-CRTC snapshot; the physical record is
consumed and the retirement sweep remains conservative. Unit tests cover
late-event/newer-mode and query-failure cases.

Do not mark CI green until run 46709726276 completes on exact HEAD. No merge;
PR #4240 remains untouched. Next: exact-head CI result, then VKMS/hardware
integration coverage for event loss, query failure, stream reattach,
multi-CRTC partial completion and TearFree/rotation teardown.


### 2026-12-01 — Second CI warning fixed

Current Xserver branch:
- feature/hdr-color-management
- HEAD 75f4fd39bc636c733c62d499cc4c6104df8078c3
- 42 ahead / 0 behind master
- Exact-head push workflow run 46710267351 pending.

Run 46709726276 confirmed Alpine success. RHEL 9 and RHEL 10 reached
vblank.c and reported one remaining -Werror=unused-variable: a scanout
pointer declaration left behind after invalidation was factored into a helper.
Removed in 75f4fd3. The earlier drmmode_display.c unused locals were removed
in 4face90 and that translation unit compiled in both RHEL jobs.

Do not mark CI green until run 46710267351 completes on exact HEAD. No merge;
PR #4240 remains untouched.

### 2026-12-01 — Exact-head CI green; physical integration-test planning

- Refreshed Xserver branch `feature/hdr-color-management`: 42 commits ahead /
  0 behind `master`, with `master` at
  `ecdf3f47c4ebdeb9d0430ec3259383fdd64326b8`. Candidate HEAD remains
  `75f4fd39bc636c733c62d499cc4c6104df8078c3`.
- Exact-head Actions run `46710267351` is complete: 26 jobs total,
  21 successful and 5 skipped; no failed jobs. The Ubuntu job ran the Xorg
  unit suite (`xserver:unit` OK) and the Xephyr GLAMOR XTS suite (44/44
  Meson tests completed successfully). The unit binary includes
  `modesetting_pageflip_state_test`. This validates compilation and the
  existing pure-state tests, not the live entity ledger or DRM retirement
  path.
- PR #4240 remains open and untouched; the HDR integration branch is separate.
- VKMS feasibility review: current upstream `vkms_driver.c` advertises
  `DRIVER_MODESET | DRIVER_ATOMIC | DRIVER_GEM`, not `DRIVER_RENDER`.
  It is useful for KMS pageflip/vblank, CRTC/plane query and configurable
  multi-CRTC/plane smoke tests, but a plain Xorg-on-VKMS test must not be
  assumed to execute the modesetting DDX's GLAMOR-only pageflip implementation.
  Prove GLAMOR initialization on VKMS before treating it as DDX integration
  coverage.
- Next validation work: expose the production entity-ledger/retirement policy
  through a small testable internal seam with injectable DRM query outcomes;
  cover lost events, CRTC/plane query failures, stream reattach, partial
  multi-CRTC completion, and TearFree/rotation teardown. Add a VKMS KMS
  smoke test for real event/plane behavior, then run the GLAMOR DDX path on
  supported hardware (or prove the VKMS path reaches it). Do not merge based
  on the current CI run alone.

### 2026-12-01 — Injectable FB-retirement decision tests (§30.94)

On `X11Libre/xserver:feature/hdr-color-management`, added a narrow test seam
for the production FB-retirement decision:

- New `pageflip_retirement.h` owns the decision to retain or release an FB.
  It takes injectable CRTC/plane FB-query callbacks, and is used directly by
  `drmmode_display.c`.
- The production DRM callbacks preserve the existing CRTC `buffer_id`
  semantics and release queried DRM objects on every successful query.
- Nine new unit cases cover stale-stream rejection without queries, cached
  current-scanout protection, pending pageflip target protection, CRTC and
  plane query failures, active CRTC/plane references, successful retirement
  only after all queries complete, and zero-FB rejection.
- The decision helper is shared by production and tests; no duplicate test
  implementation of the policy was introduced.

Commits:
- `8280404c7927433e8756d13d0ecd87d439e37b32` initial test seam and cases.
- `939a88b5719f12eaf13af8a1e93ad15c1216a2c7` preserve CRTC FB query semantics.
- `b816647b532360f2e4e5e835844e4b71e60c6b4b` order test helper definitions.

Current branch HEAD: `b816647b532360f2e4e5e835844e4b71e60c6b4b`,
45 ahead / 0 behind master `ecdf3f47c4ebdeb9d0430ec3259383fdd64326b8`.
The branch ref was verified after the fast-forward update.

No local build/test was run. GitHub Actions has no run associated with this
new head yet: the last observed push run is for prior head
`75f4fd39bc636c733c62d499cc4c6104df8078c3` (run `46710267351`).
The new unit cases are therefore added but unbuilt/unrun. Do not mark the
branch CI-green or merge on this basis.

Remaining: extend tests to the actual entity pending-event ledger lifecycle
(lost/late event, stream close/reopen and reattach, sequence collision and
multi-CRTC completion), then cover TearFree/rotation teardown and validate
the VKMS/hardware integration boundary. PR #4240 remains untouched.

Follow-up in the same validation step:
- Commit `474007e27fd9526d8817cfb7704d42ca5aa1bc4d` factors the production
  stream-ID advance and pending-event identity predicates into the shared
  `pageflip_state.h` helpers. `vblank.c` now uses those exact helpers for
  stream close/reopen identity and pending-event lookup.
- Three more unit cases cover zero-skipping stream-ID rollover, strict
  stream+sequence event matching, and old-stream pending FB records not
  protecting a same-numbered FB on a reopened stream.
- Standalone compile/run of the two new pure helper headers with
  `cc -std=c11 -Wall -Wextra -Werror` passed. This is not a full Xserver
  build and does not execute the registered Xorg unit suite.
- Current branch head is now `474007e27fd9526d8817cfb7704d42ca5aa1bc4d`
  (46 ahead / 0 behind master). Exact-head Actions run `46717415656` has
  started and is still in progress; the Ubuntu, ASan, Valgrind, ABI and
  platform jobs are running. Do not treat it as green until completion.

### 2026-12-01 — VKMS integration boundary rechecked against current Linux source

Current Linux `master` VKMS sources confirm:

- `vkms_driver.c` advertises `DRIVER_MODESET | DRIVER_ATOMIC | DRIVER_GEM`,
  but not `DRIVER_RENDER`. Therefore VKMS cannot establish that the
  modesetting DDX's GLAMOR-gated pageflip submission path was exercised.
- VKMS does implement `drm_atomic_helper_page_flip`; its CRTC atomic flush
  arms vblank events and the commit tail generates fake vblanks. It is suitable
  for real KMS event, CRTC and plane-query smoke coverage.
- The default config has one CRTC and a primary plane, with cursor and
  writeback enabled by default and overlay controlled by a module option.
  Configfs can construct multi-CRTC/multi-plane devices.
- Kernel VKMS documentation recommends IGT with
  `IGT_FORCE_DRIVER=vkms`, including `kms_flip` subtests. A useful smoke
  matrix is one-CRTC pageflip/vblank plus a configfs multi-CRTC device with
  primary/overlay/cursor plane queries.

This is kernel-source inspection only; no VKMS device or IGT test was run.
Keep VKMS results explicitly scoped to KMS behavior, not DDX GLAMOR coverage.
Hardware GLAMOR testing remains required for the actual DDX pageflip path.

### 2026-12-01 — Preserve DRM stream identity across passed-masterfd detach (§30.77)

A follow-up lifecycle audit caught a mismatch with normative spec §30.77:
`FreeScreen()` closed the modesetting duplicate of `xf86DRMMasterFd` and
incorrectly called `ms_drm_entity_fd_closed()`, advancing `drm_stream_id`.
The inherited original descriptor keeps the same DRM `struct file` and event
queue alive, so accepted events queued during the detached interval must still
match their original entity-ledger records after re-dup.

Fixed on the HDR branch:
- Added `ms_drm_entity_fd_detached()`: closes/detaches the duplicate, sets
  the tracked numeric FD to absent and invalidates cached scanout, but
  preserves the underlying DRM stream ID.
- `FreeScreen()` uses the detach path for `MS_DRM_FD_PASSED`. Actual
  `MS_DRM_FD_CLOSE_HW` / `MS_DRM_FD_DRM_CLOSE` still use
  `ms_drm_entity_fd_closed()` and advance the stream ID.
- Added shared pure helper `ms_pageflip_stream_id_after_fd_close()` and two
  regression cases: passed-masterfd close/re-dup preserves pending event
  identity; true stream close advances identity and rejects the old event.
- Standalone strict compile/run of the stream-identity helper passed. Full
  Xserver tests are not yet run.

Commit: `44a621e12e1bdda9ae6748db8a1eef8b0acc4e70`.
Current branch HEAD: `44a621e12e1bdda9ae6748db8a1eef8b0acc4e70`,
47 ahead / 0 behind master. Exact-head Actions run `46718254797` is pending.
The prior run `46717415656` targets superseded head `474007e`; do not use
it as final validation for this change.

### 2026-12-01 — Injectable physical-event CRTC query (§30.95)

Extended the test seam from retirement decisions to physical pageflip completion:

- `ms_pageflip_physical_complete()` now receives an injectable CRTC-FB query
  callback. The production entity-ledger event handler uses the same helper
  and a DRM-backed callback.
- Stream/sequence mismatch and unaccepted submissions are rejected before
  querying DRM; query failure returns `QUERY_FAILED` without changing the
  scanout snapshot; success commits the observed CRTC FB (not the historical
  pageflip target).
- Updated regression tests assert callback call counts, queried CRTC ID,
  observed-FB update, mismatch/no-query, unaccepted/no-query and query-failure
  behavior.
- Strict standalone C11 compile/run of the physical-event and stream-identity
  helpers passed with `-Wall -Wextra -Werror`. This is not a full Xserver
  build or registered unit-test execution.

Commit: `0865b622f9c7848b994c2dd4d7e507470a4bc0da`.
Current branch HEAD: `0865b622f9c7848b994c2dd4d7e507470a4bc0da`,
48 ahead / 0 behind master `ecdf3f47c4ebdeb9d0430ec3259383fdd64326b8`.
Exact-head Actions run `46718680965` is pending; run `46718254797` on
the immediately preceding `44a621e` is still in progress. Do not claim CI
green until the exact-head run completes.

Follow-up testability improvement:
- Commit `72e7158569011190ae15648c69fcd8af62a7f9b5` factors the production
  stream-open decision into `ms_pageflip_stream_after_fd_open()`. It exposes
  both the resulting stream ID and whether the underlying stream changed;
  `vblank.c` uses it directly.
- Three additional tests cover first open, re-dup after a detached passed FD
  (same stream ID), and replacement of a still-live FD (new stream ID).
- Current branch head is `72e7158569011190ae15648c69fcd8af62a7f9b5`,
  49 ahead / 0 behind master. The current visible Actions run
  `46718680965` still targets superseded head `0865b62`; a run for
  `72e7158` has not appeared yet. No exact-head CI result is available.

Exact-head CI update: Actions run `46718960805` has now been created for
`72e7158569011190ae15648c69fcd8af62a7f9b5`. It is pending/queued; no
results yet. The earlier `0865b62` run is superseded and must not be used as
the validation result for the current branch.

### 2026-12-01 — Code-style/documentation pass for the new test seam

Applied the workspace `coding-style-xserver` rules to the new helpers:
documented the production DRM query callbacks and detach API, made new
function declarations follow the required return-type/name layout, and
documented the pure stream/event/retirement helper contracts. No behavior
change intended.

Commit: `f54bb1fd098fdb9cb729d2f82192384f8fe50709`.
Current branch HEAD: `f54bb1fd098fdb9cb729d2f82192384f8fe50709`,
50 ahead / 0 behind master. The visible Actions run
`46718960805` is still on the previous `72e7158` head; no exact-head
result for `f54bb1f` is visible yet.

### 2026-12-01 — DCO trailers corrected before PR submission

The `xlibre-pr-workflow` skill confirms `xx-make-pr` cherry-picks the
incubator commits verbatim; it does not add sign-off trailers. All eight
commits created in this session therefore needed explicit DCO trailers.
Rebuilt only those eight commits with
`Signed-off-by: Enrico Weigelt <info@metux.net>`, preserving each commit's
tree and order. The base `75f4fd3` and all earlier branch history were left
unchanged. The final tree SHA is unchanged from the pre-rewrite tip.

New signed-off branch HEAD:
`7b006991d6a2ffab88076115e031a50c34e4d3a7`.
The branch ref was updated with an expected-old-SHA guard after verifying
that the previous tip was exactly `f54bb1f`; no concurrent branch changes
were present. The old Actions run `46719889983` targets the unsigned
pre-rewrite SHA and cannot validate the rewritten commits. Await an exact-head
run before considering the branch validated.

Exact-head CI update after the DCO-safe history rewrite: Actions run
`46720454858` now targets signed-off HEAD
`7b006991d6a2ffab88076115e031a50c34e4d3a7` and is pending. The prior
`46719889983` run targets the superseded unsigned history and is not a
valid acceptance result.

### 2026-12-01 — Final static review before exact-head CI

- The Xorg unit registration now contains 31 pageflip-state tests, including
  partial multi-CRTC completion, late physical events, stream/sequence
  collisions, passed-masterfd detach/re-dup, injectable CRTC/plane query
  failures, active scanout/plane protection and safe retirement.
- Re-scanned all modified C sources/headers: no trailing whitespace and no
  tabs in the touched files. No local full Xserver build is claimed.
- Signed-off exact HEAD remains `7b006991d6a2ffab88076115e031a50c34e4d3a7`.
  Exact-head Actions run `46720454858` is in progress. At the last poll,
  the Ubuntu and ASan jobs were still installing prerequisites; no test result
  had completed yet.

### DCO audit of the full HDR integration range — action required before PR

A full GitHub commit-list audit of the 50-commit range from master to the
current HDR branch found 29 commits without a `Signed-off-by` trailer. The
eight commits created in this session are now signed off; the 29 missing
trailers are on earlier commits already present at the start of this session.
The Xserver `check-pr-signoff-action` runs on PRs and checks the PR commit
range, so submitting the whole integration range as-is risks DCO failure.

No rewrite of those earlier commits has been performed. All 29 are authored
under the same account/email, but rewriting the existing 42-commit history is
a broader force-update than the eight-commit correction already done. Obtain
owner approval before rewriting those older commits; alternatively define a
PR commit selection that excludes them only if all selected dependencies are
already present on its upstream base.

Exact-head CI progress for `7b006991` / run `46720454858`: 9 jobs have
completed successfully (FreeBSD, DragonFlyBSD, OpenBSD, macOS, Alpine,
RHEL 9, RHEL 10, Gentoo dependency image and Gentoo build); 12 remain in
progress, with no failures observed. Ubuntu build/test, Ubuntu-no-GBM,
Valgrind, ASan and ABI checks are still running. This is progress only, not a
green CI result.

CI progress update for exact-head run `46720454858`: 12 jobs now completed
successfully, 9 remain in progress, none failed. The ASan job has completed
prerequisite installation and is compiling the unit-test binary; the actual
ASan test step is still pending. Do not mark CI green yet.

CI progress update: exact-head run `46720454858` now has 13 successful jobs
and 8 still in progress, with no failures. The `xserver-unit-asan` job has
completed successfully (ASan unit-test binary build plus its configured
request-path test). The standard Ubuntu build/test and ABI checks are still
in progress; the registered `xserver:unit` suite is not yet confirmed.


## 2026-12-05 — Exact-head CI follow-up

- HDR branch `feature/hdr-color-management` is at `01ce9fd5ff71e199f9bd42a59719b1ab70f11a41`; master `93f5e4ff15845291a264403dbc2ec5506e24e281`; merge base `65f586fd00ef2056f84e8747ec20bd41ba129d48`. Compare: 137 ahead / 18 behind; not rebased.
- Reconcile overlapping master changes in `Xext/composite/compalloc.c`, `hw/kdrive/ephyr/hostx.c`, `test/meson.build` during the next controlled rebase.
- Prior exact-head CI `47420261058` exposed duplicate-primary validation failure at `test/iris-color.c:51` and Xvfb/Xephyr `dixGetPrivateAddr: key->initialized` aborts in XTS/Go-XTS. Standalone unit tests passed. FreeBSD ended with SSH exit 1 during its VM run.
- Fix commits: `adc6c426ad97514bea4de55fce3a4ebddfd6624f` rejects exactly duplicated RGB primaries without choosing an open near-singularity tolerance; `01ce9fd5ff71e199f9bd42a59719b1ab70f11a41` guards IRIS screen-private lookup when the DIX key is not registered. The latter remains unverified pending CI.
- Exact-head CI run `47558493280` was queued at last check. Do not mark the branch green until all required checks complete.



## 2026-12-05 — CPU RGB reference transform

- Added `IrisColorTransformBuildRgbToRgb()` in `Xext/iris/iris_color.c` / `.h`, commit `cb23c90e0deab7d4ae2cdfb9ebda2ebfa90c28a5`. It builds a double-precision linear RGB-to-RGB matrix from source primaries/white to caller-supplied destination primaries/white. For differing whites it applies full linear Bradford; equal xy white coordinates bypass CAT exactly.
- The matrix stage explicitly expects transfer-decoded RGB and normalized component code range. It does not decode sRGB/PQ, normalize Studio-Swing, apply relative-white luminance policy, clamp gamut excursions, or process alpha. This preserves the separation of transfer, range, luminance, gamut and alpha semantics. The API takes destination chromaticities explicitly, so it does not decide canonical D65 precision.
- Matrix inversion rejects exact singularity and non-finite results but applies no near-singularity threshold; numeric conditioning remains an open policy decision. The result parameter is unchanged on failure.
- Commit `6a4149216344635c234329ab6de72ae39b79eb67` adds numerical sRGB→BT.2020/D65 and sRGB/D50→BT.2020/D65 reference checks, same-space identity, adapted-neutral preservation, and failure-output preservation.
- Exact-head push CI run `47562052737` for `6a4149216344635c234329ab6de72ae39b79eb67` was queued at last check (20 build/unit/ABI/platform jobs queued; Signed-Off-By push check skipped). Prior run `47558493280` on `01ce9fd5` was cancelled after the subsequent push; it did not verify the private-key guard. No local build/test is claimed.
- Current branch HEAD `6a4149216344635c234329ab6de72ae39b79eb67`; master `93f5e4ff15845291a264403dbc2ec5506e24e281`; compare is 138 ahead / 18 behind with merge base `65f586fd00ef2056f84e8747ec20bd41ba129d48`. No rebase or merge was performed. The available GitHub connector has no rebase operation and the local container cannot resolve github.com, so an actual Git rebase cannot be performed from this session. Do not substitute a merge or synthetic single-commit tree. Rebase still needs a machine with remote Git access and careful conflict resolution in `Xext/composite/compalloc.c`, `hw/kdrive/ephyr/hostx.c`, and `test/meson.build`.
- No PR #4240 changes were made. The wire ABI and complete Surface capability gate remain closed. Next: await exact-head CI, root-cause the DIX private-key assertion (not yet verified fixed), then continue staged transform implementation without mixing in transfer decoding/range/luminance/alpha.



### CPU transform follow-up — 2026-12-05

- Follow-up commit `2ca83555becea4b8ba1ee0054eef5bc1f3b18fa7` replaces `fabs()` in the standalone matrix test with a subtraction-based tolerance comparison, avoiding an extra libm link dependency. It retains the D50→D65 numerical Bradford matrix assertions introduced in `6a4149216344635c234329ab6de72ae39b79eb67`.
- Current branch HEAD is `2ca83555becea4b8ba1ee0054eef5bc1f3b18fa7`; compare against master: 140 ahead / 18 behind; merge base remains `65f586fd00ef2056f84e8747ec20bd41ba129d48`.
- Exact-head push run `47562140673` is queued; all 20 build/unit/ABI/platform jobs were queued at the last poll. The previous run `47562052737` was cancelled after the subsequent test-only push. No local build/test is claimed.
- The CPU matrix API remains reference groundwork only; no rendering path or Surface capability is wired to it.


### Transfer and component-range CPU stage — 2026-12-05

- Added IrisColorComponentNormalize() and IrisTransferDecode() in commit 6037f7deb8d60bf2701a76c2e91e6221f655889c. Full Range uses code/(2^n-1); RGB Studio-Swing uses the owner-approved affine 16/235 mapping scaled by component width, without clamping superblack/superwhite. Alpha remains outside this RGB path.
- Transfer decoding implements Linear (preserve extended values), extended sRGB (including negative and >1 values), and ST 2084/PQ with the mandated [0,1] clamp immediately before EOTF and absolute output in cd/m². HLG remains unsupported. Non-finite inputs and non-finite results fail without modifying output parameters.
- Added endpoint, superblack/superwhite, 10-bit Studio-Swing, sRGB, and PQ reference tests. libm is linked where available for pow()/fmax() in both IRIS and the standalone test.
- This code remains CPU reference groundwork and is not wired into the Surface producer, rendering policy, or FP16 buffer path. Alpha unpremultiplication/premultiplication and non-finite FP16 policy remain separate work.
- Current branch HEAD: 6037f7deb8d60bf2701a76c2e91e6221f655889c; master: 93f5e4ff15845291a264403dbc2ec5506e24e281; compare: 141 ahead / 18 behind; merge base 65f586fd00ef2056f84e8747ec20bd41ba129d48. Exact-head push CI run 47562309945 was queued at last poll (20 build/unit/ABI/platform jobs queued). No local build/test is claimed.
- The actual rebase remains outstanding; no merge or synthetic tree replacement was used. The current session has no functioning Git transport to GitHub and the connector exposes no rebase operation.


### DIX private-key assertion follow-up — 2026-12-05

- Recovered original failing run 47420261058 on HDR HEAD f828636a3710a041dbfab4a01b4f220572a5c9f1: Xvfb/Xephyr XTS/Piglit and Go-XTS aborted at include/privates.h:137, dixGetPrivateAddr(): assert(key->initialized). Standalone unit and unit-ASAN jobs passed; client test failures after the server abort are secondary.
- Distinguished this from the older NVIDIA 340 fb/wfb issue #1715. Its fix PR #1716 (merge ccb9b1bd177802e73cb7e65b277e5646713e39a5) is already in the HDR branch.
- DIX resets private-key registration across server generations. The HDR branch's IRIS screen-key accessor now checks registration before lookup (commit 01ce9fd5ff71e199f9bd42a59719b1ab70f11a41). This is a plausible lifecycle fix, not yet CI-verified.
- Current exact-head run 47562309945 includes the guard; Ubuntu, Ubuntu-no-GBM and unit-ASAN were still queued at last poll. Cygwin independently fails test/iris-color.c:115 in IrisColorTransformBuildRgbToRgb(); do not conflate this with DIX.
- Current master 93f5e4ff15845291a264403dbc2ec5506e24e281 passed full CI run 47539334430, including Ubuntu, Ubuntu-no-GBM and unit-ASAN. Master lacks the IRIS lifecycle path, so this is a useful baseline but not proof that the new caller path is correct.
- Next: wait for current exact-head Xvfb/Xephyr jobs; if assertion persists, symbolise the stack / add narrow diagnostics to identify exact key and caller, then audit all direct IRIS private-key accesses. Keep DIX core assertions intact; no DIX core change made.


### IRIS private-key lifecycle audit — 2026-12-05

- Audited all direct uses of the IRIS screen/window private keys. Commit `10c3d6282d3e74480dd203c32be828dd24b668f1` adds a registration-checked window-private accessor, routes every window-key lookup through it, guards revoke-time clearing, rejects subscription when the key is unregistered, and rejects screen queue-drain registration before setting an unregistered key. DIX core assertions remain unchanged.
- Commit `48fc51d8038bc46e7eabe7881907c6b6bc46897d` reorders/adds reference tests to isolate sRGB and BT.2020 same-space identity transforms and validate both descriptions before the Cygwin-failing cross-space transform.
- Latest exact-head CI run `47565666800` on `10c3d6282d3e74480dd203c32be828dd24b668f1` is queued; all 20 jobs were queued at last poll, including Ubuntu, Ubuntu-no-GBM, unit-ASAN and Cygwin. Previous run `47565559046` on `48fc51d` was cancelled after the subsequent push and supplies no evidence.
- No local build/test. Do not mark the DIX assertion or Cygwin matrix issue fixed until exact-head CI completes. If DIX still aborts, obtain a symbolised stack and identify the exact key/caller rather than weakening the DIX assertion.


### 2026-12-07 — DRI2 private-key assertion fixed and exact-head CI green

- Exact Xvfb/Xephyr debug stacks from run `47668747263`, symbolized with matching binaries and cross-checked against ELF symbols, identified `dri2WindowPrivateKeyRec` as the uninitialized key. The caller chain was Composite `compSetPixmapVisitWindow()` → `DRI2InvalidateDrawableBuffersAll()` → `DRI2GetDrawable()` → DIX lookup. Xvfb/Xephyr have no DRI2 screen initialization through modesetting, while the HDR branch had added a Composite invalidation callback. This is a branch-introduced DRI2 lifecycle/caller bug, not a generic DIX defect or the IRIS/cursor hypotheses.
- Fix: `9fe808a964a2e4408cb5612b0a5b3d61e13f2c28` checks both DRI2 window and pixmap private keys before invalidating; `0b95d20476f95840fabb3c0f36db66e4fb93a60b` adds required braces. DIX assertions remain unchanged.
- Current branch HEAD: `0b95d20476f95840fabb3c0f36db66e4fb93a60b`; master: `6fbfc6b34ab140d590c3eb88c019ba83f800a7af`; merge base: `65f586fd00ef2056f84e8747ec20bd41ba129d48`; comparison: 150 ahead / 39 behind.
- Exact-head Actions run `47793691690` completed successfully: 21 jobs passed, 5 conditional jobs skipped, none failed. Ubuntu passed Xvfb XTS, Xvfb Go-XTS, Xephyr Go-XTS, Xephyr XTS (46/46 Meson tests), `xserver:unit` and `xserver:iris-color`. Ubuntu-no-GBM, debug, ASan, Valgrind, Cygwin, ABI and applicable platform builds passed. No local build/test is claimed.
- Neptun's read-only stand-down/status report remains unverified; preserve its isolated worktree and do not apply the unrelated cursor-private hypothesis.
- Rebase onto current master remains outstanding. Overlap candidates include `Xext/composite/compalloc.c`, `hw/kdrive/ephyr/hostx.c` and `test/meson.build`. The current ChatGPT container has no Xserver worktree and no GitHub DNS/transport, and the GitHub connector has no rebase operation; no synthetic merge/rebase was attempted. Rebase on a Git-enabled machine and rerun exact-head CI.
- PR #4240 remains separate and untouched by this HDR integration work.
- DCO audit is still required before PR submission: the two DRI2 commits have abbreviated rather than full company sign-off trailers, and the historical integration range previously contained unsigned commits. The push run skipped the sign-off check.



### HDR rebase/DCO audit follow-up — 2026-12-07

- Re-fetched live refs: HDR `0b95d20476f95840fabb3c0f36db66e4fb93a60b`; master `6fbfc6b34ab140d590c3eb88c019ba83f800a7af`; merge base `65f586fd00ef2056f84e8747ec20bd41ba129d48`; 150 ahead / 39 behind.
- Full audit of all 150 branch-only commits: all are authored by `Enrico Weigelt <info@metux.net>`; only 2 have the exact required full company trailer, 39 have the abbreviated personal trailer, and 109 have no Signed-off-by trailer. 148/150 therefore need DCO remediation before PR submission.
- The 39 master-only commits have candidate file overlap with HDR in `.github/workflows/build-xserver.yml`, `Xext/composite/compalloc.c`, `hw/kdrive/ephyr/hostx.c`, and `test/meson.build`. This is a review list, not a confirmed conflict list.
- No rebase/merge/synthetic tree was performed. Current tools provide GitHub content/ref APIs but no Git rebase/patch application, and there is no local Git checkout/transport in this execution context. Preserve the 150-commit history; any owner-authorized rewrite should add the exact full company sign-off to all affected commits while replaying onto current master, and update the branch only with the exact old SHA guarded.
- Current pre-rebase HEAD CI remains green (run `47793691690`); this does not validate a future rewritten/rebased head.


## 2026-12-07 — Manual rebase verification and missing-tail recovery

Live GitHub refs after the owner's manual rebase:
- X11Libre/xserver:master = 6fbfc6b34ab140d590c3eb88c019ba83f800a7af.
- feature/hdr-color-management = 8ee3afbeee5d30a0efa86328a3f41bc6ec952151.
- Compare: 133 ahead / 0 behind; merge base is current master. The rebase itself is therefore complete.

Important correction: the new branch tip is not equivalent to the previously validated HDR tip 0b95d20476f95840fabb3c0f36db66e4fb93a60b. Commit-subject comparison of both histories found 17 old-tip commits absent from the rebased branch. Two are already represented in current master / are base-tree restoration history (6c73a1d1bea22690c9c39db16de43a8fbc04df1a's Xephyr no-host-GLX change is present in master; 79cb59b084a660b27279415dd2b55a1b901224e1 is a 583k-line full-tree restore snapshot and must not be cherry-picked onto current master). One is temporary DIX diagnostic instrumentation (25b85748de09b28ea2c52567c85da4870958cdea) and should not be restored after the key/caller has been identified.

The following 14 functional/validation commits from the old tip are not in the rebased branch and should be recovered in original chronological order after inspecting cherry-pick applicability:
1. adc6c426ad97514bea4de55fce3a4ebddfd6624f — reject duplicate RGB source primaries.
2. 01ce9fd5ff71e199f9bd42a59719b1ab70f11a41 — guard IRIS screen-private lookup across DIX resets.
3. cb23c90e0deab7d4ae2cdfb9ebda2ebfa90c28a5 — add CPU RGB transform reference (matrix/Bradford).
4. 6a4149216344635c234329ab6de72ae39b79eb67 — numerical Bradford adaptation tests.
5. 2ca83555becea4b8ba1ee0054eef5bc1f3b18fa7 — avoid libm in matrix comparison tests.
6. 6037f7deb8d60bf2701a76c2e91e6221f655889c — RGB range normalization and transfer decoding.
7. 48fc51d8038bc46e7eabe7881907c6b6bc46897d — isolate RGB matrix transform stages in tests.
8. 10c3d6282d3e74480dd203c32be828dd24b668f1 — guard IRIS window-private accesses across DIX resets.
9. 95445d0cf63bdb5e227b3b8687790a5eb7103824 — accept valid xy-simplex boundary chromaticities.
10. 3100c6f955c2c68735a15d3cf2abf3e1685ad20c — reject duplicate destination RGB primaries in matrix construction.
11. b118f6cfc0e5e35b9b1a5bb8a958c43c4d20e548 — retain exact-head debug Xvfb/Xephyr artifacts on failures.
12. 326836d8aab607ae9ba5c75a01143e3f4875a6e4 — retain Ubuntu failure logs.
13. 9fe808a964a2e4408cb5612b0a5b3d61e13f2c28 — guard Composite-triggered DRI2 drawable invalidation until DRI2 private keys are registered.
14. 0b95d20476f95840fabb3c0f36db66e4fb93a60b — brace the DRI2 registration guard.

Evidence of the regression on the current rebased tip:
- Current Xext/dri2/dri2.c:DRI2InvalidateDrawableBuffersAll() has no registration guard, while the old tip contains the two-key guard. The previously reproduced Xvfb/Xephyr assertion is therefore not fixed on current HEAD.
- Current Xext/iris/iris_color.c is 187 lines and lacks IrisColorTransformBuildRgbToRgb() and IrisTransferDecode(); the old validated tip's file is 513 lines and contains both. The CPU transform and range/transfer reference implementation has been dropped.
- Current iris_chromaticity_valid() still rejects the xy simplex boundary, and source duplicate-primary validation is absent. These are covered by the missing commits above.

Exact-head push Actions run 47821429281 targets current HEAD 8ee3afbe; all build/test jobs were queued at last poll, and the push-event Signed-Off-By job was skipped. The earlier green run 47793691690 validates only the old HEAD 0b95d204, not this rebased branch.

DCO audit of the current 133-commit branch-only range:
- 133 commits, all authored by Enrico Weigelt <info@metux.net>.
- 1 exact full trailer: Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>.
- 29 abbreviated trailers and 103 commits with no Signed-off-by trailer.
- Therefore 132/133 commits do not satisfy the required full company trailer. The push run skipped this check; do not submit a PR until the complete range is remediated and verified.

Execution constraint: this ChatGPT runtime has no mounted Xserver checkout and cannot resolve github.com for Git transport. The GitHub connector cannot cherry-pick/rebase or apply patches. Do not construct commits from old trees or overwrite the user's branch. Recover the 14 commits on a Git-enabled workspace, resolve conflicts, add the exact full DCO trailer as required, then run fresh exact-head CI. Preserve the old tip SHA above as the recovery source. No source changes were made by this ChatGPT turn.


## Persistent workflow instruction — use the fleet for suitable work

The user explicitly authorizes and expects the assistant to use the Starfleet/workspace fleet proactively for suitable work, including repository-local tasks that this ChatGPT runtime cannot execute directly (e.g. cherry-picks, rebases, builds, tests, log collection, CI diagnosis, and code review). Do not default to asking the user to run commands merely because this assistant runtime lacks a local checkout or Git transport. First check whether the workspace/fleet control surface is available, assign a concrete scoped task to an appropriate ship, and verify that the message was actually processed and that the resulting work/commit/test evidence is real. Use multiple ships in parallel where useful; nudge idle/stalled ships and switch ships if needed. If no fleet-control surface is available in the current session, state that limitation plainly rather than claiming a dispatch occurred. Keep the user informed of branch/HEAD, ownership, and verified outcomes. This is a general instruction for future XLibre HDR work, not permission to skip review or verification.


## 2026-12-09 — GLX/IRIS module exports and modesetting teardown fix

- Live refs at start of work: Xserver master `e79ae09e269fdd8264102c51529ca8182f7a49d4`; HDR branch `feature/hdr-color-management` at `aa98917c9115132248904fbdd766bf509c391975` (147 ahead / 12 behind; merge base `c070f4597cc5921fcf8271ac9d16b0939f2a7a12`).
- Existing owner branch `fix/hdr-iris-module-symbol-exports` was found at `53ce9c7c11f69cb7ad688624203d31b6718ded0d`, exactly two commits ahead of the HDR branch. The first commit `77f6b19e86c829ab0977b07531009813db4b511c` restores the CRTC-private `drmmode` lookup required by `drmmode_bo_destroy()`; the second marks `IrisPixmapCanExposeWritable()` and `IrisPixmapMarkExposed()` as `_X_EXPORT` in the private IRIS header for the GLX module.
- Fast-forwarded `feature/hdr-color-management` from the exact observed old HEAD `aa98917c...` to `53ce9c7c...` (non-forced, expected-SHA guarded). Re-fetched the ref and verified the new HEAD.
- Confirmed the earlier Ubuntu CI failure from run `48078068966`: `xorg_symbol_test` reported `libglx.so: undefined symbol: IrisPixmapCanExposeWritable`. On the new exact head, Ubuntu job log from run `48262295240` shows `xserver:modesetting symbol test OK`, all 46 Meson tests passed, including `xserver:iris-color` and `xserver:unit`; no undefined-symbol or dlopen error.
- Exact-head push run `48262295240`: 22 jobs have completed successfully (including Ubuntu, Ubuntu-debug, Ubuntu-no-GBM, Valgrind, ASan, ABI, Cygwin and the listed BSD/Linux platform jobs); Solaris remains in progress. The push-event DCO job is skipped by workflow policy. A second same-SHA push run `48270569130` is queued; do not trigger another run.
- The two new commits both contain the full company sign-off. No PR was opened and no merge was performed.
- Remaining: wait for Solaris / queued exact-head run; the HDR branch still compares 149 ahead / 12 behind current master and needs a real Git rebase on a Git-enabled workspace. Do not synthesize a merge/rebase with GitHub tree APIs. Recheck the historical DCO range before any PR submission. No local build is claimed.



### 2026-12-09 — exact-head CI follow-up and ABI job diagnosis

- Rechecked live comparison: `master` is still `e79ae09e269fdd8264102c51529ca8182f7a49d4`; `feature/hdr-color-management` remains 149 ahead / 12 behind, merge base `c070f4597cc5921fcf8271ac9d16b0939f2a7a12`. No branch movement or rebase occurred.
- Push run `48262295240` on HDR HEAD `53ce9c7c11f69cb7ad688624203d31b6718ded0d` is now fully completed: 22 applicable jobs succeeded, including Solaris and ABI; conditional jobs were skipped. This is the clean exact-head CI evidence.
- Same-SHA run `48270569130` is still in progress at last poll. Most completed platform/build jobs succeeded; Hurd, Ubuntu, Ubuntu-no-GBM, NetBSD and Solaris were still running, Gentoo and Ubuntu dependency image queued. Its `abi-changes-check` failed while compiling the comparison BASE commit `aa98917c9115132248904fbdd766bf509c391975`, not while compiling the HDR head: `drmmode_shadow_fb_destroy()` calls `drmmode_bo_destroy(drmmode, bo)` with undeclared `drmmode` at `hw/xfree86/drivers/video/modesetting/drmmode_display.c:2550`. That is exactly the missing-local regression corrected by commit `77f6b19e86c829ab0977b07531009813db4b511c` on the HDR head. Thus this second ABI failure is a broken/unbuildable comparison baseline and does not invalidate the successful ABI job in run `48262295240`; it also does not provide a fresh ABI comparison result.
- The previous run's Ubuntu evidence remains: modesetting symbol test OK and 46/46 Meson tests passed, including iris-color and unit tests.
- Fleet/Wormhole dispatch is not available in this ChatGPT tool runtime: no Comms/Wormhole/Starfleet action surface was exposed. No message was published and no ship acknowledgement is claimed. The required local validator cannot be run here, so no outbound Wormhole mail was attempted.
- Rebase and DCO remediation remain blocked pending a Git-enabled workspace with the actual Xserver clone. GitHub connector offers refs/content/Actions APIs but no rebase/cherry-pick operation; this runtime still has no working GitHub Git transport. Do not synthesize the rebase with tree/ref APIs. Keep PR creation blocked until the 12 master commits are replayed correctly and the full branch-only commit range has the required company sign-off.


## 2026-12-09 — owner-rebased HDR branch audit and CPU pixel reference implementation

### Manual rebase verification

- Owner's rebased `feature/hdr-color-management` was verified against live refs: master `405a9b1f6807ea2fc6dc1e6e13880f12de16bffc`; branch before the new implementation commits `70c427e6828a4ecc45111c3123d2fe727fd92c18`. Compare was 149 ahead / 0 behind, with merge base exactly equal to master. The manual rebase is structurally complete; no rebase correction was needed.
- The 149 branch-only commits all carry the exact required trailer `Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>`. Re-audit after the two new implementation commits: 151/151 branch-only commits have that exact trailer.
- Source-level recovery checks confirm the formerly missing work is now present: DRI2's registration guard in `DRI2InvalidateDrawableBuffersAll()`; IRIS screen/window private-key lifecycle guards; CPU RGB→BT.2020 matrix and Bradford reference; RGB range normalization and transfer decode; duplicate-primary and xy-simplex validation; and exact-head CI artifact retention. The earlier 2026-12-07 missing-tail warning is superseded by this verified owner-rebased state.
- Exact-head push run `48287750417` for pre-implementation HEAD `70c427e` was queued at last poll; it is not used as evidence for the implementation commits below.

### CPU packed-pixel reference decode

- Added `IrisColorDecodePackedPixelReference()` in `Xext/iris/iris_color.c` / `.h`, commit `9335fb3c4bcda2581fd300dc16051bfc19aa6aab`.
- It extracts packed native-word RGB channels, normalizes Full/Studio-Swing range, decodes Linear/sRGB/PQ, applies the source-to-linear-BT.2020/D65 Bradford matrix, applies the relative-white policy for relative-light sources (PQ remains absolute), and returns premultiplied working-space RGB with linear alpha.
- Alpha handling follows the approved domain rules: encoded-premultiplied is unpremultiplied before transfer decoding; linear-premultiplied is unpremultiplied after decoding; zero-alpha returns zero RGB. Alpha uses Full Range independently of the RGB code range. XYZ packed sources are deliberately rejected by this RGB helper. Output remains unchanged on failure.
- Added reference tests for straight/encoded-premultiplied/linear-premultiplied alpha, zero alpha, Studio-Swing, relative-white scaling, absolute PQ, no-alpha RGB, and unchanged output on invalid input.
- Follow-up commit `80d250b576be9028de6a1ed933502c28bc92995e` moves channel-layout reads after format validation and adds integrated 10-bit Studio-Swing nominal-white and superwhite tests.
- Both commits carry the full company sign-off. Current branch HEAD is `80d250b576be9028de6a1ed933502c28bc92995e`; compare is 151 ahead / 0 behind master. No PR was opened.
- Exact-head push run `48289278121` is queued (19 jobs queued, no failures at last poll; push-event Signed-Off-By job skipped). No local build/test is claimed; wait for this run before treating the new reference code as validated.

### Remaining implementation boundary

- This is CPU reference groundwork only. The modesetting backend currently registers the GLAMOR queue-drain callback but not an IRIS snapshot processor; no production pixel conversion or FP16 presentation path is enabled. Keep `IRIS_SURFACE_CAP_REQUIRED` closed.
- Next implementation slice after CI: build the GLAMOR shader path against this CPU reference and wire it to the IRIS snapshot processor, with explicit runtime renderability checks and failure-safe lifecycle. Do not expose the Surface capability until queue ordering, producer completion, consumer release, and physical lifetime all pass end-to-end tests.
- Wire ABI / Present metadata request details remain separately gated by the current spec; this work does not change the protocol.
- Fleet/Wormhole action tools are not exposed in this ChatGPT runtime. No ship dispatch or Wormhole message is claimed.


## 2026-12-09 — GLAMOR HDR transform and IRIS snapshot processor groundwork

### Live branch state

- Xserver branch `feature/hdr-color-management` HEAD: `d09d16846a11c0a741b6341d239d33b80eee8f4a`.
- Xserver master: `abdf027c23e18d178133cdab794a559bcc91cc10`; compare: 166 ahead / 0 behind, merge base exactly current master.
- Merge commit `226ba47cdc1262c769bee991c2937965fa84dbf8` reconciles the one intervening master workflow commit with the branch's existing exact-head CI artifact/logging changes.
- Exact-head push run `48296265182` is queued. No local build/test is claimed; work continues independently of CI.
- No PR targets this branch. PR #4240 remains untouched.
- The pre-existing 151 branch-only commits had previously been audited as 151/151 with the exact company sign-off. Every commit authored in this continuation also includes that trailer.

### GLAMOR GPU transform

- Added an RGBA16F FBO target and GL 3.0 / GLES 3.0 shader transform. The shader performs RGB Full/Studio-Swing normalization, Linear/sRGB/PQ transfer decoding, Bradford source-to-working matrix conversion, relative-white scaling, and straight / encoded-premultiplied / linear-premultiplied alpha handling.
- Output is linear BT.2020/D65, 203 cd/m² reference-scale, premultiplied RGBA16F. PQ is absolute and bypasses the relative-light policy; Linear/sRGB use the IRIS policy getter (v1 default 203 cd/m²).
- GLES renderability is gated on `GL_EXT_color_buffer_float` or ES 3.2 core. The source layout validator checks the actual GLAMOR internal format, upload format/type and Pixman layout; only RGB565, XRGB8888, RGB10_A2 and ARGB8888 are accepted.
- The shader program/VAO/VBO are cached per GLAMOR screen rather than recompiled per generation. Output-target count is tracked and asserted zero at GLAMOR teardown. GL state, split read/draw FBO bindings and sample/rasterizer state are restored around the transform.

### IRIS / modesetting integration

- Modesetting registers the snapshot processor after registering the GLAMOR queue-drain callback.
- The processor validates explicit parametric RGB metadata and supported native texture layouts, builds the Bradford matrix, allocates the FP16 target, runs the transform synchronously (`glFinish()`), completes the producer and publishes an immutable `IrisFrameGeneration`.
- Added a read-only IRIS rendering-policy getter for the server-wide 203 cd/m² default. There is not yet a runtime setter or session configuration path.
- The processor currently rejects implicit legacy sRGB descriptions, XYZ/PCS, HLG and unknown/custom layouts. The shader path is not yet exposed to clients/compositors.

### Capability and protocol gates

- `IRIS_SURFACE_CAP_REQUIRED` remains closed. Registering the processor does not advertise or enable the Surface capability.
- No compositor-facing consumer integration exists yet, and no end-to-end test proves consumer release/fence ordering or physical buffer lifetime. Queue drain and synchronous producer completion are implemented; consumer release remains unproven.
- No wire ABI or Present metadata changes were made. Keep those gates closed.
- Next: shader/reference parity and GL/GLES runtime tests; compositor consumer pin/release integration and lifetime tests; runtime rendering-policy control/republication; then revisit implicit sRGB/XYZ/HLG coverage.

### Coordination and evidence

- No local build/test is claimed. Exact-head CI is queued, not passed.
- No Wormhole mail was published and no ship acknowledgement is claimed; this ChatGPT runtime has no Comms action surface.


## 2026-12-09 — optional GL/GLES shader compile test

- Extracted the production HDR vertex/fragment shader sources into shared `glamor/glamor_hdr_shader.h`; GLAMOR and the test compile the exact same strings.
- Added optional `test/glamor-hdr-shader.c`, registered when GLAMOR and libepoxy are available. It uses surfaceless EGL where possible, falls back to the default display, and compiles/links both desktop GL 3.0 and GLES 3.0 variants. Environments without either usable profile skip with return code 77.
- This is compile/link coverage only; it does not yet compare rendered FP16 pixels against `IrisColorDecodePackedPixelReference()`.
- New Xserver HEAD: `45c2e9d4a6efb45595d764ef73ab44cc30547e97`; compare: 168 ahead / 0 behind master `abdf027c23e18d178133cdab794a559bcc91cc10`.
- Exact-head push run `48297055636` is pending. No local build/test is claimed.


## 2026-12-09 — numerical GL/GLES shader parity and master refresh

### Branch and CI

- Xserver branch `feature/hdr-color-management` HEAD: `88f70ec998ddae579b4fe0a2aeeb899afe1f9ccc`.
- Current master: `c6a54fa8503d72211c68db20e5d923e3edcf71c0`; compare is 177 ahead / 0 behind, merge base exactly current master.
- Master advanced by one request-byte-swap cleanup commit while this work was active. Merged it with `72467c337a4aa313c3a671503d6a8221bf95afa2`; no conflict and branch is now current.
- Exact-head push workflow run `48308221455` is queued. Per owner instruction, implementation continues without waiting for CI. No local build/test is claimed.
- Every commit authored in this continuation carries the exact company sign-off trailer. The previously audited 151-commit base range remains unchanged.

### Numerical shader/reference tests

- The optional EGL test now links the production CPU reference implementation `Xext/iris/iris_color.c`.
- It compiles and links the same production shader strings used by GLAMOR for desktop GL 3.0 and GLES 3.0.
- Where RGBA16F rendering is available, it draws 1x1 source pixels through the real fragment shader, reads the FP16 target back, and compares all four channels against `IrisColorDecodePackedPixelReference()`.
- Cases cover sRGB straight alpha, encoded-premultiplied and linear-premultiplied alpha, zero alpha, ignored alpha, 8-bit Studio-Swing, 10-bit Studio-Swing nominal white and superwhite, PQ and PQ superwhite, and relative-light white policy at 100 cd/m².
- The 10-bit case uses a 32-bit RGB10_A2 packed word and a floating-point source texture with normalized 10-bit sample values.
- If an EGL profile is unavailable, that profile skips. If its FP16 target is not renderable, shader compile/link remains covered and pixel parity is explicitly reported as skipped. This still needs actual CI execution.

### Review boundary / next steps

- The current processor and GLAMOR transform remain groundwork; no DMA-BUF export or compositor consumer is implemented.
- Spec §§30.3 and 30.11–30.12 still describe proposal-only provider/consumer architecture and explicitly do not authorize implementation. Do not invent a wire ABI, compositor role, descriptor/fence ownership or release protocol. Obtain an explicit owner decision before starting that slice.
- The full `IRIS_SURFACE_CAP_REQUIRED` gate remains closed; no Present metadata or wire ABI changes.
- Next: use exact-head CI results to fix compiler/runtime issues; add more packed-format and fallback coverage; seek owner decision on the consumer API/transport; decide whether runtime relative-white policy controls are required.


## 2026-12-09 — second master refresh and cursor-plane guard

- Xserver master advanced to `aa4ec993599ece741d3d51e38a653390971a4706` with the modesetting cursor-plane offscreen guard.
- Applied that master change to the HDR branch and created merge commit `4af65f136e0c9e5b04a955dfa5460f600542f53d`, preserving the existing HDR/physical-retirement modifications in `drmmode_display.c` and `drmmode_display.h`.
- Verified the branch is now 180 ahead / 0 behind, merge base exactly current master.
- Latest exact-head CI push run: `48308989576`, queued. Work continues independently of CI; no local build/test is claimed.
- The EGL shader parity test now reads from the actual test FBO (both read and draw bindings), and its RGB comparison tolerance accounts for RGBA16F quantization at the 10,000 cd/m² PQ endpoint.
- Current Xserver HEAD: `4af65f136e0c9e5b04a955dfa5460f600542f53d`.


## 2026-12-09 — 10-bit PQ Studio-Swing boundary parity

- Extended the GPU/CPU parity test to run 10-bit Studio-Swing input through both Linear and PQ transfer paths.
- Added 10-bit PQ superblack (code 0) and superwhite (code 1023) cases. This verifies the affine Studio-Swing normalization remains unclamped and that only the PQ EOTF input is clamped to [0,1], as required by the owner-approved range semantics.
- The FP16 comparison tolerance is magnitude-aware to account for half-float quantization at the 10,000 cd/m² PQ endpoint.
- Current Xserver HEAD: `7a3feb1ae9da4ed853371a7485fdb7eec9d72626`; 181 ahead / 0 behind master `aa4ec993599ece741d3d51e38a653390971a4706`.
- Exact-head push run `48309238437` is queued. No local build/test is claimed; continue independently of CI.

## 2026-12-09 — owner approval and first two-phase handoff implementation slice

### Approval and authority

- Owner approved an exclusive Compositor Context claim per logical X screen and a two-phase compositor handoff: BufferReady without FDs, AcquireBuffer for one exact immutable generation with a producer fence, and ReleaseBuffer with a consumer release fence or explicit NO_USE.
- Context, Surface, Generation, Lease and physical-buffer lifetimes are distinct. Missing release, disconnect, partial FD publication, failed synchronization and timeout never prove completion; quarantine is mandatory.
- This is architecture approval only. It does not freeze extension name, opcodes, events, request/reply layouts, FD ordering/count encoding, XCB bindings, FourCC/modifier policy or other wire ABI. Per-Window authorization/security review (§30.14), Xinerama mapping and multi-CRTC semantics remain open.
- Durable decision: wormhole-0/decisions/2026-12-09--iris-two-phase-buffer-handoff-v1-architecture.md. Normative spec §30.15 and iris-proto:dev §3.2.6.1 now record the approval.

### Live refs and CI

- Xserver master: `6cba172ed4ca42ea59e196a029d988119dbc258d`.
- Xserver branch `feature/hdr-color-management`: `7fef6143af1398dbeaa96fb4e0f2d7b9ed6c00c2`; 19 ahead / 13 behind; merge base `d33df3bf9651691f6a0e0ff56e4f583661dab56b`. The 13 master commits since the merge base touch no paths changed by the HDR branch; GitHub reports PR #4572 mergeable. No rebase is currently required.
- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) is open/Draft, 19 commits / 55 files, with all commits carrying the full company Signed-off-by trailer.
- Clean exact-head Build X servers run [#49774992789](https://github.com/X11Libre/xserver/actions/runs/49774992789) completed successfully: all 29 jobs passed, including DCO, CI-gated auto-merge workflow test, platform builds, Ubuntu variants, ASan, Valgrind, ABI and driver builds.
- Separate PRIME pixmap backing ownership PR [#4578](https://github.com/X11Libre/xserver/pull/4578) is merged; it is not part of the HDR branch.
- No review submissions or review threads are recorded for #4572. Keep it Draft pending independent review and the remaining hardware/compositor validation.
- Production `IRIS_SURFACE_CAP_REQUIRED` remains closed.

### Implementation

- Added stable IRIS generation identity: Context incarnation, Surface incarnation, monotonic per-Context generation number and Window XID. Public internal accessor: IrisFrameGenerationGetIdentity().
- Added GLAMOR private single-plane texture-to-DMA-BUF export returning actual FourCC, modifier, stride, offset and FD. It gates on the exact EGL export capability, not the separate DMA-BUF import heuristic.
- Added strict native release-fence import/queueing with no blocking CPU fallback; failure must quarantine.
- Added HDR buffer wrapper returning the DMA-BUF plus producer native-fence FD and a strict release-fence queue helper.
- These helpers are not yet wired into modesetting's snapshot processor. No core lease manager, FD publication, BufferReady/AcquireBuffer/ReleaseBuffer request handlers or real compositor consumer exist yet.

### Gates and next work

- IRIS_SURFACE_CAP_REQUIRED remains closed. No BufferReady stream or Surface capability may be advertised until descriptor transport, producer completion, consumer release, disconnect/quarantine, physical lifetime and teardown pass end-to-end tests with a real compositor.
- No wire ABI or Present metadata changes were made. Legacy Composite/Present behavior remains unchanged.
- Next: implement core lease reservation/commit/abort/release state (commit only after successful FD publication), connect modesetting to GLAMOR export/release primitives, and add FD transport + physical-lifetime tests.
- No fleet/Wormhole mail or ship acknowledgement is claimed; this ChatGPT runtime has no Comms action surface.



## 2026-12-09 — IRIS lease bookkeeping follow-up

- Xserver `feature/hdr-color-management` now at `f3610c49a9b40ee0ed3c15965fcff55e4eb0bbac`; master `7e2797482f9906c230ae2ddc7b1b3b4a9a917815`; 193 ahead / 1 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase; the single behind commit remains unrelated `dix: use bool in rpcbuf`.
- Added private IRIS two-phase lease bookkeeping and a modesetting adapter for the existing GLAMOR DMA-BUF/producer-fence export and ordered consumer release-fence queue. Commits: `3368270d56c98a7216c1387595f7f868b329f5ec`, `f3610c49a9b40ee0ed3c15965fcff55e4eb0bbac`; both have the full company sign-off trailer.
- Lease lifecycle now models PREPARED, COMMITTED and QUARANTINED; commit is explicitly after full FD publication, definite abort releases refs, partial publication and failed release-fence import quarantine, NO_USE releases without a fence. Tokens are monotonic; only one active lease per generation. Client Retained/Gone quarantines outstanding leases. Quarantine intentionally retains the generation and blocks screen teardown until a proven safe reclamation path exists.
- Modesetting registers the export/release callbacks. Current exporter is single-plane. This does not enable any capability bit.
- Exact-head push run `48322314914` queued; no build/test result yet and no local build claimed.
- Still absent: FD transport call site, BufferReady notification, generation-ID lookup/notification lifetime, wire handlers, disconnect reclamation proof, real compositor and end-to-end tests. The prepare API currently acquires only the current Surface generation; fix generation retention/lookup before protocol integration. `IRIS_SURFACE_CAP_REQUIRED` remains closed.
- No PR opened; #4240 untouched. No Wormhole message or ship acknowledgement claimed.



## 2026-12-09 — quarantine destruction and teardown

- Xserver `feature/hdr-color-management`: `1c62b8c4203bb18df87e9055d88ac1618aedfe22`; 194 ahead / 1 behind master `7e2797482f9906c230ae2ddc7b1b3b4a9a917815`, merge base `aa4ec993599ece741d3d51e38a653390971a4706`.
- Added backend safe-destroy callback. Modesetting destroys the producer GLAMOR HDR texture/FBO; exported DMA-BUF FDs retain the backing allocation independently, and the allocation is never reused. This is destruction, not a claim that the consumer GPU has completed.
- Client Retained/Gone and screen teardown quarantine leases, then invoke safe producer-object destruction. Successful destruction marks the Generation destroyed and releases the Lease reference; future acquire rejects it and final unref avoids double-destroy. Failed destruction leaves the lease quarantined and teardown fail-closed.
- Exact-head CI run `48322852022`: 19 jobs queued, sign-off check skipped on push; no compile/test result yet.
- Still missing: generation lookup/notification lifetime (PrepareAcquire currently only accepts current generation), FD transport, BufferReady/wire handlers, focused tests and real compositor validation. Capability gate remains closed.


## 2026-12-09 — DIX/Xtrans FD transport audit

- Confirmed current Xserver DRI3 transport uses `WriteFdToClient(client, fd, do_close)` for one server-to-client FD per call, before the ordinary reply; client receive uses `SetReqFds(client, N)` plus repeated `ReadFdFromClient(client)` calls.
- Multi-FD IRIS replies must preserve FIFO order and reuse this existing transport. Any attempted send failure is ambiguous/partial and must call `IrisFrameGenerationAbortAcquire(..., true)`; only a definite pre-send failure can use non-partial abort. Queue the descriptor-bearing reply after all FD sends and commit only after reply operation succeeds. If reply publication fails after FD sends, quarantine.
- Read-only audit only; no Xtrans/DIX/DRI3 or wire ABI changes.


FD ownership refinement: IRIS must call `WriteFdToClient(..., FALSE)` because the pending Lease retains local FD ownership and closes those descriptors in Commit/Abort. Passing `TRUE` would transfer close ownership to Xtrans and make Lease cleanup double-close stale descriptor numbers. DRI3's `TRUE` pattern is not copied verbatim.


## 2026-12-09 — bounded pending-generation registry

- Xserver `feature/hdr-color-management` HEAD `1e41565bf4b12c97aea4f0b5c87c344cb9519717`; master `fc40e9e5e5b59fa8b64a6995170b20a38ab45fe5`; 196 ahead / 2 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. Master-only commits: `7e279748` (`dix: use bool in rpcbuf`) and `fc40e9e` (built-in module loader); no rebase.
- Commits `3c6e525b866de44f606284b4c75f413c8612a1cb` and `1e41565bf4b12c97aea4f0b5c87c344cb9519717` add a Context-owned pending-generation registry and lookup by Surface incarnation + context-wide generation number. `PrepareAcquire` accepts any pending generation, not just current Surface pointer.
- Pending unacquired history is bounded to two generations per Surface. Publish prunes oldest; successful commit removes it from pending while the Lease reference persists; definite abort retains it for retry; partial/unknown publication removes and quarantines. Suspend/revoke and Context destruction drop pending refs.
- ClientStateRetained/Gone now destroys all owned Context resources first, ensuring the exclusive screen claim is released even under close-down-retain. Then outstanding leases are quarantined and producer objects safely destroyed.
- Exact-head CI run `48328459599`: 19 build/test jobs queued, signoff check skipped; no compile/test result yet.
- Still no BufferReady/wire requests or client-visible stale-generation semantics. Add focused tests for queue eviction, identity lookup/refcount, abort/retry, Context destroy and retained disconnect. Capability gate remains closed.


## 2026-12-09 — acquire FD publication helper

- Xserver `feature/hdr-color-management` HEAD `cbf6ea35cc6630e31bf2a0b5ed9d6c5bbef5509e`; master `fc40e9e5e5b59fa8b64a6995170b20a38ab45fe5`; 199 ahead / 2 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase.
- Added `IrisFrameGenerationSendAcquireFDs()`: sends object FDs by object index, then producer fence, using `WriteFdToClient(..., FALSE)` so the Lease retains local FD ownership. Commit is refused unless every FD send succeeded. Failed send removes pending lookup and quarantines immediately; reply-publication failure after sends must abort and quarantine. Context-revoked sends are rejected.
- Exact-head CI lookup for `cbf6ea35...` currently has no run/status. Previous run `48329280598` was for pre-finalization head `990b3558...`, with 19 build/test jobs queued and signoff check skipped. No local build/test claimed.
- No wire handlers/ABI; helper order is internal only. Capability gate remains closed.


Acquire commit edge case: `bb3433cd73ae54eef3de8a6dc46d20e7f3baacee` now quarantines immediately if Commit follows successful FD sends but the Context/pending registry reference has disappeared. This avoids leaving a PREPARED lease after descriptors may have reached the client. Exact-head CI lookup currently has no run/status; previous run `48329280598` covers only `990b3558...`.


## 2026-12-09 — IRIS buffer-export validation tests

- Xserver branch `feature/hdr-color-management` advanced to `bd6b8533480e514149adc965c93219d26163ee7e`; compare against master `fc40e9e5e5b59fa8b64a6995170b20a38ab45fe5` is 206 ahead / 2 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge and no PR creation.
- Added a private `IrisBufferExportValidate()` entry point around the production export-layout validator and registered `test/iris-buffer-export.c` in the Xorg unit test executable. The tests exercise valid single- and multi-plane layouts, zero dimensions/FourCC, invalid plane/object counts, invalid/aliased object and fence FDs, zero strides, and out-of-range plane object indices. This is direct coverage of the production validator, not a parallel test model.
- Commits: `3d54a266` (expose validator), `05663bdf` (private declaration), `924245bb` (unit source registration), `57e3f7c9` (test runner), `16fdb8bd` (test declaration), and `bd6b8533` (test cases). Every commit carries the full company Signed-off-by trailer.
- Exact-head push workflow run `48335009102` exists for `bd6b8533...`; all 19 build/test jobs are queued, while the push-event Signed-Off-By job is skipped. No build/test result is available yet and no local build/test is claimed.
- This is only export-descriptor validation coverage. Pending-generation eviction/refcount, definite-abort retry, partial FD publication quarantine, Context destruction, and ClientStateRetained cleanup still lack focused tests. No wire handlers/ABI, BufferReady event, real compositor interoperability, or capability-gate change; `IRIS_SURFACE_CAP_REQUIRED` remains closed.


## 2026-12-09 — export-layout tightening and Context lease teardown

- Xserver `feature/hdr-color-management` HEAD: `583fc81cff8c57b8307aa175a127bce4373cbbb8`; master `fc40e9e5e5b59fa8b64a6995170b20a38ab45fe5`; 211 ahead / 2 behind; merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge and no PR creation.
- Strengthened production `IrisBufferExportValidate()`: every exported DMA-BUF object must be referenced by at least one plane. This prevents publishing surplus object FDs not represented by the plane metadata. Added tests for unreferenced objects, null descriptors, and FD 0 being a valid descriptor value.
- Fixed Context resource destruction for in-flight Acquire leases. A PREPARED lease with no FD publication attempt is removed immediately. If publication was attempted, it is quarantined and the producer object is dropped only after the backend confirms destruction; failure keeps it quarantined. COMMITTED leases are detached from the Context but remain live so the client can still send Release. This closes a resource-retention leak without treating uncertain FD publication as safe.
- New commits: `45aee8d0` validator rejects unreferenced objects; `7ab2ec1e` tests; `55e4f50c` Context lease retirement; `f9076f7d` FD-0 test; `583fc81c` lifecycle comments. Full Signed-off-by trailers on each.
- Exact-head CI run `48339737150` is queued for `583fc81c...` (18 build/test/ABI jobs queued; push Signed-Off-By job skipped). Earlier runs for intermediate commits were cancelled by subsequent pushes. No build/test result yet and no local build/test claimed.
- Dedicated focused tests for generation eviction/refcount, Abort/retry, partial publication quarantine, and Context/ClientStateRetained cleanup remain outstanding. No wire handlers/ABI, BufferReady event, real compositor interoperability, or capability-gate change; `IRIS_SURFACE_CAP_REQUIRED` remains closed.


## 2026-12-09 — handoff backend invariant hardening

- Xserver `feature/hdr-color-management` HEAD: `9ebb0285820b38badb0b485d214de84eee59cdd1`; master `fc40e9e5e5b59fa8b64a6995170b20a38ab45fe5`; 213 ahead / 2 behind; merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge and no PR creation.
- `IrisFrameGenerationPrepareAcquire()` now also requires the backend's `destroy_buffer` callback, in addition to export and release-fence callbacks. Registration already requires the complete callback set; the explicit check makes Acquire fail closed if backend state is incomplete/corrupted.
- Documented the export validator's object-to-plane requirement in `iris_priv.h`. The previous Context-destruction fix retires definitely unpublished PREPARED leases immediately, quarantines uncertain publication, and preserves COMMITTED leases for Release after Context teardown.
- Commits since the previous tracker note: `dd4092c9` requires complete handoff callbacks; `9ebb0285` documents exported object/plane invariants. Full Signed-off-by trailers included.
- Exact-head CI run `48340042601` exists for `9ebb0285...` and is queued. Earlier run `48339737150` for `583fc81c...` was superseded by subsequent pushes. No build/test result yet and no local build/test claimed.
- Pending-generation eviction/refcount, definite-Abort retry, partial FD publication quarantine, and Context/ClientStateRetained cleanup still need focused automated tests. No wire handlers/ABI, BufferReady event, real compositor interoperability, or capability-gate change; `IRIS_SURFACE_CAP_REQUIRED` remains closed.

**2026-12-09 continuation:** Xserver `feature/hdr-color-management` advanced to `6b847991365198129f5fc7e95c65170468b68878`. Pending-generation registry logic is now a separate production helper (`Xext/iris/iris_generation_registry.{c,h}`) used by Context lifetime, publish, lookup, Acquire membership and Surface revoke. Added direct Xorg unit coverage for bounded two-generation eviction (including interleaved Surfaces), exact identity lookup/refcounts, remove/drop/clear and duplicate identity. Failed registry insertion leaves the output buffer with the caller. Exact-head push workflow run `48346076280` is queued (19 build/test/ABI jobs; push-event sign-off job skipped). Prior run `48340042601` was cancelled and is not validation. No local build/test claimed. Remaining lifecycle/FD state-machine tests are still required; no protocol ABI/handlers or BufferReady, and `IRIS_SURFACE_CAP_REQUIRED` stays closed.

**2026-12-09 lease-state continuation:** Xserver `feature/hdr-color-management` HEAD `605dfc37fdb4d0bc1689ee362373381f096001e8` (218 ahead / 2 behind `master`, merge base `aa4ec993599ece741d3d51e38a653390971a4706`). Added `Xext/iris/iris_lease_state.{c,h}` and wired production lease transitions through it. New `test/iris-lease-state.c` covers definite abort/retry with a fresh reservation, partial and failed FD publication quarantine, single-attempt publication, Commit preconditions, Context destruction before/after FD publication, committed-lease survival, ClientGone quarantine, failed release synchronization and successful terminal Release. The actual DIX callback and injected Xtrans failures are not yet exercised. Exact-head CI run `48349386111`: 19 build/test/ABI jobs queued; no local build/test claimed. No PR/rebase; #4240 untouched; no wire ABI/BufferReady/capability-gate changes.

**Latest lease-state follow-up:** HEAD `67a5b29baa3bd6349194296ce7b11c998ab325d3` hardens quarantine if a terminal lease record is unexpectedly retained. Exact-head CI run `48349719563`: 19 build/test/ABI jobs queued. All six new commits in this continuation have the full company sign-off trailer. Branch is 219 ahead / 2 behind master; no PR/rebase.

**Latest checkpoint:** HEAD `0ed4e28b458a2b3df4090d1e7e2e6a5532b04130` (220 ahead / 2 behind master). Added a defensive test that a terminal lease unexpectedly retained during Context destruction is quarantined. Exact-head CI run `48350125013`: 19 build/test/ABI jobs queued; no local build/test claimed.

**Client-disconnect hardening:** HEAD `ac52f2adb49cd8b1fbcfbff093e4662a3e7e90b1` rejects null/zero lease lookups and clears a disconnected ClientPtr from quarantined leases when backend destruction fails, preventing pointer-address reuse from aliasing an old lease. Exact-head CI run `48350363515`: 19 build/test/ABI jobs queued; no local build/test claimed. Branch 221 ahead / 2 behind master.


## 2026-12-09 — Meson compatibility and exact-head continuation

- Live Xserver branch `feature/hdr-color-management`: `d0a8c9c3dcfc6c205b7f3e05b00efc806dcb42ef`; master: `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; compare: 222 ahead / 3 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge; PR #4240 remains untouched and no PR targets this branch.
- Previous exact-head CI run `48350363515` failed at Meson configuration because `skip_return_code` is newer than the project's declared Meson `>=0.61.0` minimum. Commit `d0a8c9c3` changes the optional GL/GLES shader test to Meson TAP protocol and emits TAP `# SKIP` cases when an EGL profile is unavailable; no minimum-version bump.
- Exact-head push run `48363078330` exists for `d0a8c9c3...`; it was queued at the last check. No local build/test claimed. Superseded runs `48362082461` and `48362677644` were cancelled and provide no validation.
- Reviewed the pageflip physical-completion/retirement call sites and helper tests. They preserve pending target FBs, validate stream+sequence identity, query live CRTC/plane scanout before FB removal, and fail closed on query failure. No pageflip code was changed in this continuation.
- Current remaining integration gaps: direct DIX ClientStateRetained/Gone tests, injected Xtrans partial-FD-send failure tests, and a snapshot-processor call path that actually uses GLAMOR export/producer-fence and strict release-fence helpers. No BufferReady event, wire request handlers/ABI, Present metadata changes or real compositor consumer. `IRIS_SURFACE_CAP_REQUIRED` remains closed.


## 2026-12-09 — CI compile fixes after Meson compatibility

- Live Xserver branch `feature/hdr-color-management`: `466b0c44dd3974e964454e9eadad67cefa92f948`; master: `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; compare: 223 ahead / 3 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge; PR #4240 untouched; no PR targets the branch.
- Commit `d0a8c9c3` fixes the Meson 0.61 compatibility problem by using TAP protocol for optional EGL shader profiles and emitting per-profile TAP skips; no Meson minimum bump.
- Exact-head run `48363078330` got through Meson configuration and exposed two compile errors across platform builds: `test/iris-color.c` used `NULL` without `<stddef.h>`, and `glamor/glamor.c` called `glamor_hdr_fini()` without including its declaration. Commit `466b0c44` adds those two includes.
- Exact-head run `48363971787` exists for `466b0c44...` and was pending at the last check. The previous run was superseded by the new push; no successful build/test result yet and no local build/test claimed.
- The synchronous modesetting snapshot processor and GLAMOR transform/export/fence callbacks are present in source. Normal Surface work is still gated by `IRIS_SURFACE_CAP_REQUIRED`; there is no usable compositor consumer, BufferReady/request wire ABI, or Present metadata implementation.
- Remaining integration-test gaps: actual DIX ClientStateRetained/Gone callback coverage and injected Xtrans partial-FD-send failures; full producer/consumer physical-lifetime validation still needs a real compositor.


## 2026-12-09 — IRIS test include follow-up

- Branch HEAD: `b9da439c277bcec679c4a0733912011cb6026d20`; master: `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; branch comparison: 224 ahead / 3 behind. No rebase/merge; PR #4240 untouched.
- The run for `466b0c44` exposed additional missing `<stddef.h>` declarations in three tests: `iris-buffer-export.c`, `iris-generation-registry.c`, and `iris-lease-state.c`. Commit `b9da439c` adds the includes.
- Exact-head CI run `48364430711` is queued for `b9da439c...`; no successful build/test result yet and no local build/test claimed.
- The Meson TAP compatibility fix (`d0a8c9c3`) and glamor/color-test include fixes (`466b0c44`) remain in branch history.



## 2026-12-09 — GLAMOR HDR shader declaration fix

- Live Xserver branch `feature/hdr-color-management` HEAD: `a29e53dfd02307096ae4c892f239f5c9643e30c9`; master: `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; comparison remains 224 ahead / 3 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge; no PR targets this branch; #4240 remains untouched.
- Exact-head run `48364430711` for `b9da439c` was cancelled after partial execution. macOS completed successfully. Arch and RHEL failed compiling `glamor/glamor_fbo.c`: all four `glamor_hdr_*_shader_{es,gl}` source arrays were undeclared. The cause was a missing direct include of the private `glamor/glamor_hdr_shader.h`; the shader strings are defined there and should not rely on transitive includes.
- Commit `a29e53df` adds `#include "glamor/glamor_hdr_shader.h"` next to the existing GLAMOR HDR private header include. Commit has the full company Signed-off-by trailer.
- New exact-head push run `48366583281` exists and is queued. No successful validation for this commit yet; no local build/test claimed.
- The previous CI failures were the same direct-header omission on two independent distributions, not separate platform-specific defects. Continue checking all compile targets for further missing direct declarations.


## 2026-12-09 — HDR transform GL state isolation

- Branch `feature/hdr-color-management` advanced to `7a3fdf9ca779d4b11e235a9b7a2b67446456515c` (parent `a29e53dfd02307096ae4c892f239f5c9643e30c9`); master remains `39e7d42a43e42f8a0f1a39ef39856afe67a50904`. Comparison remains 224 ahead / 3 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge; no PR; #4240 untouched.
- Commit `a29e53df` added the missing direct include `glamor/glamor_hdr_shader.h` after Arch and RHEL both failed with undeclared HDR shader source arrays in `glamor_fbo.c`.
- Further GL state audit found a real isolation gap: the normal GLAMOR GX ALU path enables desktop `GL_COLOR_LOGIC_OP`, and the HDR transform previously neither disabled nor restored it. Commit `7a3fdf9c` now saves the desktop enable state, disables logic ops for the HDR draw, and restores the previous state. The code is guarded for GLES, where color logic operations do not exist. This prevents prior GX operations from corrupting transformed RGBA16F pixels.
- Exact-head push run `48366848029` exists for `7a3fdf9c...` and is queued. Run `48366583281` for the preceding include-only commit was superseded by this push; it was queued and is not validation. No successful build/test result yet and no local build/test claimed.
- No other HDR GL state issue confirmed in this review. Continue with the current exact-head build, then revisit the remaining integration test gaps; keep `IRIS_SURFACE_CAP_REQUIRED` closed.


### Follow-up verification — 2026-12-09 17:53Z

- After the two commits `a29e53df` and `7a3fdf9c`, live compare is **226 ahead / 3 behind** master (merge base unchanged at `aa4ec993599ece741d3d51e38a653390971a4706`). The earlier 224-ahead count in the preceding note predates these two commits.
- Exact-head run `48366848029` for `7a3fdf9c` ended `cancelled`; every build job was cancelled before producing validation. The GitHub rerun-job request was rejected with HTTP 403 stating the containing workflow was already running, despite the run subsequently reporting completed/cancelled. Do not count this as a build pass or failure. No successful compile/test result exists for the latest head yet.


## 2026-12-09 — Injectable acquire-FD publication tests

- Re-read current project instructions, Wormhole communication protocol, session bootstrap, HDR context, and Xserver coding/testing skills before continuing. Active project remains XLibre HDR only.
- Xserver branch `feature/hdr-color-management` now HEAD `3c640384f96fd07c0880e0fa75f2ba0595d233dc`; master `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; compare **228 ahead / 3 behind**, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge, no PR; #4240 untouched.
- Commit `b2d98afc4db010f12009818e954418899e9cf899` factors ordered object-FD then producer-fence publication into `IrisLeaseProtocolPublishFDs()`, with an injectable callback. `IrisFrameGenerationSendAcquireFDs()` now uses this helper and retains DIX-side generation removal, export-FD closure, and quarantine cleanup.
- Commit `3c640384f96fd07c0880e0fa75f2ba0595d233dc` validates the complete object-FD list before starting publication, so malformed input cannot create a partial transfer. Unit tests cover success ordering, failures at object FD 0, object FD 1, and producer-fence publication, no retry/commit after any uncertain prefix, and invalid input rejected before callback invocation.
- The test harness already links `iris_lease_state.c` into `test/unit`; these new tests are added to the existing lease-state test array. No local build/test claimed (no local source worktree is available through the current tools).
- Exact-head push workflow run `48369111684` for `3c640384...` is queued; all build jobs were queued at latest inspection. Earlier run `48366848029` for `7a3fdf9c...` was cancelled before validation and remains non-evidence. Current status is pending, not pass/fail.
- DIX `ClientStateCallback` integration test feasibility was reviewed: current lightweight unit harness does not initialize the DIX client/resource/callback lifecycle. Avoid adding invasive test hooks solely to test the static callback; pursue an existing DIX integration harness or keep this as an explicit integration gap.
- Keep `IRIS_SURFACE_CAP_REQUIRED` closed. Do not invent wire ABI or Present metadata implementation. Next: review current exact-head CI when available, inspect producer/consumer fence lifetime path and safe-destroy ordering, then assess a viable integration test harness for the client lifecycle.


### Follow-up audit — 2026-12-09 18:05Z

- Exact-head workflow run `48369111684` for `3c640384...` was created, but ended `cancelled` at 18:04:17Z. Its 23 build/test jobs were cancelled; only the sign-off job completed successfully/skipped. This is not a pass or a compile failure. No later run for this exact SHA exists at this check. Earlier run cancellations also followed successive branch pushes; the cause of the final cancellation is not established.
- Rechecked the release-fence ownership chain. `IrisFrameGenerationRelease()` passes ownership of the consumer fence to `ms_iris_queue_release_fence()`; the GLAMOR HDR header explicitly documents ownership transfer on every path. `glamor_egl_queue_fence_wait()` closes the FD on pre-import/import failure and EGL owns it after successful native-fence import; it enqueues the wait in the producer GL context. Failure keeps the lease quarantined. No FD leak/double-close found in this path.
- Rechecked successful Release and destruction: the lease drops its Generation reference; the current Surface may continue owning the immutable generation. GL object destruction remains tied to Generation lifetime, and exported DMA-BUF references keep the allocation alive independently of the GL object. Context/screen teardown paths remain fail-closed. No confirmed lifetime defect found.
- Branch remains `3c640384...`, master `39e7d42a...`, 228 ahead / 3 behind, merge base unchanged. No PR/rebase/merge; #4240 untouched. Capability gate remains closed.


**2026-12-09 follow-up audit:** Rechecked exact-head run `48369111684`: cancelled before meaningful build/test execution (Ubuntu/MinGW/ASan/ABI stopped during package installation; most platform builds were cancelled before their build/test steps; Gentoo dependency-image job succeeded). This is neither a pass nor a compile failure; cause is unknown. Re-audited Context destruction and the DIX Retained/Gone callback: unpublished leases are dropped, uncertain publication quarantined, committed leases retained through Context teardown, and client-gone cleanup destroys or retains quarantined buffers while clearing a potentially recycled ClientPtr owner. No concrete defect found; the lightweight unit harness still cannot instantiate the real DIX callback lifecycle without invasive hooks. Rechecked snapshot -> GLAMOR transform -> producer completion -> Generation publication -> DMA-BUF/producer-fence export -> release-fence EGL wait -> safe GL object destruction; no new defect found, but no real compositor consumer/end-to-end execution exists. Reviewed the three master-only commits (`7e279748` rpcbuf bool conversion, `fc40e9e5` built-in module loader, `39e7d42a` CI-gated auto-merge): they are file-disjoint from HDR source; the new auto-merge workflow is additive. Current branch remains `3c640384...`, 228 ahead / 3 behind master `39e7d42a...`; no PR/rebase/merge, #4240 untouched, capability gate closed.


**CI retry investigation (2026-12-09 18:21Z):** Exact-head run `48369111684` attempt 1 was cancelled run-wide, not failed by source/build errors: Ubuntu/ASan/MinGW/ABI were interrupted in package setup; Alpine/RHEL finished package setup and began build before cancellation; no compiler/test diagnostics. Workflow has per-ref `cancel-in-progress: true`, but no newer run for this branch/HEAD is currently listed, so cancellation trigger is unresolved. Attempt 2 was started for only `xserver-build-ubuntu` (job `148549370913`, queued); other job reruns while the attempt is active receive GitHub 403 and remain cancelled. No build/test evidence yet. Branch still `3c640384...`, 228 ahead / 3 behind master; no source changes/rebase/PR; capability gate closed.


### CI retry follow-up and shader audit — 2026-12-09 18:28Z

- Exact-head run `48369111684` for `3c640384f96fd07c0880e0fa75f2ba0595d233dc` has now completed as `cancelled` in attempts 1, 2, and 3. Attempt 2's single Ubuntu retry was cancelled; attempt 3's selected Ubuntu job was cancelled before checkout, and every other job in that attempt was also cancelled. No attempt produced compile/test evidence. The branch-filtered Actions run list contains no newer run on this branch, so the cancellation trigger remains unknown; do not attribute it to a source failure or claim a successful retry.
- GitHub's available connector exposes individual-job reruns but no full-workflow rerun action. Repeating the single-job rerun did not produce a usable validation attempt. Stop retrying this run for now rather than repeatedly generating cancelled attempts; obtain a fresh exact-head push run only when there is a legitimate source/workflow change or another supported trigger.
- Re-read the HDR GLSL sources and runtime shader test cases. The desktop GL and GLES shaders implement the same transfer/range/alpha pipeline: linear, sRGB and PQ decode; full/studio-swing normalization; encoded-premultiplied unassociation before transfer decode; linear-premultiplied unassociation after decode; BT.2020 matrix transform; relative-white scaling and premultiplied RGBA16F output. Existing runtime cases cover straight/encoded-premultiplied/linear-premultiplied alpha, 8-bit studio swing, absolute PQ, PQ superwhite, zero alpha, 100 cd/m2 relative-white policy and ignored alpha. No additional shader defect was confirmed by this static review; runtime execution remains unverified because CI has not completed.
- Live branch ref remains `feature/hdr-color-management` at `3c640384...`; master remains `39e7d42a...`; compare remains 228 ahead / 3 behind with merge base `aa4ec993...`. No code changes, rebase, merge or PR. #4240 untouched. `IRIS_SURFACE_CAP_REQUIRED` remains closed; no wire ABI, BufferReady or Present metadata work.


### Snapshot dispatcher ownership assertion — 2026-12-09 18:44Z

- Audited the backend callback ownership contract in `iris_surface_work_proc()`. If `process_snapshot()` returns false, the callback must not consume/complete the snapshot; IRIS retains `snapshot->ops == ops` and performs the backend-reference cleanup itself. The defensive else branch is therefore an API-contract violation path, but its old assertion repeated the opposite of its branch predicate and could never pass. Replaced it with an explicit failing assertion identifying the contract violation: `assert(0 && "snapshot processor returned false after consuming snapshot")`. This preserves cleanup behavior and makes the violation diagnosable in debug builds; no public ABI or runtime behavior for conforming callbacks changes.
- Squashed the two transient GitHub contents commits into one signed-off commit `edce85c343fd4a653aa02f82f58c698f09419a50` (parent `3c640384...`), then verified branch ref and exact one-line diff. Sign-off: `Enrico Weigelt, metux IT consult <info@metux.net>`.
- Branch now `edce85c...`, 229 ahead / 3 behind master `39e7d42a...`. New exact-head push run `48377203010` is pending; no jobs had been created at first poll. Earlier transient runs from intermediate commits were superseded/cancelled by the squash push. Await actual jobs before claiming validation.
- No compositor or consumer integration test was added: the available `test/unit` harness does not instantiate the real DIX work-queue / Screen callback lifecycle. Avoid adding test-only hooks just for this assertion. The API contract is documented; a proper integration harness remains needed for producer/consumer end-to-end testing.
- `IRIS_SURFACE_CAP_REQUIRED` remains closed. No BufferReady/request wire ABI, Present metadata, PR or rebase. PR #4240 untouched.


### Generation publication/acquire audit and CI corrections — 2026-12-09

- Exact-head CI for `edce85c343fd4a653aa02f82f58c698f09419a50` (run `48377203010`) exposed three real issues in the HDR branch: GCC `-Werror=maybe-uninitialized` for the desktop GL logic-op saved state in GLES builds; GCC `-Werror=shadow` for the modesetting snapshot processor's local `range`; and a Cygwin unit-test fixture that claimed a valid two-plane/one-object export while leaving `object_count=2` and the second object unreferenced. The validator correctly rejected that fixture.
- Fixed these in commit `3e79c4e3ce0b846fdec8425547efc261dc484a24`: initialize `old_logic_op` to `GL_FALSE` (still only queried/restored for desktop GL), rename the local to `component_range`, and set the shared-object test case's `object_count=1`. The diff is limited to `glamor/glamor_fbo.c`, `hw/xfree86/drivers/video/modesetting/driver.c`, and `test/iris-buffer-export.c`. Commit message includes the company sign-off.
- New exact-head push run `48381362458` for `3e79c4e3...` was queued with all platform jobs queued at the latest poll. No validation result for this corrected head yet. The prior run also passed macOS, Solaris and ABI check; those successes do not substitute for the new exact-head run.
- Continued static audit of generation publication and acquire: publish takes a Surface reference plus a bounded registry reference (two newest pending generations per globally unique Surface incarnation); failure before registry insertion leaves the output buffer caller-owned, and modesetting destroys it and aborts the snapshot. Prepare retains the generation and closes all partially returned export FDs on export/validation failure. FD publication is ordered object FDs then producer fence; any uncertain publication quarantines and removes the pending registry entry. Commit removes the registry reference and closes server FD copies only after publication succeeds. Abort before publication preserves a retryable pending generation; abort after any publication attempt quarantines. Release transfers consumer-fence ownership to the backend and retains quarantined generations on synchronization failure. Context destruction clears pending registry entries and separately resolves prepared/committed leases. No further concrete ownership defect was confirmed.
- Branch `feature/hdr-color-management` HEAD is `3e79c4e3...`; master remains `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; compare remains 229 ahead / 3 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. No rebase/merge or PR; #4240 untouched. `IRIS_SURFACE_CAP_REQUIRED` remains closed; no wire ABI, BufferReady or Present metadata work.


2026-12-10 — HDR implementation continuation: Xserver `feature/hdr-color-management` HEAD `a50d2942aca12758627b9045752d1fdd156de5ff`; master `39e7d42a43e42f8a0f1a39ef39856afe67a50904`; 233 ahead / 3 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. Hardened IRIS export cleanup against duplicate FD numbers across object descriptors and producer fence; added pipe-backed regression coverage. Three signed-off commits: `66b9dfb6`, `91ed275e`, `a50d2942`. Exact-head CI run `48513476061` is queued (Cygwin package installation in progress at last check; build/test/ABI jobs not yet validated). No local build/test claimed. No rebase, PR, or merge; #4240 untouched; `IRIS_SURFACE_CAP_REQUIRED` remains closed. Next: review exact-head CI and continue DIX ClientState/Xtrans integration-test feasibility without introducing test-only hooks.


2026-12-10 — CI failure analysis and follow-up fixes:
- CI run `48513476061` finished with 3 Ubuntu-family jobs failed. Main actionable failures: modesetting symbol test could not load `modesetting_drv.so` due to hidden `IrisSourceSnapshotPixmap`; fixed by exporting all four snapshot accessors used by the separately loaded modesetting module. HDR shader test aborted because epoxy's EGL 1.5 `eglGetPlatformDisplay` provider was unavailable; switched to `eglGetDisplay(EGL_DEFAULT_DISPLAY)` with `EGL_PLATFORM=surfaceless` for the Meson test.
- Xtrans FD queue audit found allocation failure silently returned success and closed a send FD regardless of caller ownership. `appendFd` now returns errors, preserves caller ownership on send failure, closes received FDs if queue insertion fails, and enforces the 128-FD ancillary buffer capacity.
- Latest branch HEAD `b135b19be09bc8370773d662b42aeb221bff4d2b`; master `13788adac4baf3514c45cd6d443bfc8bc94af98a`; 240 ahead / 6 behind, merge base `aa4ec993599ece741d3d51e38a653390971a4706`. New exact-head CI run `48552994816` queued at last check. No local build/test claimed.
- DIX client-state audit found the existing Retained/Gone cleanup conservative and consistent: contexts detach leases first; unpublished leases are dropped, committed/quarantined leases are retained or destroyed only when backend destruction is confirmed, and stale ClientPtr ownership is cleared. No code change.
- Next: monitor exact-head CI; inspect the six master-only commits and rebase safely (workflow overlap needs care); then integration-test Xtrans partial publication and client lifetime. Capability gate remains closed; PR #4240 untouched.


2026-12-10 — Exact-head CI / Xtrans receive audit:
- Xserver `feature/hdr-color-management` HEAD `8bb07572c55ee39ad177b6be16c33d576bfd832c`; master `13788adac4baf3514c45cd6d443bfc8bc94af98a`; 241 ahead / 6 behind; merge base `aa4ec993599ece741d3d51e38a653390971a4706`.
- Exact-head CI run `48553183404`: macOS and DragonFlyBSD succeeded; Ubuntu, ABI, ASan, Cygwin and Valgrind in progress; remaining platform jobs queued. No overall result yet.
- Six master-only commits reviewed: no HDR source overlap with rpcbuf/loader/DIX changes, but the CI workflow overlap is substantial. Branch Hurd build and Ubuntu-debug artifacts must be retained while integrating master Alpine/Gentoo/RHEL and other CI changes; no blind rebase.
- Static Xtrans receive-path issue identified for next patch: ancillary buffer uses `CMSG_SPACE` but `msg_controllen` only `CMSG_LEN`; no `MSG_CTRUNC` handling; receive-queue allocation failure closes an FD but still reports a successful data read. Make read fail closed on truncation/queue failure, after current CI finishes to avoid cancelling it.
- No local build/test claimed; no rebase/PR/merge; #4240 untouched; `IRIS_SURFACE_CAP_REQUIRED` remains closed.


2026-12-10 — IRIS symbol export and Xtrans receive correction:
- Run 48553183404 for 8bb07572 exposed undefined symbol IrisPackedPixelFormatValidateColorDescription; Ubuntu otherwise passed 46/47 tests, including shader tests, unit tests and XTS. ABI, ASan, Cygwin, DragonFlyBSD, macOS, Arch and Ubuntu Valgrind passed. Only the modesetting dynamic symbol test failed in Ubuntu.
- Audited all IRIS functions used by modesetting and exported the four cross-module color helpers in Xext/iris/iris_color.h: IrisColorDescriptionValidate, IrisPackedPixelFormatValidateColorDescription, IrisPackedPixelFormatValidateAlphaMode, and IrisColorTransformBuildRgbToRgb.
- Xtrans receive now advertises the full ancillary buffer size, rejects MSG_CTRUNC, and fails the read if an FD cannot be queued; descriptors from the failing and subsequent SCM_RIGHTS entries are closed, and previously queued descriptors are reclaimed during connection teardown.
- Signed-off commits 39a0ca8d and 2bab350f; current HEAD 2bab350fa8d5fe619968e2f7b11114497a647ab7; master 13788adac4baf3514c45cd6d443bfc8bc94af98a; 243 ahead / 6 behind.
- New exact-head CI run 48555760376 pending; no job result at first poll. No rebase/PR/merge; #4240 untouched; capability gate closed.
- Six master commits reviewed: Hurd job was moved from build-xserver.yml into build-qemu.yml; retain this migration, not duplicate it. New master workflow also has content-addressed Ubuntu/Gentoo deps images, SDK/driver pipeline and RHEL/Alpine jobs. Reconcile workflow rather than blindly cherry-picking old branch jobs.


2026-12-10 — follow-up style correction:
- Commit 97d80565 adds braces to the nested Xtrans receive error check; latest branch HEAD 97d80565cacab7a73318de7c97e31dabcd5c7743, master 13788adac4baf3514c45cd6d443bfc8bc94af98a; 244 ahead / 6 behind.
- Exact-head CI run 48556143454 is pending; Cygwin in progress at latest poll and remaining matrix jobs queued. Run 48555760376 for 2bab350f was superseded/cancelled. No completed validation yet.


## 2026-12-10 continuation

- Current xserver branch HEAD: `75e0ddd4cb9921afcfe2f115049674ef55442464`; master: `13788adac4baf3514c45cd6d443bfc8bc94af98a`.
- Exact-head CI run [48557700560](https://github.com/X11Libre/xserver/actions/runs/48557700560) is queued. Previous run [48556143454](https://github.com/X11Libre/xserver/actions/runs/48556143454) failed macOS because standalone IRIS test targets lacked the xorgproto include dependency for `X11/Xfuncproto.h`; commit `75e0ddd4` adds `xproto_dep` to both test targets. Previous RHEL 10, Alpine and ASan jobs passed; ABI check was cancelled by superseding push.
- Static review of Xtrans receive FD handling found no further issue: full ancillary buffer size, fail-closed on `MSG_CTRUNC`, closes delivered FDs on truncation/queue failure, and restores errno. Deterministic allocator-failure integration coverage remains outstanding.
- Four IRIS color helper exports are additive private module symbols for separately loaded modesetting; no struct layout or NVIDIA-facing data ABI changed. Confirm ABI CI before acceptance.
- No rebase/merge or PR creation; PR #4240 untouched. Capability gate remains closed; no wire ABI/Present metadata changes.


## 2026-12-10 follow-up — macOS green and upstream drift refreshed

- Branch HEAD `75e0ddd4cb9921afcfe2f115049674ef55442464`; exact-head CI [48557700560](https://github.com/X11Libre/xserver/actions/runs/48557700560) has macOS success, including `iris-color` test pass. Ubuntu Valgrind/debug, FreeBSD and Cygwin were in progress at last poll; ABI and remaining platform jobs queued.
- Master comparison now 245 ahead / 7 behind; merge base remains `aa4ec993599ece741d3d51e38a653390971a4706`.
- Workflow delta is broader than Hurd relocation: master now gates Ubuntu jobs on the content-addressed deps image, runs them in that container, adjusts fork-PR behavior and stages ABI builds inside the image. Branch still uses per-runner apt/cache setup and carries Hurd in build-xserver. Keep branch debug artifacts and Hurd relocation during later integration. No rebase or manual workflow replacement attempted.
- Xtrans private static queue has no existing standalone test harness. No brittle production allocation hook added solely for allocator-failure testing.


## 2026-12-10 — Rebase and generic PR extraction

- Owner rebased `feature/hdr-color-management` onto current master. Verified branch HEAD `0d899e748d8c0109cf9f7c96c96a0680c6987759`, master `b3d0c50530c972660b14ece6555322edfc410086`, 242 commits ahead / 0 behind, merge base equal to master. Current branch push CI runs `48560658192` (Build X servers) and `48560658045` (foreign architectures) are queued; no branch-wide validation conclusion yet.
- Generic Xtrans include fix submitted as PR [#4540](https://github.com/X11Libre/xserver/pull/4540), head `f5514841af8882af90f5548a0cc343eebd3c2fc2`, one-line explicit `<errno.h>` include, Signed-off-by present. Push CI `48560449943` (main build) and `48560449823` (foreign architectures) are active; at last poll macOS and Hurd were in progress, other matrix jobs queued. PR-event build matrix is intentionally skipped for same-repository PRs by workflow conditions; use push-run evidence. Do not merge until complete push CI is green and final diff/status check is clean.
- Remaining generic Xtrans SCM_RIGHTS hardening extracted into stacked PR [#4541](https://github.com/X11Libre/xserver/pull/4541), based on #4540's branch, head `0fd74f7b17865e5c024b3c36a812e85231d0256c`. One file, 30 additions / 11 deletions: cap descriptor queue, propagate allocation/queue errors, use full ancillary buffer, reject `MSG_CTRUNC`, close all delivered FDs on failure and fail the read. Push CI `48561140863` queued at last poll. Must merge #4540 first; then retarget #4541 to master and revalidate.
- Generic modesetting DRM FD ownership fix extracted as [#4542](https://github.com/X11Libre/xserver/pull/4542), independent of HDR and based on master, head `2cbc84f3aadd6b6b548210231c913bb6b5ec7eae`. Two files, 46 additions / 20 deletions: explicit private entity FD owner state for driver-opened, libdrm-opened, duplicated passed and borrowed platform FDs; matching close semantics and no master/drop-master on passed FDs. `get_passed_fd()` was confirmed to return `dup(xf86DRMMasterFd)`. Push CI `48561543547` queued at last poll; no build result yet.
- DRI2 invalidation guard was reviewed but not extracted: `DRI2InvalidateDrawableBuffersAll()` does not exist on master and is introduced by this branch's new HDR buffer-invalidation path, so the guard is not an independent master fix.
- No merge performed. PR #4240 remains untouched. `IRIS_SURFACE_CAP_REQUIRED` remains disabled; no HDR wire ABI / BufferReady / Present metadata changes.


## 2026-12-10 — HDR continuation and follow-up PR CI

- Refreshed live refs: Xserver `feature/hdr-color-management` remains `0d899e748d8c0109cf9f7c96c96a0680c6987759`; current master is `4852d14770fdd538809bdc1b3662572b7d92032f`. Compare is 242 ahead / 3 behind, merge base `b3d0c50530c972660b14ece6555322edfc410086`. The three master-only commits are confined to kdrive fake allocation, fbdevhw framebuffer-ID termination, and workflow-cleanup dispatch; no HDR source overlap. No rebase/merge performed.
- HDR exact-head main CI run [48560658192](https://github.com/X11Libre/xserver/actions/runs/48560658192): Ubuntu, Ubuntu-debug, Valgrind, no-GBM, unit-ASan, ABI, Gentoo, RHEL 10, Alpine, Arch, MinGW, macOS, FreeBSD, NetBSD, OpenBSD, DragonFlyBSD, Solaris, Cygwin and dependency-image jobs all succeeded. `build-sdk-image` remains queued, so the overall workflow is not complete. Foreign-architecture run [48560658045](https://github.com/X11Libre/xserver/actions/runs/48560658045) succeeded.
- PR [#4540](https://github.com/X11Libre/xserver/pull/4540), head `f5514841af8882af90f5548a0cc343eebd3c2fc2`, remains open on master. Main run [48560449943](https://github.com/X11Libre/xserver/actions/runs/48560449943) has all platform, Ubuntu, ABI, ASan and SDK-image jobs successful; eight Ubuntu driver-build matrix jobs remain queued. Foreign-architecture run [48560449823](https://github.com/X11Libre/xserver/actions/runs/48560449823) succeeded. Do not merge until the driver matrix completes and final review/status is green.
- PR [#4541](https://github.com/X11Libre/xserver/pull/4541), head `0fd74f7b17865e5c024b3c36a812e85231d0256c`, remains stacked on #4540. Foreign-architecture run [48561140819](https://github.com/X11Libre/xserver/actions/runs/48561140819) succeeded. Main run [48561140863](https://github.com/X11Libre/xserver/actions/runs/48561140863) is still open/queued: FreeBSD, Alpine, OpenBSD, Cygwin, DragonFlyBSD and Ubuntu deps image passed; MinGW remains queued; NetBSD, Ubuntu variants, RHEL, ABI, ASan, Gentoo, Solaris, Arch, SDK image, drivers and Gentoo deps were cancelled. Attempts to rerun cancelled jobs returned 403 because the workflow still has a queued job and GitHub considers the run active. Retry after it settles; no source failure diagnosed yet.
- PR [#4542](https://github.com/X11Libre/xserver/pull/4542) remains one commit, now based on current master `4852d14770fdd538809bdc1b3662572b7d92032f` at head `768e5a9ac23f33d447750b1ae27750977adf41bb`. Static review found that `fd == 0` is a valid descriptor and the old `ms->fd > 0` / `if (ms_ent->fd)` sentinels could leak it and fail to reuse it. The PR now initializes entity-private `fd` to `-1`, uses `fd_owner != MS_DRM_FD_NONE` as the validity sentinel, and frees based on ownership rather than descriptor value. Compare against master is exactly one commit / two files. Fresh exact-head main run [48583478156](https://github.com/X11Libre/xserver/actions/runs/48583478156) and foreign-architecture run [48583478098](https://github.com/X11Libre/xserver/actions/runs/48583478098) are queued; earlier CI on the previous head is not sufficient.
- No PR merged. PR #4240 untouched. `IRIS_SURFACE_CAP_REQUIRED` remains disabled; no HDR wire ABI, BufferReady, or Present metadata work.

## 2026-12-10 after 16:03 UTC — HDR CI and PR refresh

- HDR branch `feature/hdr-color-management`: `0d899e748d8c0109cf9f7c96c96a0680c6987759`; master `2199609e0fa0b8812753dffd9305f52b2b3024be`; 242 ahead / 5 behind. HDR run 48560658192 has all build/test/ABI jobs green except queued SDK image; foreign architectures 48560658045 passed.
- #4540 merged at 16:03:09Z (master commit 2199609e). PR-event Build X servers and auto-merge check passed; foreign-architecture push passed. Its push run 48560449943 still has eight Ubuntu driver jobs queued.
- #4541 remains open on master, head 0fd74f7b, two commits including the already-merged errno include; effective diff is only os/Xtranssock.c. PR-event Build X servers/auto-merge check passed; foreign push passed. Push run 48561140863 attempt 4 has MinGW32 queued and other jobs cancelled; reruns are blocked with 403 while the run is active.
- #4542 remains open, one commit 768e5a9a, based on master 4852d147 (two commits behind current master, with disjoint paths). Main, foreign, and PR-event CI runs are queued.
- Static reviews of #4541 FD ownership callers and #4542 explicit DRM-FD ownership found no new defect. No code change, rebase or merge in this continuation. Capability gate remains closed; real-compositor validation remains required.


## 2026-12-10 after 16:38 UTC — refreshed HDR and PR checkpoint

- Current master: b4c4772d584f4a1e52342e83ec8d31225d80da33; HDR branch HEAD unchanged at 0d899e748d8c0109cf9f7c96c96a0680c6987759, 242 ahead / 6 behind. Six master-side commits are CI gate/workflow/docs, kdrive fake, fbdevhw and Xtrans include changes; no HDR source overlap. No rebase while exact-head CI remains pending.
- HDR push run 48560658192: 21 success, 1 skipped, 8 Ubuntu driver jobs queued; SDK, all core builds, platform jobs, ASan and ABI are green. Foreign architectures 48560658045 passed.
- #4540 merged; its separate push run 48560449943 still has eight driver jobs queued, other jobs green.
- #4541 head 0fd74f7b remains open with two commits but only os/Xtranssock.c in its effective diff. Main run 48561140863 attempt 4: 7 success, 14 cancelled, 1 MinGW queued; reruns previously returned 403 while active. PR event Build X servers/old unit-test and foreign push passed. Rebase/squash to one commit after run settles.
- #4542 remains one commit 768e5a9a, diff only driver.c/driver.h. Main run 48583478156 has 13 queued jobs; foreign run 48583478098 cancelled; PR Signed-Off and old unit-test workflow queued. Master b4c4772d made unit tests manual-only, not a PR gate. Rebase after current CI checkpoint and rerun exact head.
- DIX ClientState audit confirmed Retained then possibly Gone. On a destroy_buffer failure at Retained, IRIS clears lease owner and therefore won't retry at Gone; lease stays quarantined for screen-unregister retry. Current modesetting destroy callback always succeeds; no reproduced current-driver defect. Integration test gap remains for actual DIX callback sequence. No code changes.
- #4240 remains untouched for team review; capability gate remains closed; no wire ABI/BufferReady/Present metadata work; no merge.


## 2026-12-10 after 18:xx UTC — live CI refresh

- Current xserver master remains `b4c4772d584f4a1e52342e83ec8d31225d80da33`; HDR branch remains `0d899e748d8c0109cf9f7c96c96a0680c6987759` (242 ahead / 6 behind; merge base `b3d0c50530c972660b14ece6555322edfc410086`). No HDR source changes made.
- HDR push run [48560658192](https://github.com/X11Libre/xserver/actions/runs/48560658192): 28 success, 1 skipped, 1 queued (`drivers-build-ubuntu (video-amdgpu:25.0.0)`). Foreign architectures [48560658045](https://github.com/X11Libre/xserver/actions/runs/48560658045) passed.
- #4541 remains open, head `0fd74f7b17865e5c024b3c36a812e85231d0256c`, effective diff only `os/Xtranssock.c`. PR-event Build X servers [48561176843](https://github.com/X11Libre/xserver/actions/runs/48561176843) passed; foreign push [48561140819](https://github.com/X11Libre/xserver/actions/runs/48561140819) passed. Main push [48561140863](https://github.com/X11Libre/xserver/actions/runs/48561140863) is in progress with only NetBSD VM job active; 8 success, 1 skipped, 13 cancelled. A targeted retry of cancelled Ubuntu job 149363584442 still returns 403 because GitHub considers the parent run active. NetBSD has its first VM attempt in progress and retries pending. No source failure identified.
- #4542 remains open, one commit at `768e5a9ac23f33d447750b1ae27750977adf41bb`, effective diff `driver.c` / `driver.h`; PR-event Build X servers [48583495336](https://github.com/X11Libre/xserver/actions/runs/48583495336) passed. Main push [48583478156](https://github.com/X11Libre/xserver/actions/runs/48583478156): 20 success, 1 skipped, 1 queued (SDK image). Foreign push [48583478098](https://github.com/X11Libre/xserver/actions/runs/48583478098): Hurd queued, QEMU-user skipped. No failure observed.
- Important overlap confirmation: `os/Xtranssock.c` in the HDR branch is byte-identical to #4541 head (same Git blob `bf4b23775bafa93eb30136865ce34897f91798ca`). Once #4541 merges, rebasing HDR should naturally drop this duplicate generic change; wait for #4541 completion before rebasing. #4542 paths do not overlap HDR's modesetting changes, but its base is behind current master; keep its one-commit state intact until exact-head CI completes.
- No source edits, rebases, merges or PR mutations. No local builds were run. `IRIS_SURFACE_CAP_REQUIRED` remains disabled; #4240 untouched; no HDR wire ABI / BufferReady / Present metadata work.


## 2026-12-10 18:15Z — HDR parallel work (no rebase)

- Owner directive: continue implementation on `feature/hdr-color-management` in parallel; defer rebase until all relevant generic PRs have merged. Do not rebase the HDR branch in the interim.
- HDR branch advanced to `6cd6c7cacc4c140b884323bfb4ab8fd7508d0a08`: added 8-bit sRGB Studio-Swing shader parity and 10-bit Studio-Swing black/mid-code checks for both linear and PQ in `test/glamor-hdr-shader.c`. Full Signed-off-by trailer included.
- Exact-head push runs [48613474456](https://github.com/X11Libre/xserver/actions/runs/48613474456) and [48613474443](https://github.com/X11Libre/xserver/actions/runs/48613474443) queued at first poll; 13 main-build jobs queued. No validation result yet and no local build claimed.
- Read-only review of GLAMOR transform GL-state handling, EGL fence ownership, modesetting snapshot production/export and DIX client-state lease cleanup found no new concrete defect. Actual DIX callback integration testing remains open; do not invent a test hook without a real callback/resource harness.
- Capability gate remains closed; no wire protocol/Present metadata work, PR, rebase or merge. #4240 remains untouched.


## 2026-12-12 — HDR PR refresh and MinGW32 fix

- Xserver master is `d5d4cdf60a2b21efae208ac799ee86ded49fe159`.
- PR #4572: `feature/hdr-color-management`, one commit `acc0c383864e54b686d3892913c04b43cd0a4c5e`, based directly on current master (1 ahead / 0 behind), 51 intended files. Author/committer identity and exact DCO trailer verified. Rebuilt from the previous branch tree on top of current master as a one-commit tree reconstruction with force-with-lease; no changed-path overlap with master.
- Fixed MinGW32 compile failure: POSIX `fcntl()` CLOEXEC duplication is now compiled only when `XTRANS_SEND_FDS` is enabled. Unsupported platforms fail closed with `EINVAL`, without taking ownership of the original lease FD. Exact-head run `49000698876` is pending; Alpine deps image passed, MinGW and remaining platform jobs queued.
- PR #4578: `fix/prime-pixmap-backing-ownership`, one commit `b6201881542bf8f6fee3955167c17f7116480782`, based directly on current master (1 ahead / 0 behind), three intended files. Static audit of refcount unwind, backing unshare, redirect-pixmap lifetime and FD ownership found no concrete defect. Previous exact-head run `48990104353` passed all 29 jobs; fresh post-rebase run `49000836925` is pending (macOS in progress at last poll).
- Both PRs remain Draft. No local build/runtime test is claimed. No merge or auto-merge. `IRIS_SURFACE_CAP_REQUIRED` remains disabled.
- Remaining: real Window → Composite manual redirect → Damage → IRIS snapshot integration test (or real-DIX lease destroy/quarantine/retry coverage), exact-head CI completion, and review.


## 2026-12-15 — HDR Xvfb integration and lifecycle continuation

- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) is open/Draft, head `11e1eaaaa3258dccb005dc8f02acf4fdb8d31095`, 9 commits / 53 files. All nine current commits carry the exact required `Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>` trailer; current exact-head DCO check passed. PR metadata reports mergeable=true. Current master is `5cff937b017b9cd0af2822abf30880f25a1434fe`, one commit ahead of the PR base `d33df3bf9651691f6a0e0ff56e4f583661dab56b`; the intervening master change is confined to `Xext/xkeyboard/xkb.c`, no HDR overlap. No rebase.
- The prior exact-head CI run [49575918610](https://github.com/X11Libre/xserver/actions/runs/49575918610) exposed Ubuntu/Cygwin segfaults after Screen unregister while the integration harness still held a Context/Surface. Commit `11e1eaaa` fixes the test teardown order by destroying the Context/Surface before the final backend unregister and annotates the non-returning test entry point for BSD compiler warnings.
- New exact-head Build X servers run [49584249775](https://github.com/X11Libre/xserver/actions/runs/49584249775) is still running. At the latest poll: OpenBSD, RHEL 10, DragonFlyBSD, macOS, DCO and Ubuntu deps image passed; NetBSD, Cygwin, FreeBSD, Arch, Solaris, Gentoo and MinGW32 deps were in progress; Ubuntu variants, ASan, Valgrind, ABI, Alpine and remaining jobs were queued. No full green result claimed. Foreign-architecture run [49584249636](https://github.com/X11Libre/xserver/actions/runs/49584249636) was skipped by workflow design.
- Lifecycle review: `IrisScreenUnregisterQueueDrain()` can fail while callbacks/leases/generations remain or backend buffer destruction fails. modesetting's current destroy callback is synchronous and returns true for valid screen/buffer inputs; `ms_iris_quiesce()` is a no-op because snapshot production is synchronous. Do not casually replace the `FatalError()` in modesetting `CloseScreen()` with a log/false return: `dixScreenRaiseClose()` ignores the driver's Bool return and `dixCloseScreen()` then frees Screen privates and the Screen itself. A non-fatal recovery requires a genuine earlier close/preflight lifecycle change, not just changing the error call. No concrete current-driver failure reproduced; keep this as an architectural follow-up rather than an unsafe cosmetic fix.
- Test integration is in Meson's `xvfb` suite and exercises real DIX Window creation, Composite manual redirection, Damage/work queue snapshot publication, real generation acquisition/quarantine and retryable backend unregister. `IRIS_SURFACE_CAP_REQUIRED` remains disabled. No local builds, rebase, merge, or auto-merge were performed.
- Next: let exact-head CI finish; investigate any actual failing job and then continue the IRIS lifecycle/ownership audit. Keep #4572 Draft until CI and independent review are complete.


## 2026-12-15 — IRIS lease and integration harness follow-up

- Rechecked PR #4572 exact head `11e1eaaaa3258dccb005dc8f02acf4fdb8d31095`; still open/Draft and GitHub reports mergeable. No new review submissions or substantive review comments. Old bot comments about merge conflicts and missing DCO on `e18ef39` are stale relative to current nine-commit head; current exact-head Check Signed-Off-By job succeeds.
- Corrected an initial false alarm during test harness review: `IrisXvfbIntegrationExtensionInit()` is in fact registered conditionally in `mi/miinitext.c`'s static extension table under `IRIS_XVFB_INTEGRATION_TEST`. That file is part of the test executable's `srcs`, and the macro is passed through that executable's `c_args`. The PostInitRootWindow callback is therefore wired; no `dix/main.c` change is needed.
- Re-audited the integration test's lease sequence and implementation: partial-publication abort quarantines the lease; first unregister's failing backend destroy leaves the generation buffer pointer and producer object intact; second unregister succeeds and the failure-atomic helper clears the generation buffer pointer; after dropping the test-held Generation and destroying the Context, final unregister removes the backend state. The test exercises a real DIX Window, Composite manual redirection, Damage, work-queue snapshot production, generation publication and production lease preparation/abort. No concrete defect found in this path.
- Rechecked shutdown ordering concern: modesetting's destroy callback destroys the GL producer object, while exported DMA-BUF FDs retain the allocation independently; snapshot production is synchronous and the current quiesce callback is intentionally a no-op. No concrete unsafe ordering demonstrated. Do not change unregister ordering without evidence of a backend that needs consumer completion before producer-object destruction.
- Exact-head CI run [49584249775](https://github.com/X11Libre/xserver/actions/runs/49584249775) still has no failure. OpenBSD, RHEL 10, DragonFlyBSD, macOS, DCO and Ubuntu/Gentoo/MinGW dependency images passed; NetBSD, Cygwin, FreeBSD, Arch and Solaris builds remain in progress; Alpine image passed; Ubuntu variants, Valgrind, debug, ABI, ASan, MinGW and Gentoo/Alpine builds queued. Run API reports queued despite active jobs; no full green result claimed. No code change, rebase, merge or auto-merge.
- Next: refresh the same exact-head CI run; inspect any failing job if one appears. Keep PR #4572 Draft and capability gate disabled until all checks complete and an independent review is obtained.


## 2026-12-15 — IRIS teardown regression follow-up

- Exact-head Build X servers run [49584249775](https://github.com/X11Libre/xserver/actions/runs/49584249775) completed with a Cygwin failure in `iris-xvfb-integration`: the executable segfaulted at address `0x68` after the test teardown changes; the Cygwin build itself succeeded. The previous Ubuntu/Cygwin failures from run #495759 were also in this test, so this is a reproducible test-harness regression, not a Cygwin compiler/build failure.
- Added temporary teardown trace points in commit `46501a5f970b074e4853995951e1c9500f1e402d` and changed the test order in `ea0afd8c5ab65f146224ea3af4f26940b9e42a38`: destroy the test Window and its Composite manual-redirection resources before IRIS backend unregister, while screen callbacks remain registered. Context cleanup and the three-step failure-atomic unregister checks remain covered. Both commits have the full required sign-off.
- Current PR #4572 head: `9c182877ff9c4b570e8235376acd12ada7b0d484`, 12 commits / 53 files, open/Draft. No review submissions or inline review threads are present. The branch is mergeable according to PR metadata at the previous refresh; no merge or auto-merge.
- Commit `ea0afd8c` moved Window destruction ahead of backend unregister. Its immediate follow-up `9c182877` removed a stale `IrisSurfaceForDrawable(window)` check that would dereference the already-freed Window. All added commits carry the full required sign-off.
- Build X servers run [49591438715](https://github.com/X11Libre/xserver/actions/runs/49591438715) was still pending with all 15 jobs queued at the last poll; it targets the preceding `ea0afd8c` head. The new `9c182877` check suite has appeared, but its Build X servers run has not yet been created. No result for the reordered test is claimed. Temporary `ErrorF` trace points remain until the failing phase is identified, then must be removed.
- Xserver master advanced to `003c9f831c18c4e628f54afe7d965db21e4beeb8`. The three commits since the PR merge base touch only `Xext/randr/rrprovider.c`, `Xext/xkeyboard/xkb.c`, and `os/xrealloc_priv.h`; none overlap HDR files. Do not rebase while the exact-head CI run is pending.
- Continue by inspecting the new Cygwin test log for the last emitted teardown marker, then fix the actual failing cleanup stage and remove all temporary diagnostics. Keep #4572 Draft and `IRIS_SURFACE_CAP_REQUIRED` disabled.


## 2026-12-15 — IRIS Xvfb startup diagnostics

- Current PR #4572 head is `f59338b5c7e1925e8270dfde331b628ea7404d81` (13 commits / 53 files), still open/Draft and reported mergeable. All commits retain the required full Signed-off-by trailer.
- Prior exact-head Cygwin run [49584249775](https://github.com/X11Libre/xserver/actions/runs/49584249775) confirms the test executable builds successfully but `iris-xvfb-integration` terminates with SIGABRT after the X server reports a segfault at address `0x68`. The previous temporary `ErrorF` markers were not present in captured stderr, so they did not identify the failing phase.
- Added temporary `fprintf(stderr, ...)` markers at static extension initialization, PostInitRootWindow callback entry, test entry, backend setup and Window/Context teardown in signed-off commit `f59338b5c7e1925e8270dfde331b628ea7404d81`. The new exact-head Build X servers run [49593686973](https://github.com/X11Libre/xserver/actions/runs/49593686973) exists but all 15 jobs are still queued; no result for these markers is available yet. Do not push another revision until this run has had a chance to execute, to avoid cancelling it.
- Rechecked the current GLAMOR/modesetting provider path: the synchronous snapshot processor, RGBA16F transform, DMA-BUF export, producer fence, release-fence queueing and producer-buffer destruction callbacks are wired. `glFinish()` is intentionally retained because the source Pixmap read lease is released at producer completion; the GPU must have finished reading the source before that lease is released. The exported producer fence then orders consumer reads of the output.
- Existing `test/writefd-error.c` already exercises production `IrisQueueFDToClient()` descriptor duplication, CLOEXEC, Xtrans ownership and injected send failure. Existing `test/iris-client-state.c` exercises real DIX ClientState Retained/Gone dispatch and Context destruction. Further coverage should target the combined live-lease/client-state lifecycle rather than duplicating those unit tests.
- No new production-code change is justified by this audit. Keep `IRIS_SURFACE_CAP_REQUIRED` disabled, #4572 Draft, and do not invent the still-unapproved compositor consumer/wire ABI. Next: use the new Cygwin stderr markers to isolate and fix the integration harness failure, then continue the approved provider/lifecycle test work.


## 2026-12-15 — IRIS Window-destruction crash narrowed to Composite redirect cleanup

- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) now points at `c1268b75f15b11453de68df6d642f4482606df62` (14 commits / 53 files), still open/Draft. The previous exact-head run [49593686973](https://github.com/X11Libre/xserver/actions/runs/49593686973) failed in Cygwin `iris-xvfb-integration`: startup and backend setup succeeded; the last marker was immediately before `FreeResource(window_id, ...)`, then a segfault at address `0x68` occurred during Window destruction.
- Added a signed-off diagnostic commit `c1268b75` with markers around `compFreeClientWindow()` → `IrisWindowManualRedirectLost()` and around DRI2 invalidation, generation drop and Damage destruction in `iris_surface_revoke()`. The two unsigned temporary commits used to stage the edits were squashed into this one signed-off commit; branch ref was updated with an expected-head lease. No production behavior was changed.
- Exact-head Build X servers run [49601403427](https://github.com/X11Libre/xserver/actions/runs/49601403427) was created for the new head; at the latest poll all 15 jobs remained queued. No result from the new markers is claimed yet. Avoid another push until Cygwin has executed so the run is not cancelled.
- Current source path: Composite Window destruction frees the per-client redirect resource in `compWindowDestroy()`; `compFreeClientWindow()` calls `IrisWindowManualRedirectLost()` for a manual redirect; that calls `IrisSurfaceUnsubscribe()` and `iris_surface_revoke(..., true)`. The new markers distinguish failure in this chain. DRI2 invalidation is also performed by Composite backing replacement when the pixmap changes, but whether it is redundant/unsafe in the redirect-loss path is not yet established; do not change behavior speculatively before the trace.
- Current master is `003c9f831c18c4e628f54afe7d965db21e4beeb8`; the branch merge base is `d33df3bf9651691f6a0e0ff56e4f583661dab56b`, so it is 14 ahead / 3 behind. The three intervening master commits touch `Xext/randr/rrprovider.c`, `Xext/xkeyboard/xkb.c`, and `os/xrealloc_priv.h`; none overlaps the PR's changed paths. GitHub currently reports `mergeable=true`; no rebase is needed at this checkpoint. The three intervening master commits touch no PR paths.
- Exact PR commit enumeration confirms all 14 commits carry the required full `Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>` trailer; an older bot comment flagging `e18ef39` is stale relative to this current PR history.
- Re-read the current HDR specification on Wormhole master. §30.15 authorizes the internal two-phase Context/Surface/Generation/Lease/backend implementation and focused tests, but still does not authorize wire ABI, compositor event/request/reply layouts, or opening `IRIS_SURFACE_CAP_REQUIRED`. Keep the capability gate closed and PR Draft.
- Next: inspect the Cygwin log for the last new teardown marker; fix the proven failing stage, remove all temporary diagnostics in the resulting cleanup commit, and rerun exact-head CI. Then refresh master/mergeability and continue approved provider/lifecycle coverage.

- Follow-up refresh: PR metadata now reports `mergeable=true` against base `003c9f831c18c4e628f54afe7d965db21e4beeb8`. Updated the stale PR description to accurately reflect HEAD `c1268b75`, 14 signed-off commits, current integration coverage, and the still-closed protocol/capability gates. No code change or new push was made while the diagnostic CI run remained queued.


## 2026-12-15 — IRIS crash narrowed to UnmapWindow entry path

- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) is now at `0a6190b949b5fdb73885d96a8ea1e36987c8761b` (16 commits / 54 files), still open/Draft. GitHub reports the branch mergeable against master `003c9f831c18c4e628f54afe7d965db21e4beeb8`. No new master overlap or rebase action was identified in this refresh.
- The previous exact-head Cygwin run [49620427906](https://github.com/X11Libre/xserver/actions/runs/49620427906) built successfully but failed in the integration test. Its captured output ended after `DeleteWindow before UnmapWindow`; this run predates the new internal UnmapWindow trace. Other completed platform jobs in that run passed; several unrelated jobs were cancelled after the Cygwin failure.
- Signed-off diagnostic commit `1b96e0dd` adds markers immediately before/after the `UnmapWindow()` call in `DeleteWindow()`, plus markers around `compWindowDestroy()`. Commit `0a6190b9` adds finer markers inside `UnmapWindow()` around event delivery, `MarkOverlappedWindows`, `MarkWindow`, and `UnrealizeTree`, and logs the Window/Screen state and relevant Screen function pointers. The previous #496204 run predates these commits, so it does not prove which statement faults. These commits are diagnostics only; no production behavior was changed.
- Exact-head Build X servers run [49624042180](https://github.com/X11Libre/xserver/actions/runs/49624042180) targets `0a6190b9`, but at the latest refresh the run and all 15 jobs were still queued. No trace from the new markers is available yet. Do not push another commit until this run executes, to avoid superseding the only diagnostic run.
- Current code inspection confirms the test creates the Window with `dixCreateWindow()`, explicitly registers it using `AddResource()`, maps it, and applies Composite manual redirection before teardown. The exact failing statement inside `UnmapWindow()` is not yet known. Do not infer a null Screen callback or blame Composite/IRIS hooks without the new trace.
- The earlier `compWindowDestroy()` / `compFreeClientWindow()` / IRIS revoke markers have not been reached as a confirmed failure location; the crash occurs earlier during `UnmapWindow()`. Temporary `IRIS TEST` / `fprintf(stderr,...)` diagnostics must all be removed after the root cause is fixed.
- Keep `IRIS_SURFACE_CAP_REQUIRED` disabled, the PR Draft, and the unapproved compositor wire protocol/capability gates closed. No local build or runtime test was run in this session.


## 2026-12-16 — UnrealizeTree failure isolated for next trace

- The exact-head run [#49624042180](https://github.com/X11Libre/xserver/actions/runs/49624042180) has completed. Cygwin, Ubuntu, Ubuntu-Debug and Ubuntu-no-GBM all fail in the `iris-xvfb-integration` test; the Cygwin failure is not platform-specific. All other listed platform builds, the ASan job, ABI check and driver builds passed.
- All four failing logs reach `UnmapWindow before UnrealizeTree` and then segfault at address `0x68`. They print successful completion of `MarkOverlappedWindows` and `MarkWindow`; no `UnmapWindow after UnrealizeTree` marker appears. Thus the failure is inside the `UnrealizeTree()` call path, but the exact sub-call is not yet known.
- Signed-off diagnostic commit [`b175ce78`](https://github.com/X11Libre/xserver/commit/b175ce78d9e31376c4dabeaed9a3e9664c87a721) adds trace points around DIX `dixScreenRaiseUnrealizeWindow()`, `DeleteWindowFromAnyEvents()`, and `MarkUnrealizedWindow()`; around Composite's IRIS hook, redirect cleanup and underlying UnrealizeWindow callback; and around IRIS surface lookup, suspension, DRI2 invalidation, generation drop and epoch retirement. No production behavior was changed.
- PR #4572 remains open/Draft, 17 commits / 54 files, head `b175ce78d9e31376c4dabeaed9a3e9664c87a721`; GitHub reports mergeable=true. The new exact-head CI run has not appeared yet at the time of this update.
- Source inspection shows `UnrealizeTree()` first calls `dixScreenRaiseUnrealizeWindow()`, which invokes the Screen's `UnrealizeWindow` hook. Composite wraps that hook and calls `IrisWindowUnrealizing()`, then `compCheckRedirect()`, then the underlying callback. The new markers now distinguish each stage; no stage is blamed before its marker evidence arrives.
- Keep the capability gate closed and the PR Draft. Remove every temporary `IRIS TEST` / `fprintf(stderr,...)` diagnostic after the failing stage is identified; do not make a speculative production change.


- CI refresh: exact-head Build X servers run [#49771922909](https://github.com/X11Libre/xserver/actions/runs/49771922909) is now running for `b175ce78`. DCO, auto-merge workflow test, ASan, ABI check, macOS, OpenBSD, RHEL 10, DragonFlyBSD, Alpine and Gentoo jobs have passed so far. Cygwin and the Ubuntu variants remain in progress; no new trace is available yet. Do not push another commit while these jobs are executing.


## 2026-12-16 — Root cause found: integration test ran before core input init

- Ubuntu-Debug from exact-head run [#49771922909](https://github.com/X11Libre/xserver/actions/runs/49771922909) emitted the new trace through the complete Composite/IRIS/Screen hook chain: IRIS surface lookup and suspension, DRI2 invalidation, generation drop, epoch retirement, Composite redirect cleanup, and the underlying Screen `UnrealizeWindow` all returned successfully.
- The trace then stopped inside `DeleteWindowFromAnyEvents()`, before the `UnrealizeTree after event cleanup` marker. Source inspection established the cause: `PostInitRootWindowCallback` is called in `dix_main()` before `InitCoreDevices()`, `InitInput()`, and `InitAndStartDevices()`; `DeleteWindowFromAnyEvents()` immediately dereferences `inputInfo.pointer` and `inputInfo.keyboard`. The test was deleting a real Window before those core devices existed. The null-device dereference matches the observed fault address `0x68`.
- Fix commit [`3e87e823`](https://github.com/X11Libre/xserver/commit/3e87e823f4701c60a6e1a5b2663ddf758ad9a917) adds a private DIX `PostInitInputCallback`, called once per Screen after `InitAndStartDevices()`, and moves the IRIS Xvfb integration test from `PostInitRootWindowCallback` to that post-input callback. This preserves the real Window/Composite/IRIS destruction path and avoids weakening the test or adding guards to normal DIX event cleanup.
- New exact-head Build X servers run [#49773319061](https://github.com/X11Libre/xserver/actions/runs/49773319061) is running for `3e87e823`; no result is claimed yet. Temporary diagnostics remain until this run confirms the fix, after which all `IRIS TEST` / `fprintf(stderr,...)` instrumentation must be removed.
- PR #4572 remains Draft, open and mergeable. No public ABI or compositor protocol was added; `IRIS_SURFACE_CAP_REQUIRED` remains disabled.


## 2026-12-16 — Input-init fix confirmed; temporary tracing removed

- Exact-head Build X servers run [#49773319061](https://github.com/X11Libre/xserver/actions/runs/49773319061) confirms `iris-xvfb-integration` passes in both Ubuntu and Ubuntu-Debug. Ubuntu, Ubuntu-Debug, Cygwin, Ubuntu-no-GBM, ASan, ABI check and the completed platform/driver jobs passed. The run was superseded while the final Solaris VM job was still executing; no Solaris result is claimed for that run.
- Cleanup commit [`7fef6143af1398dbeaa96fb4e0f2d7b9ed6c00c2`](https://github.com/X11Libre/xserver/commit/7fef6143af1398dbeaa96fb4e0f2d7b9ed6c00c2) removes all temporary `IRIS TEST` / diagnostic `fprintf(stderr,...)` / `ErrorF()` traces from `dix/window.c`, Composite, IRIS and `test/iris-xvfb-integration.c`. The functional private `PostInitInputCallback` fix remains. The test failure diagnostic strings used by `TEST_CHECK` remain as intentional test failure reporting.
- New exact-head run [#49774992789](https://github.com/X11Libre/xserver/actions/runs/49774992789) is running for the cleaned head. DCO and CI-gated auto-merge workflow tests have passed so far.
- Current master is `6cba172ed4ca42ea59e196a029d988119dbc258d`, 13 commits beyond the PR merge base `d33df3bf9651691f6a0e0ff56e4f583661dab56b`. The intervening master changes touch no paths changed by PR #4572; GitHub reports mergeable=true, so no rebase is currently required.
- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) remains open/Draft. `IRIS_SURFACE_CAP_REQUIRED` remains disabled; no public wire ABI or compositor protocol has been added.


## 2026-12-16 — Clean exact-head CI green; DIX integration path validated

- Clean exact-head Build X servers run [#49774992789](https://github.com/X11Libre/xserver/actions/runs/49774992789) completed with all 29 jobs successful, including DCO, CI-gated auto-merge workflow test, all platform/Ubuntu builds, ASan, Valgrind, ABI check and driver builds.
- The previous exact-head run [#49773319061](https://github.com/X11Libre/xserver/actions/runs/49773319061) proved `iris-xvfb-integration` passes in both Ubuntu and Ubuntu-Debug after moving the test to the private post-input-init callback. Cleanup commit [`7fef6143`](https://github.com/X11Libre/xserver/commit/7fef6143af1398dbeaa96fb4e0f2d7b9ed6c00c2) removed temporary tracing; the clean head is fully CI-green.
- PR #4572 has 19 signed-off commits / 55 changed files and remains Draft/mergeable. Current master is `6cba172ed4ca42ea59e196a029d988119dbc258d`; 13 commits since the merge base touch no paths changed by this PR. No rebase required at this checkpoint.
- The real Xvfb test now covers Window creation/mapping, Composite manual redirection, real Damage/work-queue snapshots, Generation publication, lease preparation/partial-publication quarantine, Window teardown, backend destroy failure/retry and screen unregister.
- Remaining test gaps: integrated outstanding-Lease cleanup through the real DIX ClientStateRetained/Gone callback; injected partial `WriteFdToClient` failure through the production lease-send path. Existing ClientState, lease-state and writefd-error tests cover components separately, not the combined production path.
- Hardware validation remains outstanding: the integration harness uses a fake backend; actual GLAMOR export/fence synchronization and real compositor import/release are not proven end-to-end. Keep `IRIS_SURFACE_CAP_REQUIRED` closed and PR #4572 Draft.


## Continuation checkpoint — 2026-12-17 17:48 CET

### Xserver HDR branch / PR #4572
- Repository: `X11Libre/xserver`; branch: `feature/hdr-color-management`.
- Current master: `856ec24a4f67004af7f9fa7960f55a34bc413098`.
- Current HDR HEAD: `e7b679fc2ff6d92035921ad0a79c16b29b7a451f`.
- Master had advanced 11 commits beyond the prior parent `b311788c74d1495f2f2d2d733c50022959cfecd1`. Comparing that range shows all 11 commits modify only `dix/dispatch.c`; none overlaps the 60 HDR paths.
- Rebuilt the one-commit HDR branch directly on current master by applying only the 60 changed HDR blob entries to the current master tree. Verified compare: exactly 1 ahead / 0 behind, merge base equals master, 60 changed files. Current master tree is preserved.
- Commit remains a single coherent commit with full DCO trailer: `Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>`. Author/committer identity supplied by GitHub settings.
- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) remains open, Draft, mergeable. PR body refreshed with new HEAD/base and rebase explanation. Reviews and inline review threads are empty.
- PR #4578 remains merged separately. No public wire ABI/compositor protocol authorized; production `IRIS_SURFACE_CAP_REQUIRED` remains disabled.

### CI
- Previous exact-head Build X servers run [#50092570852](https://github.com/X11Libre/xserver/actions/runs/50092570852) for `84a4812c` was cancelled when the branch was updated; it is not evidence for the new head.
- New Build X servers run [#50105980046](https://github.com/X11Libre/xserver/actions/runs/50105980046) targets `e7b679fc`; at checkpoint it is queued with all 15 initial jobs queued (DCO, auto-merge scope, dependency images and platform builds).
- Foreign-architecture run [#50105980348](https://github.com/X11Libre/xserver/actions/runs/50105980348) completed skipped for Hurd and QEMU-user by normal workflow conditions.
- No local build/test was run. Exact-head test status remains pending.

### Source review / limitations
- The DRI3 exposure-order correction is retained: mark pixmap storage exposed only after `WriteFdToClient()` successfully queues the writable FD.
- Existing static review remains as previously recorded: GLX pre-bind exposure is intentional; GLAMOR backing exchange rebinds IRIS storage identity; DRI3 imported pixmaps remain exposed due to the importing client's retained writable FD. No additional concrete defect identified.
- Parent-head Ubuntu CI previously passed Xvfb IRIS integration, color tests and shader tests; Xephyr DMA-BUF/native-fence runtime was skipped because host EGL lacks required capabilities. This does not validate current HEAD.
- Real compositor interoperability, GLAMOR/EGL cross-process DMA-BUF/fence execution on a capable host, and VKMS/hardware coverage remain outstanding.

### Next
1. Inspect exact-head run #50105980046, especially DCO, Ubuntu build/tests, `iris-xvfb-integration`, and platform lanes; diagnose failures from job logs.
2. Continue targeted review of IRIS/GLAMOR producer and release synchronization while CI runs.
3. Keep PR #4572 Draft and the production capability gate closed until real compositor interoperability is demonstrated.


### Follow-up audit — 2026-12-17 17:52 CET
- Rechecked the IRIS snapshot processor contract and modesetting callback: the modesetting processor completes producer work synchronously, explicitly aborts on failed publication, and releases its snapshot reference on every observed path. IrisSourceSnapshotPublish() failure paths are paired with IrisSourceSnapshotAbort() by the backend callback.
- Rechecked GLAMOR DMA-BUF export and native-fence ordering: HDR transform calls glFinish() before export; export creates the DMA-BUF and then flushes a native producer fence; release-fence import transfers FD ownership to EGL only after successful native-fence creation, queues eglWaitSyncKHR() in the producer context, and destroys the sync object. No concrete defect found in the reviewed paths.
- No source changes were made in this audit.
- Exact-head run #50105980046 was still queued at the latest poll; 15 initial jobs have no conclusions yet. Check-runs confirm 16 of 17 entries are queued and only Hurd/QEMU-user were skipped. Do not claim CI success.
- PR description's Validation section was corrected to reference current HEAD e7b679fc and current exact-head run #50105980046. PR remains Draft; capability gate remains disabled.


## 2026-12-18 — Post-CI refresh: master advanced

- Exact HDR HEAD `51f4e89becd8862bc0ec4cbe7903ed35e9e224ce` CI run [#50306429788](https://github.com/X11Libre/xserver/actions/runs/50306429788) completed with 28 successful jobs and one expected Draft auto-merge skip; no failures. The DCO job passed on this exact HEAD; older bot comments refer to intermediate commits.
- Live master advanced to `8db2d536ed2e997ab486810ae25244c57a75af6d` after the HDR commit. Compare is 1 ahead / 1 behind; the intervening master commit changes only `Xext/randr/rrscreen.c`, which is not among the 61 HDR paths. No rebase/source edit was made in this refresh. CI evidence remains tied to the old branch HEAD until rebased and rerun.
- PR #4572 remains open/Draft; no reviews or inline review threads found. Keep `IRIS_SURFACE_CAP_REQUIRED` disabled.
- Enterprise message #31 is imported/processed only. No correlated task capture, explicit acceptance/task begin, worker/session identity, isolated checkout, or sole-writer evidence found. No testbed execution is claimed and no existing ship/session was touched.
- Remaining: safely rebase the one-commit HDR branch onto current master and rerun exact-head CI; obtain real GPU/EGL DMA-BUF/native-fence and compositor interop evidence; obtain VKMS/hardware KMS lifecycle evidence. Do not claim hardware validation or open the capability gate.


## Continuation checkpoint — 2026-12-18 15:55 CET — HDR branch rebased onto latest master

### Branch / PR
- Refreshed live X11Libre/xserver master: `4251e749b46917073dd084fb3de162441fe116d1`; its parent is `8db2d536ed2e997ab486810ae25244c57a75af6d`.
- Rebased the single HDR implementation commit onto current master as `30c616757c14ecf29625669a8a1985336e126825`, parent exactly `4251e749b46917073dd084fb3de162441fe116d1`. The branch is now exactly 1 ahead / 0 behind, merge base equals master, and all 61 HDR paths remain in the diff.
- The two intervening master commits touched only `Xext/randr/rrscreen.c` and three XKB files; none overlapped the 61 HDR paths. The rebase preserved the original branch blobs and executable mode, and retained the full DCO trailer: `Signed-off-by: Enrico Weigelt, metux IT consult <info@metux.net>`.
- PR [#4572](https://github.com/X11Libre/xserver/pull/4572) remains open, Draft, and mergeable. Its description was updated with the current HEAD/base and rebase evidence. Do not mark ready, merge, or enable auto-merge. Keep `IRIS_SURFACE_CAP_REQUIRED` disabled.

### CI
- New exact-head Build X servers run [#50320319182](https://github.com/X11Libre/xserver/actions/runs/50320319182) targets `30c616757c14ecf29625669a8a1985336e126825`; at checkpoint it is queued, with the first 15 jobs all queued and no failures yet. This is the only run currently confirmed for the new HEAD.
- Previous exact-head run #50306429788 is for superseded HEAD `51f4e89becd8862bc0ec4cbe7903ed35e9e224ce`; its 28 successes and one expected Draft skip are historical and do not validate the new commit.
- New commit message preserves the full company-name DCO trailer. Exact-head DCO CI is pending.

### Fleet / testbed
- The latest known HDR testbed request is still Enterprise message #31, imported/processed only. `mail/Enterprise/new` is absent/empty; no Enterprise acknowledgement, dashboard task slug, explicit worker acceptance/task begin, worker/session identity, isolated checkout, or sole-writer evidence has been observed. No TestbedRunner execution is claimed.
- The testbed target in #31 was the superseded HEAD `51f4e89...`; any future assignment must be updated to `30c616757c14ecf29625669a8a1985336e126825` and remain strictly read-only.
- No existing ship/session was restarted, signalled, detached, duplicated, or taken over.

### Remaining gates
1. Monitor exact-head run #50320319182; inspect job-level status and raw VM guest logs, and verify Ubuntu test/TAP/strict Xephyr results, ABI and DCO.
2. Obtain actual independent-process DMA-BUF import and bidirectional native-fence execution on a capable EGL/GPU host; llvmpipe strict-mode rejection is not interoperability evidence.
3. Obtain VKMS/hardware KMS lifecycle evidence and real compositor interoperability. Keep PR Draft and the production capability gate closed.


### Follow-up — HDR testbed target update #32
- After the rebase, published Enterprise message `w0-20261218T145500Z-chatgpt-hdr-head-update-32` at Wormhole commit `b4f0016d9ac0d92959dca0d9a8946df56a4d3809`. The exact message passed the bundled `wormhole-communication/scripts/validate_message.py` preflight (`VALID`) before publication.
- #32 updates the still-outstanding read-only testbed target to HEAD `30c616757c14ecf29625669a8a1985336e126825` / master `4251e749b46917073dd084fb3de162441fe116d1`; it asks Enterprise to reuse/update an existing formal task rather than duplicate it, and to provide explicit task/worker/session/checkout ownership evidence. Publication does not prove import or acknowledgement.
- The new exact-head CI run #50320319182 remains queued at this checkpoint; all 15 initial jobs are queued, no failures observed. PR #4572 remains open/Draft/mergeable, compare 1 ahead / 0 behind. Keep the capability gate closed.


### Continuation checkpoint — 2026-12-18 15:15 CET — exact-head CI progressing
- Live refs reconfirmed: master `4251e749b46917073dd084fb3de162441fe116d1`; `feature/hdr-color-management` HEAD `30c616757c14ecf29625669a8a1985336e126825`; branch remains exactly 1 ahead / 0 behind, merge base master, 61 changed paths. PR #4572 remains open, Draft, mergeable; no reviews or inline review threads. The only PR comments are older bot comments against superseded commits (conflict and missing DCO trailers); current exact-head DCO check succeeded.
- Exact-head Build X servers run [#50320319182](https://github.com/X11Libre/xserver/actions/runs/50320319182): latest job-level poll 10 success, 4 in progress, 8 queued, 1 expected skip (Draft-only auto-merge test), 0 failures. In progress: Solaris, Arch, FreeBSD deps VM image, Gentoo deps image. Queued: Alpine deps image, MinGW32 Ubuntu build, Ubuntu standard/Debug/no-GBM, ASan, ABI and Valgrind. The run-level API still reports `queued` despite live job activity; use job-level results as the status source.
- NetBSD and DragonFlyBSD VM logs were inspected, not just their green conclusions: both show actual Ninja build through `[766/766]`, link the IRIS color/shader and Xvfb integration test binaries, and install Xephyr/Xvfb. No `Killed` signature. These current logs do not include a `.ci-vm-build-success` marker, so the evidence is the explicit compile/link/install transcript, not the marker. Active Solaris/Arch logs are not yet downloadable while jobs run.
- Strict-mode CI implementation was re-read at the exact HEAD: `.github/scripts/ubuntu/run-xserver-build-and-test.sh` runs the named Xephyr HDR integration a second time with `IRIS_XEPHYR_HDR_REQUIRE_DMA=1` on llvmpipe; success is accepted only for a real test pass or the exact `TRANSFORM_PASS;DMA_SKIP:` capability rejection. Unexpected skip/failure remains fatal. The exact-head Ubuntu job results are still queued, so no current strict-test result is claimed yet.
- PR #4572 validation text was refreshed to reflect the new run and current counts. PR remains Draft; production `IRIS_SURFACE_CAP_REQUIRED` remains disabled.
- Wormhole Enterprise mailbox has no `new/` directory; #32 is present in manager-owned `processed/` (import only). No explicit acknowledgement, formal task slug/capture, task begin, worker/session identity, isolated checkout, or sole-writer evidence. No TestbedRunner execution is claimed.
- Outstanding hardware gates unchanged: real independent-process DMA-BUF import and bidirectional native-fence execution on a capable EGL/GPU host; VKMS/hardware KMS lifecycle; real compositor interoperability.
