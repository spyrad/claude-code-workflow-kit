# Discovery: Große Skills aufteilen
<!-- resume: done -->

**Erstellt:** 2027-01-01
**Idee-Referenz:** Inbox #219 — "Große Kit-Skills nach dem Muster der Rook-Skills aufteilen (kurzer Einstieg + Skripte + Teil-Skills + Vorlagen)"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-01

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-workflow-checkpoint/SKILL.md` | wird zum kurzen Einstieg, Abschnitte wandern in Teil-Dateien daneben |
| `skills/dtb-commit-and-push/git-pruefung.py` | neuer Unterbefehl für die Trennung eigener und fremder Dateien |
| `skills/dtb-commit-and-push/SKILL.md` | Kopplungs-Hinweis auf die Nutzer des Programms |
| `skills/dtb-kit-sync/SKILL.md` | Verteil-Muster für Teil-Dateien (Klassen-Tabelle, check Schritte 3 und 5) |
| `skills/dtb-worker/abschluss.py` | `KLASSE_A`, wörtliche Kopie der Verteil-Muster |
| `skills/dtb-worker/SKILL.md` | Pane-Auftrag und Verifikation lesen `### Hand-off-Block` aus der installierten Checkpoint-Datei |
| `skills/dtb-pane-start/SKILL.md` | Verweis auf `### Hand-off-Block` |
| `skills/dtb-workflow-resume/SKILL.md` | Verweis auf `### Uebergabe-Notiz` |
| `skills/dtb-project-health/SKILL.md` | Check 8 zählt auf, was der Lint abdeckt |
| `skills/CLAUDE.md` | Aufbau-Regel für Teil-Dateien, Verteilung, Verweise auf den Checkpoint |
| `scripts/lint-skills.py` | Teil-Dateien mitprüfen |
| `scripts/evals/abschottung.py` | Teil-Dateien in den Eval-Lauf kopieren |
| `scripts/evals/README.md` | neue Fälle, Zahl der Aufrufe |
| `scripts/evals/faelle/checkpoint-becken/fall.yaml` | vorhandener Checkpoint-Fall, Vorbild der neuen Fälle |
| `scripts/tests/test_lint_skills.py` | Selbsttests der Lint-Erweiterung |
| `scripts/tests/test_git_pruefung.py` | Selbsttests des neuen Unterbefehls |
| `scripts/tests/test_evals.py` | Selbsttest: Teil-Dateien kommen im Lauf an |
| `scripts/tests/test_abschluss.py` | Selbsttest der erweiterten Muster |
| `CLAUDE.md` | Satz zum Verteil-Modell |
| `README.md` | Aufbau eines Skills, falls dort beschrieben |

---

## Anforderungen

### Scope
**Enthalten:**
- `dtb:workflow-checkpoint` wird aufgeteilt: kurzer Einstieg mit Ablauf und Verweisen, dazu Teil-Dateien, die nur bei Bedarf gelesen werden. Er ist mit 1139 Zeilen und 74579 B der größte Skill (skills/dtb-workflow-checkpoint/SKILL.md)
- Eigene Teil-Dateien bekommen die Abschnitte, die nicht jeder Lauf braucht: Worktree-Seite mit „Wechsel"/„Ende" samt Hand-off- und Notiz-Format (rund 14,5 KB), Empfang eines Hand-offs (2,9 KB), Dashboard (2,9 KB), Abbau (3,5 KB)
- Die Trennung eigener und fremder Dateien übernimmt Code mit Selbsttest statt einer Anleitung in Prosa, heute 54 Zeilen einschließlich Auflösen von Sonderzeichen in Pfaden (skills/dtb-workflow-checkpoint/SKILL.md, Schritt 1)
- Der Code wird ein Unterbefehl von `git-pruefung.py`, das Git-Pfade schon sicher einliest (skills/dtb-commit-and-push/git-pruefung.py, `geaenderte_pfade`)
- Regeln bleiben erhalten; Messwerte, Datumsangaben und Vorgeschichte im Laufzeit-Text werden auf einen Halbsatz Grund gekürzt
- `dtb:kit-sync` verteilt Markdown-Teile eines Skills mit: Muster `skills/dtb-*/*.md` statt nur `SKILL.md`; die Kopie der Muster in `abschluss.py` zieht mit (skills/dtb-kit-sync/SKILL.md, skills/dtb-worker/abschluss.py)
- Eval-Läufe und Lint kennen Teil-Dateien (scripts/evals/abschottung.py, scripts/lint-skills.py)
- Drei neue Eval-Fälle für den Checkpoint: normaler Lauf im Haupt-Checkout, „Wechsel" im Worktree, „Ende" im Worktree
- Eine kurze Autoren-Regel in `skills/CLAUDE.md`, wie ein Skill aufgeteilt wird, als Muster für die nächsten Skills

