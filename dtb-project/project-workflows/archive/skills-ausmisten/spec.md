# Feature: Skills ausmisten

**Erstellt:** 2027-01-01
**Ziel:** Das Kit wird schlanker, und Ideen und Bugs lassen sich im Chat notieren, ohne einen Befehl zu tippen.
**Prioritaet:** Mittel (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Zehn Kit-Skills liefen in den Messungen nie oder kaum. Fünf davon werden entfernt, samt allen Verweisen; fünf bleiben bewusst, je mit Grund. Dazu darf das Modell `dtb:idea` und `dtb:bug-report` künftig selbst starten, `dtb:idea` nur auf Bitte des Menschen.

---

## Scope / Abgrenzung

### Enthalten
- Zu jedem der 12 Skills steht eine Entscheidung mit Grund (Tabelle unten)
- `dtb:idea` und `dtb:bug-report` darf das Modell starten
- Die Auslöser-Phrasen beider Skills werden geprüft und geschärft
- Fünf Skills werden aus dem Kit entfernt: build-check, repo-sync, project-team, pipeline-graph, workflow-status
- Fünf Skills bleiben bewusst: project-health, meeting-dump, generate-rules, docs-extract, opportunity-map
- Alle Verweise auf entfernte Skills in Skills, Regeln, README und CLAUDE.md werden bereinigt
- Neue Liste `dtb-project/project-workflows/archive/skills-ausgemustert.md`: je entferntem Skill Datum, Grund, Ersatz und letzter Commit zum Zurückholen, nach dem Muster von `archive/lessons-ausgemustert.md`

| Skill | Entscheidung | Grund |
|-------|--------------|-------|
| idea | freigeben | notiert nur; 25 + 6 Starts bis Oktober, fast alle per Slash-Befehl |
| bug-report | freigeben | notiert nur; danach folgt ohnehin `debug-plan` als eigener Befehl |
| build-check | entfernen | startet nur die Befehle aus der Config; die sind in fast allen Projekten leer, die Prüfung je Phase macht `implement` |
| repo-sync | entfernen | `git status` je Repo; `commit-and-push` prüft die Repos vor dem Push selbst |
| project-team | entfernen | schreibt TEAM.md, die kein anderer Skill liest; einzige TEAM.md stammt von 2026-03-13 |
| pipeline-graph | entfernen | 502 Zeilen mit festem Diagramm, das jede Skill-Änderung veralten lässt; letzter belegter Lauf 2026-09-11, Pfade dabei von Hand ergänzt |
| workflow-status | entfernen | freigegeben und trotzdem kein Lauf; `project-dashboard` zeigt den Stand je Stufe und lief im Dezember 7-mal |
| project-health | behalten | lief doch: zweimal am 2026-11-06; einzige Gesamtprüfung für Zielprojekte |
| meeting-dump | behalten | Gegenstück zu `meeting-agenda`, einziger Skill, der Antworten zurückschreibt |
| generate-rules | behalten | Einmal-Skill je Projekt; einziger Erzeuger der Regeln, die `impl-review` prüft |
| docs-extract | behalten | Einmal-Skill; die `input/`-Ordner aus `project-init` sind für ihn da, ein Security-Eval hängt daran |
| opportunity-map | behalten | Einmal-Skill, erster Schritt der behaltenen Greenfield-Kette |

### Nicht enthalten
- greenfield-prd, greenfield-roadmap, migrate-change-folders (bleiben laut Idee)
- Freigabe von `workflow-resume` und `kit-sync` (Becken #222)
- Aufteilen großer Skills (#219)
- Weitere Skills, die erst in der neuen Messung ungenutzt sind, z.B. `feature-start`, `task`, `worker`

### Geklaerte Anforderungen

**Verhalten**
- Sagt der Mensch im Chat „notier die Idee …", speichert das Modell über `dtb:idea`, ohne dass er den Befehl tippt
- `dtb:idea` startet nur, wenn der Mensch selbst darum bittet, und übernimmt seine Aussage; eigene Funde des Modells gehen weiter über den Checkpoint ins Becken
- `dtb:bug-report` startet ebenfalls nur, wenn der Mensch selbst darum bittet; selbst gefundene Bugs meldet das Modell im Chat und legt sie nicht an (entschieden im plan-review 2027-01-01)
- Die Zwei-Becken-Regel in `skills/CLAUDE.md` heißt dann „vom Menschen getippt oder ausdrücklich beauftragt" statt „trägt `disable-model-invocation: true`"
- Zu weite Auslöser fallen weg: „idea" allein bei `dtb:idea`, „das geht nicht" bei `dtb:bug-report`, sonst startet jede beiläufige Klage den Skill
- „wo steckt was", „Workflow Status" und „Pipeline" führen künftig zu `dtb:project-dashboard`
- Auf jedem Rechner meldet `dtb:kit-sync sync` die entfernten Skills als verwaist und fragt vor dem Löschen

**Randfälle**
- Modell startet `dtb:idea` in einem Worktree: der Guard bricht ab und gibt den Text als fertigen Befehl zurück
- Idee steht schon in der Inbox: die bestehende Duplikat-Frage gilt auch beim Modellaufruf
- Bug-Beschreibung zu knapp: `dtb:bug-report` fragt wie bisher nach
- Alte Logs und Archive nennen entfernte Skills: sie bleiben unverändert
- Jemand tippt nach dem Sync einen entfernten Befehl: er ist unbekannt; der Ersatz steht in `skills-ausgemustert.md`
- Zielprojekte mit älterer Regel-Datei: `kit-sync check` meldet dort den Unterschied, bis sie nachgezogen ist

**Einschränkungen**
- „Nie gelaufen" ist nur für die Messfenster belegt: privat 2026-09-13 bis 2026-10-30 und 2026-11-30 bis 2027-01-01, Arbeitsrechner nur Oktober-Messung
- Der Arbeitsrechner ist von hier aus nicht messbar
- Beschreibungen freigegebener Skills haben höchstens 350 Zeichen
- `master` nimmt nur Pull Requests mit grünem Lint an

**Integrationspunkte**
- `scripts/lint-skills.py` prüft Kanten und Anker; `scripts/evals/` prüft das Auslösen
- `dtb:kit-sync` verteilt die Änderung und räumt alte Kopien ab
- Unverändert: `dtb:workflow-checkpoint` und `dtb:idea-triage` nutzen den Duplikat-Check von `dtb:idea` weiter

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Ein entfernter Skill wird auf dem Arbeitsrechner doch gebraucht | Niedrig (Vorschlag) | Niedrig (Vorschlag) | `skills-ausgemustert.md` nennt den Commit zum Zurückholen |
| Ein Verweis auf einen entfernten Skill bleibt stehen | Mittel (Vorschlag) | Mittel (Vorschlag) | Suche über das ganze Repo außerhalb von Logs und Archiven |
| Das Modell startet `dtb:idea` oder `dtb:bug-report` ungebeten | Mittel (Vorschlag) | Mittel (Vorschlag) | geschärfte Auslöser, Regel „nur auf Bitte des Menschen", Eval-Fall für die beiläufige Klage |

---

## Dependencies

### Erforderlich vor Start
- Keine; 0 andere aktive Changes, kein Konflikt

### Überschneidungen
- Becken #69 (Freigabe der Erfassungs-Skills) ist mit diesem Change für `idea` und `bug-report` beantwortet; #222 bleibt eigenständig
- #219 (große Skills aufteilen) kommt laut Kit-Landkarte danach

### Referenz-Dokumente
- `features/skills-ausmisten/discovery.md` - freigegebene Discovery mit Fundstellen
- `../mega.dev/lessons/s01e02/s01e02-skill-measurements.md` - Messung vom Oktober 2026

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Zu jedem der 12 Skills steht eine Entscheidung mit Grund
- [ ] `python scripts/lint-skills.py` meldet 40 Skills, 0 Fehler, 0 Warnungen
- [ ] Außerhalb von Logs und Archiven nennt keine Datei des Kits mehr einen entfernten Skill als Befehl
- [ ] Ein natürlicher Satz löst `dtb:idea` bzw. `dtb:bug-report` aus, eine beiläufige Klage nicht; je ein Eval-Fall belegt es
- [ ] Die Selbsttests `python -m unittest discover -s scripts/tests` sind grün

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-plan`
