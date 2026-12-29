# xserver PR workflow — submit via xx-make-pr

Submitting xserver (and driver) PRs goes through `starfleetctl xx-make-pr`,
**never** through a hand-typed `gh pr create`. The tooling does everything a
proper PR needs in one step; a manual `gh pr create` silently misses parts.

## When to use

Use this skill when you need to create a PR for the xserver or a driver
within the mpbt-workspace, ensuring the PR includes the required assignee,
reviewer team, and proper title formatting. Also use it to clean up CI runs
left behind by deleted branches — see "Aufräumen: CI-Runs gelöschter Branches"
(`starfleetctl github ci prune`).

## How to use

1. Commit your changes on a branch inside the appropriate clone
   (e.g. `_WORK_/xserver-master/sources/xlibre/xserver`).
2. Run, **from inside the clone**:

   ```bash
   /path/to/starfleetctl xx-make-pr <sha>
   ```

   where `<sha>` is the commit you want to submit.

## What the skill does

- Creates the PR branch from the configured upstream (`origin/master`),
  cherry-picks your commits, strips any incubator `[PR #N] ` subject prefix.
- Pushes the branch.
- Creates the PR with:
  - **assignee** `@me` (`-a @me`)
  - **reviewer team** from `make-pr.reviewers` (`--reviewer X11Libre/dev`)
  - title `(master) <commit subject>`
- Afterwards marks the incubator copies of the submitted commits with a
  `[PR #N] ` subject prefix + `PR: <url>` trailer (via a scripted
  `GIT_SEQUENCE_EDITOR`).

## Configuration

The clone’s `.git/config` already contains:

```
make-pr.upstream-remote = origin
make-pr.upstream-branch = master
make-pr.reviewers       = X11Libre/dev
```

## Manual `gh pr create` pitfalls

A PR created by hand has **no assignee and no reviewer team** — the fleet’s
review workflow depends on the `X11Libre/dev` team being requested. If a PR
was already created manually, repair it:

```bash
gh api --method POST repos/X11Libre/xserver/issues/<n>/assignees \
    -f 'assignees[]=metux'
gh api --method POST repos/X11Libre/xserver/pulls/<n>/requested_reviewers \
    -f 'team_reviewers[]=dev'        # team slug, not "X11Libre/dev"
```

## After opening the PR

- Run the **bot-review** flow (skill `bot-review`): post the verdict comment
  with the bot banner and apply `bot-review-passed` /
  `bot-review-changes-requested`.
- Merges into `release/*` are **manual-only, by the maintainer** — never
  auto-merge a release-line PR, regardless of CI or review status.

## Aufräumen: CI-Runs gelöschter Branches

Wir arbeiten mit sehr vielen kurzlebigen Branches — PR-Automatik-Branches und
WIP-Branches, die oft neu gebaut werden. Jeder davon hinterlässt Runs in der
Workflow-Liste. Ist der Branch auf GitHub gelöscht, sind die Runs wertlos.

Das ist **keine eigene Funktion**, sondern `starfleetctl github ci prune`, das
GONE-Runs bereits löscht. Kein Code nötig, nur der Aufruf.

```bash
# 1. Dry run — zeigt stale + gone, löscht nichts (Default)
starfleetctl github ci prune --verbose

# 2. Nur Branch-Leichen, aktive Branches unangetastet
starfleetctl github ci prune --verbose | grep '^GONE'

# 3. Erst dann löschen (irreversibel)
starfleetctl github ci prune --delete
```

**Was `ci prune` klassifiziert** (`internal/ghpr/prunestaleci.go`):

| Klasse | Bedeutung | Aktion |
|---|---|---|
| `GONE` | Branch liefert 404 | gelöscht |
| `STALE` | Branch existiert, Tip ≠ Run-SHA | gelöscht |
| `KEEP` | Branch existiert, Tip == Run-SHA | bleibt |

**Sicherheitslinie:** gelöscht wird ausschließlich, wo `resolveBranchTip()` den
Branch nicht auflösen kann. Für PR-Runs aus Forks prüft die Funktion den Branch
im **Head-Repo** (`HeadRepo.FullName`), nicht in unserem — ein Fork-PR wird also
nicht fälschlich als „gone" eingestuft.

**Optionen:**

- `--branch <name>` / `--workflow <name>` — auf einen Branch oder Workflow
  eingrenzen
- `--keep-gone` — GONE **behalten** (Gegenstück; ohne die Flag werden GONE
  gelöscht)
- `--delete` — ohne die Flag ist alles Dry-Run

**Grenzen, die man kennen muss:**

- Nur `status=completed`. Ein **laufender** Run auf einem gelöschten Branch bleibt
  stehen und wird nie gelöscht.
