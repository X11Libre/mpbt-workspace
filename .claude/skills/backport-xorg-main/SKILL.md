---
name: backport-xorg-main
description: "Porting new xorg/main commits onto an XLibre target branch (master or a release line) via the per-target tracker and incubator branches. Load when syncing from xorg/main, when working on rfc/backport-* incubator branches, or when a tracking/xorg/main-on-* tracker is behind xorg/main. NOT for backporting our own master commits — that is the backport-ours skill."
---

# backport-xorg-main — xorg/main → ein Target-Branch

Dieser Workflow portiert **Commits von `xorg/main`** auf **ein** Target-Branch. Für eigene
Commits aus unseren master-PRs gibt es `backport-ours` — die beiden Workflows sind verschieden
und nicht austauschbar, siehe `backport` (Router).

Der Workflow läuft **pro Target vollkommen unabhängig** und **immer im Clone, der zu diesem
Target gehört**: `_WORK_/xserver-master` für master, `_WORK_/xserver-25.0` / `-25.1` / `-25.2` / `-25.3`
für die Releases. Es sind getrennte mpbt-Clones mit getrennter `make-pr.*`-Konfiguration.

## Die gemeinsamen Inkubator-Regeln stehen im Router

Rebase-Kadenz, das `[PR #NNNN]`-Ledger, das **Abbrechen bei noch ungemergten PRs** (mit den
verrückten Konflikten, die man nicht auflösen, sondern aussitzen soll) und die Clone-zu-target-
Zuordnung stehen in `backport`. Hier nur das, was spezifisch für `xorg/main` ist.

## Die beiden Branches pro Target

| Branch | Rolle |
|---|---|
| `tracking/xorg/main-on-<target>` | **Tracker**: der letzte `xorg/main`-Commit, den wir für dieses Target **bearbeitet** haben. Alles bis dahin ist erledigt: gemergt, in einem offenen PR, oder bewusst ausgelassen. |
| `rfc/backport-<target>` | **Incubator**: die Queue der noch nicht eingereichten `xorg/main`-Commits, rebased auf den Target-Branch. |

`rfc/backport-<target>` ist ein **geteilter** Branch. Er sammelt laut Definition immer
Commits, die in `<target>` wandern sollen, und dient **auch** als WIP-Sammelstrecke, aus
der fertige Stücke isoliert herausgezogen werden. Geteilter Branch — er ist die Queue, nicht ein privater
Arbeitsplatz. Commits, die bereits als PR eingereicht wurden, tragen den Marker `[PR #NNNN]`
im Subject; den setzt `scripts/xx-make-pr.sh`, und dieselbe Stelle entfernt ihn wieder, wenn der
Incubator auf den Submission-Branch rebased wird. **Dieses Subject-Marking ist das Ledger.**
Deshalb weichen die SHAs im Incubator zwangsläufig von `xorg/main` ab: Rewriting plus Rebase
auf den Target-Branch ergeben andere Hashes. Das ist kein Fehler, sondern zu erwarten.

## Harte Vorbedingungen

1. **Im richtigen Clone arbeiten.** `xx-make-pr.sh` liest `make-pr.upstream-remote`,
   `make-pr.upstream-branch` und `make-pr.reviewers` aus dem **aktuellen** Repos `.git/config`.
   Im falschen Clone submitted man Backports im falschen Kontext und findet sie später nicht.
2. **Vor jedem Force-Push auf `rfc/backport-<target>` prüfen, ob dort ein offener PR eines
   anderen Schiffs liegt.** Genau diese eine Prüfung wurde am 2026-09-28 zweimal versäumt und
   hat einmal 20 fremde Commits und einmal einen Backport zerstört. Der Board-Status sagt
   nichts darüber aus, ob der Branch frei ist.
3. **`xwayland` und andere bewusst entfernte Bereiche werden ausgelassen**, ebenso
   **zweig-spezifisch**, und **je Zweig einzeln messen**. Das gilt besonders für
   **`.gitlab-ci/`-Bereich**: auslassen, aber NUR die Commits, die **ausschließlich**
   `.gitlab-ci/` betreffen. Wir haben GitLab-CI entfernt und nutzen nur GitHub CI, der
   Ordner existiert hier also nicht. Achtung: nicht den ganzen Commit verwerfen, weil
   CI-Anpassungen intern oft zusammen mit anderen Aenderungen laufen (z. B. wenn sich eine
   Dependency aendert). Entscheidend ist die **Dateimensge**, nicht das Subject: hat der
   Commit neben `.gitlab-ci/` auch echten Quellcode oder Build-Dateien, werden diese Teile
   uebernommen und nur die CI-Dateien fallen weg.

   **Die CI-Dateien sind kein Muell.** Bevor ein `.gitlab-ci/`-Commit verworfen wird,
   lohnt der Blick auf den Inhalt: CI installiert oft Abhaengigkeiten, und eine
   Aenderung dort spiegelt eine Anforderung des gleichzeitigen Codes wider. Beispiel:
   verlangt ein Commit neueres `xorgproto` (z. B. `>= 2025.1` fuer `_X_FALLTHROUGH`),
   steht das in der CI-Install-Zeile des Upstream. Dann muss auch unsere eigene github-CI
   das neue `xorgproto` liefern, sonst schlaegt unser Lauf genau dort fehl. Der CI-Block
   ist also ein **Signal**, das in die Betrachtung gehoert, nicht nur ein Auslass-Kandidat.
   Faustregel: Wenn der ausgefallene CI-Teil eine Abhaengigkeits-Anforderung nennt, die
   der uebernommene Code braucht, als eigene Notiz zur CI-Anpassung fassen.
   (Ob unsere CI das im Lauf sichtbar macht, ist ein Nebenprodukt, keine Garantie: ein
   fehlendes Paket faehrt erst auf, wenn der Build es wirklich braucht.)
   xorg-Testskripte: `test/pyxtest` ist **nicht** auf master beschränkt, es existiert
   mit identischem Umfang auch auf `release/25.2` (42 Einträge auf beiden, gemessen am
   2026-09-28). Eine pauschale Annahme wie „die Tests nehmen wir nur mit master" ist
   falsch. Auslassungen gehören
   **vor** den Lauf in den Task/Plan, nicht hinterher in einen PR-Body.

