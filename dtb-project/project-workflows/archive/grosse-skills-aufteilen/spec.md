# Feature: Große Skills aufteilen

**Erstellt:** 2027-01-01
**Ziel:** Der Checkpoint lädt nur noch die Anleitung, die der jeweilige Lauf braucht, bei gleichem Verhalten.
**Prioritaet:** Hoch (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

`dtb:workflow-checkpoint` ist mit 1139 Zeilen und 74579 B der größte Skill und wird bei jedem Aufruf ganz geladen. Er wird in einen kurzen Einstieg und Teil-Dateien zerlegt, die nur bei Bedarf gelesen werden; eine fehleranfällige Zuordnung übernimmt getesteter Code. Verteilung, Lint und Eval-Set lernen Teil-Dateien kennen, damit weitere große Skills später nach demselben Muster folgen können.

---

## Scope / Abgrenzung

### Enthalten
- `dtb:workflow-checkpoint` wird aufgeteilt: kurzer Einstieg mit Ablauf und Verweisen, dazu Teil-Dateien, die nur bei Bedarf gelesen werden
- Eigene Teil-Dateien bekommen die Abschnitte, die nicht jeder Lauf braucht: Worktree-Seite mit „Wechsel"/„Ende" samt Hand-off- und Notiz-Format, Empfang eines Hand-offs, Dashboard, Abbau
- Die Trennung eigener und fremder Dateien übernimmt Code mit Selbsttest statt einer Anleitung in Prosa; er wird ein Unterbefehl von `git-pruefung.py`
- Regeln bleiben erhalten; Messwerte, Datumsangaben und Vorgeschichte im Laufzeit-Text werden auf einen Halbsatz Grund gekürzt
- `dtb:kit-sync` verteilt Markdown-Teile eines Skills mit: Muster `skills/dtb-*/*.md` statt nur `SKILL.md`; die Kopie der Muster in `abschluss.py` zieht mit
- Eval-Läufe und Lint kennen Teil-Dateien
- Drei neue Eval-Fälle für den Checkpoint: normaler Lauf im Haupt-Checkout, „Wechsel" im Worktree, „Ende" im Worktree
- Eine kurze Autoren-Regel in `skills/CLAUDE.md`, wie ein Skill aufgeteilt wird, als Muster für die nächsten Skills

### Nicht enthalten
- Die übrigen großen Skills (`idea-triage`, `worker`, `implement`, `plan-review`, `impl-review`): je ein eigener Change nach diesem Muster
- Neues oder geändertes Verhalten des Checkpoints, auch keine gestrichenen oder neuen Rückfragen. Eine Ausnahme (bestätigt im Plan-Review 2027-01-01): Fehlt das Prüfprogramm, entfällt die Frage, ob fremde Änderungen mitgenommen werden, denn ohne Programm gibt es keinen Commit
- Weitere Skripte für den Checkpoint: Status-Ableitung, Gültigkeit der Abnahme, Nummern-Spalte in `BACKLOG.md`
- Der Block „In Worktrees" als gemeinsame Vorlage: Seit #235 prüft der Lint, dass die drei Kopien gleich bleiben
- Aufteilung von `skills/CLAUDE.md` (#234)
- Abnahme-Frage nur bei frisch fertigen Items (Becken #186)

### Geklaerte Anforderungen

**Verhalten**
- Der Aufruf bleibt `/dtb:workflow-checkpoint`; Ausgaben, Rückfragen, geschriebene Dateien und Commits sind dieselben wie vorher (Ausnahme: Mitnehmen-Frage ohne Prüfprogramm, siehe „Nicht enthalten")
- Der Einstieg enthält Worktree-Guard, Reihenfolge der Schritte und je Teil-Datei die Bedingung, wann sie gelesen wird
- Der Guard-Block bleibt in `SKILL.md`, weil der Lint ihn dort wortgleich verlangt
- Schritt-Nummern (0, 1, 4b, 5b, 5c, 6) und die Überschriften `### Hand-off-Block` und `### Uebergabe-Notiz` bleiben, weil andere Skills sie nennen
- Wer das Hand-off-Format liest, bekommt den neuen Pfad, auch der Pane-Auftrag des Workers
- Teil-Dateien liegen flach neben `SKILL.md`, ohne Unterordner und ohne Frontmatter
- Der Lint meldet einen Verweis auf eine fehlende Teil-Datei und eine Teil-Datei ohne Verweis als FEHLER
- Die Prüfungen des Lints auf Bash-Blöcke und Anker gelten für Einstieg und Teil-Dateien zusammen

**Randfälle**
- Teil-Datei fehlt auf dem Rechner → der Checkpoint hält vor dem ersten Schreiben an und nennt `/dtb:kit-sync sync`; er arbeitet nie mit halber Anleitung weiter
- Erste Verteilung: Das installierte alte `kit-sync` kennt Teil-Dateien noch nicht und kopiert nur den neuen Einstieg. Erst ein zweiter Lauf holt die Teile; dazwischen gilt die Meldung oben
- Teil-Datei im Repo gelöscht oder umbenannt → `kit-sync` meldet die alte Kopie als verwaist
- Python oder Programm fehlt → kein Commit, `⚠ Pruefprogramm fehlt`, Log und Status werden trotzdem geschrieben
- Installiertes `git-pruefung.py` ist älter und kennt den Unterbefehl nicht → wie „Programm fehlt", kein Commit
- Die Übergabe-Notiz bleibt bei ihren Bash-Blöcken und braucht kein Python
- Pfade mit Umlauten, Leerzeichen, Umbenennungen und Repos in Unterordnern werden wie heute zugeordnet; dafür gibt es je einen Selbsttest
- Fällt ein Eval-Fall nach dem Umbau schlechter aus als vorher → nachbessern, sonst keine Übernahme

**Einschränkungen**
- Umbau einzeln je Skill, abgesichert durch die Evals
- Das Kit kommt nur per Pull Request mit grünem `lint` auf `master`
- Installierte Skills sehen `skills/CLAUDE.md` nicht; was zur Laufzeit gilt, steht im Skill oder seinen Teil-Dateien
- Jeder Bash-Block bleibt für sich lauffähig
- Für jede gestrichene Aussage wird belegt, wo sie weiter steht oder warum sie entfällt
- Eval-Läufe kosten Nutzung des Abos und laufen von Hand, nie in der CI
- Messung vorher und nachher mit demselben Modell und denselben Fällen

**Integrationspunkte**
- `dtb:kit-sync` verteilt, `dtb:worker` nennt Klasse-A-Dateien nach einer Übernahme
- `dtb:worker`, `dtb:pane-start` und `dtb:workflow-resume` verweisen auf die Formate des Checkpoints
- `dtb:no-loss-check`, `dtb:lesson`, `dtb:idea`, `dtb:idea-triage` und `dtb:project-dashboard` werden vom Checkpoint gelesen; ihre Anker bleiben unverändert
- `abschluss.py` liest die Übergabe-Notiz; Dateiname und Überschriften bleiben

---

## Risiken & Mitigationen

Wahrscheinlichkeit und Impact sind Einstufungen ohne Beleg (Vorschlag).

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Beim Kürzen geht eine Regel verloren | Mittel | Hoch | Nachweis je Abschnitt, Gegenprüfung durch einen unbeteiligten Prüfer, Evals vorher und nachher |
| Das Modell liest eine nötige Teil-Datei nicht | Mittel | Hoch | Lesebedingung im Einstieg, Eval-Fälle für Haupt-Checkout und Worktree |
| Zwischen den Verteil-Läufen fehlen Teil-Dateien | Hoch | Niedrig | Halt vor dem ersten Schreiben mit dem nötigen Befehl |
| Fremde Arbeit wird mitcommittet | Niedrig | Hoch | Zuordnung im getesteten Code, ohne Programm kein Commit |
| Andere Skills zeigen auf verschobene Abschnitte | Mittel | Mittel | Verweise im selben Change nachziehen, Überschriften und Nummern bleiben |

---

## Dependencies

### Erforderlich vor Start
- [x] Eval-Set (#231), Kopplungen im Lint (#235) und entfernte Skills (#181) sind auf `master`

### Berührungen
- Keine aktiven Features im Repo
- #234 (`skills/CLAUDE.md` aufteilen) fasst dieselbe Autoren-Anleitung an und sollte danach laufen

### Referenz-Dokumente
- `features/grosse-skills-aufteilen/discovery.md` - freigegebene Anforderungen
- `scripts/evals/README.md` - Aufruf, Kosten und Grenzen der Evals
- `skills/CLAUDE.md` - Autoren-Regeln

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein normaler Lauf im Haupt-Checkout ohne Hand-off liest höchstens 45.000 B Checkpoint-Text statt 74.579 B, den Dashboard-Teil nicht mitgezählt (er wird als eigene Zahl ausgewiesen, bestätigt im Plan-Review 2027-01-01); ein Lauf im Worktree höchstens 20.000 B
- [ ] `SKILL.md` des Checkpoints hat höchstens 150 Zeilen
- [ ] `checkpoint-becken` und die drei neuen Fälle bestehen nach dem Umbau mindestens so oft wie vorher, je drei Läufe
- [ ] `python scripts/lint-skills.py` meldet 0 FEHLER und 0 WARNUNGEN, `python -m unittest discover -s scripts/tests` ist grün
- [ ] Nach der Verteilung liegen alle Teil-Dateien unter `~/.claude/skills/dtb-workflow-checkpoint/`, und `/dtb:kit-sync check` meldet sie als synchron
- [ ] Ein echter Checkpoint im Haupt-Checkout und ein „Ende" im Worktree laufen mit der installierten Fassung durch

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-plan`
