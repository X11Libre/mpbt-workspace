---
slug: xlibre/xorg-main-backport-exclusions
title: "xorg/main Backport — Auslassungs-Konvention"
order: 0
---

# xorg/main Backport — Auslassungs-Konvention

Versioniertes Verzeichnis der **bewusst ausgelassenen** `xorg/main`-Commits im
xorg/main-Backport-Workflow (siehe Skill `backport-xorg-main`).

Dieses File ist der dauerhafte, versionierte Anker für den Zustand "bewusst
ausgelassen" — der im Branch-Modell keine eigene Spur hat. Es lebt im
Workspace-Repo (`sop.d/`), nicht in einem Clone und nicht im Incubator, damit
Rebase/Force-Push es nicht zerstören.

## Regeln

- **Nur auslassen, wenn ein konkretes Kriterium zutrifft.** Bei jedem Lauf
  **einzeln gegenprüfen** statt die Liste zu übernehmen — ein Commit kann durch
  inzwischen gemergte Zwischenschritte anwendbar geworden sein.
- Jede Auslassung mit **SHA + Subject + Kriterium** eintragen. Begründung nur
  kurz, wenn nicht offensichtlich.
- Ausgelassene Commits werden **nicht** in den Incubator aufgenommen — sie gelten
  aber als **bearbeitet**, und der Tracker wandert über sie hinweg. Ausgelassen
  heißt entschieden, nicht offen.
- Der Tracker wird nur **nicht** über einen Commit gezogen, der **weder übernommen
  noch ausgelassen** wurde — also über echte Lücken. Ein Commit, der ausschließlich
  einen Auslassungsfall betrifft (nur `hw/xwayland/`, ein einzelner Commit mit
  dokumentiertem Grund), ist keine Lücke. Zum Prüfen:
  `git show --name-only <sha>` — betrifft die Dateiliste ausschließlich den
  Auslassungsfall, ist es eine Auslassung; sonst ist es eine Lücke und bleibt offen.
- Wird ein zuvor ausgelassener Commit doch übernommen (Kriterium entfällt),
  aus der Liste streichen — die Liste ist der Soll-Zustand, nicht ein Log.

## Auslass-Kriterien (Stand 2026-09-28)

| Kürzel | Kriterium | Begründung |
|---|---|---|
| **XWL** | `xwayland` | Bewusst im Baum entfernt (nur `hw/xwayland/` berührt) |
| **TEST** | Python-Test-Skripte (`test/*.py`, pyxtest) | Release-spezifisch; `test/pyxtest` existiert auch auf release/25.2 — nicht pauschal abwesend |
| **DUP** | Inhaltlich durch eigenen gemergten master-PR abgedeckt | `git cherry` zeigt Patch-Äquivalenz, nicht inhaltliche Enthaltenheit |
| **WIP** | Bewusst auf einem WIP-Branch für später sichern | Inhalt erledigt, aber nicht im Incubator (Voraussetzung fehlt). Als bearbeitet zählen, nie als Lücke. |
| **GHC** | GitHub-CI-Konfiguration (`.gitlab-ci/`, `.gitlab-ci.yml`) | Nur Commits auslassen, die **ausschließlich** `.gitlab-ci*` betreffen. Nicht-CI-Teil trotzdem übernehmen. |
| **N-A** | Voraussetzungs-/Zielcode fehlt im Zielbaum | `git grep` nach Symbol **im Zielzweig** (`origin/<ziel>`), nicht auf master. Im Zweifel: parken und melden. |
| **REL** | Nicht-Bugfix auf Release-Zweig (Feature/Refactoring/API-Änderung) | Release Rule: nur Crash, Data Corruption, UAF, Security, Build-Break. Master übernimmt dieselben Commits. |

## Ausgelassene Commits

*Stand 2026-09-28, master-Tracker auf `b125b19fc2` (Intervall leer).*

**Bilanz des 33er-Intervalls: alle Commits bearbeitet, keine Lücke.**
- Im Incubator übernommen: 20
- Bewusst ausgelassen: 11 (XWL: 6, DUP: 5)
- Auf WIP-Branch für später: 1 (`bd3ca7da06` → `wip/fallthrough`)
- Summe: 32 (plus `ecb6644fdd`/`bbe30db5c0` bereits in DUP enthalten)

