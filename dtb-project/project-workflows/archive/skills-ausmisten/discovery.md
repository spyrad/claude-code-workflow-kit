# Discovery: Skills ausmisten
<!-- resume: done -->

**Erstellt:** 2027-01-01
**Idee-Referenz:** Inbox #181 — "Kette straffen, zweiter Durchgang (nach #177–#180): Freigabe und Ausmisten. (a) `dtb:idea` und `dtb:bug-report` freigeben, (b) zehn nie gelaufene Skills prüfen und archivieren oder bewusst behalten"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-01

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| skills/dtb-build-check/SKILL.md | entfernen |
| skills/dtb-repo-sync/SKILL.md | entfernen |
| skills/dtb-project-team/SKILL.md | entfernen |
| skills/dtb-pipeline-graph/SKILL.md | entfernen |
| skills/dtb-workflow-status/SKILL.md | entfernen |
| skills/dtb-idea/SKILL.md | Modellaufruf freigeben, Auslöser schärfen, Regel „nur auf Bitte des Menschen" |
| skills/dtb-bug-report/SKILL.md | Modellaufruf freigeben, Auslöser schärfen |
| skills/CLAUDE.md | Zwei-Becken-Regel, Read-only-Liste, Verweise auf entfernte Skills |
| skills/dtb-project-init/SKILL.md | `next`-Kante auf project-team, Hinweis auf pipeline-graph, Leser-Liste |
| skills/dtb-commit-and-push/SKILL.md | zwei Verweise auf repo-sync |
| skills/dtb-kit-sync/SKILL.md | Abgrenzungszeile zu repo-sync |
| skills/dtb-project-health/SKILL.md | Verweise auf build-check und workflow-status |
| skills/dtb-workflow-next/SKILL.md | „Not for"-Satz und Verweis auf workflow-status |
| skills/dtb-backlog-status/SKILL.md | „Not for"-Satz und Verweis auf workflow-status |
| skills/dtb-project-dashboard/SKILL.md | „Not for"-Satz, übernimmt Auslöser von workflow-status |
| skills/dtb-feature-discover/SKILL.md | Nennungen von workflow-status und pipeline-graph |
| skills/dtb-greenfield-prd/SKILL.md | Nennung von pipeline-graph |
| skills/dtb-meeting-dump/SKILL.md | veraltete Aussage zur Sperre von idea/open-question |
| dtb-project/project-rules/DERIVED_STATE_RULES.md | Leser-Listen und Statusmatrix ohne workflow-status |
| scripts/evals/faelle/ausloese-status/fall.yaml | Auslöse-Fall für workflow-status entfällt oder zielt auf den Nachfolger |
| CLAUDE.md | Skill-Liste, Verweis auf pipeline-graph, Leser-Liste, Beschreibung des Beckens |
| README.md | Skill-Tabelle |

---

## Anforderungen

### Scope
**Enthalten:**
- Zu jedem der 12 Skills steht eine Entscheidung mit Grund (Tabelle unten)
- `dtb:idea` und `dtb:bug-report` darf das Modell starten
- Die Auslöser-Phrasen beider Skills werden geprüft und geschärft
- Fünf Skills werden aus dem Kit entfernt: build-check, repo-sync, project-team, pipeline-graph, workflow-status
- Fünf Skills bleiben bewusst: project-health, meeting-dump, generate-rules, docs-extract, opportunity-map
- Alle Verweise auf entfernte Skills in Skills, Regeln, README und CLAUDE.md werden bereinigt
- Neue Liste `dtb-project/project-workflows/archive/skills-ausgemustert.md`: je entferntem Skill Datum, Grund, Ersatz und letzter Commit zum Zurückholen, nach dem Muster von `archive/lessons-ausgemustert.md`

**Entscheidung je Skill:**

| Skill | Entscheidung | Grund |
|-------|--------------|-------|
| idea | freigeben | notiert nur; 25 + 6 Starts bis Oktober, fast alle per Slash-Befehl (Messung 2026-10-30) |
| bug-report | freigeben | notiert nur; danach folgt ohnehin `debug-plan` als eigener Befehl |
| build-check | entfernen | startet nur die Befehle aus der Config; die sind in fast allen Projekten leer (workflow.config.yaml der Projekte), die Prüfung je Phase macht `implement` |
| repo-sync | entfernen | `git status` je Repo; `commit-and-push` prüft die Repos vor dem Push selbst (skills/dtb-commit-and-push/SKILL.md) |
| project-team | entfernen | schreibt TEAM.md, die kein anderer Skill liest; einzige TEAM.md stammt von 2026-03-13 |
| pipeline-graph | entfernen | 502 Zeilen mit festem Diagramm, das jede Skill-Änderung veralten lässt; letzter belegter Lauf 2026-09-11, Pfade dabei von Hand ergänzt (project-changelog/2026-09/2026-09-11.md) |
| workflow-status | entfernen | freigegeben und trotzdem kein Lauf; `project-dashboard` zeigt den Stand je Stufe und lief im Dezember 7-mal |
| project-health | behalten | lief doch: zweimal am 2026-11-06 (project-changelog/2026-11/2026-11-06.md); einzige Gesamtprüfung für Zielprojekte |
| meeting-dump | behalten | Gegenstück zu `meeting-agenda`, einziger Skill, der Antworten zurückschreibt (DERIVED_STATE_RULES §6.3) |
| generate-rules | behalten | Einmal-Skill je Projekt; einziger Erzeuger der Regeln, die `impl-review` prüft |
| docs-extract | behalten | Einmal-Skill; die `input/`-Ordner aus `project-init` sind für ihn da, ein Security-Eval hängt daran (scripts/evals/faelle/security-input/fall.yaml) |
| opportunity-map | behalten | Einmal-Skill, erster Schritt der behaltenen Greenfield-Kette (skills/dtb-greenfield-prd/SKILL.md) |

