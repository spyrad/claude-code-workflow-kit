# Review-Snapshot: checkpoint-auto-commit
Scope: git-pruefung.py, commit-and-push/SKILL.md, workflow-checkpoint/SKILL.md, kit-sync/SKILL.md, project-init/SKILL.md, workflow.config.yaml, skills/CLAUDE.md, CLAUDE.md, checkpoint-phasen.py, Probe-Werkzeuge (15 Dateien, 5 Commits) · Geprueft bis: `033a7be` · Datum: 2026-12-10
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | FAIL |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | FAIL |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:281 — Inhaltspruefung fail-open: Exit-Code von `git diff … HEAD -- pfad` ungeprueft (git-Fehler = 0 Zeilen = kein Treffer); ohne `--no-textconv` wird umgewandelter Text statt der committeten Bytes geprueft.
Fix: `--no-textconv` ergaenzen; bei `returncode != 0` `NichtLesbar` ausloesen (zaehlt als Treffer); Probe-Fall.
Decision: FIXED

### F2 — Plan Adherence — [S:Hoch × I:Hoch]
skills/dtb-workflow-checkpoint/SKILL.md:861, skills/dtb-commit-and-push/SKILL.md:46 — Pruefprogramm wird zuerst unter `skills/` im Projekt gesucht, dann installiert (Plan 2.3: umgekehrt). Eine Datei an diesem Pfad im Zielprojekt ersetzt das Gate; der Checkpoint ruft sie ohne Rueckfrage.
Fix: in beiden Skills zuerst `$HOME/.claude/skills/…`, Projekt-Kopie nur als Rueckfall.
Decision: FIXED

### F3 — Architecture — [S:Hoch × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:378 — `--ohne-sichtbarkeit` stoppt bei jeder URL-Umschreibung, auch bei der verbreiteten `url."git@github.com:".insteadOf https://github.com/` — commit-and-push kann dort nicht mehr pushen (brechend).
Fix A (Empfehlung, gewaehlt): nur stoppen, wenn Host oder `owner/repo` wechselt. Fix B: mit Schalter nicht stoppen, tatsaechliche Push-URL anzeigen; 24 nur bei mehreren Push-URLs.
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-commit-and-push/SKILL.md:212/216 — Nach `ja` auf Code 21/25 nacktes `git push`: spaetere Pruefungen (Deploy-Frage, Umleitung, mehrere Push-URLs) und expliziter Refspec entfallen.
Fix: Programm-Schalter `--bestaetigt {code}` (ueberspringt nur den bestaetigten Stopp); Skill ruft erneut `push`.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:486 — Nur `Stopp` abgefangen; andere Ausnahmen enden mit Traceback/Exit 1 ohne `CODE`-Zeile (z.B. `--pfad` auf anderem Laufwerk).
Fix: in `main` `except Exception` → `melde(2, "Aufruffehler", …)`.
Decision: FIXED

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:861 (+ commit-and-push) — `command -v python || python3` kann Python 2 oder den Windows-Store-Stub finden: weder `PYTHON-FEHLT` noch ein Code.
Fix: zuerst `python3`, dann `python`, je mit Versionsprobe ≥ 3.7.
Decision: FIXED

### F7 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:628 — Fremd-Liste aus `git status --short` (Umlaute escaped, Leerzeichen gequotet, untracked Ordner zusammengefasst); das Programm loest dasselbe mit `-z`.
Fix: `git -C {root} -c core.quotepath=off status --porcelain=v1 --untracked-files=all`.
Decision: FIXED

### F8 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:198 — Sonderzustaende ohne `REVERT_HEAD` und `sequencer/`.
Fix: beide ergaenzen; Kurzgrund Code 11 in beiden Skills mitziehen.
Decision: FIXED

### F9 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:160 — Push-Timeout unter Windows nicht hart; ein Credential-Manager-Dialog kann den Checkpoint haengen lassen.
Fix: `GCM_INTERACTIVE=never`; `GIT_SSH_COMMAND="ssh -o BatchMode=yes"` nur wenn nicht gesetzt.
Decision: FIXED

### F10 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:443 — Code 30 (nichts zu pushen) erst nach Deploy (25) und Sichtbarkeit: mit `auto_push` + `deploy_on_push` endet jeder Checkpoint mit ⚠; jeder Push zahlt den gh-Aufruf.
Fix: Code 30 direkt hinter die Tracking-Pruefung ziehen.
Decision: FIXED