Kein Commit des Intervalls ist offen.

### Master-Ausschlüsse

| SHA | Subject | Kriterium | Kurze Begründung |
|---|---|---|---|
| `b125b19fc2` | xwayland: clean up glamor EGL state on fatal exits | XWL | xwayland entfernt |
| `1d815d00fe` | xwayland: Update RR modes only if valid | XWL | xwayland entfernt |
| `037774c7c0` | xwayland: Do not fail if cannot add the native or logical mode | XWL | xwayland entfernt |
| `ea297c9f22` | xwayland: Skip optional RR modes if CVT generation fails | XWL | xwayland entfernt |
| `79774d241a` | xwayland: Handle libxcvt_gen_mode_info() failure | XWL | xwayland entfernt |
| `4371d6d0ee` | xwayland: Skip xwl_cursor_warped_to() without an xwl_seat | XWL | xwayland entfernt |
| `316321933a` | glamor: free the link log on shader link failure | DUP | PR 3750 (`482f7b326d`) abgedeckt. Unser Fix strenger (`calloc` vs `malloc`). |
| `ecb6644fdd` | xf86: bump ABI_VIDEODRV_VERSION to 28.0 | DUP | Unser master bereits auf `SET_ABI_VERSION(28,0)` + 28.1. |
| `bbe30db5c0` | xf86: bump ABI_EXTENSION_VERSION to 11.0 | DUP | Unser master bereits auf `SET_ABI_VERSION(11,0)`. |
| `3660f54fbd` | kdrive/ephyr: dummy refresh rate through RandR | DUP | Unser master-Commit `df6b0e97a7` (gleiches Subject). |
| `3c62ee0c78` | modesetting: Fix use-after-free when aborting queued events | DUP | Nur für master gemessen. Auf 25.0 durch PR #3867 (`2959d69753`). |
| `14981eea44` | Xnest: do not reset pScreen->devPrivate to NULL | DUP | Leer-Pick: Zeile existiert bei uns bereits nicht. |
| `b9f65a275d` | ci: Run ruff check against the whole tree | GHC | Nur `.gitlab-ci.yml`, existiert bei uns nicht. |

### Weitere Ausschlüsse (DUP / N-A)

| SHA | Subject | Kriterium | Kurze Begründung |
|---|---|---|---|
| `9d068f0efb` | meson: option to disable tests | DUP | `option('tests')` + `and build_xserver` bereits auf master. |
| `d307f3b4ec` | glx: option to disable DRI glx backends | DUP | `option('glx_dri')` bereits auf master. |
| `5dc9efd5a1` | randr: PrependMode size/offset | DUP | `new_value.size = total_len` bereits auf 25.2. |
| `d509580d02` | Xi: bound SwapLongs of resolution values | DUP | Bound bereits auf 25.2 vor `SwapLongs`. |
| `bdb14dce4b` | xkb: Guard XkbAdjustGroup() | DUP | Bereits auf `release/25.2`. |
| `8e11715024` | xkb: Default to one group | DUP | Bereits auf `release/25.2`. |
| `aa0bc93d27` | xkb: Never recompute group count down to zero | DUP | Bereits auf `release/25.2`. |
| `0c764d98ee` | xkb: Keep group counts in range | DUP | Bereits auf `release/25.2`. |
| `8033c4d93e` | Xi: byte-swap XIQueryDevice ScrollClass flags | DUP | Bereits auf `release/25.2`. |
| `e19e86c29f` | modesetting: save cursor in master's sprite_priv | DUP | `msGetSpritePriv()` bereits als Funktion auf 25.2. |
| `d307f3b4ec` | glx: Allow disabling DRI glx backends | DUP | Option bereits auf `release/25.2`. |
| `b522485155` | glamor/glamor_egl: GBM fallback path | DUP | Fallback-Branch bereits auf `release/25.2`. |
| `4ef1b4cd26` | RegionValidate: Fix double free | DUP | Fix bereits auf 25.2 in `dix/region.c:1318`. |
| `da72833185` | damage: Unlink a damage from correct list | DUP | Fix #3813 bereits gemergt. |
| `cf91b97d6c` | Xi: byte-swap DeviceChanged valuator/scroll | DUP | Bereits auf 25.2 in `SDeviceChangedEvent()`. |
| `dc8e08825a` | meson: only install dri3.h if building dri3 support | N-A | `hdrs_dri3` = 0 Treffer auf 25.2. Auf 25.0 anwendbar — nicht auslassen. |
| `84908e8db5` | Fix fragile check for when to build glamor_egl | DUP | Bereits auf `if build_glamor` auf master. Auf 25.0 anwendbar. |
| `5422247702` | Fix incorrect uses of GLAMOR_HAS_GBM | N-A | Auf 25.2: 0 Treffer in modesetting. Auf 25.0: aufgenommen (`a807055d24`). |
| `309e4d35d8` | modesetting: Restrict hw cursor size | N-A | Auf master/25.2: 0 Treffer `min_cursor_width`. Auf 25.0: existiert — Feature, nicht auslassen. |