**Nicht enthalten:**
- greenfield-prd, greenfield-roadmap, migrate-change-folders (bleiben laut Idee)
- Freigabe von `workflow-resume` und `kit-sync` (Becken #222)
- Aufteilen großer Skills (#219)
- Weitere Skills, die erst in der neuen Messung ungenutzt sind, z.B. `feature-start`, `task`, `worker`

### Gewünschtes Verhalten
- Sagt der Mensch im Chat „notier die Idee …", speichert das Modell über `dtb:idea`, ohne dass er den Befehl tippt
- `dtb:idea` startet nur, wenn der Mensch selbst darum bittet, und übernimmt seine Aussage; eigene Funde des Modells gehen weiter über den Checkpoint ins Becken
- Die Zwei-Becken-Regel in `skills/CLAUDE.md` heißt dann „vom Menschen getippt oder ausdrücklich beauftragt" statt „trägt `disable-model-invocation: true`"
- Zu weite Auslöser fallen weg: „idea" allein bei `dtb:idea`, „das geht nicht" bei `dtb:bug-report`, sonst startet jede beiläufige Klage den Skill
- „wo steckt was", „Workflow Status" und „Pipeline" führen künftig zu `dtb:project-dashboard`
- Auf jedem Rechner meldet `dtb:kit-sync sync` die entfernten Skills als verwaist und fragt vor dem Löschen (skills/dtb-kit-sync/SKILL.md)

### Randfälle
- Modell startet `dtb:idea` in einem Worktree: der Guard bricht ab und gibt den Text als fertigen Befehl zurück (skills/dtb-idea/SKILL.md)
- Idee steht schon in der Inbox: die bestehende Duplikat-Frage gilt auch beim Modellaufruf (skills/dtb-idea/SKILL.md)
- Bug-Beschreibung zu knapp: `dtb:bug-report` fragt wie bisher nach (skills/dtb-bug-report/SKILL.md)
- Alte Logs und Archive nennen entfernte Skills: sie bleiben unverändert
- Jemand tippt nach dem Sync einen entfernten Befehl: er ist unbekannt; der Ersatz steht in `skills-ausgemustert.md`
- Zielprojekte mit älterer Regel-Datei: `kit-sync check` meldet dort den Unterschied, bis sie nachgezogen ist (skills/dtb-kit-sync/SKILL.md)

### Einschränkungen
- „Nie gelaufen" ist nur für die Messfenster belegt: privat 2026-09-13 bis 2026-10-30 und 2026-11-30 bis 2027-01-01, Arbeitsrechner nur Oktober-Messung
- Der Arbeitsrechner ist von hier aus nicht messbar
- Beschreibungen freigegebener Skills haben höchstens 350 Zeichen (scripts/lint-skills.py)
- `master` nimmt nur Pull Requests mit grünem Lint an (CLAUDE.md)

### Integrationspunkte
- `scripts/lint-skills.py` prüft Kanten und Anker; `scripts/evals/` prüft das Auslösen
- `dtb:kit-sync` verteilt die Änderung und räumt alte Kopien ab
- Unverändert: `dtb:workflow-checkpoint` und `dtb:idea-triage` nutzen den Duplikat-Check von `dtb:idea` weiter (scripts/lint-skills.py)

### Erfolgskriterien
- Zu jedem der 12 Skills steht eine Entscheidung mit Grund
- `python scripts/lint-skills.py` meldet 40 Skills, 0 Fehler, 0 Warnungen
- Außerhalb von Logs und Archiven nennt keine Datei des Kits mehr einen entfernten Skill als Befehl
- Ein natürlicher Satz löst `dtb:idea` bzw. `dtb:bug-report` aus, eine beiläufige Klage nicht; je ein Eval-Fall belegt es
- Die Selbsttests `python -m unittest discover -s scripts/tests` sind grün

---

## Abhängigkeiten

- 0 aktive Change-Ordner geprüft, kein Konflikt
- Überschneidung: Becken #69 (Freigabe der Erfassungs-Skills) ist mit diesem Change für `idea` und `bug-report` beantwortet; #222 bleibt eigenständig
- #219 (große Skills aufteilen) kommt laut Kit-Landkarte danach

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-discover`