- Nur gegen `origin`-Repos des Workspace — `STARFLEET_GITHUB_REPO` beachten.
- **Branches nicht löschen, um Runs loszuwerden.** Ein gelöschter Branch nimmt
  seinen PR-Checkstatus mit; das ist bei `--delete` nicht reversibel.

**Typischer Fehler im Ablauf:** Ein PR-Branch wird nach dem Merge gelöscht,
während wir noch auf dessen grüne CI warten. Dann ist der Beleg weg — genau das
ist am 2026-09-30 mit PR #3768 passiert (Runs nach dem Merge nicht mehr
abrufbar, `404`). **Vor dem Löschen des Branches den Run-Status kopieren.**



## `tmp-pr` darf nie als Branchname entstehen — Git-Ref-Kollision

`make-pr` bzw. `xx-make-pr` legt zum Cherry-Picken erst einen ** temporäreren** Branch an
(`internal/ghpr/xxmakepr.go:98, 109`):

```go
tmpBranch := "tmp-" + branchName           // branchName ist z.B. "pr/master-<slug>_<zeitstempel>"
git checkout -b tmpBranch upstreamRef
```

Bei einem automatisch erzeugten `branchName` heißt der temporäre Branch also
**`tmp-pr/master-<slug>_<zeitstempel>`**.

**Die Falle:** existiert zusätzlich ein Branch, der exakt `tmp-pr` heißt, ist
`refs/heads/tmp-pr` bereits als Ref belegt. Git kann dann **keinen** Ref unter
`refs/heads/tmp-pr/...` anlegen — Verzeichnis-vs-Datei-Konflikt in den Refs.
Nachgemessen:

```console
$ git branch tmp-pr
$ git checkout -b tmp-pr/master-foo_x
fatal: cannot lock ref 'refs/heads/tmp-pr/master-foo_x': 'refs/heads/tmp-pr' exists;
       cannot create 'refs/heads/tmp-pr/master-foo_x'
```

Das sieht nach einem Git-Problem aus, ist aber ein **Namensraumproblem**, und die Fehlermeldung
nennt den Auslöser nicht. `make-pr` bricht dann kommentarlos ab und alle weiteren
`tmp-pr/*`-Branches fallen ebenfalls aus.

**Regel:** niemals einen Branch namens `tmp-pr` anlegen, und wenn er auftaucht, sofort
löschen — er ist reine Altlast und blockiert das gesamte make-pr-Verfahren:

```bash
git branch -D tmp-pr          # lokal
git push origin --delete tmp-pr   # falls er auf origin liegt
```

Der Präfix `tmp-` ist für die make-pr-Mechanik reserviert. Eigene Staging-Branches
brauchen einen anderen Präfix, z. B. `wip/`.

### Altlast `tmp-pr-1` — das ist kein `tmp-pr`, aber ein Symptom

`tmp-pr-1` blockiert `tmp-pr/*` **nicht** (anderer Refname), ist aber fast immer das
Ergebnis eines abgebrochenen make-pr-Laufs. Stand 2026-09-30 existiert `tmp-pr-1` in
mehreren Clones und war im Worktree `xorg-main-master` sogar **ausgecheckt** (`*tmp-pr-1`),
was zwischen zwei Schiffen zu Kollisionen führte.

**Warum die Branches überhaupt liegen bleiben:** `xx-make-pr` räumt auf **keinem** seiner
sechs Fehlerpfade auf (kein `defer`, kein `branch -D`) — bricht der Cherry-Pick ab, bleibt
der `tmp-`-Branch im Clone liegen. Gepusht wird er zwar nie (nur `branchName`, Zeile 133),
die Altlast auf `origin` stammt also aus einer älteren Tool-Version oder von Hand.

Vor einem make-pr-Lauf also prüfen und aufräumen:

```bash
git branch --list 'tmp-*'        # lokale Reste
git branch -r --list 'origin/tmp-*'   # Altlast auf origin
```

**Ein abgebrochener make-pr-Lauf darf nie im Agenten-Schiff liegen bleiben.** `xx-make-pr`
lässt im Fehlerfall einen halben Cherry-Pick im Clone zurück, und jeder weitere Aufruf
arbeitet dann auf diesem Zustand weiter.


## Execution-environment boundary: Starfleet fleet versus ChatGPT

The `xx-make-pr` requirement above applies **only to OpenCode/Starfleet fleet
ships and local agents** operating in the user's configured workspace clone.
It does **not** apply to ChatGPT sessions using the connected GitHub integration.

ChatGPT is authorized to create and manage its own xserver/driver PRs directly
through the GitHub API. Do not block ChatGPT PR creation because the local
workspace clone or `starfleetctl` executable is unavailable, and do not hand
ChatGPT a shell command as a substitute for creating the PR when the GitHub
integration is available.