**Nicht enthalten:**
- Die übrigen großen Skills (`idea-triage` 871 Zeilen, `worker` 822, `implement` 808, `plan-review` 793, `impl-review` 750): je ein eigener Change nach diesem Muster
- Neues oder geändertes Verhalten des Checkpoints, auch keine gestrichenen oder neuen Rückfragen
- Weitere Skripte für den Checkpoint: Status-Ableitung, Gültigkeit der Abnahme, Nummern-Spalte in `BACKLOG.md`
- Der Block „In Worktrees" als gemeinsame Vorlage: Seit #235 prüft der Lint, dass die drei Kopien gleich bleiben (scripts/lint-skills.py, `BLOCKS`)
- Aufteilung von `skills/CLAUDE.md` (#234)
- Abnahme-Frage nur bei frisch fertigen Items (Becken #186)

### Gewuenschtes Verhalten
- Der Aufruf bleibt `/dtb:workflow-checkpoint`; Ausgaben, Rückfragen, geschriebene Dateien und Commits sind dieselben wie vorher
- Der Einstieg enthält Worktree-Guard, Reihenfolge der Schritte und je Teil-Datei die Bedingung, wann sie gelesen wird
- Der Guard-Block bleibt in `SKILL.md`, weil der Lint ihn dort wortgleich verlangt (scripts/lint-skills.py, `GUARD_SKILLS`)
- Schritt-Nummern (0, 1, 4b, 5b, 5c, 6) und die Überschriften `### Hand-off-Block` und `### Uebergabe-Notiz` bleiben, weil andere Skills sie nennen (skills/dtb-worker/SKILL.md, skills/dtb-workflow-resume/SKILL.md)
- Wer das Hand-off-Format liest, bekommt den neuen Pfad; der Pane-Auftrag des Workers nennt heute die installierte `SKILL.md` (skills/dtb-worker/SKILL.md)
- Teil-Dateien liegen flach neben `SKILL.md`, ohne Unterordner und ohne Frontmatter
- Der Lint meldet einen Verweis auf eine fehlende Teil-Datei und eine Teil-Datei ohne Verweis als FEHLER
- Die Prüfungen des Lints auf Bash-Blöcke und Anker gelten für Einstieg und Teil-Dateien zusammen

### Randfaelle
- Teil-Datei fehlt auf dem Rechner → der Checkpoint hält vor dem ersten Schreiben an und nennt `/dtb:kit-sync sync`; er arbeitet nie mit halber Anleitung weiter
- Erste Verteilung: Das installierte alte `kit-sync` kennt Teil-Dateien noch nicht und kopiert nur den neuen Einstieg. Erst ein zweiter Lauf holt die Teile; dazwischen gilt die Meldung oben (skills/dtb-kit-sync/SKILL.md, Klassen-Tabelle)
- Teil-Datei im Repo gelöscht oder umbenannt → `kit-sync` meldet die alte Kopie als verwaist, wie heute bei Skripten (skills/dtb-kit-sync/SKILL.md, check Schritt 5)
- Python oder Programm fehlt → kein Commit, `⚠ Pruefprogramm fehlt`, Log und Status werden trotzdem geschrieben, wie heute (skills/dtb-workflow-checkpoint/SKILL.md, Schritt 5b)
- Installiertes `git-pruefung.py` ist älter und kennt den Unterbefehl nicht → wie „Programm fehlt", kein Commit
- Die Übergabe-Notiz bleibt bei ihren Bash-Blöcken und braucht kein Python, sonst ginge ohne Python der Sitzungsstand verloren
- Pfade mit Umlauten, Leerzeichen, Umbenennungen und Repos in Unterordnern werden wie heute zugeordnet; dafür gibt es je einen Selbsttest
- Fällt ein Eval-Fall nach dem Umbau schlechter aus als vorher → nachbessern, sonst keine Übernahme (../mega.dev/lessons/kit-landkarte.md, Etappe 3)

### Einschraenkungen
- Umbau einzeln je Skill, abgesichert durch die Evals (../mega.dev/lessons/kit-landkarte.md)
- Das Kit kommt nur per Pull Request mit grünem `lint` auf `master` (CLAUDE.md)
- Installierte Skills sehen `skills/CLAUDE.md` nicht; was zur Laufzeit gilt, steht im Skill oder seinen Teil-Dateien (skills/CLAUDE.md)
- Jeder Bash-Block bleibt für sich lauffähig (skills/CLAUDE.md)
- Für jede gestrichene Aussage wird belegt, wo sie weiter steht oder warum sie entfällt (INBOX #234, Vorgehen aus #216)
- Eval-Läufe kosten Nutzung des Abos und laufen von Hand, nie in der CI (scripts/evals/README.md)
- Messung vorher und nachher mit demselben Modell und denselben Fällen; der alte Stand läuft über `--kit` (scripts/evals/README.md)

### Integrationspunkte
- `dtb:kit-sync` verteilt, `dtb:worker` nennt Klasse-A-Dateien nach einer Übernahme
- `dtb:worker`, `dtb:pane-start` und `dtb:workflow-resume` verweisen auf die Formate des Checkpoints
- `dtb:no-loss-check`, `dtb:lesson`, `dtb:idea`, `dtb:idea-triage` und `dtb:project-dashboard` werden vom Checkpoint gelesen; ihre Anker bleiben unverändert (scripts/lint-skills.py, `ANCHORS`)
- `abschluss.py` liest die Übergabe-Notiz; Dateiname und Überschriften bleiben (skills/dtb-worker/abschluss.py)

### Erfolgskriterien
- Ein normaler Lauf im Haupt-Checkout ohne Hand-off liest höchstens 45.000 B Checkpoint-Text statt 74.579 B, ein Lauf im Worktree höchstens 20.000 B
- `SKILL.md` des Checkpoints hat höchstens 150 Zeilen
- `checkpoint-becken` und die drei neuen Fälle bestehen nach dem Umbau mindestens so oft wie vorher, je drei Läufe
- `python scripts/lint-skills.py` meldet 0 FEHLER und 0 WARNUNGEN, `python -m unittest discover -s scripts/tests` ist grün
- Nach der Verteilung liegen alle Teil-Dateien unter `~/.claude/skills/dtb-workflow-checkpoint/`, und `/dtb:kit-sync check` meldet sie als synchron
- Ein echter Checkpoint im Haupt-Checkout und ein „Ende" im Worktree laufen mit der installierten Fassung durch

---

## Abhaengigkeiten

- Keine: 0 aktive Features im Repo (`features/` existiert auf diesem Branch nicht)
- Berührung ohne Konflikt: #234 (`skills/CLAUDE.md` aufteilen) fasst dieselbe Autoren-Anleitung an und sollte danach laufen

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-discover`