## Die drei Phasen

### I. Incubator auf den Target-Branch rebasen

Damit fallen bereits gemergte Commits automatisch wieder heraus, und Konflikte mit dem
Target-Branch werden früh sichtbar.

```sh
cd <Clone des Targets>          # z. B. _WORK_/xserver-25.2/sources/xlibre/xserver
git fetch origin --prune
git checkout rfc/backport-25.2
# Vor dem Force-Push: ist der Branch gerade in Gebrauch?
gh pr list --repo X11Libre/xserver --head rfc/backport-25.2 --state open
git rebase make-pr.upstream-branch    # bzw. origin/release/25.2
git push --force-with-lease origin rfc/backport-25.2
```

`--force-with-lease` ist hier Pflicht, nicht Kosmetik: Phase I schreibt auf einen geteilten
Branch.

### II. Fehlende Commits aus `tracker..xorg/main` übernehmen

```sh
git fetch xorg main
git log --oneline origin/tracking/xorg/main-on-25.2..xorg/main   # was fehlt
```

Aufnahme in den Incubator, wahlweise per `--onto`-Rebase oder sequenziellem Cherry-Pick. Was
ausgelassen wird, wird **nicht** aufgenommen und **nicht** über den Tracker abgehakt.

#### Trailer-Pflicht bei jedem übernommenen Commit

Bei xorg fehlt die `Signed-off-by:`-Zeile **häufig** — sie ist bei uns aber Pflicht. Der
Commit darf deshalb nicht als übernommen gelten, bevor beide Trailer geprüft sind:

| Trailer | Inhalt | Pflicht |
|---|---|---|
| `Signed-off-by:` | **Original-Autor** des xorg-Commits | ja, sonst darf er nicht übernommen werden |
| `Part-of:` | direkter Link in das **xorg**-Repo (MR) | ja |

`Signed-off-by:` nennt den **Original-Autor**, nicht den Übertragenden — sie ist der
Herkunftsnachweis, nicht die DCO-Zusage des Portierers. Der Portierer steht ohnehin als
`Committer:` im Commit. Das `Author:`-Feld bleibt der Original-Autor.

`Part-of:` zeigt nach **außen** auf das Herkunftsprojekt und ist damit das Spiegelbild des
nach **innen** zeigenden `[PR #NNNN]`-Markers vom Inkubator-Ledger. Beides nicht mischen.

**Automatisch ergänzen, nicht von Hand** — deshalb diese Regel in Phase II, weil sie für
jeden Commit gilt und beim Handnachziehen erfahrungsgemäß durchgerutscht wird:

```sh
# pro übernommenem Commit prüfen, was fehlt
git show -s --format='Author: %an <%ae>%n%b' <commit>
```

Fehlt `Signed-off-by:`, wird sie aus `%ae`/`%an` **des xorg-Originals** ergänzt (nicht aus
dem des Inkubator-Commits — das ist derselbe Autor, aber der Ursprung ist der xorg-Commit).
Fehlt `Part-of:`, gehört der MR-Link aus dem xorg-Original in den Trailer. Danach der
übliche Nachweis, dass der Commit wirklich ankommt:

```sh
git log --format='%h %s' <inkubator> | grep -c '^\S* \[PR #'
# Signed-off-Luecke über den ganzen Inkubator zaehlen, nicht nur den letzten Commit:
git log --format='%b' <inkubator> | grep -c '^Signed-off-by:'
git rev-list --count <inkubator>          # muessen beide Zahlen gleich sein
```

