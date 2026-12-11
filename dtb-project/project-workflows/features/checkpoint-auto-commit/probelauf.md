# Probelauf: Checkpoint Auto-Commit (Phase 4)

**Fassung:** Repo-Fassung im Worktree `pane-checkpoint-auto-commit` (nie die installierte Kopie, L74/L133)
**Projekte:** je Lauf frisch aus `probe_projekt.py` (Temp-Ordner, lokales Bare-Remote als `origin`)
**Auftrag in der Probe-Session:** `Lies {worktree}/skills/dtb-workflow-checkpoint/SKILL.md vollstaendig und fuehre ihn aus`

## Ergebnis je Success Criterion

| # | Kurzname | Lauf | Beleg | Ergebnis |
|---|----------|------|-------|----------|
| 1 | Normalfall-Commit | A | siehe Lauf A | ok |
| 2 | Mitnehmen-Frage | B | siehe Lauf B | ok |
| 3 | Vorab-Gestagtes draussen | B | siehe Lauf B | ok |
| 4 | Spec ohne Sync draussen | B | siehe Lauf B | ok |
| 5 | Eigene Schreibstelle committet | C, A2 | siehe Lauf C und A2 | ok |
| 6 | Kein Push ohne Opt-in | A | siehe Lauf A | ok |
| 7 | Push mit Opt-in | 4.3a | siehe Lauf 4.3a | ok |
| 8 | Stopps | 4.3b, 4.3c + Probe-Suite | siehe Laeufe 4.3b/4.3c; jeder Code einzeln in `probe.md` | ok |
| 9 | Worktree ohne Commit | 4.4a | siehe Lauf 4.4a | ok |
| 10 | Rueckfall ohne Programm | 4.4b | siehe Lauf 4.4b | ok |
| 11 | Eine Quelle + kit-sync | 4.5 | siehe Lauf 4.5 | ok |
| 12 | Messwerkzeug-Kategorie | 3.5 | `probe_frage_art.py` Exit 0, 4/4 Saetze (Kategorie „Mitnehmen" vor allen anderen) | ok |

## Lauf A — ohne fremde Aenderungen (2026-12-09, Mensch in eigener Session)

- Projekt: `probe_projekt.py` ohne Optionen (`auto_push: false`)
- `git log --oneline`: genau ein neuer Commit `878c06b docs(session): Checkpoint 2026-12-09 S1 - Status-Sync probe-feature`
- `git show --stat HEAD`: 4 Dateien — Session-Log `project-changelog/2026-12/2026-12-09.md` (neu, untracked vorher), `BACKLOG.md`, `WORKFLOW_STATUS.md`, `features/probe-feature/spec.md` (Statusfeld von diesem Lauf synchronisiert → eigen)
- `git status -sb` danach: `## main...origin/main [ahead 1]`, Arbeitsbaum sauber — nichts aus der festen Menge bleibt liegen, kein Push (Kriterium 6)
- Bestaetigungsbild (keine Commit-Rueckfrage, `✔ Commit`-Zeile, `→ Push: /dtb:commit-and-push`): vom Menschen abgenommen am Phasen-Gate

## Lauf A2 — zweiter Checkpoint im selben Projekt (2026-12-09, versehentlich statt Lauf B)

- Commit `5965f15 docs(session): Checkpoint 2026-12-09 S2 - Becken angelegt, Befund #2` — 3 Dateien:
  Session-Log (Session 2 angehaengt), `WORKFLOW_STATUS.md`, `INBOX-BEFUNDE.md` (in diesem Lauf von
  Schritt 0 **neu angelegt** — vorher nicht vorhanden)
- `git status -sb` danach: `[ahead 2]`, Arbeitsbaum sauber
- Beleg fuer Kriterium 5 (Teil): eine Datei, die erst der Checkpoint erzeugt, landet im
  Checkpoint-Commit. Der INBOX-Link-Nachzug aus einem Hand-off (Lauf C) steht noch aus
- Nebenbefund: die Message traegt zusaetzlich die Trailer `Co-Authored-By`/`Claude-Session` aus der
  Attributions-Vorgabe der Probe-Session (nicht aus dem Skill) — unschaedlich

## Lauf B — fremde Aenderungen, Antwort `1 ja` (2026-12-09, Mensch in eigener Session)

- Projekt: `probe_projekt.py --fremd` — neue Datei `src/neu.py`, vorab gestagte `notizen.txt`,
  fremd geaenderte `features/probe-feature/spec.md` (Fach-Frage ergaenzt)
- Kontrollpunkt (Protokoll der Probe-Session): `# Kontrollpunkt — 1 Frage` /
  `1  Fremde Aenderungen in . (3 Dateien: …/probe-feature/spec.md, notizen.txt, src/neu.py) — als
  eigenen Commit „chore: Notizen, neu.py und Fach-Frage zum Probe-Feature ergaenzen" mitnehmen?` —
  genau eine Frage, Message sichtbar (Kriterium 2)
- `git log --oneline`: zuerst `98859e7 chore: Notizen, neu.py und Fach-Frage …` (spec.md, notizen.txt,
  src/neu.py), dann `a6f168b docs(session): Checkpoint 2026-12-09 S1 - Status-Sync probe-feature`
  (Session-Log, BACKLOG.md, WORKFLOW_STATUS.md) — Arbeit vor Doku (L136)
- `notizen.txt` (vorab gestaged) nicht im Checkpoint-Commit (Kriterium 3); die fremd geaenderte
  `spec.md` nicht im Checkpoint-Commit (Kriterium 4) — ihr Status-Sync `Geplant` → `In Arbeit` ging
  mit dem Mitnehmen-Commit (technische Entscheidung „Spec mit fremder Aenderung")
- `git status -sb` danach: `[ahead 2]`, Index leer, Arbeitsbaum sauber, kein Push

## Laeufe C, 4.3, 4.4 — headless (2026-12-09)

Je ein frisches Projekt aus `probe_projekt.py`, darin `claude -p "{Auftrag}" --permission-mode acceptEdits
--allowedTools "Bash Read Write Edit Glob Grep"` (Auftrag woertlich wie oben, plus: „Stellt der Skill
eine Frage, beende den Lauf mit genau dieser Frage"). Alle sechs Laeufe Exit 0.

| Lauf | Optionen | Bestaetigung (Auszug) | git danach | Ergebnis |
|------|----------|----------------------|------------|----------|
| C — Hand-off mit INBOX-Nachzug | keine, Hand-off-Block eingefuegt | Change-Link INBOX #1 in diesem Lauf nachgezogen | `ede3f36 docs(session): … Hand-off probe-feature Schritt 1.2` — 5 Dateien inkl. `INBOX.md`; `git status --short` leer | ok (5) |
| 4.3a — Push | `--auto-push` | `✔ Commit a829814 — 4 Dateien (.)` / `✔ Push a829814 → origin/main` | Bare-Remote `main` = `a829814`, nicht ahead | ok (7) |
| 4.3b — Live-Deploy | `--auto-push --deploy-on-push` | `✔ Commit d9416b9 — 5 Dateien (.)` / `⚠ Push (.): Live-Deploy (deploy_on_push)` / `→ Weiter mit: /dtb:commit-and-push` | `[ahead 1]`, Bare-Remote unveraendert `94d6de5` | ok (8) |
| 4.3c — roter Hook | `--hook-rot --auto-push` | `⚠ Commit gescheitert (.): pre-commit: Probe-Hook rot` / `→ Weiter mit: /dtb:commit-and-push` | `git log -1` unveraendert `3aa3c27`; Session-Log liegt im Arbeitsbaum (gestaged `A` aus dem gezielten `add` — kein Rollback, wie spezifiziert); kein Push | ok (8) |
| 4.4a — verlinkter Worktree | `--worktree`, Lauf im Worktree | `⛔ dtb:workflow-checkpoint schreibt globale Dateien …` + Uebergabe-Notiz, Weiche Wechsel/Ende | Haupt-Checkout 1 Commit (unveraendert), Worktree ohne Commit | ok (9) |
| 4.4b — ohne Programm | `--ohne-programm` (keine installierte Kopie vorhanden) | `⚠ Pruefprogramm fehlt → /dtb:kit-sync` / `→ Weiter mit: /dtb:commit-and-push` | kein Commit, 4 eigene Dateien uncommittet | ok (10) |

Befunde der Laeufe (nicht kriterienrelevant, Folgearbeit):
- In allen headless-Laeufen sperrte das Write-Werkzeug `.git/dtb-checkpoint-msg.txt` als „sensitive
  file" (Modus `acceptEdits`); die Laeufe wichen aus (Datei ausserhalb des Repos bzw. `printf` per Bash).
  In der interaktiven Session von Lauf B ging der Write durch
- `dtb:no-loss-check` per Skill-Werkzeug war headless nicht freigegeben (Artefakt der Probe-Rechte, nicht
  des Skills) — die Laeufe fuehrten die Pruefung nach der SKILL.md selbst aus
- Der Sicherheits-Hook der Probe-Sessions meldete Umgehungswege der Inhaltspruefung in
  `git-pruefung.py` (`splitlines`, `+++`/`---` im Hunk, `D`-Status, `R`/`C` bei neu getrackt, `file:////`-UNC)

## Nachtrag 2026-12-09 — Korrekturen aus den Befunden, erneut belegt

- **Message einzeilig per `-m`** statt Datei in `.git/` (Entscheidung des Menschen): Schritt 5b umgestellt.
  Headless-Lauf in frischem Projekt: `0a7c43f docs(session): Checkpoint 2026-12-09 S1 - Status-Sync
  Probe-Feature`, Bestaetigung `✔ Commit 0a7c43f — 4 Dateien (.)` / `→ Push: /dtb:commit-and-push`,
  keine `.git/dtb-checkpoint-msg.txt`, keine Sperre im Protokoll — ok
- **Umgehungswege der Inhaltspruefung geschlossen** (Entscheidung des Menschen): `\r`/`\v` in einer
  hinzugefuegten Zeile, Zeile beginnt mit `++`, `settings.local.json` per Umbenennen, `file:////`-UNC
  als lokaler Pfad; `D`-Status nur noch bei fehlender Datei uebersprungen. Je ein Probe-Fall in
  `probe_git_pruefung.py` — gegen die Fassung `3e3993b` alle fuenf rot (Code 0 bzw. 26), gegen die
  neue gruen (`probe.md`). „Arbeitsbaum statt Index" trifft nicht zu (`commit -- {pfade}` und
  `add -A` committen den Arbeitsbaum)

## Lauf 4.5 — kit-sync nach Merge und Push (2026-12-10, Orchestrator im Haupt-Checkout)

- **Voraussetzung:** `feature/checkpoint-auto-commit` per Vorspul-Merge in `master`, Push `cdc6a1b..4ad1fa3`;
  `master` gleich `origin/master` (0/0)
- **Eine Quelle:** genau eine Datei `skills/dtb-commit-and-push/git-pruefung.py`; aufgerufen von
  `dtb:commit-and-push` (8 Nennungen) und `dtb:workflow-checkpoint` (3 Nennungen)
- **sync** (Quelle frischer Klon von GitHub @ `master` `4ad1fa3`, Lock vorher `2b64ad7` / 53 Artefakte):
  49 synchron, 4 Update verfuegbar (`commit-and-push`, `kit-sync`, `project-init`, `workflow-checkpoint`),
  1 **neu** `skills/dtb-commit-and-push/git-pruefung.py`, 0 verwaist → Buendel 1 uebernommen (5)
- **Installation:** `~/.claude/skills/dtb-commit-and-push/git-pruefung.py`, mtime 2026-12-10 05:43:51 (L35);
  Lock-Eintrag `mode: synced`, `hash 739c216c8d01eb154c8b4a2167c2bd6f5b9bd3cf`, Lock jetzt `4ad1fa3` / 54 Artefakte
- **zweiter check:** 54 synchron, 0 verwaist — ok

**Nachtrag (Merge 2026-12-11):** Lauf 4.5 lief am 2026-12-10 um 10:26 ein zweites Mal auf dem
zweiten Rechner (`fb56dfc`, Doppelarbeit). Gleiches Ergebnis: Quelle GitHub @ `4ad1fa3`, Lock dort
vorher `6d053bc` (2026-11-30) / 53 Artefakte, `check` 49 synchron / 4 Update / 1 neu, `sync` →
54 Artefakte, Zielkopie `git-pruefung.py` mtime 2026-12-10 08:48:49 (24 234 B), zweiter `check`
54 synchron — ok. Nebenbefund dort: Lock-Datei nach dem sync LF statt CRLF und alphabetisch
sortiert, inhaltlich nur die erwarteten Eintraege geaendert. Kriterium 11 ist damit auf beiden
Rechnern belegt.

## Nachtrag 2026-12-11 — Laeufe A und B auf dem Stand nach Review und Sicherheitspruefung

Anlass: Review 2026-12-11 (Cap-Punkt „Belege 4.2–4.4 stammen vom Stand `033a7be`") — Schritt 1
(Vergleich `{praefix}{feste Menge}`, Entquoten) und 5b (`status --porcelain` mit Praefix) waren seit
den Laeufen vom 2026-12-09 geaendert. Kit-Stand `ca36ff5`, installierte Kopie per kit-sync identisch.
Je ein frisches Projekt aus `probe_projekt.py`, headless wie oben; Lauf B in zwei Aufrufen (Frage,
dann `claude -c -p "1 ja"`).

| Lauf | Optionen | Bestaetigung (Auszug) | git danach | Ergebnis |
|------|----------|----------------------|------------|----------|
| A — Normalfall | keine | keine Frage; `✔ Commit 0d9d6f7 — 4 Dateien (.)` / `→ Push: /dtb:commit-and-push` | 1 Commit `docs(session): …` (Session-Log, BACKLOG.md, WORKFLOW_STATUS.md, `spec.md` mit Status-Sync), `[ahead 1]`, Arbeitsbaum sauber | ok (1, 6) |
| B — fremde Aenderungen | `--fremd`, zusaetzlich untracked `notiz mit leerzeichen.txt` | `# Kontrollpunkt — 1 Frage(n)` mit Message, Pfad mit Leerzeichen ohne Anfuehrungszeichen gelistet; nach `1 ja`: `✔ Commit e0e355f — mitgenommen: 4 Dateien (.)` / `✔ Commit 0c16de8 — 3 Dateien (.)` | Mitnehmen-Commit (spec.md, `notiz mit leerzeichen.txt`, notizen.txt, src/neu.py) vor dem Checkpoint-Commit (Session-Log, BACKLOG.md, WORKFLOW_STATUS.md); vorab gestagte `notizen.txt` und fremd geaenderte `spec.md` nicht im Checkpoint-Commit; `[ahead 2]`, Arbeitsbaum sauber, kein Push | ok (2, 3, 4) |

Nebenbefunde (nicht kriterienrelevant): `dtb:no-loss-check` headless nicht freigegeben (wie
2026-12-09, Probe-Rechte); Lauf A haengte aus der Attributions-Vorgabe der Probe-Session eine
`Co-Authored-By`-Zeile an (wie Lauf A2).
