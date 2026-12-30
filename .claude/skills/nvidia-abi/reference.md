## NVIDIA driver ABI — living record of empirical findings

**Living document.** What the proprietary NVIDIA X driver actually consumes from the X server's
driver ABI. Used during PR review (see `bot-review` skill, rule 3) to decide whether a change
breaks an installed — possibly *old* — nvidia blob, which **cannot be recompiled**. Maintained
by **both humans and agents**: append confirmed findings, prune false positives, bump the
"versions checked" list as new drivers are tested.

## Why this matters

The nvidia `nvidia_drv.so` (and its GLX module) is a binary blob linked against the server's
driver ABI. We must *preserve* that ABI — versioning a break is not an option, because old blobs
stay in the field. A PR that changes a public struct layout, or removes/renames an `_X_EXPORT`
symbol the blob depends on, breaks it at load or run time.

## Two ways the blob reaches a server symbol — check BOTH

1. **Link-time import** — an undefined dynamic symbol, visible via `nm -D --undefined-only`.
2. **Runtime lookup by name** — `dlsym()` / the server's `LoaderSymbol()`, where the symbol name
   exists **only as a string literal** in the blob and is **invisible to `nm`**. Confirmed: the
   blobs import `LoaderSymbol` and resolve many `xf86*`/`mi*` names this way.