**Gemessen am Lauf vom 2026-10-01 (PRs #3772–#3790):** 19 von 19 Commits hatten
`Part-of:`, aber nur **17** `Signed-off-by:`. Es fehlten **#3787**
(*modesetting: save cursor in master's sprite_priv instead of slave's*) und **#3777**
(*test: fail when a child terminates abnormally*) — beide von Hand nachzuziehen wäre
genau der Fall, den diese Regel verhindern soll.

Danach den Tracker so weit hochziehen, dass die bearbeiteten Commits beim nächsten Durchlauf
nicht erneut drankommen, und **Incubator wie Tracker** pushen. Beides soll **Fast-Forward**
sein, **keine Merge-Nodes**.

```sh
git branch -f origin/tracking/xorg/main-on-25.2 <letztes bearbeiteter xorg/main-Commit>
git push origin tracking/xorg/main-on-25.2
```

Optimalerweise steht der Tracker danach auf `xorg/main` selbst, also `origin/tracking/…` und
`xorg/main` sind identisch und das Intervall ist leer.

### Release-Zweige: nur Bugfixes, keine Features

Auf `master` wird portiert, was im xorg/main-Intervall liegt. Auf einem
**Release-Zweig** gilt dieselbe Prüfung wie bei eigenen Commits in
`backport-ours`, und sie ist strenger: **ein Release-Zweig bekommt Bugfixes,
keine neuen Features.** Ein Commit, der ein Verhalten hinzufügt statt es zu
reparieren, gehört dort nicht hin.

| Auf master | Auf `release/*` |
|---|---|
| Korrektheitsfix (UAF, NULL-Deref, Bounds) | **ja** — höchste Priorität |
| Absturz, Datenkorruption, Hänger | **ja** |
| Sicherheitslücke | **ja** |
| Build-Fix, der einen Release-Build bricht | **ja** |
| Refactoring, Umbau, Aufräumen | nein |
| Neue Option, neue Funktion, neues Feld | nein — das ist ein Feature |
| Kommentar-/Format-/Stil-Änderung | nein |

**Der Aufwand ist dabei nicht das Argument, sondern die Frage, ob der
Release-Zweig den Zustand überhaupt kennt.** Eine neue Funktion auf einem
Release-Zweig setzt Code voraus, den es dort nicht gibt, und erzeugt genau
die Konflikte, die ein Release-Zweig nicht mehr auflösen soll. Deshalb steht
diese Prüfung **vor** dem Aufnehmen, nicht als Fußnote beim Einreichen.

**Und die Konsequenz, die man akzeptieren muss:** Wenn das Intervall
ausschließlich aus nicht-bugfixenden Commits besteht, bleibt der Tracker auf
dem alten Stand **stehen** — auch wenn damit die Queue formal nie leer wird.
Ein nicht leeres Intervall ist das richtige Ergebnis, ein leeres durch
Feature-Aufnahme in einen Release-Zweig wäre das falsche. Die Auslassung wird
in der Liste mit Kriterium vermerkt, damit sie beim nächsten Lauf nicht wieder
als offen erscheint.

### Alles hängt am Target — drei Namen, pro Ziel

Für jedes Ziel ist **alles eigene** und läuft ohne Bezug zu den anderen:

| | master | release/25.0 | release/25.1 | release/25.2 | release/25.3 |
|---|---|---|---|---|---|
| **Inkubator** | `rfc/backport-master` | `rfc/backport-25.0` | `rfc/backport-25.1` | `rfc/backport-25.2` | `rfc/backport-25.3` |
| **Tracker** | `tracking/xorg/main-on-master` | `tracking/xorg/main-on-25.0` | `tracking/xorg/main-on-25.1` | `tracking/xorg/main-on-25.2` | `tracking/xorg/main-on-25.3` |
| **PR-Basis** | `master` | `release/25.0` | `release/25.1` | `release/25.2` | `release/25.3` |
| **Clone** | `_WORK_/xserver-master` | `_WORK_/xserver-25.0` | `_WORK_/xserver-25.1` | `_WORK_/xserver-25.2` | `_WORK_/xserver-25.3` |
| **Auslassliste** | eine Datei, alle Zeilen tragen ihr Kriterium; pro Ziel die passenden Zeilen | | | | |

Die Auslassliste ist **eine** Datei, aber jede Zeile nennt ihr Kriterium, und
welche Zeile für welches Ziel gilt, ergibt sich aus dem Kriterium — nicht aus
ihrer Position. `XWL` gilt überall, ein release-spezifisches `TEST` nur dort.

**Was geteilt wird, ist nur Wissen, nie Zustand.** Ein erfolgreicher Durchlauf
auf master ist ein Muster für 25.2, kein Beweis für 25.0. Konkret:

- derselbe Commit kann auf einem Zweig clean picken und am anderen kollidieren
  (am 2026-09-28 fiel `bd3ca7da06` als Patch-Konflikt, und der 3547-Tausch
  hätte auf 25.0 anders ausgegangen als auf 25.2);
- dieselbe Funktion kann auf einem Zweig durch einen anderen Guard geschützt
  sein (`drmmode_legacy_cursor_probe_allowed` existiert auf 25.0/25.1/25.2, auf
  master nicht);
- der Build kann auf einem Zweig grün und am anderen rot sein (async-flip-
  Helfer: auf 25.0 nicht vorhanden, auf 25.1/25.2 benutzt).

Also **niemals den grünen Zweig als Beleg für den anderen zitieren.** Was man
überträgt, ist die Methode; jedes Ergebnis ist je Ziel neu zu messen. Und ein
blockierter Durchlauf auf 25.0 blockiert 25.2 nicht und umgekehrt.

### III-0. Vor jedem Durchlauf: Inkubator auf den Target holen

Phase III ist **nicht** ein einmaliger Schritt. Zwischen den Durchläufen können
Tage liegen, es können Commits in `target` landen, und ein Lauf kann an einem
Fremd-PR scheitern, der noch offen ist — der Commit bleibt dann liegen und wird
im nächsten Durchlauf erneut versucht.

Deshalb **vor jedem** Durchlauf, nicht nur vor dem ersten:

```sh
cd <Clone des Targets>
git fetch origin
# Inkubator auf den aktuellen target holen
git checkout rfc/backport-<target>
gh pr list --repo X11Libre/xserver --head rfc/backport-<target> --state open   # in Gebrauch?
git rebase make-pr.upstream-branch          # bzw. origin/<target>
git push --force-with-lease origin rfc/backport-<target>
```

Und am Anfang jedes Durchlaufs prüfen, wie viel Rückstand `target` hat:

```sh
git rev-list --count origin/rfc/backport-<target>..origin/master
```

Ist das **0**, ist der Durchlauf aktuell. Ist es größer, erst den Rebase
machen, sonst reicht man PRs gegen einen veralteten Target ein.

**Warum das nicht Kosmetik ist.** Am 2026-09-28 lag `rfc/backport-master` nach
dem Push auf einem Stand, der noch in Sync war, aber der Inkubator trug
15 **offene** Fremd-PRs. Jeder davon kann einen Durchlauf blockieren — beim
ersten Versuch hat #3547 genau das getan (`xf86Config.c:735`, Union-Initializer
gegen `stdbool`), der Build war rot und der Commit musste getauscht werden. Ein
zweiter Blockadefall ist keine Ausnahme, sondern der Normalfall bei
Fremd-PRs im Inkubator.

