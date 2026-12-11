# Implementierungsplan: Checkpoint Auto-Commit

**Erstellt:** 2026-11-13
**Feature-Spec:** `features/checkpoint-auto-commit/spec.md`
**Geschaetzte Dauer:** 8,5–10,5 h (Umsetzungsbeginn erst nach der Nachmessung bis 2026-12-02)
**Status:** Reviewed (plan-review 2026-11-13: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Pruefprogramm `git-pruefung.py` mit Probe-Suite | 3,5–4 h | Geplant |
| Phase 2 | Checkpoint-Umbau (Fremd-Ermittlung, Kontrollpunkt, Schritt 5b, Bestaetigung) | 2–2,5 h | Geplant |
| Phase 3 | Mitnutzer und Kanon (`commit-and-push`, `kit-sync`, Config/`project-init`, `skills/CLAUDE.md`, Messwerkzeug) | 1,5–2 h | Geplant |
| Phase 4 | Probelaeufe im Wegwerf-Projekt und Abnahme | 2–2,5 h | Geplant |

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-workflow-checkpoint/SKILL.md` | 838 Zeilen. Schritt 1 liest Git je `config.repos` (Z. 599 ff.); `#### Kontrollpunkt` (Z. 631 ff.) nur fuer unscharfe Vergleiche, Mengenprobe L90; Schritt 6 Zeile `→ Weiter mit: /dtb:commit-and-push` nur bei `HAUPT-CHECKOUT` (Z. 824), Absatz „Kein Commit-Nachlauf" (Z. 833–838). `allowed-tools` enthaelt Bash; `consumes` hat `workflow.config.yaml` |
| `skills/dtb-commit-and-push/SKILL.md` | 213 Zeilen. Root-Gruppierung per `rev-parse --show-toplevel` (Schritt 1); nur detached HEAD als Sonderzustand (Schritt 2), kein Merge/Rebase-Check; Red-Flag-Block als Text (Schritt 3, Namens-Muster + > 1 MB + `settings.local.json`); Auffaelligkeits-Stopp „mehr als ein Remote ODER nicht `origin`" (Schritt 6); Sicherheitsregeln dupliziert aus `implement` P7 (Gegen-Hinweis). „Verwandte Skills" nennt Checkpoint als „Session-Log-Commit am Session-Ende" |
| `skills/CLAUDE.md` | Z. 304–311: Textzeile/Knopf nach „Commit-Folge", Form-Auflage „keiner loest einen Commit aus"; Z. 352 Zeile I (Commit = Stille Anzeige, Messbeleg 35 %) |
| `workflow.config.yaml` | `repos:`-Eintrag mit `name/path/type/test_command/build_command`, kein Push-Schluessel |
| `skills/dtb-project-init/SKILL.md` | Template Schritt 3 (`repos:` ab Z. 95); Seed `settings.json` Schritt C — bleibt unveraendert (Entscheid 3a) |
| `settings.json` | Seed ohne `ask`-Regeln — bleibt unveraendert |
| `skills/dtb-kit-sync/SKILL.md` | Klassen-Tabelle Z. 74 ff.: Klasse A nur `.md`; Repo-Bestand (Z. 135), Verwaist-Erkennung ueber Praefix-Muster (Z. 153 ff.) |
| `skills/dtb-worker/SKILL.md` | Commit auf eigenem Task-Branch, nie push — unberuehrt; nur Verweis-Sweep |
| `skills/dtb-pane-start/SKILL.md` | Rueckweg ueber Hand-off — unberuehrt; nur Verweis-Sweep |
| `CLAUDE.md` | Beschreibung `workflow-checkpoint` (Lifecycle Punkt 3: „ends with `→ Weiter mit: /dtb:commit-and-push`") und `commit-and-push` |
| `dtb-project/project-workflows/features/checkpoint-schneller/checkpoint-phasen.py` | Rueckfrage-Kategorien per Regex (Z. 57 „Sammelvorlage/Kontrollpunkt", Z. 61 „Aufgaben-Zuordnung") |

---

## Phase 1: Pruefprogramm

### Ziel
Ein Python-Programm `skills/dtb-commit-and-push/git-pruefung.py` entscheidet deterministisch, ob ein Commit bzw. Push erlaubt ist, fuehrt den Push selbst aus und meldet jeden Stopp-Grund ueber einen eigenen Exit-Code. Eine Probe-Suite belegt jeden Code in Wegwerf-Repos.

### Schritte

#### Schritt 1.1: Schnittstelle und Exit-Code-Schema
- **Zweck:** Eine feste Schnittstelle, auf die Checkpoint und `commit-and-push` sich beziehen (offener Punkt der Spec)
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py` (Kopf-Docstring + Argument-Parser)
- **Input:** Spec (Stopp-Gruende), Technische Entscheidungen unten
- **Output:** Zwei Unterbefehle:
  - `commit-check --root {root} [--pfad {p}]…` — Sonderzustaende des Roots + Red-Flags auf den genannten Pfaden (ohne `--pfad`: alle geaenderten/untracked Pfade wie `commit-and-push`)
  - `push --root {root} [--deploy-on-push]` — Remote-, Tracking-, Sichtbarkeits- und Deploy-Pruefung, danach `git push` (nie `--force`), Ablehnung klassifiziert
  - Exit-Codes: `0` ok · `2` Aufruffehler · `10` Red-Flag · `11` Merge/Rebase/Cherry-Pick laeuft · `12` detached HEAD · `13` Inhalts-Treffer (Schluesselmuster) · `20` kein Tracking-Branch · `21` fremdes Remote (mehr als eins oder nicht `origin`) · `22` non-fast-forward · `23` oeffentliches Repo · `24` Sichtbarkeit nicht ermittelbar · `25` Live-Deploy (`--deploy-on-push`) · `26` Push aus anderem Grund abgelehnt · `30` nichts zu pushen. Jede Ausgabe: genau eine Zeile `CODE {n} {kurzgrund}` auf stdout, Details auf stderr
  - Programm setzt `sys.stdout.reconfigure(encoding="utf-8")` selbst (L92), loest Pfade selbst auf (L40), gibt nur LF aus

#### Schritt 1.2: `commit-check`
- **Zweck:** Stopps vor jedem Commit
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py`
- **Input:** Red-Flag-Block aus `commit-and-push` Schritt 3 (Namens-Muster, > 1 MB, neu getracktes `.claude/settings.local.json`); Sonderzustaende
- **Output:** detached HEAD (`symbolic-ref -q HEAD` leer) → 12; Merge/Rebase/Cherry-Pick (`MERGE_HEAD`, `rebase-merge/`, `rebase-apply/`, `CHERRY_PICK_HEAD` im Git-Verwaltungsordner per `rev-parse --git-path`) → 11; Red-Flag auf einem Pfad, den `git check-ignore` nicht ausschliesst (L11) → 10, Pfad(e) auf stderr. Inhaltspruefung: hinzugefuegte Zeilen der zu committenden Pfade (`git diff HEAD` bzw. ganze neue Datei) gegen hochpraezise Muster — `-----BEGIN … PRIVATE KEY-----`, `sk-ant-`, `ghp_`/`github_pat_`, `AKIA[0-9A-Z]{16}`, `xox[bp]-` → 13, Ausgabe nur Datei + Zeilennummer, nie der Wert (L71). Red-Flag- und Inhaltsmuster stehen als je eine benannte Liste im Programmkopf (eine Quelle)

#### Schritt 1.3: `push`
- **Zweck:** Push-Stopps und Push in einem Aufruf, damit non-fast-forward ein Exit-Code wird statt einer Prosa-Deutung
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py`
- **Input:** Edge Cases aus `commit-and-push` Schritt 6; Entscheid 2a (Sichtbarkeit per `gh`)
- **Output:** Reihenfolge: Sonderzustaende (11/12) → Remotes (`git remote`: ≠ genau `origin` → 21) → Upstream (`@{u}` fehlt → 20) → `--deploy-on-push` → 25 → Sichtbarkeit genau des Push-Ziels: `owner/repo` aus `git remote get-url --push origin` (HTTPS- und SSH-Form) ableiten, dann `gh repo view {owner/repo} --json visibility` — nie ohne Argument, das Default-Repo von `gh` kann ein anderes sein (Fork, `set-default`); `PUBLIC` → 23; keine GitHub-URL erkennbar, kein `gh`, Fehler, Timeout nach 15 s → 24 → nichts ahead → 30 → `git push` (ohne Optionen); Ablehnung mit „non-fast-forward"/„fetch first" → 22, sonst → 26. Erfolg: `CODE 0 {short-sha} → {remote}/{branch}`

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Probe-Suite
- **Zweck:** Jeden Exit-Code gegen ein echtes Repo belegen, bevor ein Skill sich darauf beruft (L135)
- **Dateien:** `features/checkpoint-auto-commit/probe_git_pruefung.py` (nicht verteilt — liegt im Change-Ordner, nicht unter `skills/`)
- **Input:** Schritte 1.1–1.3
- **Output:** Die Probe legt je Fall ein Wegwerf-Repo im Temp-Ordner an (mit lokalem Bare-Remote als `origin`), ruft das Programm auf und vergleicht Code + Kopfzeile; Sichtbarkeit (23) per Attrappe `gh.cmd` im `PATH` der Probe (unter Windows findet `subprocess` nur `.cmd`/`.exe`). Zusaetzlich die drei Unbekannten aus dem plan-review, vor Phase 2 belegt: (a) `gh` ohne Anmeldung bzw. offline — Exit-Code und Dauer messen; das Programm bricht den Aufruf nach 15 s ab → Code 24; (b) Commit per Pfadangabe mit einem frisch per `add` aufgenommenen, nie committeten Monatsordner unter Git for Windows; (c) die `gh.cmd`-Attrappe selbst. Ausgabe eine Tabelle Fall/erwartet/ist; Testdaten mit Backslashes nur als Datei (L51). Ergebnis als Belegzeile in `features/checkpoint-auto-commit/probe.md`

### Deliverables
- [ ] `skills/dtb-commit-and-push/git-pruefung.py`
- [ ] `features/checkpoint-auto-commit/probe_git_pruefung.py` + `probe.md`

### Checkpoint-Kriterien

#### Automated
- [ ] `python -I features/checkpoint-auto-commit/probe_git_pruefung.py` endet mit Exit 0 und meldet jeden Code aus 1.1 (0, 2, 10–13, 20–26, 30) als `ok`, dazu fuer 13 die Faelle „Treffer nur in entfernter Zeile → kein Stopp" und „Ausgabe enthaelt den Musterwert nicht"
- [ ] Jeder Exit-Code, der in einer SKILL.md genannt wird, steht in der Belegzeile von `probe.md` (Grep je Code, L135)
- [ ] `grep -nE "['\"]--(force|no-verify|amend)['\"]" skills/dtb-commit-and-push/git-pruefung.py` liefert 0 Treffer (Optionen als String-Literal, wie sie in einer `subprocess`-Argumentliste stuenden)

---

## Phase 2: Checkpoint-Umbau

### Ziel
`dtb:workflow-checkpoint` committet im Haupt-Checkout seine eigenen Pfade, fragt fremde Aenderungen im Kontrollpunkt ab und pusht per Opt-in — im verlinkten Worktree bleibt alles wie heute.

### Schritte

#### Schritt 2.1: Eigene und fremde Pfade ermitteln (Schritt 1)
- **Zweck:** Grundlage fuer Commit-Umfang und Frage „mitnehmen?" (Entscheid 2a)
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md` (Schritt 1, Block „Aus Git")
- **Input:** Spec Scope; Root-Gruppierung wie `commit-and-push` Schritt 1
- **Output:** Neuer Unterblock „Eigene und fremde Pfade": **feste Menge** = Session-Log-Ordner `{config.paths.changelog}/`, `WORKFLOW_STATUS.md`, `BACKLOG.md`, `INBOX-BEFUNDE.md`, `project-rules/lessons.md`, `INBOX.md` (Hand-off-Nachzug, SKILL.md Z. 589), `project-strategy/ROADMAP.md` (Status-Sync Schritt 2, Z. 719) — Entscheid plan-review 2026-11-13; abgeglichen mit dem Frontmatter `produces` (L44), Dashboard ausgenommen. **Fremd** = jeder per `git status --short` geaenderte/untracked Pfad ausserhalb der festen Menge, erhoben je Root VOR Schritt 2. Eine `spec.md`/`task.md` gilt als eigen nur, wenn Schritt 2 ihr Statusfeld schreibt UND sie vorher nicht fremd-geaendert war (siehe Technische Entscheidungen „Spec mit fremder Aenderung"). Wartungs-Hinweis an der Menge: „Kopie der Schreibziele aus dem Frontmatter `produces` — aendert sich `produces`, die Menge mitziehen (L44)"

#### Schritt 2.2: Kontrollpunkt um „mitnehmen?" erweitern
- **Zweck:** Eine Frage, keine zweite Runde (Entscheid 1a aus 3b und Spec)
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md` (`#### Kontrollpunkt`)
- **Input:** Fremd-Menge aus 2.1; Message-Ableitung wie `commit-and-push` Schritt 4.2 (Repo-Stil aus `log --oneline -5`)
- **Output:** Einleitung neu gefasst (der Kontrollpunkt traegt kuenftig auch eine Absichtsfrage, nicht nur unscharfe Vergleiche — Begruendung ein Satz). Neue Zeilenart je Root mit Fremd-Aenderungen: `{Nr}  Fremde Aenderungen in {Root} ({n} Dateien: {bis 5 Pfade}{ +N weitere}) — als eigenen Commit „{Message}" mitnehmen?`. Antwortregeln: `ja` → zweiter Commit mit der Message; `ja, Message: {Text}` → mit korrigierter Message; `nein` → unangetastet; `Abbruch` → wie `nein`; unklar → Fallback-Rueckfrage wie bisher. Mengenprobe (L90) um die Mitnehmen-Zeilen erweitern — Bedingung und Zaehlgroesse im selben Zug (L42, L47)

#### Schritt 2.3: Neuer Schritt 5b „Sichern (Commit und Push)"
- **Zweck:** Der eigentliche Auto-Commit
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md` (neue Sektion `### Schritt 5b: Sichern (Commit und Push)` zwischen Schritt 5 und 6)
- **Input:** Phase 1 (Programm), 2.1, 2.2, Config `repos[].auto_push`/`deploy_on_push`
- **Output:** Ablauf je Root, jeder Folgeschritt an den Erfolg des vorigen gebunden (L100, L117):
  1. Nur bei Guard `HAUPT-CHECKOUT`; `DURCHLASS-NOGIT` → Schritt entfaellt; im verlinkten Worktree wird 5b nie erreicht (Voll-Guard, L98)
  2. Programm aufloesen: `~/.claude/skills/dtb-commit-and-push/git-pruefung.py`, sonst `skills/dtb-commit-and-push/git-pruefung.py` im Projekt-Root (Kit-Repo); fehlt beides → kein Commit, Bestaetigung zeigt den heutigen Hinweis plus `⚠ Pruefprogramm fehlt → /dtb:kit-sync`. Wartungs-Hinweis (Kopplung): „Programmpfad `skills/dtb-commit-and-push/git-pruefung.py` gehoert `dtb:commit-and-push` und wird hier mitgenutzt — beim Umbenennen/Verschieben beide Seiten mitziehen"; Gegen-Hinweis in `commit-and-push` (Schritt 3.1)
  3. **Zuerst der Mitnehmen-Commit** (nur nach `ja`; Arbeit vor Doku — L136, Bestands-Historie `fix(…)` → `docs(session)`): `commit-check --root {root} --pfad {fremde Pfade}`; Red-Flag → `⚠`, nichts gestaged; sonst untracked fremde Pfade gezielt `git add -- {pfad}`, dann `git -C {root} commit -F {msgdatei} -- {fremde Pfade}` mit der Message aus dem Kontrollpunkt
  4. Eigene Pfade des Roots, soweit geaendert und nicht ignoriert (`git check-ignore`, L11); leer → `↷ nichts zu committen (eigene Pfade ignoriert oder unveraendert)`
  5. `commit-check --root {root} --pfad {eigene Pfade}` → bei Code ≠ 0: `⚠ {Grund}` + Hinweis, kein Checkpoint-Commit
  6. **Dann der Checkpoint-Commit:** `git -C {root} commit -F {msgdatei} -- {eigene Pfade}` (Pfadangabe statt `add` + `commit`, damit vorab Gestagtes draussen bleibt; Message per Datei, L38/L100); untracked eigene Pfade (neuer Session-Log, neues Monatsverzeichnis) vorher gezielt `git add -- {pfad}`. Message: `docs(session): Checkpoint {YYYY-MM-DD} S{N} - {Kurzthema}` (Stil der Bestands-Historie)
  6a. Gilt fuer beide Commits (3 und 6): Commit-Exit ≠ 0 (z.B. `pre-commit`-Hook) → `⚠ Commit gescheitert ({Root}): {erste Fehlerzeile}`; kein Wiederholungsversuch, nie `--no-verify`, kein Rollback (Dateien bleiben geschrieben); Push fuer diesen Root entfaellt. Die Commits sind unabhaengig — scheitert der Mitnehmen-Commit, laeuft der Checkpoint-Commit trotzdem und umgekehrt
  7. Push nur bei `auto_push: true` des zugeordneten `config.repos`-Eintrags (Zuordnung `repo.path` → Root; kein Eintrag → kein Push): `push --root {root} [--deploy-on-push]`; Code 0 → Berichtszeile, sonst `⚠ {Grund}`

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung + Feedback einholen

#### Schritt 2.4: Bestaetigung und Restbezuege
- **Zweck:** Ergebnis sichtbar machen, alte Absage-Texte entfernen
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md` (Schritt 6, Absatz „Kein Commit-Nachlauf", Teil 2 Kontextblock-Hinweis falls vorhanden, Frontmatter)
- **Input:** 2.3
- **Output:** Schritt 6 zeigt statt der Weiter-Zeile `✔ Commit {short-sha} — {n} Dateien ({Root})`, ggf. `✔ Commit {short-sha} — mitgenommen: {n} Dateien`, `✔ Push {short-sha} → {remote}/{branch}`; direkt unter den `✔ Commit`-Zeilen je betroffener Datei `↷ Status-Sync {features/<slug>/spec.md|task.md} nicht committet (fremde Aenderung, „nein" im Kontrollpunkt)` (Technische Entscheidung „Spec mit fremder Aenderung" — keine eigene Schreibstelle bleibt still uncommittet); ohne Push-Opt-in die Zeile `→ Push: /dtb:commit-and-push` (keine Frage); bei Stopp `⚠ {Grund}` + `→ Weiter mit: /dtb:commit-and-push`. Absatz „Kein Commit-Nachlauf" umgeschrieben: weiterhin keine Commit-/Push-Frage nach der Bestaetigung, der Commit ist bereits geschehen. Worktree-Satz: Sendeseite unveraendert. Frontmatter: `description` um Auto-Commit ergaenzen; `allowed-tools` bleibt (Bash vorhanden, L75)

### Deliverables
- [ ] Checkpoint mit Fremd-Ermittlung, Mitnehmen-Zeile, Schritt 5b und neuer Bestaetigung

### Checkpoint-Kriterien

#### Automated
- [ ] `grep -n "^### Schritt 5b: Sichern (Commit und Push)" skills/dtb-workflow-checkpoint/SKILL.md` trifft genau einmal
- [ ] In der Sektion `#### Kontrollpunkt` steht die Antwortform `ja, Message:` und die Mengenprobe nennt die Mitnehmen-Zeilen (Grep auf die Sektion geankert, L2/L116)
- [ ] Der Absatz `**Kein Commit-Nachlauf:**` enthaelt nicht mehr „ist der Uebergang, den Befehl setzt der Mensch ab" (Negativ-Kriterium auf die Wirkstelle geankert, L116)
- [ ] Jeder in Schritt 5b genannte Exit-Code steht in `probe.md` (L135)
- [ ] `git diff --stat` der Phase beruehrt nur `skills/dtb-workflow-checkpoint/SKILL.md` und den Change-Ordner
- [ ] `grep -n "Wartungs-Hinweis.*produces" skills/dtb-workflow-checkpoint/SKILL.md` und `grep -n "Wartungs-Hinweis.*git-pruefung.py" skills/dtb-workflow-checkpoint/SKILL.md` treffen je einmal (Gegen-Hinweis in `commit-and-push` prueft Phase 3)

#### Manual
- [ ] Ablauf 5b gedanklich gegen die drei Root-Faelle (ein Root, Poly-Repo, eigene Pfade in anderem Root als Code) durchgespielt

---

## Phase 3: Mitnutzer und Kanon

### Ziel
Alle Stellen, die das alte Verhalten beschreiben oder dieselben Pruefungen tragen, sind auf eine Quelle umgestellt und verteilbar.

### Schritte

#### Schritt 3.1: `commit-and-push` nutzt das Programm
- **Zweck:** Eine Quelle fuer Red-Flags und Stopps
- **Dateien:** `skills/dtb-commit-and-push/SKILL.md`
- **Input:** Phase 1
- **Output:** Schritt 2 ruft `commit-check` (neu: Merge/Rebase-Erkennung), Schritt 3 verweist auf die Red-Flag-Liste im Programm statt sie zu fuehren (Rueckfrage bei Treffer bleibt — hier entscheidet der Mensch); Schritt 6 ruft `push` und uebersetzt die Codes in die bisherigen Edge-Case-Rueckfragen (20 → `push -u` zeigen und fragen, 21 → rueckfragen, 22 → `pull --rebase` vs. `pull` vorschlagen). Programm-Fehlt-Fall: Abbruch mit Hinweis `/dtb:kit-sync` (kein Rueckfall auf Prosa-Pruefung). Gegen-Hinweis (Kopplung): „`git-pruefung.py` wird von `dtb:workflow-checkpoint` Schritt 5b mitgenutzt — Pfad, Unterbefehle und Exit-Codes nur mit beiden Seiten aendern". „Verwandte Skills": Checkpoint committet seine Pfade selbst, `commit-and-push` = Code-Commits und Rueckfallweg. Repo-weiter Grep auf `commit-and-push` (L3) — Verweise in `implement`, `worker`, `pane-start`, `meeting-dump`, `repo-sync`, `impl-review` gesichtet, nur sachlich falsche nachgezogen

#### Schritt 3.2: `kit-sync` verteilt `.py`
- **Zweck:** Programm gelangt nach `~/.claude/` mit Drift-Pruefung
- **Dateien:** `skills/dtb-kit-sync/SKILL.md`
- **Input:** Klassen-Tabelle, Repo-Bestand, Verwaist-Erkennung
- **Output:** Neue Klasse-A-Zeile `skills/dtb-*/*.py` → `~/.claude/skills/dtb-*/*.py`; Repo-Bestand und Verwaist-Muster woertlich mitgezogen (L53, L42); Hash-Verfahren `kithash` (CR-bereinigt) unveraendert auch fuer `.py`; Lesefehler per `pipefail` abfangen (L126)

#### Schritt 3.3: Config und `project-init`
- **Zweck:** Opt-in-Schluessel dokumentiert und im Template
- **Dateien:** `workflow.config.yaml`, `skills/dtb-project-init/SKILL.md`
- **Input:** Spec
- **Output:** je `repos:`-Eintrag `auto_push: false` und `deploy_on_push: false` mit Kommentar (Wirkung, fehlend = `false`, Stopps gelten trotzdem); im Kit-Repo selbst bleibt `auto_push: false` (Entscheidung beim Menschen nach der Abnahme)

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung + Feedback einholen

#### Schritt 3.4: Kanon und Repo-Beschreibung
- **Zweck:** Regeltext und Verhalten stimmen ueberein
- **Dateien:** `skills/CLAUDE.md`, `CLAUDE.md`
- **Input:** Spec „Kanon und Verteilung nachziehen"
- **Output:** `skills/CLAUDE.md`: Form-Auflage um genau eine erklaerte Ausnahme (Checkpoint-Commit der eigenen Pfade: feste Message, pfadbeschraenkt, Ergebnis in der Bestaetigung) — Regel und Ausnahme in derselben Zeile (Kriterium unten); Bedienregel Knopf um die Ausnahme „mitnehmen?" im Kontrollpunkt (Message in der Frage sichtbar); Zeile I neu (Commit = Auto-Commit eigener Pfade, Mitnehmen-Frage im Kontrollpunkt, Push per Opt-in; Messbeleg 35 % bleibt als Grund). `CLAUDE.md`: Lifecycle Punkt 3 und Kategorie „Development" (`commit-and-push`) nachgezogen. Sweep: alle Zitate der alten Regel (Grep `Commit-Folge`, `loest einen Commit`, `Weiter mit: /dtb:commit-and-push`) erfasst und gemeinsam umgestellt (L47)

#### Schritt 3.5: Messwerkzeug
- **Zweck:** Folgemessungen zaehlen „mitnehmen?" nicht als Zuordnungsfrage
- **Dateien:** `dtb-project/project-workflows/features/checkpoint-schneller/checkpoint-phasen.py`, `features/checkpoint-auto-commit/probe_frage_art.py` (nicht verteilt)
- **Input:** Kategorien-Liste Z. 57–61; Funktion `frage_art`
- **Output:** Neue Kategorie „Mitnehmen" vor „Aufgaben-Zuordnung" (Regex auf `mitnehmen\?`). Das Werkzeug liest immer alle Protokolle und kennt keine Eingabedatei — daher eine Probe, die `frage_art` importiert und drei Saetze prueft: Mitnehmen-Zeile → „Mitnehmen", „ist X = Y?" → „Aufgaben-Zuordnung", Duplikat-Zeile → „Sammelvorlage/Kontrollpunkt" (Reihenfolge belegt statt angenommen; unabhaengig von Protokollen, die nach 30 Tagen verschwinden, L106)

### Deliverables
- [ ] `commit-and-push`, `kit-sync`, Config, `project-init`, Kanon, `CLAUDE.md`, Messwerkzeug nachgezogen

### Checkpoint-Kriterien

#### Automated
- [ ] `grep -n "git-pruefung.py" skills/dtb-commit-and-push/SKILL.md skills/dtb-workflow-checkpoint/SKILL.md` trifft in beiden Dateien
- [ ] `grep -n "Gegen-Hinweis (Kopplung).*workflow-checkpoint" skills/dtb-commit-and-push/SKILL.md` trifft einmal
- [ ] Die Red-Flag-Muster (`id_rsa`, `.pem`) stehen nur noch in `git-pruefung.py`, nicht mehr als eigener Block in `commit-and-push` (Grep auf Schritt 3 geankert)
- [ ] `grep -n "skills/dtb-\*/\*.py" skills/dtb-kit-sync/SKILL.md` trifft in Klassen-Tabelle und Repo-Bestand
- [ ] `grep -n "auto_push" workflow.config.yaml skills/dtb-project-init/SKILL.md` trifft in beiden
- [ ] `grep -c "keiner loest einen Commit aus" skills/CLAUDE.md` = 1 und `grep -c "keiner loest einen Commit aus.*Ausnahme\|Ausnahme.*keiner loest einen Commit aus" skills/CLAUDE.md` = 1 (Regel und Ausnahme in derselben Zeile — Formulierungsauflage fuer 3.4)
- [ ] `python -I features/checkpoint-auto-commit/probe_frage_art.py` endet mit Exit 0 (alle drei Zuordnungen stimmen)

---

## Phase 4: Probelaeufe und Abnahme

### Ziel
Der umgebaute Checkpoint verhaelt sich in einem Wegwerf-Projekt in allen Spec-Faellen wie beschrieben — Probe gegen die Repo-Fassung, nicht die installierte Kopie (L74, L133).

### Schritte

#### Schritt 4.1: Wegwerf-Projekt aufsetzen
- **Zweck:** Ohne Fixture laege das Programm im Probe-Projekt nirgends — jeder Lauf traefe „Pruefprogramm fehlt" (Challenger-Befund 3)
- **Dateien:** `features/checkpoint-auto-commit/probe_projekt.py` (nicht verteilt)
- **Input:** Phase 1–3
- **Output:** Das Skript legt im Temp-Ordner ein Projekt an: `workflow.config.yaml` mit einem `repos:`-Eintrag (`auto_push` per Argument schaltbar), `dtb-project/` mit `WORKFLOW_STATUS.md`, `BACKLOG.md`, `lessons.md`, Changelog-Ordner und einem Change-Ordner mit `spec.md`/`plan.md`; lokales Bare-Remote als `origin` mit Upstream. Programm aus dem Worktree nach `{probe}/skills/dtb-commit-and-push/git-pruefung.py` kopiert (Aufloesung „Kit-Repo-Fall" aus 2.3, kein Sonderweg). Aufruf des Checkpoints in der Probe-Session woertlich: „Lies {worktree}/skills/dtb-workflow-checkpoint/SKILL.md vollstaendig und fuehre ihn aus" (L133) — nie `/dtb:workflow-checkpoint` (installierte Kopie, L74)

#### Schritt 4.2: Normalfall und Fremdfall
- **Zweck:** Success Criteria 1–5
- **Dateien:** `features/checkpoint-auto-commit/probelauf.md`
- **Input:** Wegwerf-Projekt aus 4.1, `auto_push: false`
- **Output:** Lauf A ohne fremde Aenderungen → genau ein Commit, keine Rueckfrage; Lauf B mit fremder Datei + vorab gestagter Datei + fremd geaenderter `spec.md` → eine Mitnehmen-Zeile, „ja" ergibt zweiten Commit, vorab Gestagtes nicht im Checkpoint-Commit (`git show --stat`); Lauf C mit einem Hand-off-Block, dessen INBOX-Link-Nachzug erst der Checkpoint schreibt → `INBOX.md` im Checkpoint-Commit, `git status` danach ohne Rest in der festen Menge

#### Schritt 4.3: Push-Opt-in und Stopps
- **Zweck:** Success Criteria 6–8
- **Dateien:** `features/checkpoint-auto-commit/probelauf.md`
- **Input:** dasselbe Projekt mit `auto_push: true`
- **Output:** Push mit Berichtszeile; ein Stopp-Beispiel `deploy_on_push: true` → `⚠`-Zeile, kein Push (die uebrigen Stopp-Codes belegt die Probe-Suite 1.4 einzeln — hier zaehlt nur, dass der Checkpoint einen Code richtig in die `⚠`-Zeile uebersetzt); ein Lauf mit `pre-commit`-Hook (Exit 1) → `⚠ Commit gescheitert`, `git log -1` unveraendert, Session-Log liegt geschrieben im Arbeitsbaum

> **3x3-Block:** Nach Schritt 4.3 → Zusammenfassung + Feedback einholen

#### Schritt 4.4: Worktree und Rueckfall
- **Zweck:** Success Criteria 9–10
- **Dateien:** `features/checkpoint-auto-commit/probelauf.md`
- **Input:** verlinkter Worktree des Wegwerf-Projekts; Lauf mit umbenanntem Programm
- **Output:** Worktree: kein Commit, Hand-off wie heute; ohne Programm: kein Commit, heutiger Hinweis + `⚠ Pruefprogramm fehlt`

#### Schritt 4.5: kit-sync-Nachweis nach dem Merge
- **Zweck:** Success Criterion 11 (Installation + Drift) belegen — geht erst, wenn der Stand gepusht ist (Quelle von `kit-sync` ist der gepushte Stand, L39)
- **Dateien:** `features/checkpoint-auto-commit/probelauf.md`
- **Input:** gemergter und gepushter master; `git status -sb` nicht `ahead`
- **Output:** `/dtb:kit-sync sync` meldet `skills/dtb-commit-and-push/git-pruefung.py` als „neu", installiert es nach `~/.claude/skills/dtb-commit-and-push/` und traegt es ins Lock; ein zweiter `check` meldet „synchron"; Beleg bezeugt durch die mtime der Zielkopie (L35)

### Deliverables
- [ ] `features/checkpoint-auto-commit/probe_projekt.py`
- [ ] `features/checkpoint-auto-commit/probelauf.md` mit Beleg je Success Criterion

### Checkpoint-Kriterien

#### Automated
- [ ] `python -I features/checkpoint-auto-commit/probe_projekt.py` endet mit Exit 0, danach zeigt `git -C {probe} status -sb` einen Branch mit Upstream
- [ ] `probelauf.md` enthaelt je Success Criterion der Spec eine Zeile mit Ergebnis `ok` (Grep auf die zwoelf Kriterien-Kurznamen)

#### Manual
- [ ] Mensch fuehrt Lauf A und Lauf B selbst aus (je Nachricht ein Handgriff, L131) und nimmt das Bild der Bestaetigung ab
- [x] Nach dem Merge: `kit-sync`-Nachweis aus 4.5 in `probelauf.md` eingetragen (laeuft nach dem Merge, daher manuell)

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Ort/Sprache Pruefprogramm | Python im Skill-Ordner / Inline-Bash | Python in `skills/dtb-commit-and-push/` | Entscheid 2026-11-13 (1a): eine Quelle, Windows-Quoting (L38, L91) |
| Wer pusht | Skill nach Freigabe des Programms / Programm selbst | Programm (`push`) | non-fast-forward wird Exit-Code statt Deutung der git-Ausgabe durch das Modell |
| Pruefung „fremdes Remote" | eigene Definition / aus `commit-and-push` | aus `commit-and-push`: mehr als ein Remote oder Ziel ≠ `origin` | bestehende, gelebte Definition |
| Erkennung oeffentlich/Live | Pruefung / Config | `gh`-Sichtbarkeit, sonst Stopp; Live per `deploy_on_push` | Entscheid 2026-11-13 (2a) |
| Commit-Umfang | git add + commit / Commit per Pfadangabe | Commit per Pfadangabe, untracked eigene Pfade gezielt `add` | vorab gestagte fremde Dateien bleiben draussen (Spec) |
| Spec mit fremder Aenderung | mitcommitten / ausschliessen | ausschliessen: eine vor dem Lauf fremd geaenderte `spec.md` laeuft ueber die Mitnehmen-Frage; bei „nein" bleibt auch ihre Status-Synchronisation uncommittet (eine `↷`-Zeile) | sonst ginge ein fremder Spec-Entwurf ueber den Checkpoint-Commit mit (Entscheid 2a) |
| Probe-Suite verteilen | unter `skills/` / im Change-Ordner | Change-Ordner | Klasse A `skills/dtb-*/*.py` wuerde sie sonst nach `~/.claude/` kopieren |
| Inhaltspruefung auf Schluesselmuster (L71) | immer / nur vor Push / nein | Immer, eng gefasst — eigener Code `13` (plan-review 2026-11-13) | Stopp vor der Historie (ohne `--amend` kaeme ein Geheimnis nur per `reset` wieder heraus); nur hochpraezise Praefix-Muster auf hinzugefuegten Zeilen → Fehlalarme nahe null; wirkt ueber das gemeinsame Programm auch fuer `commit-and-push` |
| Skill-Aenderungen und Checkpoint-Commit | — | Skill-Dateien sind nie eigene Pfade des Checkpoints | L136: Nacharbeit an Skills bekommt einen eigenen Commit — die Mitnehmen-Frage haelt sie getrennt |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (Automated-Kriterien der Phase gruen); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Schnittstelle und Exit-Codes — `5120074`
- [x] 1.2 commit-check — `5120074`
- [x] 1.3 push — `5120074`
- [x] 1.4 Probe-Suite — `5120074`
- [x] 2.1 Eigene/fremde Pfade — `e269b10`
- [x] 2.2 Kontrollpunkt mitnehmen — `e269b10`
- [x] 2.3 Schritt 5b Sichern — `e269b10`
- [x] 2.4 Bestaetigung und Restbezuege — `e269b10`
- [x] 3.1 commit-and-push nutzt Programm — `3e3993b`
- [x] 3.2 kit-sync verteilt .py — `3e3993b`
- [x] 3.3 Config und project-init — `3e3993b`
- [x] 3.4 Kanon und CLAUDE.md — `3e3993b`
- [x] 3.5 Messwerkzeug — `3e3993b`
- [x] 4.1 Wegwerf-Projekt aufsetzen — `033a7be`
- [x] 4.2 Normal- und Fremdfall — `033a7be`
- [x] 4.3 Push-Opt-in und Stopps — `033a7be`
- [x] 4.4 Worktree und Rueckfall — `033a7be`
- [x] 4.5 kit-sync-Nachweis nach Merge — kit-sync @ `4ad1fa3`, `probelauf.md` Lauf 4.5

---

## Umsetzung

Umsetzung mit `/dtb:implement Checkpoint Auto-Commit` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/checkpoint-auto-commit/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).
**Fruehester Beginn:** nach Abschluss der gemeinsamen Nachmessung #177 + #173 (bis 2026-12-02).

### Abweichungen von der Planung

Nachgetragen nach dem Impl-Review 2026-12-11 (Finding F7). Die Schritte oben bleiben im
Originalwortlaut; massgeblich fuer das Verhalten ist der Code.

1. **1.3 Reihenfolge:** „nichts zu pushen" (30) kommt vor Live-Deploy (25) und Sichtbarkeit —
   ohne neuen Commit ist keiner der beiden ein Befund (Review 2026-12-10 F10, `4ad1fa3`)
2. **1.3 Push-Befehl:** expliziter Refspec `git push {remote} HEAD:refs/heads/{ziel}` statt
   `git push` ohne Optionen — bei `push.default=matching` gingen sonst alle Branches mit (`be177c0`)
3. **1.3 Sichtbarkeit:** ein lokaler Pfad als Ziel ist keine Veroeffentlichung (kein Stopp); geprueft
   wird nur die tatsaechliche Push-URL, mehrere Push-URLs → 24; Code 26 hat den Fall „Push-Ziel nicht
   ermittelbar" (`be177c0`)
4. **1.1/3.1 Schalter:** `--ohne-sichtbarkeit` (`3e3993b`; ohne ihn stoppte `commit-and-push` an
   jedem oeffentlichen Repo) und `--bestaetigt 20|21|24|25` (21/25: Review 2026-12-10 F4; 20: Review
   2026-12-11 F3, pusht mit `-u`; 24 nur fuer die umgeleitete Push-URL: Review 2026-12-11 F9,
   nur zusammen mit `--bestaetigt-ziel {host/pfad}` — gepusht wird nur an das gezeigte Ziel,
   Sicherheitspruefung 2026-12-11) — nur fuer den Handlauf, der Checkpoint setzt sie nie
5. **1.3 Kurzgrund bei Code 0:** `{alt}..{neu} ({n} Commits) → {remote}/{branch}` statt nur HEAD
   (Review 2026-12-11 F4, Spec: „Hash, Bereich und Ziel")
6. **2.3 Message:** beide Commits einzeilig per `-m` statt `-F {msgdatei}` — Claude Code sperrt
   Schreiben in den Git-Verwaltungsordner (Probelauf, Nachtrag 2026-12-09, Entscheidung des Menschen)
7. **1.2 Inhaltspruefung:** laeuft immer ueber alle Pfade, auch Red-Flag-Pfade; 13 hat Vorrang vor 10;
   NUL-Bytes werden vor dem Abgleich entfernt (UTF-16) (Review 2026-12-11 F1, F2)

---

**Erstellt mit:** `/dtb:impl-plan`