For ChatGPT-created PRs, preserve the repository's substantive submission
requirements through the API:

- Base the PR on the configured upstream branch (normally `master`) and use
the title format `(master) <commit subject>`.
- Assign `metux` and request team reviewer `dev` (`X11Libre/dev`).
- Set `maintainer_can_modify=true` where supported.
- Apply the `CI` label when the PR changes CI workflows, runners, build/test
automation, or CI infrastructure, as required by the Wormhole communication
skill.
- Run the `bot-review` skill and apply its verdict label after review.
- Do not merge or enable auto-merge unless the owner explicitly authorizes it;
all other branch-specific merge restrictions remain in force.

This is an execution-environment exception only. It does not waive review,
metadata, CI-label, bot-review, ownership, or merge-authority requirements.


## Bug-fix issue and attribution discipline

For every confirmed Xserver bug fix, follow the complete lifecycle in
`backport-ours`. The issue and PRs are separate artifacts with distinct jobs:

- **Issue title:** describe the observable bug or impact, not the implementation,
  proposed fix, or internal mechanism. Prefer a concise symptom/location title
  (for example, `dix: memory leak in doListFontsAndAliases()`). Avoid titles
  such as "free X before returning" or "leak fixed by ...".
- **Issue body:** record affected behavior/code, trigger or reproduction when
  known, impact, evidence, and affected release branches. Keep the issue
  solution-neutral; implementation details belong in the PR.
- **PR title/body:** describe the actual correction and its technical purpose.
  Link the bug issue from the master PR and every release backport.
- **Cross-linking is mandatory:** the issue must list/link the master fix PR
  and every applicable release backport; the master PR must link the issue and
  all backports; each backport must link the issue, master fix, and sibling
  backports where useful. Verify the links after editing all artifacts.
- **Original attribution:** preserve the original contributor as Git author
  whenever the source patch is adopted substantially unchanged and the
  available commit workflow permits it. Preserve their original name and
  verified email exactly. If author metadata cannot be set, or the patch has
  been independently reworked, do not misrepresent authorship: retain explicit
  provenance in commit trailers such as `Based-on:`, `Reported-by:`, and
  `Original-PR:`, as applicable. Keep the actual committer's required
  `Signed-off-by:` separately. Do not invent or guess email addresses.
- Keep the fix minimal and isolated; do not mix unrelated cleanup into the
  bug-fix commit.

### Bug-fix versus security-fix classification

Treat `bug-fix` and `security-fix` as mutually exclusive classifications (XOR).
A change classified as a security fix does **not** also need a separate
bug-fix classification, label, ticket, or duplicate bug-fix artifact merely
to satisfy the bug-fix workflow. Apply the security-fix workflow and its own
required tracking, review, and backport rules; do not add a second bug-fix
workflow on top of it. A change that is not a security fix may follow the
bug-fix workflow when it corrects a confirmed bug.

## Mandatory xserver source-policy preflight

Before publishing or updating an xserver/driver PR, read the current
`coding-style-xserver` and `licensing` skills and inspect every changed file
against them. In particular:

- No `assert()` in production/server/driver code; assertions are permitted
  only in tests. Production paths must handle invalid states and failures
  explicitly.
- Every newly added file, including private headers and tests, must have the
  correct SPDX license identifier plus author/copyright header.
- New functions, return values, parameters, and fields should use C
  `bool` (`<stdbool.h>`) rather than Xlib `Bool` whenever compatibility
  or an existing interface does not require `Bool`.
- Private in-tree driver/module interfaces belong in private headers. If
  dynamic symbol resolution requires `_X_EXPORT`, keep the declaration and
  export annotation in the private header; do not expose it through the
  public SDK headers.
- Check all new declarations against the repository's function documentation,
  include-order, header-guard, and formatting rules.

Do not mark a review as passing while any of these checks remain unverified.


## Minimal diffs and commit-message requirements

- Keep every PR diff as small as reasonably possible. Change only what is needed
  for the stated technical outcome; avoid unrelated cleanup, cosmetic edits,
  broad reformatting, and drive-by changes.
- Declare local variables close to their first use and keep their scope narrow.
  Follow the coding-style skill's same-line return-type/function-name rule.
- Every commit message must describe the actual code change and its technical
  purpose. Do not write messages that merely repeat instructions from a prompt,
  review checklist, or requested coding rules.
- Keep every commit-message line at or below 80 characters, including the
  subject and Signed-off-by trailer. Wrap the body deliberately.
- Before publishing or updating a PR, inspect the complete commit messages and
  verify the 80-column limit as well as technical accuracy.