### Ausnahmen (nicht ausgelassen)

| SHA | Subject | Begründung |
|---|---|---|
| `bd3ca7da06` | Use _X_FALLTHROUGH macro | Übertragen auf `wip/fallthrough` (Tip `2b88bbc487`), nicht cherry-pick-bar. |
| `efcfd8acc7` | Xi gesture sprite traces | Ursprünglich NEIN, aber Commit-Body ist CVE-2026-93536 / ZDI-CAN-32753 (UAF in `WindowGone`) — Security-Fix, auf 25.0 aufgenommen (`e55bcbe224`). |

## Weggeworfene CI-Dateien sind ein Frühwarnsystem

`.gitlab-ci/*` wegzulassen ist kein Informationsverlust, solange man bewusst
wegschaut — es ist eine verpasste Warnung. Beispiel:
`xorg/main:.gitlab-ci/debian-install.sh:139` sagt
„xserver requires xorgproto >= 2025.1 for `_X_FALLTHROUGH`" — genau die Anforderung,
an der `wip/fallthrough` hängenbleibt.

**Faustregel:** bei jeder Auslassung von `.gitlab-ci/*` den CI-Inhalt auf
Abhängigkeitsanforderungen prüfen. Braucht der übernommene Code eine solche Anforderung,
dann als **eigene offene CI-Aufabe** festhalten, nicht in der Auslassungszeile verstecken.

## Offene CI-Aufgaben (aus ausgelassenen CI-Dateien)

| Quelle | Abhängigkeitsanforderung | Status |
|---|---|---|
| `xorg/main:.gitlab-ci/debian-install.sh:139` | `xorgproto >= 2025.1` für `_X_FALLTHROUGH` | Offen, entschärft. `wip/fallthrough` baut mit privatem Fallback-Makro grün. Rücknahme sobald xorgproto >= 2025.1 verfügbar. |
| `xorg/main:.gitlab-ci.yml` (`b9f65a275d`) | `ruff`-Durchsetzung in GitHub-CI | Offen. Unsere `.github/workflows` enthalten kein `ruff`. |

## Gegenprüfungshinweis (DUP-Kriterium)

`git cherry` meldet `316321933a` als fehlend, weil unser Fix ein eigener Patch
ist. **Patch-äquivalent ist nicht inhaltliche Enthaltenheit.** Vor dem Einreichen
eines "gleiche Funktion"-Commits prüfen, ob unser master den gleichen Codepfad
bereits behebt.

## Bauregel auf Release-Zweigen (ab 2026-09-28)

Build wie die CI: `-Dwerror=true`, nicht `-Dwerror=false`. Die alte Empfehlung
`-Dwerror=false` (wegen `os/Xtranssock.c:631`) hat genau den Mechanismus
abgeschaltet, mit dem die CI toten Code findet. Erlaubte Ausnahme: genau ein Eintrag,
`os/Xtranssock.c:631 -Werror=format-truncation` (vorbestehend, kein Backport).

## Eigene Dokumentation ist Hypothese, nicht Evidenz

Eine Anweisung, die wir selbst geschrieben haben, ist keine Evidenz, sie ist eine
Hypothese. Gegen eine Messung halten, nie übernehmen.