### III. Commits einzeln als PR einreichen

Schrittweise, nicht alle auf einmal, damit die Review-Last und der Konfliktradius klein bleiben.

```sh
# im Clone des Targets, HEAD ist der Incubator
scripts/xx-make-pr.sh <commit> [<commit> ...]           # --branch <name> optional
```

Das Skript legt einen temporären Submission-Branch an, cherry-pickt die Commits, pusht, eröffnet
den PR, **schreibt den `[PR #NNNN]`-Marker in die Subjects** und rebased den Incubator auf den
Submission-Branch, sodass die eingereichten Commits mit Marker unten liegen.

Danach `origin` und lokal vergleichen: **die Trees müssen gleich sein, die History darf
abweichen.** Erst dann force-pushen.

**Nach Thema grupieren, nicht Commit für Commit.** Ein PR pro Commit bedeutet
20 PRs für 20 Commits, auch wenn fünf davon dieselbe Datei betreffen und nur
gemeinsam sinnvoll prüfbar sind. Nach dem Anwenden von Phase II ist die
übliche Grouping-Form:

| Gruppe | Umfang |
|---|---|
| Ein logischer Fix | zusammengehörige Commits, die dieselbe Datei/ denselben Codepfad betreffen (z. B. der xkb-Block, ein Xi-Byte-Order-Block, die meson-Konvertierungen) |
| Ein Commit | alles, was thematisch für sich steht |

Ein PR muss für sich reviewbar sein. Ein Sammel-PR über 20 gemischte Themen
ist das Gegenteil, auch wenn er weniger Klicks spart.

**Den ersten Lauf als Probe machen.** `xx-make-pr.sh` schreibt auf dem
Inkubator um und ist damit nicht gefahrlos. Beim ersten Mal in einem
Workspace deshalb mit **einem** Commit starten, Push und PR prüfen, und erst
dann fortsetzen. Nicht alle 20 auf einmal — ein Fehler in der Mechanik
sonst einmal für alle.

**Nach jedem Lauf prüfen, nicht nur am Ende.** Nach jedem `xx-make-pr.sh`:
steht der neue PR offen, trägt der Incubator-Commit den `[PR #NNNN]`-Marker,
und ist der Incubator um genau diese Commits kürzer geworden. Der Marker ist
das Ledger; fehlt er, wird beim nächsten Durchlauf doppelt eingereicht.

**Bricht das Skript mit verrückten Konflikten ab, ist das eine Blockierung durch noch
ungemergte PRs, keine kaputte Basis.** Nicht auflösen, sondern liegen lassen, bis zum nächsten
Rebase auf die target-branch neu versuchen — in der Regel ist der blockierende PR dann gemerged.
Wer das nicht kennt, erzwingt Konflikte und macht aus einer Warteschleife eine Scheinlösung.

**Was ein blockierter Commit im Inkubator hinterlässt, und wie man damit
weiterarbeitet.** Ein an Fremd-PR scheiternder Commit wird **nicht** aus dem
Inkubator entfernt. Er bleibt liegen, ohne `[PR #NNNN]`-Marker, und wird beim
nächsten Durchlauf erneut versucht. Das ist gewollt: der Marker ist das
Ledger, und ein Commit ohne Marker ist im Inkubator ein **offener**, kein
erledigter.

Daraus folgt die Arbeitsregel für einen blockierten Durchlauf:

1. **Nicht aufheben, nicht überspringen mit `--skip`.** `--skip` ließe den
   Commit fallen und der nächste Durchlauf wüsste nicht mehr, dass er je
   eingereicht werden sollte. Liegen lassen ist die richtige Antwort.
2. **Festhalten, welcher Commit es war und wodurch blockiert.** Das ist die
   Information, die beim nächsten Durchlauf fehlt, wenn sie nicht notiert wird.
3. **In der Zwischenzeit die unabhängigen Commits einreichen.** Die Blockade
   betrifft den einen Commit, nicht die 19 anderen. Ein blockierter
   Durchlauf ist kein Grund, den ganzen Durchlauf zu verschieben.
4. **Nicht erzwingen.** Wer die Konflikte auflöst, um weiterzukommen, nagelt
   eine fremde, halb angepasste Änderung fest, die dann beim Merge des
   Fremd-PRs wieder auftritt.

