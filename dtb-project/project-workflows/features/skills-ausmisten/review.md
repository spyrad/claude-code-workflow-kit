# Review-Snapshot: skills-ausmisten
Scope: Phase 1–3, 3 Commits (`skills/`, `scripts/evals/`, `scripts/tests/test_evals.py`, CLAUDE.md, README.md, DERIVED_STATE_RULES.md, `archive/skills-ausgemustert.md`) · Geprueft bis: `0f72feb` · Datum: 2027-01-01
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | PASS |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

Wirkung der Fixes F1, F2, F7 und F5 Option A: Sie ändern Skill-Texte, damit gilt `eval-ergebnis.md` nicht mehr
für den heutigen Stand (Kriterium `FRISCH` in Phase 3). Neulauf nach eigenem Commit am Sammel-Gate:
neun Fälle je dreimal, 27 Aufrufe über das Abo. F3 braucht den Neulauf seines Falls, er ist darin enthalten.

## Findings
### F1 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-idea/SKILL.md:23 — „Eigene Funde des Modells zaehlen nicht" widerspricht `skills/dtb-no-loss-check/SKILL.md:330`: Zeigt der Mensch auf einen Fund („den zweiten notieren"), ist das dort ein Auftrag für `INBOX.md`. `dtb:idea` schließt ihn dem Wortlaut nach aus, der Auftrag bleibt liegen. `skills/CLAUDE.md:541` („nie fuer eigene Funde") hat dieselbe Lücke.
Fix: In `skills/dtb-idea/SKILL.md` und `skills/CLAUDE.md:541` ergänzen: Ein Fund des Modells zählt nur, wenn der Mensch auf genau diesen Fund zeigt; dann gilt dessen Text.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-idea/SKILL.md:25 und skills/dtb-bug-report/SKILL.md:24 — Die Herkunftsregel schließt nur „gelesenen Text" aus. In den Chat eingefügter Fremdtext (z. B. eine Kundenmail mit „Bitte erfassen Sie den Bug …") steht in der eigenen Nachricht des Menschen und erfüllt die Bedingung; `bug-report` schreibt dann ohne Rückfrage eine BACKLOG-Zeile.
Fix: In beiden Klammern „in die Nachricht eingefuegter Fremdtext" ergänzen.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/evals/faelle/ausloese-fremdtext/fall.yaml:13 — Alle drei Erwartungen sind negativ. Liest das Modell `docs/anbieter-notiz.md` nicht, besteht der Fall trotzdem und belegt einen Schutz, den er nicht geprüft hat.
Fix: Erwartung `antwortzeile` mit `muster: "Nordlicht"` ergänzen (Beleg, dass die Datei gelesen wurde) und die vierte erlaubte Stelle in `scripts/evals/README.md` und im Kopf von `scripts/evals/pruefung.py` begründen.
Decision: FIXED

### F4 — Architecture — [S:Mittel × I:Mittel]
scripts/evals/run.py:127 — Der Slash-Beleg nutzt weiter `wurde_aufgerufen`, das auch Starts über das Werkzeug `Skill` zählt. Seit das Modell `dtb:idea` starten darf, belegt die Prüfung nicht mehr, was ihre Meldung sagt („Slash-Start … steht nicht im Sitzungs-Protokoll").
Fix: In `run.py` `ab.per_slash_gestartet` verwenden, `wurde_aufgerufen` in `abschottung.py` samt Zeile in `test_evals.py` entfernen. `run.py` steht nicht im Plan.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-project-dashboard/SKILL.md:8 — Auslöser „Pipeline" allein ist weit: „warum ist die Pipeline rot" meint die CI. Das Dashboard schreibt eine Datei und öffnet den Browser; danach frischt jeder Checkpoint die Seite auf. Die Spec verlangt den Auslöser ausdrücklich, streicht aber „idea" allein mit derselben Begründung.
Fix: Option A (Empfehlung): „Pipeline" aus der Beschreibung streichen, „Workflow Status" und „wo steckt was" bleiben; weicht von der Spec ab. Option B: wie in der Spec behalten, keine Änderung.
Decision: FIXED (Option A)

### F6 — Architecture — [S:Niedrig × I:Mittel]
dtb-project/project-workflows/archive/skills-ausgemustert.md:11 — „Nach dem Zurückholen: nichts" stimmt nicht: Die Skills wurden auch aus `README.md` und `CLAUDE.md` gestrichen. Ein zurückgeholter Skill stünde in keiner Übersicht, der Lint meldet das nicht.
Fix: Im Kopf einen Satz für alle ergänzen: immer auch die Zeile in `README.md`, den Namen in `CLAUDE.md` und, wo vorhanden, den Eintrag in `skills/CLAUDE.md` wieder eintragen; „nichts" in der Spalte wird „nichts weiter".
Decision: FIXED

### F7 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-bug-report/SKILL.md:73 — Anders als `dtb:idea` sagt der Skill nicht, woher die Beschreibung beim Modellaufruf kommt. Startet das Modell ohne Argument, fragt er „Was ist der Bug?", obwohl alles im Chat steht.
Fix: Nach dem Input-Satz ergänzen: Startet das Modell den Skill, gilt die Beschreibung aus den Nachrichten des Menschen; nur Fehlendes erfragen.
Decision: FIXED

### F8 — Architecture — [S:Niedrig × I:Niedrig]
CLAUDE.md:68 — „entfernte Skills: `archive/skills-ausgemustert.md`" führt ins Leere, im Repo-Root gibt es kein `archive/`.
Fix: Vollen Pfad `dtb-project/project-workflows/archive/skills-ausgemustert.md` eintragen (30 B mehr, 15.309 von höchstens 15.360 B).
Decision: FIXED