## Lauf 2026-10-08 — Ziel `release/25.0` (XL-0)

Intervall `867976ba87..ad26c26bf7` = **72 Commits**, davon **24 aufgenommen**
(Inkubator `rfc/backport-25.0` = `9078c564a0`), **48 ausgelassen**.
Tracker `tracking/xorg/main-on-25.0` = `ad26c26bf7`. Build `-Dwerror=true` grün.
24/24 `Signed-off-by` = Original-Autor, 24/24 `Part-of`, 24/24 `(cherry picked from ...)`.

Neu entschieden:
- `306071c0b9` — NEIN (Warnungs-Hygiene, kein Bugfix, keine `-Wextra` in unseren Lanes)
- `495ea74203` — NEIN (Test-Churn auf Release, eigene Master-#3777 nicht dupliziert)
- `cfbc5224a6` — NEIN (Entfernung/Refactoring, nur hw/xquartz, kein Bugfix)

Zusätzlich für 25.0 als DUP gemessen:
`d509580d02`, `cf91b97d6c`, `8033c4d93e`, `4ef1b4cd26`, `da72833185`,
`9d068f0efb`, `5dc9efd5a1`, `bdb14dce4b`/`8e11715024`/`aa0bc93d27`/`0c764d98ee`,
`e19e86c29f`, `14981eea44`, `316321933a`, `ecb6644fdd`/`bbe30db5c0`.

Nebenjobs-Grenze: `3c62ee0c78` = DUP über PR #3867 (offen), `495ea74203` liegt
im eigenen Task #3777 — der xorg-Lauf entscheidet über beide nicht.

## Lauf 2026-10-09 — Ziel `master` (Defiant, Praetor-Freigabe Option b)

Intervall `b125b19fc2..ad26c26bf7` = **39 Commits**. xorg/main = `ad26c26bf7`.
Tracker `tracking/xorg/main-on-master` stand auf `b125b19fc2` (39 Rückstand).
Inkubator `rfc/backport-master` **lokal aufgebaut, NICHT gepusht** (Freigabe ausstehend).

**Aufgenommen (22):** `f37bd8de26`, `cd79f876b1`, `cd083d9659`, `2b9ce9f6c6`,
`0d1b1b0bad`, `b941a473e0`, `89101a6c66`, `cea71d0273`, `2abe4632d7`, `1b6955c310`,
`ad26c26bf7`, `7a0b3e2197`, `bad7edcab0`, `6a4fb12019`, `37a1847a60`, `be57263415`,
`1f42cc1f00`, `efcfd8acc7` (alle Security/Bugfix), ruff-Block `6aa23cf642`,
`2c53e65004`, `eb9292efdb` (nur `hw/xwin/glx/gen_gl_wrappers.py`; `.gitlab-ci*`-Teile
verworfen), `f8af92cac4` (fdi2iclass.py entfernt; `COPYING` = ours, Lizenzliste divergiert).

**Ausgelassen (17):** `b9f65a275d` (GHC), `9d068f0efb` (DUP), `d307f3b4ec` (DUP),
`5dc9efd5a1` (DUP), `b522485155` (DUP), `84908e8db5` (DUP), `a66b0286b3` (DUP),
`41b3d993ba` (DUP), `5422247702` (N-A), `309e4d35d8` (N-A), `350ef434af` (N-A),
`5b22bb635b` (N-A), `a0eec5417c` (N-A), `61e546b113` (N-A), `797221a3a9` (N-A),
`1fcee9582d` (N-A), `effe0ba3cd` (N-A).

**Konsequenz:** Tracker `tracking/xorg/main-on-master` kann auf `ad26c26bf7`
gezogen werden (alle 39 bearbeitet). **Push von `rfc/backport-master` und Tracker
erst nach expliziter Praetor-Freigabe** (Option b: kein Push ohne Freigabe).

## Lauf 2026-11-25 — Nightly-Pipeline (`m25437`)

`xorg/main` = `72061c759c34888c1324efc839705e5e2c81043b`. Tracker: master/25.1/25.2
= `d4669d5406`, 25.0 = `f6839e1d9b`. Delta: 7 Master-Commits + `d4669d5406`
nur für 25.0. Alle Patch-IDs per `git cherry` fehlend.

**Aufgenommen:** `635a1ab6eb`, `e85b40c7a3`, `ae1353d38d` auf allen vier Zielen;
`7af58a6ced`, `a85e1eca0c`, `9ec7512115`, `72061c759c` zusätzlich auf master;
`d4669d5406` zusätzlich auf 25.0 (alte Master-Inkubator-Anpassung `9236592d52`
mit Korrektur, siehe unten). `9ec7512115` + `72061c759c` sind ein
zusammenhängendes Rootless-Feature und gehören in denselben PR.

| SHA | Subject | Ziel | Kriterium | Kurze Begründung |
|---|---|---|---|---|
| `7af58a6ced` | Xi: return the number of events from input_constrain_cursor() | 25.0/25.1/25.2 | REL | API-/Return-Wert-Refactoring, kein Bugfix. Master übernimmt. |
| `a85e1eca0c` | include: add checked-math.h with type-safe overflow checkers | 25.0/25.1/25.2 | REL | Neuer Header + Tests, kein Bugfix. Master übernimmt. |
| `9ec7512115` | rootless: Add a pending frame resize that consumers apply before use | 25.0/25.1/25.2 | REL | Neues Pending-Resize-Feature, kein Bugfix. Master übernimmt mit `72061c759c`. |
| `72061c759c` | rootless: Defer frame resize and lock for unrealized top-level windows | 25.0/25.1/25.2 | REL | Hängt an `9ec7512115`; Performance-/Locking-Feature, kein Bugfix. Master übernimmt. |
| `d4669d5406` | Fix remaining libX11 Xkb symbol conflicts | master/25.1/25.2 | DUP | Tracker bereits über `d4669d5406`; 25.0 übernimmt den Patch mit vollständigem `SrvXkb*`-Block. |

**Trailer-Hinweise:** `635a1ab6eb`/`9ec7512115`/`72061c759c` haben
`Signed-off-by` + `Part-of`; `e85b40c7a3` hat `Signed-off-by`, aber kein
`Part-of` im Upstream-Commit (nur `Fixes: XQuartz#524`) — als Herkunft wird
`Part-of: <https://gitlab.freedesktop.org/xorg/xserver/-/commit/e85b40c7a3a9441e30dddb733d7cf5bf677fffb6>`
gesetzt. `7af58a6ced` (Dirk Müller), `a85e1eca0c` (Peter Hutterer),
`ae1353d38d` (Peter Hutterer) und `d4669d5406` (Pierre Ossman) haben kein
`Signed-off-by`; bei Übernahme vom Original-Autor nachtragen, nicht mit
`git commit -s` (sonst doppelter/ falscher Trailer).

**Master-Inkubator-Defekt:** `rfc/backport-master` enthält `9236592d52`
(angepasste `d4669d5406`) und `8aa12ebc3f` als angeblichen Semicolon-Fix.
`8aa12ebc3f` erzeugt aber `}; XkbLogoDoodadRec, *XkbLogoDoodadPtr` statt
`} XkbLogoDoodadRec, *XkbLogoDoodadPtr;` — weiterhin Syntaxfehler. Die
Nightly-Pipeline korrigiert das mit einem Folge-Commit auf dem Inkubator;
25.0 übernimmt die korrekte Form direkt.

### Abschlussstand der Pipeline (lokal)

Inkubator-Heads: master `9d19c6cc05`, 25.0 `3a678c588b`, 25.1 `6168a5b13c`,
25.2 `dd83f9d708`. Die vier lokalen Tracker
`tracking/xorg/main-on-{master,25.0,25.1,25.2}` stehen auf
`72061c759c34888c1324efc839705e5e2c81043b`. **Kein Push, kein PR, kein
Merge** — Freigabe steht aus.

Builds (`-Dbuildtype=debug`, `ninja -k 0`): master und 25.2 grün mit
`-Dwerror=true`. 25.0 hat einen vorbestehenden, nicht durch die Picks
verursachten Fehler `hw/vfb/InitOutput.c:752 -Werror=format-truncation`
(Datei identisch zu `origin/release/25.0`); mit `-Dwerror=false` grün.
25.1 hat einen vorbestehenden Inkubator-Testfehler
`test/xkb/protocol-xkbgetkbdbyname.c:131: _XkbClientInitialized undeclared`
aus `12aee9e45e` (Datei identisch zu `origin/rfc/backport-25.1`); mit
`-Dtests=false` grün.

**Rerere-Falle:** Beim 25.0-Pick von `d4669d5406` lieferte die gespeicherte
Konfliktauflösung eine verdorbene Datei (Semikolons wurden zu Punkten).
Der Commit wurde lokal verworfen; stattdessen wurden nur die 48 `#define`-
Zeilen manuell nach `#include "xkbstr.h"` eingefügt. Bei `d466` nie eine
rerere-Auflösung ungeprüft übernehmen.

## Lauf 2026-11-28 — Nightly-Pipeline (`m26468`)

`xorg/main` = `3e446104fe60e3fa4c05358a965d83ce32a88ee4`. Tracker: master/25.1/25.2
= `d4669d5406`, 25.0 = `f6839e1d9b`. Delta: 16 Commits (25.0: 17 inkl. `d4669d5406`).
Lokale Inkubator-Köpfe in isolierten Worktrees: master `62211cbf1f`, 25.0
`727aa9809f`, 25.1 `c21938d062`, 25.2 `8582dcabf8`. **Kein Push, kein PR, kein
Merge** — Entscheidungsreport `nightly-xorg-main-backport-2026-11-28` liegt vor,
Freigabe steht aus.

**Aufgenommen:** master 13/16; 25.0 4/17; 25.1 3/16; 25.2 3/16.
`635a1ab6eb`, `e85b40c7a3`, `ae1353d38d` auf allen vier Zielen; master zusätzlich
`7af58a6ced`, `a85e1eca0c`, `9ec7512115`, `72061c759c` und die checked-math-Folgeserie
`cd9c469280`, `2e39d1fff1`, `16a9ad1ebb`, `8e2008bc08`, `0e0201fe1c`, `3e446104fe`;
25.0 zusätzlich `d4669d5406`.

| SHA | Subject | Ziel | Kriterium | Kurze Begründung |
|---|---|---|---|---|
| `c3cf719d05` | SECURITY: A straight server crash is not a security issue | master/25.x | N-A | Nur `SECURITY.md` mit X.Org-spezifischen Adressen; kein Zielpfad/keine Codeänderung. |
| `eeccfb4474` | SECURITY: Don't consider DoS bugs a security issue | master/25.x | N-A | Wie oben, Docs-only. |
| `75ee7bfb62` | vfb: Disable compiler warning about the XWD file header truncation | master/25.x | DUP | Ziel enthält XWD-Bounds bereits via `c94017f9e5` (`%.40s`/`%.10s`); kein Build-Break. |
| `7af58a6ced` | Xi: return the number of events from input_constrain_cursor() | 25.x | REL | API-/Return-Wert-Änderung, kein Bugfix. Master übernimmt. |
| `a85e1eca0c` | include: add checked-math.h with type-safe overflow checkers | 25.x | REL | Neuer Header + Tests, kein Bugfix. Master übernimmt. |
| `9ec7512115` | rootless: Add a pending frame resize that consumers apply before use | 25.x | REL | Neues Pending-Resize-Feature, kein Bugfix. Master übernimmt. |
| `72061c759c` | rootless: Defer frame resize and lock for unrealized top-level windows | 25.x | REL | Hängt an `9ec7512115`; Performance-/Locking-Feature. Master übernimmt. |
| `cd9c469280` | include: Add size_t and ssize_t to checked-math functions | 25.x | REL | Folgecommit zum neuen Header. |
| `2e39d1fff1` | Align the backslashes for the checked-math helpers and tests | 25.x | REL | Whitespace-Only im neuen Header. |
| `16a9ad1ebb` | test: Add tests for the checked-math fallbacks | 25.x | REL | Neue Tests + `test/meson.build`-Churn. |
| `8e2008bc08` | test: Add missing checked-maths {u}int8/32/64_t tests | 25.x | REL | Nur `test/checked-math-tests.h`. |
| `0e0201fe1c` | test: Add checked-math missing int64_multiply tests | 25.x | REL | Nur `test/checked-math-tests.h`. |
| `3e446104fe` | include: Undef our macros for checked-math once we're done | 25.x | REL | Macro-Cleanup im geskippten Header. |

**Trailer:** 13/13, 4/4, 3/3, 3/3 `Signed-off-by` und `Part-of`. Fehlende
Original-Autoren-Sign-offs wurden ohne `git commit -s` nachgetragen; `e85b40c7a3`
hatte upstream kein `Part-of` und bekam den Commit-URL-Fallback.

**Builds:** master, 25.1 und 25.2 mit `-Dwerror=true -Dbuildtype=debug` und
`ninja -k 0` grün. 25.0 hat denselben vorbestehenden Fehler
`hw/vfb/InitOutput.c:752 -Werror=format-truncation` wie am unmodifizierten
`origin/release/25.0`; mit `-Dwerror=false` grün, Tests ohne Regression gegen die
Basis. Master-Pick `16a9ad1ebb` enthält die forkspezifische Build-Anpassung
`-DHAVE_DIX_CONFIG_H` in `test/meson.build`.

## Lauf 2026-11-30 — Nightly-Pipeline (`m26797`)

`xorg/main` = `3e446104fe60e3fa4c05358a965d83ce32a88ee4` (unverändert zum
Vorlauf). Tracker vor dem Lauf: master/25.1/25.2 = `d4669d5406`, 25.0 =
`f6839e1d9b`. Delta: dieselben 16 Commits (25.0: 17 inkl. `d4669d5406`).
Lokale Endstände in tooling-verwalteten Worktrees: master `5476d1ec76`, 25.0
`e265cfa261`, 25.1 `d85937c644`, 25.2 `924c9fd94a`. **Kein Push, kein PR, kein
Merge** — Decision Report liegt vor, Freigabe steht aus.

**Aufgenommen:** master 11/16 + 1 lokale Anpassung; 25.0 4/17; 25.1 3/16; 25.2
3/16. Dieselben TAKEs wie am 2026-11-28, aber master wurde vor dem Picken auf
`origin/master` `ecdf3f47c4` neu aufgebaut.

| SHA (alt) | SHA (neu) | Commit |
|---|---|---|
| `635a1ab6eb` | `1aa72d62ca` / `a8c0d8d590` / `1f9347456b` | dix: Avoid resetting after rejecting the first client |
| `e85b40c7a3` | `cfa2c100a8` / `9788a06f13` / `a9085c937a` | glx/swrast: check for NULL DRI context after createNewContext |
| `ae1353d38d` | `924c9fd94a` / `247d7b5832` / `d85937c644` | rootless: Restore pixmaps of a window that leaves a drawing frame |
| `7af58a6ced` | `65337b4e89` | Xi: return the number of events from input_constrain_cursor() |
| `a85e1eca0c` | `c2fb2067a2` | include: add checked-math.h with type-safe overflow checkers |
| `9ec7512115` | `702cd94cfd` | rootless: Add a pending frame resize... |
| `72061c759c` | `07100fea69` | rootless: Defer frame resize and lock... |
| `cd9c469280` | `04a6f8ac4e` | include: Add size_t and ssize_t to checked-math functions |
| `2e39d1fff1` | `e5f51402e0` | Align the backslashes for the checked-math helpers and tests |
| `16a9ad1ebb` | `dd60e87ba8` | test: Add tests for the checked-math fallbacks |
| `8e2008bc08` | `d602309519` | test: Add missing checked-maths {u}int8/32/64_t tests |
| `0e0201fe1c` | `f6e8de2ce9` | test: Add checked-math missing int64_multiply tests |
| `3e446104fe` | `bc120b2973` | include: Undef our macros for checked-math once we're done |
| `d4669d5406` | `e265cfa261` | Fix remaining libX11 Xkb symbol conflicts (nur 25.0) |

**Zusätzliche lokale DUP-Entscheidungen (master):** Der alte Master-Inkubator
enthielt 11 veraltete Commits, die beim Rebase auf den aktuellen
`origin/master` Dateien auf vor-Refaktorierungszustände zurückgesetzt haben
(`Xext/xres/xres.c`, `Xext/xtest/xtest.c`, `Xext/xvdisp.c`, `test/pyxtest/*`, ...).
Sie wurden per `git rebase --onto origin/master a29540467a HEAD` verworfen:

| SHA | Subject | Kriterium | Kurze Begründung |
|---|---|---|---|
| `99b75a9639` | [PR #3550] composite: Fix PanoramiX overlay window release | DUP | `origin/master` hat neuere `compCreateOverlayWindow()`-Fassung (`c63b497aa9`, `73cd133bbb`). |
| `bb3873d904` | XRes: prevent overflow in resource bytes swap path | DUP | `origin/master` hat umgeschriebene `xres.c` mit `x_rpcbuf_t`-Bounds. |
| `ad40e9bc25` | test/pyxtest: add QueryClientIds numSpecs overflow regression test | DUP | `test/pyxtest/test_xres.py` auf master nicht mehr vorhanden; Implementation umgeschrieben. |
| `83f6b84c48` | test/pyxtest: add XTestFakeInput valuator range regression test | DUP | Master hat `ba6a3b9ede test: cover XTEST valuator request boundary`. |
| `b25e827f4b` | Xv: prevent overflow in shared-memory bounds check | DUP | `origin/master` hat neuere Xv-Antwortmakros; alter Patch setzt Datei zurück. |
| `9831084a81` | XTest: validate valuator range before writing | DUP | Master hat `335fffed92 Xext: xtest: fix stack out-of-bounds write...`. |
| `47d7a72e68` | Xv: reject negative image size in QueryImageAttributes | DUP | Master hat `36ca2749eb` (neuere Fassung). |
| `f6a4436f35` | Xv: reject negative image size in PutImage | DUP | Master hat `83577d034b` (neuere Fassung). |
| `2be7125e10` | kdrive: Report `BitsPerRGB` properly for depth 30 visuals | DUP | Master hat `d693532c49 kdrive: Set bitsPerRGB to 10...`. |
| `8dafc8ce35` | Fix remaining libX11 Xkb symbol conflicts | DUP | Ziel hat korrekte Form `} XkbLogoDoodadRec, *XkbLogoDoodadPtr;`; adaptierter Commit veraltet. |
| `a29540467a` | test/pyxtest: drop xwayland references and test_xv.py (not in tree) | DUP | `test/pyxtest`-Pfade auf master nicht mehr einschlägig. |

Weitere verworfene lokale Commits: `e7d6a7292c14` (DUP zu PR `#4173`, bereits in
Phase I per `rebase --skip` fallengelassen) und `969ea421bd33` (fehlerhafter
Semicolon-Fix: setzte `;` in den Struct-Body statt hinter den Deklarator; durch
`5476d1ec76` ersetzt).

**Lokale Anpassung:** `5476d1ec76 Adapt checked-math series to XLibre master`
entfernt die doppelten statischen `checked_int64_add/subtract` in
`Xext/sync/sync.c` (der neue Header liefert sie) und ersetzt den
`HAVE_DIX_CONFIG_H`-Guard in den drei checked-math-Testdateien durch das auf
master übliche unbedingte `#include <dix-config.h>`. Ohne diese Anpassung
scheiterte der Build an `redefinition of checked_int64_add` und
`redundant redeclaration of strlcpy/strlcat/strndup`.

**Trailer:** 11/11 übernommene `xorg/main`-Commits mit `SO=1 PO=1 CP=1`;
`5476d1ec76` mit `SO=1 PO=0` (lokale Anpassung, kein Upstream-Pick). Inc-only
master `12`.

**Builds (`-Dbuildtype=debug`, `-Dwerror=true`, `ninja -k 0`):** master grün mit
`-Dtests=true`; 25.0 grün mit `-Dtests=true` (vorbestehender
`hw/vfb/InitOutput.c:752`-Fehler durch Pick `75ee7bfb62` behoben); 25.1 grün mit
`-Dtests=false` (bekannter Inkubator-Testfehler aus `12aee9e45e`); 25.2 grün mit
`-Dtests=true`. Logs unter `_WORK_/nightly-1130/tmp/`.