Am 2026-09-28 war das der Fall bei #3547: der Queue-Commit `81b87194e` brach
gegen `58f140059b` (stdbool, inzwischen in master) und musste durch den
gerebasteten PR-Head `8d4586f187` **ersetzt** werden — nicht aufgelöst. Der
Commit blieb an derselben Position, der `[PR #3547]`-Marker blieb, und die
Begründung („ersetzt 81b87194e, der nicht mehr baut") steht im Commit-Body.
So ist der Durchlauf wiederholbar: fällt #3547 später in master, ist der
eingereichte Commit patch-identisch und fällt beim nächsten Rebase von selbst
heraus.

## Wo die Auslassungen dokumentiert sind

Kanonisch ist **`sop.d/xlibre/xorg-main-backport-exclusions.md`** im Workspace,
versioniert auf `mtx/agent-config`. Nicht in `_WORK_/` — das ist nicht versioniert und
überlebt keinen Reset. Nicht im Inkubator — `.backport-skips` wurde verworfen, weil eine
Datei auf einem geteilten, gepushten und gelegentlich neu aufgesetzten Branch
verlorengehen kann, während die versionierte Datei das nicht kann.

Der Preis dieser Wahl ist Discoverability: wer den Inkubator öffnet, sieht die
Auslassungen nicht. Deshalb steht hier der Verweis, und der Task-Log des
xorg/main-Backports verweist ebenfalls darauf.

## Der Target wird ausschließlich über PRs weitergeschrieben

In diesem Workflow wird **kein** Target-Branch direkt gepusht oder gemergt — weder `master` noch
`release/*`. Phasen I und II pushen auf `rfc/backport-<target>` und `tracking/xorg/main-on-<target>`,
Phase III reicht PRs ein. Das ist der Weg.

Grund: dass bereits gemergte Commits beim Rebase automatisch aus der Queue fallen, setzt
voraus, dass der Target über PRs vorankommt. Ein direkter Merge macht den Tracker-Fortschritt
unüberprüfbar und erzeugt beim nächsten Rebase Konflikte über Commits, die nie reviewt wurden.
Die vollständige Regel steht im Router unter „Merge-Grenze".

## Einzelfall, der vor dem Einreichen zu entscheiden ist

Patch-Äquivalenz ist nicht inhaltliche Enthaltenheit. Beispiel aus dem aktuellen Intervall
(Stand 2026-09-28): `316321933a glamor: free the link log on shader link failure` ist das
Upstream-Gegenstück zu unserem gemergten PR #3750 (`482f7b326d`). `git cherry` meldet es als
fehlend, weil unser Fix ein eigener Patch ist und kein Cherry-Pick. Inhaltlich deckt unser Fix
das ab und ist der vollständigere, weil er den `calloc`-Guard mitbringt. Solche Commits gehören
ausgelassen und **in `sop.d/xlibre/xorg-main-backport-exclusions.md` begründet** —
nicht eingereicht und später bereinigt. Dateiformat und die Begründung, warum die
Ablage versioniert und nicht im Inkubator liegt, stehen im Router unter
„Auslassungen festhalten“. Die Auslassungsentscheidung gehört **vor** den Lauf.

## Entscheidungspunkte → immer einen Entscheidungsreport

An jedem Ort, an dem der Praetor eine Entscheidung treffen muss, wird **kein Chat-Text**,
sondern ein **`reports submit`** mit einer klar erkennbaren **Entscheidungsvorlage** abgelegt
— die er lesen, ggf. bearbeiten und dann freigeben kann. Chat-Kommentare sind flüchtig und
gehen in der Fortsetzung verloren; der Report bleibt im Fleet-Archiv.

Wo dieser Punkt liegt: mindestens **vor Phase III** (welche Kandidaten werden eingereicht,
welche ausgelassen) und bei jedem **Auslassungs-Konflikt** (z.B. DUP-Fälle wie `316321933a`).
Die Vorlage muss enthalten:

- **Entscheidungspunkt**: was genau freizugeben oder zu entscheiden ist (ein Satz).
- **Optionen** mit Vor- und Nachteilen (ein Satz je Option), eine davon als Empfehlung
  markiert.
- **Status-Ecke**: Tracker-Stand, xorg/main-Stand, Zahl der Kandidaten, Zahl der
  Auslassungen, Referenz auf die versionierte Auslassungs-Konvention.
- **Was nach der Entscheidung passiert**: der konkrete nächste Schritt (z.B. „Phase III:
  17 clean + 9 Konflikte einzeln einreichen").

`reports submit "…" --task-ref <task> --body-file <file>` — Titelsuffix „Entscheidung
erforderlich" macht die Antwortpflicht sichtbar. Erst die Freigabe des Praetors auf den
Report (per comms) löst den nächsten Schritt aus; kein eigenmächtiges Weiterspringen über
einen Entscheidungspunkt hinweg.

## Was nicht mehr dazugehört

Eigene Commits aus unseren master-PRs in den Incubator zu legen war früher üblich und ist
**Auslaufmodell**, weil wir inzwischen PR-Dashboards haben. Für eigene Commits gilt
`backport-ours` mit einem eigenen Branch pro Task.

### Weggeworfene CI-Dateien sind ein Frühwarnsystem

Wenn `.gitlab-ci/*`-Dateien ausfallen, ist das **kein Informationsverlust**, solange man
bewusst wegschaut — es ist eine verpasste Warnung. Der Upstream-CI-Block ist oft die
**einzige** Stelle, an der eine neue Abhängigkeitsanforderung früh und maschinenlesbar
steht. Beispiel: `xorg/main:.gitlab-ci/debian-install.sh:139` sagt
„xserver requires xorgproto >= 2025.1 for _X_FALLTHROUGH" — genau die Anforderung, an der
unser `wip/fallthrough`-Branch hängenbleibt. Verwerft man den CI-Teil ersatzlos, fällt
das erst auf, wenn der Code die Abhängigkeit wirklich braucht, also mitten im Lauf.

**Faustregel:** bei jeder Auslassung von `.gitlab-ci/*` den CI-Inhalt auf
Abhängigkeitsanforderungen ansehen. Braucht der übernommene Code eine solche Anforderung,
dann als **eigene Notiz** festhalten — nicht in der Auslassungszeile verstecken, sondern
als offene CI-Aufgabe mit Bezug auf den Commit. Der Nicht-CI-Teil des Commits wird
trotzdem übernommen (siehe Kriterium GHC).

## Konflikte klassifizieren, bevor man sie zählt

Ein `cherry-pick`, der abbricht, liefert eine Liste unaufgelöster Pfade. Die Liste
ist **keine** Konfliktliste — sie mischt drei Dinge, die getrennt behandelt
gehören:

| Befund | Bedeutung | Behandlung |
|---|---|---|
| `UU`/`AA` in einer Datei, die im Ziel existiert | echter Inhaltskonflikt | manuell, mit Semantik prüfen |
| `DU`/`UD` an einer Datei, die im Ziel existiert | delete/modify | Zielzustand entscheiden |
| `DU`/`UD` an einer Datei, die im Ziel **nicht existiert** | Datei fehlt im Zielbaum, meist CI-Konfig | **kein Code-Konflikt** — Hunk entfällt ersatzlos |

**Die dritte Klasse wird routinemäßig als Code-Konflikt fehlklassifiziert.** Am
2026-09-28 meldete `bd3ca7da06` 12 „Konfliktdateien", darunter drei
`.gitlab-ci*`, die es in unserem Baum nicht gibt. Erst die Gegenprobe
`git merge-base --is-ancestor <commit> <inkubator-tip>` trennt die Klassen.

**Reihenfolge bei jedem Konflikt:** erst `git ls-tree <ziel> -- <pfad>` (existiert
die Datei im Ziel?), dann `merge-base` gegen den Inkubator-Tip (ist der Commit
überhaupt in der Kette?), dann erst über Inhaltskonflikt urteilen. Erst drei
solcher Fehlklassifikationen fielen auf — eine davon führte dazu, dass ein Backport
als „Fremd-PR" gemeldet wurde, obwohl es die eigene PR #3364 war.

## Ein Commit aus der Mitte der Inkubator-Kette entfernen

Kommt vor, wenn ein Commit im Inkubator überholt ist: er ist keine xorg/main-Fassung
mehr, oder er ist eine eigene Master-PR, die dort liegen geblieben ist. Ein solcher
Commit bricht bei **jedem** Gesamtbuild identisch und wird dabei leicht als „fremde
Ursache" fehlattribuiert — 2026-09-28 stand `516b44f3f1` so im Inkubator (unsere PR
#3364, nicht xorg/main) und erzeugte fünf Build-Fehler in `disconnect.c`.

Zwei saubere Wege, in dieser Reihenfolge:

```sh
# Standard: rebase onto, der entfernte Commit fällt raus
git rebase --onto <neuer-parent> <zu-entfernender-sha> <branch>

# Alternative: die Restcommits frisch auf eine saubere Kette setzen
git cherry-pick <restliche-commits>          # auf origin/<neuer-parent>
```

**Vorher sichern, danach prüfen.** Vor dem Umbau den alten Tip als
`refs/rescue/<branch>-pre-drop` festhalten; den Push mit `--force-with-lease`
gegen genau diesen bekannten Wert. **Nachher verifizieren**, sonst ist der Drop
der nächste Fehler:

```sh
git rev-list --count <parent>..<branch>        # Anzahl vorher notiert?
git log --oneline <parent>..<branch>           # stimmt die Reihenfolge?
git fsck --no-progress 2>&1 | head             # existieren alle SHAs der Kette noch?
```

**Niemals** `git filter-branch` und **niemals** ein `update-ref` ohne diese Prüfung.
Ein Force-Push auf den Inkubator ist Normalbetrieb, nicht schon an sich ein Vorfall —
aber die Wiederherstellbarkeit kommt vorher, nicht nachher.

## Der Inkubator-Mechanismus, der Phase III entscheidet

Vier Dinge, die beim Einreichen und beim Rebase zusammenwirken. Alle am
2026-09-28 gemessen.

### Ein bereits gemergter Commit fällt nur bei Patch-Identität heraus

`git rebase` droppt einen Commit als „zuvor angewendet", wenn der **Patch
identisch** im neuen Ziel liegt — nicht wenn er inhaltlich dasselbe tut.

```
git show <commit> | git patch-id --stable | cut -d' ' -f1
```

Gleiche Patch-ID → Git droppt beim nächsten Rebase von selbst, kein Hand-Edit.
**Verschiedene Patch-ID → bleibt liegen**, auch wenn der Commit inhaltlich
bereits erledigt ist, und bricht jeden Build identisch. Am 2026-09-28 war das
PR #3547: der Queue-Commit war patch-verschieden vom inzwischen auf master
gereihten PR-Head (9 Dateien, 65/117), also wäre er **nicht** automatisch
gefallen. Wer das annimmt, wartet vergeblich auf einen Merge.

Umgekehrt gilt das für den **eingereichten** Commit: nimmt man einen
reparierten PR-Head in den Inkubator auf, ist er patch-identisch zum
PR-Head und fällt später automatisch heraus. Genau das ist der Grund, einen
Tausch sauber zu machen statt ihn zu verschieben.

### Der PR-Subject bekommt einen xorg-Marker

Commit-Marker und PR-Marker sind **zwei verschiedene Dinge** und beide
nötig. Der `[PR #NNNN]`-Marker im Commit ist das Ledger, das den
Inkubator vor dem Doppel-Einreichen schützt. Im **PR-Subject** muss aber
zusätzlich erkennbar sein, dass der Commit von `xorg/main` kommt und nicht
von uns — sonst ist ein Backport-PR nicht von einem eigenen
Backport-PR zu unterscheiden.

| Herkunft | PR-Subject |
|---|---|
| eigener master-Commit (`backport-ours`) | `(release/25.2) modesetting: …` |
| `xorg/main`-Commit (`backport-xorg-main`) | `(xorg) <base> <Subject> (backport of #NNNN)` |
| `xorg/main`-Commit auf einen Release-Zweig | `(xorg) (release/25.0) <Subject> (backport of #NNNN)` |

**Auf einem Release-Zweig bleibt der Release-Marker zusätzlich stehen** —
`(xorg) (release/25.0) …`, nicht nur `(xorg)`. Der Release-Marker sagt dem
Reviewer, welcher Target-Zweig gemeint ist, der xorg-Marker sagt, woher der
Patch stammt. Beides geht in **einem** Subject, in dieser Reihenfolge.

Er ist nicht Kosmetik: an einem PR-Subject lässt sich ablesen, ob ein
eingereichter Commit aus der Inkubator-Queue (xorg) oder aus
`backport-ours` (eigener Patch) stammt, **ohne** die Commit-Historie
aufzurollen. Genau das ist die Prüfung, die beim Sichten der offenen PRs
immer wieder Zeit kostet.

### Der `[PR #NNNN]`-Marker gehört in den Commit-Subject

Beim Einsetzen eines fremden PR-Commits in den Inkubator den Marker
**wieder setzen**. Er entsteht sonst nur auf dem Submission-Branch und geht
beim Übernehmen verloren, und der Inkubator zeigt nicht mehr, dass etwas schon
eingereicht war. Im Body zusätzlich festhalten, **welchen** Queue-Commit er
ersetzt und warum (nicht baubar, inzwischen upstream).

### Position prüfen, nicht annehmen

Ein `cherry-pick` legt **immer auf HEAD**. Wer einen Commit an einer
bestimmten Position der Kette einsetzen will, darf nicht auf HEAD picken und
danach hoffen, dass er richtig landet. Zwei Weile, die funktionieren:

- alles bis zur Einfügeposition als Basis setzen, dort picken, den Rest in
  **alter Reihenfolge** wieder anhaengen (`git rev-list --reverse` vom alten Tip)
  — so wird die Position konstruktiv erhalten;
- oder die vollständige geordnete Liste der Commits einmal abnehmen und
  neu aufbauen, Position für Position.

Immer danach messen: Commit-Anzahl, ob der neue Commit an der erwarteten
Position sitzt, ob der ersetzte wirklich raus ist.

### `checkout --detach` auf einen Punkt außerhalb des Ziels zerlegt die Kette

`git checkout --detach <sha>` setzt den Zeiger auf **diesen** Commit, nicht auf
das Ziel. Ist `<sha>` nicht auf `origin/master`, zeigt `rev-list --count
origin/master..HEAD` plötzlich weit weniger Commits — die unterhalb liegenden
gehören dann nicht mehr zur Kette. Man hat nicht „nichts angefasst", man hat
die Kette zerschnitten.

Vor jedem Umbau: Ausgangspunkt notieren, und wenn die eigene Zählung
plötzlich einstellig ist, **die Ausgabe lesen, nicht den Exitcode**. Genau das
ist am 2026-09-28 zweimal schiefgegangen, mit Auswirkung auf Position, nicht
auf den Inhalt.

## Zwei Fehler, die kein CI-Gate sieht

Beide am 2026-09-28 in diesem Arbeitsstrang, beide durch Messung gefunden,
nicht durch einen roten Job.

### Ein Commit kann bauen und trotzdem falsch sein

`composite: Fix PanoramiX overlay window release` (#3550) änderte in
`Xext/composite/compext.c` den Nachschlagetyp des Overlay-Fensters von
`XRT_WINDOW` auf `X11_RESTYPE_WINDOW` — **die Registrierung blieb aber auf
`XRT_WINDOW`** (`:684` und `:737`). Das sind zwei verschiedene
Resourcenklassen: `XRT_WINDOW` ist ein PanoramiX-Typ (`panoramiX.c:89`), das
hier zu Recht benutzt wird, weil die Overlay-Nutzung ein `PanoramiXRes` mit
Fenster-Payload ist.

Gemessen: **beide** Fassungen kompilieren sauber, `meson/ninja` mit
`-Dwerror=true`, `Xext/composite/libxserver_composite.a.p/compext.c.o`, exit 0
vor und nach dem Patch. Der Fehler ist ein Logik-inkonsistenter Zustand, kein
Compile-Fehler, also für kein Gate sichtbar.

**Regel:** Bei Commits, die einen **Nachschlagetyp, ein Feld, ein Register oder
eine Rückgabebedeutung** ändern, nicht nur den Compiler fragen. Die Prüfung ist:
*Wird der Wert, nach dem gesucht wird, an anderer Stelle unter demselben Wert
registriert?* Der Patch traf eine von zehn inkonsistenten Stellen und legte
selbst eine neue an. Ein `git grep` auf den **verbleibenden** Vorkommen
zeigt das in Sekunden — 9 Reststellen nach dem Patch gegenüber 10 davor.

### Nach dem ersten Fehlschlag: die Konstruktion lesen, nicht weiterprobieren

Der Tausch eines Commits in der Mitte der Inkubator-Kette kostete vier
Versuche. Zwei verschiedene Ursachen, beide aus dem Werkzeug-Umfeld:

- `git checkout --detach <sha>` auf einen Commit, der **nicht auf
  `origin/master` liegt**, setzt den Zeiger dorthin und **zerschneidet die
  Kette** — `rev-list --count origin/master..HEAD` fällt einstellig. Man hat
  nichts angefasst, aber die Position ist falsch.
- Ein liegengebliebener `rebase-merge`-Zustand im Worktree-Git-Dir blockiert
  jeden weiteren Rebase mit `fatal: <pfad> is in use`; weg mit
  `rm -rf "$(git rev-parse --git-dir)"/rebase-merge`.

**Regel:** Nach dem ersten Fehlschlag die Kommandoausgabe lesen, nicht den
Exitcode und nicht den nächsten Versuch planen. Die Zählung ist das
Warnzeichen: wird sie einstellig, ist die Kette zerschnitten, nicht der
Commit schuld. Und `refs/rescue/<name>` **vor** dem ersten Umbau anlegen —
nicht danach.

## Ist-Zustand (Stand 2026-09-28, vor dem ersten Lauf messen!)

Nicht ungeprüft übernehmen, das hier ist eine Momentaufnahme und dient nur der Größenordnung:

- alle vier Tracker auf `867976ba87` (20.08.), `xorg/main` bei `b125b19fc2`
- 33 offene Commits, davon 6 ausschließlich `xwayland` (auszulassen), 27 in Frage kommend
- 67 Dateien, +441/−185
- der Spitzen-Commit war ein `xwayland`-Commit, also die erste Zeile, die ausfällt

## Reproduktion

```sh
# Tracker-Stand je Target
git fetch xorg main
for t in master 25.0 25.1 25.2 25.3; do
  printf '%s %s %s\n' "$t" \
    "$(git rev-parse --short origin/tracking/xorg/main-on-$t)" \
    "$(git rev-list --count origin/tracking/xorg/main-on-$t..xorg/main)"
done

# Bereichsgruesse des Rueckstands
git diff --shortstat origin/tracking/xorg/main-on-25.2 xorg/main

# nur-xwayland-Kandidaten, die auszulassen waeren
git log --format=%H origin/tracking/xorg/main-on-25.2..xorg/main |
  while read c; do git show --name-only --format='' "$c" |
    grep -qE '^hw/xwayland/' && ! git show --name-only --format='' "$c" |
    grep -qvE '^hw/xwayland/' && echo "$c"; done

# Inkubator: in Gebrauch?
gh pr list --repo X11Libre/xserver --head rfc/backport-25.2 --state open
```

## Bekannte Stolpersteine

- **`-Dwerror=true` ist auf den Release-Zweigen als Prüfkriterium unbrauchbar.** Der Build bricht
  in `os/Xtranssock.c:631` (`-Werror=format-truncation`) ab, und zwar **am sauberen Tip ohne
  jeden Backport** — vorbestehend. Für die Verifikation `-Dwerror=false` verwenden und das im
  PR-Body festhalten, sonst hält man den eigenen Backport für kaputt.
- **Ein Cherry-Pick ist nur dann ein Auswahlvorgang, wenn der Quell-Commit älter ist als die
  Divergenz des Target-Zweigs.** Sonst zieht er unbemerkt Zwischen-Commits mit, die der Zweig
  nie hatte, und der Build bricht. Bei Portierung aus `xorg/main` in alte Releases ist genau das
  der Normalfall, nicht die Ausnahme.
- **Dieselbe Konfliktstelle löst sich pro Zweig semantisch verschieden.** Beispiel
  `drmmode_legacy_cursor_probe_allowed()`: auf 25.2/25.1 als `!probe_allowed` mit early return,
  auf 25.0 als positive Klammer um die Probes. „Merge-Resolution aus master übernehmen" ist
  falsch, „Union bilden und beide Semantiken erhalten" ist die Regel.
- **Ein Vorkommen auf den Release-Zweigen, das master nicht hat, ist eine Divergenz, die in
  keinem Verzeichnis steht.** Sie findet man nur, indem man jeden Zweig einzeln liest.