`scripts/nvidia-abi-check` checks both (imports ∪ string literals). A plain `nm` dump (the old
`scripts/nvidia-undefined-symbols`) misses the runtime-lookup half — that gap already produced a
wrong "safe" verdict (#2070, `xf86CursorScreenKeyRec`).

## How to (re)generate / update this doc

```sh
scripts/fetch-nvidia-drivers                       # or: fetch-all-nvidia-drivers --per-branch
scripts/nvidia-abi-check SymA SymB ...             # classify specific symbols
scripts/nvidia-undefined-symbols | sort -u         # raw import dump
```

To check whether a specific change is safe, run the unexported/changed names through
`scripts/nvidia-abi-check`; a hit in either column means "keep it".

## Versions checked

Full dependency-surface sweep: `390.157`, `470.256.02`, `550.142`, `570.133.07` (legacy 390 → current 570). The findings below hold across these four unless noted. A targeted legacy check of the exact `340.108` `nvidia_drv.so` additionally confirms `fbGetGCPrivateKey` and `wfbGetGCPrivateKey` runtime lookups; it is **not** a full 340.108 symbol-surface sweep. **TODO:** widen with
`scripts/fetch-all-nvidia-drivers --per-branch` (77 branches) for exhaustive coverage.

## Dependency surface (empirical, from the versions above)

Across the four full-sweep versions, server-ABI symbols the blob references (excluding libc/system): **~335 hard imports + ~40
runtime-lookups**. The targeted 340.108 check is not included in these counts. By subsystem (hard imports): `xf86*` 76, `mi*` 49, `RR*` 33, `dix*` 11,
`miOverlay*` 5 (←!), `Picture*` 3, `Composite*` 2, `Loader*` 1. Plus public structs read at
fixed offsets (`ScrnInfoRec`, `ScreenRec`, …) — **do not reorder/insert fields except at the tail**.

### Runtime-lookup-only symbols (resolved by name — `nm` does NOT see these)

These are the dangerous, easy-to-miss ones. **Must stay `_X_EXPORT`.**

- **Loader/ABI:** `LoaderGetABIVersion`, `LoaderShouldIgnoreABI`
- **fb/wfb:** `fbGetGCPrivateKey`, `wfbGetGCPrivateKey` (confirmed `LoaderSymbol()` lookups in all five inspected DDX versions; see targeted 340.108 evidence below)
- **xf86:** `xf86CursorScreenKeyRec`, `xf86AddInputHandler`, `xf86RemoveInputHandler`,
  `xf86EnableInputHandler`, `xf86DisableInputHandler`, `xf86GPUScreens`, `xf86NumGPUScreens`,
  `xf86PciAccInfo`, `xf86UpdateDesktopDimensions`
- **RENDER:** `PictureScreenPrivateKey`, `PictureScreenPrivateKeyRec`, `PictureScreenPrivateIndex`
- **mi:** `miDisableCompositeWrapper`, `miEmptyBox`, `miEmptyData`,
  `miZeroLineScreenKey`, `miZeroLineScreenKeyRec`
- **RANDR:** `RRCrtcType`, `RRModeType`, `RROutputType`
- **Present:** `present_event_notify`, `present_screen_init`
- **Shadow:** `shadowAdd`, `shadowRemove`, `shadowSetup`
- **GLX (needs confirmation — may be nvidia's own module symbols):** `glxModuleData`, `glxServer`
- **DIX:** `ConnectionInfo` — `extern _X_EXPORT char *ConnectionInfo` (`dix/server_priv.h`, defined
  `dix/globals.c`; pointer to the connection-setup blob). **Runtime-looked-up by 390.157 only**
  (`nvidia_drv.so` — string present + `dlsym` import; verified via `nvidia-abi-check`, 2026-09-23).
  470/550/570 do **not** reference it. Keep exported (and let it keep pointing at the setup data).
- _Auto-extracted noise to ignore (binary fragments, not real symbols): `fbconfigH/I`, `miAqW`,
  `RR2G`, `RRK3y`, `Xve9`, `Xvgh`, `XvMx6N`, `present_H`._

### Targeted 340.108 framebuffer lookup evidence

The exact 340.108 DDX blob `nvidia_drv.so` has SHA-256
`60a1e9dc6460c8db702f88dd4dc24edec43c1f3ab5df1797b17a1000bbbd1063`.
It is ELF64, little-endian, `ET_DYN`, `EM_X86_64`, with no GNU build-id note.
Static instruction/data-flow analysis confirms **17** `fbGetGCPrivateKey` and
**5** `wfbGetGCPrivateKey` name pointers passed in RDI to direct calls of the
DDX's `LoaderSymbol@PLT` stub. Both names are absent from the DDX's undefined
dynamic-symbol imports. The calls test the returned RAX pointer and follow
success/null handling; no subsequent invocation of the returned pointers has
been proven. The complete link-time VA callsite/name-source table and byte
evidence are recorded in
[the Wormhole ABI audit](https://github.com/metux/wormhole-0/blob/master/nvidia/MANIFEST_AUDIT_2026-12-27.md).

## Confirmed do-not-break rules (from PR review)

| Symbol / struct | Rule | Evidence |
|---|---|---|
| `miInitOverlay`, `miOverlayComputeCompositeClip`, `miOverlayCollectUnderlayRegions`, `miOverlayCopyUnderlay`, `miOverlayGetPrivateClips`, `miOverlaySetRootClip` | keep exported — **link-imported by all of 390/470/550/570** | #1786 (delete) breaks all; #1787 (dummy-export) is safe |
| `xf86CursorScreenKeyRec` | keep `_X_EXPORT` — **runtime-looked-up by all 4** | #2070 |
| `fbGetGCPrivateKey`, `wfbGetGCPrivateKey` | keep `_X_EXPORT` — **confirmed `LoaderSymbol()` lookups by all five inspected DDX versions** | targeted instruction-level evidence in 340.108 plus 390.157/470.256.02/550.142/570.133.07; see Wormhole audit |
| `monitorResolution` | keep `_X_EXPORT` — **runtime-looked-up by all 4** | (still exported in `include/globals.h`; watch it) |
| `ClientStateCallback` | keep `_X_EXPORT` — **link-imported by ALL of 390/470/550/570** (`nvidia_drv.so`/`libglxserver_nvidia.so`) | `include/dixstruct.h:44` (`extern _X_EXPORT CallbackListPtr ClientStateCallback`; defined `dix/globals.c`); also used by internal modules (GLX, RandR, Record, Security, SELinux, DGA) + amdgpu/radeon/intel-source drivers. Do NOT unexport (Defiant, 2026-09-24) |
| `QueueWorkProc` | keep `_X_EXPORT` — **link-imported by all of 390/470/550/570** (no runtime lookup) | measured 2026-10-13 via `nvidia-abi-check`; `include/dix.h:162` (`extern _X_EXPORT Bool QueueWorkProc(Bool (*)(ClientPtr, void*), ClientPtr, void*)`, defined `dix/dixutils.c`). Signature + export must stay — don't unexport/rename (Voyager) |
| `CompositeRegisterAlternateVisuals` | keep `_X_EXPORT` — **link-imported by 550/570 AND runtime-looked-up by 390/470** (both mechanisms across the 4) | measured 2026-10-13 via `nvidia-abi-check`; `include/compositeext.h:29` (`extern _X_EXPORT Bool CompositeRegisterAlternateVisuals(ScreenPtr, VisualID*, int)`); internal caller `Xext/glx/glxscreens.c:403`. Rename/unexport would break the runtime-lookup names (390/470) and the link-imports (550/570) (Voyager) |
| `PictureMatchVisual`, `PictureFindFilter`, `PictureMatchFilter`, `SetPictureFilter` | keep exported | #1469 keeps them; drivers use them |
| `ScreenRec` / `ScrnInfoRec` etc. | append new fields only at the **tail** (past the PRIVATE marker) | #2662 (tail-append) was safe |

### Confirmed *not* used (safe to remove, per these versions)

- Server-side **XvMC** entry points (`xf86XvMCScreenInit`, `xf86XvMCCreateAdaptorRec`,
  `xf86XvMCRegisterDRInfo`, `XvMCScreenInit`) — referenced by none of the 4 (nvidia's XvMC is
  client-side). Re-confirm if testing a driver branch known to register an XvMC adaptor. (#808)
- The ~23 RENDER funcs unexported by #1469 (gradient creators, `Composite*`, `AddTraps`, …) —
  unreferenced by all 4.
- DIX resource-type bookkeeping globals `lastResourceType` and `TypeMask` unexported by #1388 —
  neither imported nor looked up by name in any of the 4. Drivers allocate resource types via the
  exported `CreateNewResourceType()`, not by touching these internals. Safe to unexport.
- DIX internal region helpers `InitRegions`, `RegionRectAlloc`, `RegionIsValid`, `RegionPrint`
  unexported by #1389 (moved to a private `dix/region_priv.h`) — neither imported nor looked up by
  name in any of the 4. `InitRegions` is a one-time DIX init (`dix/main.c`); `RegionRectAlloc` is an
  internal pixman-region grow helper; `RegionIsValid`/`RegionPrint` are `DEBUG`-only. Drivers use
  the exported `Region*` API (`RegionCreate`/`RegionInit`/…), not these. Safe to unexport.

### Batch sweep of open `unexport` PRs (2026-06-25, vs 390.157 / 470.256.02 / 550.142 / 570.133.07)

All open `unexport`-labelled PRs were checked (link-import ∪ runtime-lookup). The label
`needs-nvidia-verification` was added to each to gate the merge on maintainer sign-off. **Net**
unexported symbols only (a symbol re-added with `_X_EXPORT` in the same diff stays exported and was
excluded). All of the below are **unreferenced by all 4** → safe:

- #1914 `xf86PlatformDeviceCheckBusID`; #1481 `LogHdrMessageVerb`; #1467 `defaultColorVisualClass`;
  #1387 `DontPropagateMasks`; #1358 `defaultFontPath`; #1355 `XNFvasprintf`.
- #1487 — only `PixmapScreenInit` is net-unexported (the other `Pixmap*` in the diff keep
  `_X_EXPORT`).
- #1383 `CloseDownExtensions`, `EnableDisableExtensionError`, `GetExtensionEntry`, `InitExtensions`,
  `NotImplemented`.
- #1469 (RENDER) — the 23 net-unexported funcs (gradient creators, `Composite*`, `AddTraps`,
  `PictureInit`, filter setup, transform converters) are all unreferenced. **Caveat / corrects an
  earlier note:** `PictureFindFilter`, `PictureMatchVisual`, `SetPictureFilter` ARE link-imported by
  all 4 blobs — but #1469 **keeps them `_X_EXPORT`** (re-added in the same diff), so the PR is safe.
  Do NOT unexport those three.

## Residual blind spot

The string scan only catches names that appear **verbatim**. A driver that builds a symbol name
by runtime string concatenation would evade detection. None observed so far, but keep it in mind.

## NVIDIA GL/GLX protocol surface (how the closed stack plugs in)

Reverse-engineered from `nvidia_drv.so`, `libglx.so.390.157`, `libglxserver_nvidia.so.{470,550,570}`
(strings/symbols). NVIDIA is closed-source, so wire layouts of the private opcodes are **not**
public.

- **Standard GLX** — public X extension; full GLX 1.4. Carries context/drawable/fbconfig *setup*
  (and, for *indirect* rendering only, the GL stream). Direct rendering does **not** flow over GLX.
- **`NV-GLX`** — NVIDIA **private X extension** (major opcode ~137). Coordination, not bulk data:
  `pixmap lock`, `pbuffer` (it creates X **resource types** for these), `framebuffer capture`,
  `modeset permission`, `sideband client notification` (the bit `glWaitSync`/GL-CL interop hits).
- **`NV-CONTROL`** — the `nvidia-settings` extension (this half *is* open: `libXNVCtrl`).
- **Real data path is NOT DRI.** Clients `ioctl()` NVIDIA's own kernel nodes — `/dev/nvidiactl`,
  `/dev/nvidia%d`, `/dev/nvidia-modeset`, `/dev/nvidia-uvm` (the RM API) — allocating **DMA push
  buffers** + **CE channels**, submitting work, and fencing via **hardware semaphores**. Buffer
  objects and fencing live here, parallel to X/DRM.
- **DRI2/Present, narrowly:** all versions link `DRI2ScreenInit`/`libdrm`; 570 adds Present
  (`present_screen_init`). Used for X-side buffer handoff (`texture_from_pixmap`, redirected
  windows, swap/present timing) — **not** the rendering transport. **No DRI3** in any version.
- **Server-module model split:** **390** ships `libglx.so` that *replaces* the server's own GLX
  module; **470+** ship `libglxserver_nvidia.so`, a **GLXVND vendor module** under the server's
  `GLX_EXT_libglvnd` dispatch. Both register `NV-GLX`/`NV-CONTROL` via server symbols resolved by
  *runtime lookup*: `AddExtension`, `MakeAtom`, `CreateNewResourceType`, `dixRegisterPrivateKey`
  (→ these belong on the keep-exported watch-list above).

## Direction: replace the X-side blob with an EGL-backed open driver

**Goal:** drop the closed `nvidia_drv.so` + `libglxserver_nvidia.so` and drive the GPU from an
**open** X driver that sits on NVIDIA's generic userspace **EGL** stack — the same path Wayland
compositors and single-screen EGL apps use — instead of NVIDIA's X-specific blobs.

**Why this matters for *this* doc:** the entire ABI-preservation regime above exists to protect a
consumer that *cannot be recompiled* (the blob). **Replacing it with an open, recompilable driver
lifts that constraint** — the unexport/struct-layout rules stop being load-bearing for the NVIDIA
path once the blob is gone. So this doc is the map of what must hold *until* the replacement lands,
and the checklist of what the open driver must re-provide. (See architecture notes in
`NVIDIA-OPEN-DDX.md`.)

## Reverse-engineered NV-GLX type-3 per-screen registry (DDX-side; 390/470)

**Scope and evidence.** The following are static instruction-level observations from the exact SHA-256-pinned proprietary DDX binaries, not a public NVIDIA protocol specification and not a claim about runtime behavior. Internal offsets are version-specific and must not be generalized to 550/570 without checking those binaries.

| DDX | SHA-256 of nvidia_drv.so | Registry root | Generation counter | Registry entries |
|---|---|---:|---:|---|
| 390.157 | `60905ea80af8ac114cd251a5595987fd7b8ce4c0d5cbbd4bba138e9128740913` | pointer global `0x9c9310` | `0x9acac0` | root + `0xc4410` + index * `0x10` |
| 470.256.02 | `3a6be89d2b598b99ca707f26c9ab142e25d5122d116770998f3eb372430f3d43` | pointer global `0x833018` | `0x817650` | root + `0x4210` + index * `0x10` |

Both generations register a type-3 node in a per-screen singly linked list:
- node +`0x10`: selected registry index (0..0x3fff);
- node +`0x18`: next pointer;
- node +`0x8c` (390) / +`0x90` (470): old value of the per-screen 32-bit generation counter; this is the key compared with the type-3 request's key field;
- list head: per-screen context +`0x08` (390) / DevPrivate container +`0x10` (470).

Function map:
- **390:** registration `0x1362a0` (caller `0x147aa5`); lookup `0x1318d0`; unlink `0x1340a0`; index/key getter `0x1f7280` (outputs node +`0x10` and +`0x8c` through caller-provided pointers; its DDX dispatch/caller remains unresolved).
- **470:** registration `0xfbf00` (caller `0x10c909`); lookup `0xfc200`; unlink `0xf9d70`; index/key getter `0xf8660`; method-ID-4 handler `0x1097c0` calls the getter and sends a 32-byte reply with registry index at reply +`0x08` and generation key at reply +`0x0c` via `WriteToClient` (callsite `0x10995d`).

The 390 backing region is initialized by an indirect per-screen allocator callback at `[rbx+0x5e50]+0x18`, then zeroed for `0x104408` bytes and stored in global `0x9c9310`. The 470 path calls `dixSetPrivate` for DevPrivateKey `0x833008`, invokes a per-screen allocator callback at `[context+0x5d78]+0x10`, stores the returned backing pointer in globals `0x833010` and `0x833018`, zeroes a page-rounded `0x1a420f` bytes, and writes marker `0x100000080` at backing +`0x44208`.

**Do not conflate this registry with the separate NV-GLX minor-0x03 resource path.** The minor-0x03 helper uses a different per-screen slot array (+`0x118` in 390; +`0xa8` in 470) and returns its own slot index/XID fields. No direct DDX store joins that array to the type-3 linked list.

**Open client-side join.** The NVGLX client trace has a source record with dword +`0x00` used as a 16-byte-stride index and dword +`0x04` copied into the type-3 request key field. This is consistent with the DDX registry index/generation-key pair, but the client parser assignment and exact backing-pointer relation still require proof. In 390, the client entry formula is base +`0xc4408` + index * `0x10`, so entry +`0x08` aliases the DDX key if its base is the DDX registry root. In 470, the client formula is base +`0x42008` + index * `0x10`; aliasing the DDX key at root +`0x4210` requires client_base = DDX_root - `0x3de00`, which is not yet verified.

The unlink helpers do not visibly clear the generation registry entry or reset the counter. Registry-slot reuse/cleanup remains unproven. No runtime exchange has been observed.


## Reverse-engineered NVIDIA 550/570 overlay hook set and ScreenRec ABI delta

The exact binary/function offsets and object-base distinctions are in `metux/wormhole-0/NVIDIA_DDX_ABI_ANALYSIS.md`. Important corrections:

- The 0x28-byte DIX private record is registered through `dixRegisterPrivateKey(&key, PRIVATE_SCREEN, 0)`; key globals are 550 `0x72b440`, 570 `0x759480`. The DDX uses ScreenPtr+`0x3f0` as its PRIVATE_SCREEN storage base and dereferences the key slot because key.size=0.
- DIX record fields: +`0x00` original ScreenPtr+`0x3f8` callback; +`0x08` original **ScrnInfoPtr**+`0x4d0` callback; +`0x10` original ScreenPtr+`0x298` callback; +`0x18` helper-owned resource; +`0x20` overlay PixmapPtr.
- Hooks installed: ScreenPtr+`0x390`, ScreenPtr+`0x2c8`, ScreenPtr+`0x298`, ScrnInfoPtr+`0x4d0`, ScreenPtr+`0x3f8`. Do not mislabel +`0x4d0` as a ScreenRec field.
- The selected driver record pointer is reached through ScrnInfoRec+`0x128`, the public `drv` pointer in upstream 21.1.3. The DDX treats the pointed-to DriverRec as an NVIDIA-extended descriptor; dword +`0xfc4c` bit 1 selects pointer +`0x2c0` or +`0x2c8`. That selected record supplies +`0x08` data pointer, +`0x18` width, +`0x1c` height, +`0x20` devKind, +`0x24` bits-per-pixel byte, +`0x25` depth byte. These offsets are from the DriverPtr-based private object, not ScrnInfoRec.
- In stock upstream 21.1.3, `sizeof(ScrnInfoRec)=0x498`, so ScrnInfoPtr+`0x4d0` is 0x38 past the structure. Its wrapper forwards (ScrnInfoPtr, int), which resembles `SetOverscan`, but stock SetOverscan is +`0x430`. A larger `MAXCLOCKS=168` (upstream is 128) would shift post-clock fields by +`0xa0`, placing SetOverscan at +`0x4d0`; this is only an arithmetic hypothesis.
- +`0x298` wrapper is CloseScreen-shaped (ScreenPtr argument, restores hooks, releases overlay resources, tail-calls original); +`0x2c8` wrapper is CreateWindow-shaped (WindowPtr argument, resolves ScreenPtr via WindowPtr+`0x10`); +`0x3f8` is CreateScreenResources-shaped; +`0x330`/+`0x338`/+`0x400` are CreatePixmap/DestroyPixmap/ModifyPixmapHeader-shaped. +`0x390` callback type remains unresolved.
- `miInitOverlay` is called with DDX callbacks `inOverlayFunc` (550 `0x2b3560`, 570 `0x2b3300`) and transparency callback (550 `0x2b3630`, 570 `0x2b33d0`). Its 21.1.3 prototypes are `Bool(WindowPtr)` and `void(ScreenPtr,int,BoxPtr)`.
- Exact upstream xorg-server 21.1.3 headers at tag commit `59ee62d6de914bea5dc9b191eca61d3cf38e9fc6`, with `PRIVATE_LAST=17`, calculate ScreenRec offsets: CloseScreen `0x268`, CreateWindow `0x298`, CreatePixmap `0x308`, DestroyPixmap `0x310`, devPrivates `0x3d0`, CreateScreenResources `0x3d8`, ModifyPixmapHeader `0x3e0`. The DDX uses +`0x298`, +`0x2c8`, +`0x330`, +`0x338`, +`0x3f0`, +`0x3f8`, +`0x400` for the corresponding contracts. This nonuniform delta (+0x30/+0x28/+0x20) is unresolved; the version string `xorg-server-21.1.3` does not prove stock header layout. Do not equate these with upstream offsets until the target build/header is identified.
- Setup caller 550: `0x2aa750` calls installer `0x2b3a80` at `0x2aa9b3`. Setup caller 570: `0x2aa4c0` calls `0x2b3819` at `0x2aa71c`; this is seven bytes before installer prologue `0x2b3820` and an unresolved overlapping entry. The earlier raw-byte match at `0x2aa723` was false.

## ScrnInfoRec +0x4d0 callback boundary (550/570)

The 550/570 overlay installer writes one callback at **ScrnInfoPtr+0x4d0**, not ScreenPtr+0x4d0. Its wrapper forwards the first argument and a 32-bit second argument to the saved callback; the public member name is UNKNOWN. Stock upstream xorg-server 21.1.3 has `sizeof(ScrnInfoRec)=0x498` and `SetOverscan` at +0x430; +0x4d0 is 0x38 beyond the struct. Upstream `include/displaymode.h` at tag commit `59ee62d6de914bea5dc9b191eca61d3cf38e9fc6` defines `MAXCLOCKS=128`. An earlier hypothesis that a larger `MAXCLOCKS=168` explains the +0xa0 shift is withdrawn. Keep the access as a binary-observed extended callback slot; do not assign a public ScrnInfoRec member or infer allocation safety until the exact NVIDIA target header/allocation contract is recovered.

Canonical detailed evidence: `metux/wormhole-0/NVIDIA_DDX_ABI_ANALYSIS.md`, section “550.142 / 570.133.07 overlay hook set”.

## DDX handshake input callbacks +0x40/+0x68/+0x70 (470/550/570)

The canonical function/field ledger is in `metux/wormhole-0/NVIDIA_DDX_ABI_ANALYSIS.md`, section “Cross-generation DDX input callbacks +0x40/+0x68/+0x70”. The short conclusion:

- +0x40 targets are thunks (470 `0xfcbe0 -> 0xfc9e0`; 550 `0x1118c0 -> 0x1115b0`; 570 `0x1115e0 -> 0x1112e0`). They resolve an NVIDIA per-screen record, use a nested callback table and walk per-screen entries.
- +0x68 targets (470 `0xf8e10`, 550 `0x10cc40`, 570 `0x10c950`) use `dixLookupPrivate(ScreenPtr+0x290, key)` and traverse DIX-private per-screen state.
- +0x70 targets (470 `0xf7f70`, 550 `0x10c1e0`, 570 `0x10bf60`) also use DIX-private per-screen state, derive a registry/slot entry and return a Bool-shaped status.
- The 470 Type-3 generation-key getter is input slot +0x58 (`0xf8660`) and is called directly by method-ID-4 handler `0x1097c0`. No direct call edge from +0x40/+0x68/+0x70 to that getter/handler has been established. Keep the GLX callback family separate from the Type-3 getter/backing-allocation analysis until an object-identity or data-flow edge is demonstrated.

## 550/570 generation-key getter at input +0x58

The 550 target `0x10e260` and 570 target `0x10df80` are now instruction-decoded. Both take (context, index_out, generation_key_out, status_out, aux_out1, aux_out2), resolve DIX private state from the ScreenPtr at context+`0x10` and ScreenPtr+`0x290`, then select a type-specific DIX-private record using keys 550 `0x71f324`/`0x71f320` or 570 `0x74d364`/`0x74d360`. That selected record supplies +`0x10` (index) and +`0x90` (generation key). Helpers `0xdaac0`/`0xda160` fill separate auxiliary metadata; they are not the index/key lookup. They are the same kind of getter as 470 input+`0x58` target `0xf8660`; 390 target `0x1f7280` uses node+`0x10` and +`0x8c`. See the canonical per-instruction mapping in `NVIDIA_DDX_ABI_ANALYSIS.md`, section “550/570 generation-key/index getter at input-table +0x58”.

This does not join the separate +`0x40`/+ `0x68`/+ `0x70` callback family to the getter; no direct call edge was found.

## 390 generation-key getter and method-ID-4 reply path

Correct function entry: `0x1f7290` (not `0x1f7280`; the latter is a 16-byte pre-entry block). A relative relocation initializes GOT VA `0x99ffc8` with `0x1f7290`. The getter resolves ScreenPtr private state using keys `0x9ce980`, then `0x9ce984`/`0x9ce988` selected by the context discriminator. The selected DIX-private record supplies index +`0x10` and generation key +`0x8c`; helper `0xe5700` fills auxiliary outputs.

Direct caller is method-ID-4 handler `0x200f70` (guard `[request+0xd8] == 4`), callsite `0x201076`. It builds a 32-byte reply and sends it through `WriteToClient` PLT `0x4e6c0` at `0x2010cf`. Reply +`0x08` is the index and +`0x0c` the generation key. Client parser assignment and any relation to NVGLX GLX input slot +`0x320` remain unproven. Canonical offsets and register flow are in `NVIDIA_DDX_ABI_ANALYSIS.md`.

## 390 DDX → GLX handshake table registration

DDX setup `0x2087f0` calls `LoaderSymbol("__glXNvHandShake")` (PLT `0x4d670`), builds a 0x178-byte callback table with initializer `0x1ea8e0`, sets header dword `0x0100270f`, and invokes the handshake callback at `0x208914` with (RDI=table, RSI=ScreenPtr+`0x108`). Table +`0x48` is the getter pointer: loaded from GOT VA `0x99ffc8`, whose relative relocation resolves to `0x1f7290`. This is a proven DDX-to-GLX registration edge. The GLX-side relationship between handshake table +`0x48` and the later global interface slot +`0x320` still requires a copy/forwarding edge; do not assume aliasing. Canonical details: `NVIDIA_DDX_ABI_ANALYSIS.md`.

## 470 DDX → GLX handshake callback table

DDX setup `0x110720` resolves `__glXNvHandShake` through `LoaderSymbol` (PLT `0x3c770`), calls table initializer `0x100c90` at `0x11077d`, then invokes the handshake callback at `0x110829` with the table base in RDI. The table is `0x170` bytes. Its key entries are +`0x40` = `0xfcbe0`, +`0x58` = getter `0xf8660`, +`0x68` = `0xf8e10`, +`0x70` = `0xf7f70`. This directly identifies the DDX callback targets used by the GLX handler at `0x8b36c0` (+0x40/+0x70). The GLX-side forwarding from the received table to its later global interface object still needs exact pointer-copy proof. See `NVIDIA_DDX_ABI_ANALYSIS.md`.
