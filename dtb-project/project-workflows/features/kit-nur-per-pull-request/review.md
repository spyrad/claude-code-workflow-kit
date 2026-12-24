# Review-Snapshot: kit-nur-per-pull-request
Scope: Prüfprogramm, Tests, 6 Skills, Config, 2 CLAUDE.md, CI-Workflow · Geprueft bis: `18dd1c7` · Datum: 2026-12-24
Gesamt-Verdikt: REJECTED

Zweiter Lauf. Der erste (bis `721840b`, F1–F10, alle FIXED) steht in der Fassung von `18dd1c7`. Abweichung
dort: Der Fix zu F3 (zurückgenommene Vormerkung) meldet Code 46 statt des vorgeschlagenen 43.

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | PASS |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:932 — `pr --branch` lädt immer die aktuelle Branch-Spitze hoch. Committet der Tab nach der Abnahme weiter und ruft die Hauptsession nach 42, 43, 45 oder 47 „denselben Aufruf“ erneut auf, kommt der nicht abgenommene Commit bei Grün auf `master`; Code 0 gibt danach den Abbau frei. Code 27 schützt nur den direkten Push.
Fix: Schalter `--stand {sha}`, Pflicht bei `--branch`: Weicht die Branch-Spitze vom abgenommenen Commit ab, stoppt das Programm vor dem Hochladen mit neuem Code 48. `dtb:worker` übergibt die Kennung aus der Abnahme bei jedem Aufruf, nach einer Korrektur die neu bestätigte. Tests.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:872 — Eine zwischen zwei Aufrufen zurückgenommene Vormerkung wird still neu gesetzt: Der Stopp-Befehl erscheint erst am Ende eines Laufs (40/42), der nächste Lauf startet aber mit `gesehen = False`. Code 46 greift nur während des Wartens.
Fix: Gibt es schon einen offenen Pull Request ohne Vormerkung, vor dem Hochladen mit 46 stoppen; weiter nur mit `--bestaetigt 46` nach dem Ja. Skill-Zeilen zu 46 nachziehen. Tests.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:883 — Meldungen zum Stand der Vormerkung können falsch sein: 43 sagt „nicht vorgemerkt“ bzw. „kein Pull Request angelegt“, obwohl ein früherer Lauf vorgemerkt hat; 41 nennt den Stopp-Befehl nicht; 42 sagt „vorgemerkt“, wenn die Vormerkung vor der ersten Abfrage zurückgenommen wurde. Die Skill-Zeilen zu 43 sagen dann „alles nur lokal“.
Fix: Offenen Pull Request samt Vormerkung vor dem Hochladen lesen und durchreichen; 41 und 43 nennen den letzten bekannten Stand und den Stopp-Befehl; 42 nur, wenn die Vormerkung bestätigt gesehen wurde. Skill-Zeilen zu 43: „in diesem Aufruf nichts hochgeladen, ein früherer Lauf kann noch vorgemerkt sein“. Tests.
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:846 — Laufen zwei Prüfungen gleichen Namens und ist die früher gestartete rot, die spätere grün, meldet das Programm nur 42 „wartet noch“, ohne das Rot zu nennen. Betrifft Projekte, deren Prüfung bei Push und Pull Request läuft, nicht das Kit. Dass GitHub dann sperrt, ist eine Vermutung.
Fix: Auswahl so lassen, bei 42 überholte rote Läufe mit Link auf stderr nennen. Test.
Decision: FIXED

### F5 — Plan Adherence — [S:Mittel × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:945 — Leerer Arbeits-Branch, `master` zurück und offene Änderungen im Haupt-Checkout: Das Programm meldet 45 „uebernommen, lokal nicht nachgezogen“, obwohl nichts übernommen wurde (Rest des ersten F2). Kein falscher Abbau.
Fix: Bei einem Arbeits-Branch ohne übernommenen Pull Request sofort 30 melden, ohne Nachziehen; Test zum leeren Branch anpassen.
Decision: FIXED

### F6 — Plan Adherence — [S:Niedrig × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:979 — Code 46 hat eine dritte, nicht dokumentierte Ursache („uebernahm nicht diesen Stand“); 45 nach gescheitertem Nachziehen nennt entgegen der Kopf-Doku keinen Link.
Fix: Dritte Ursache in Kopf-Doku und beiden Tabellen ergänzen; bei 45 den Link anhängen.
Decision: FIXED

### F7 — Plan Adherence — [S:Niedrig × I:Mittel]
skills/dtb-commit-and-push/SKILL.md:262 — Bei 41 soll nur stderr gezeigt werden; „Merge laeuft noch, von Hand abbrechen“ steht aber im Kurzgrund und kann untergehen. Gleiches bei 45.
Fix: In beiden Skills bei 41 und 45 „Kurzgrund und stderr zeigen“.
Decision: FIXED

### F8 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-commit-and-push/SKILL.md:261, skills/dtb-worker/SKILL.md:663 — „Höhere Zahl als vor dem Neustart“: Die Zahl wird vorher nie gelesen.
Fix: Reihenfolge ausschreiben: `attempt` lesen, neu starten, erneut lesen.
Decision: FIXED

### F9 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-workflow-checkpoint/SKILL.md:942, skills/CLAUDE.md:472 — Zwei Texte kennen `dtb:worker` als Nutzer der Bestätigungs-Schalter nicht; in der Tabelle der Frage-Stellen fehlt er bei F40, F54 und F55.
Fix: `worker` an diesen Stellen und im Absatz „Restmenge“ ergänzen; Summen bleiben.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Niedrig]
scripts/tests/test_git_pruefung.py:456 — Für 43 und 44 bei `push --pull-request` fehlt ein Test.
Fix: je einen Fall ergänzen.
Decision: FIXED

4 weitere Findings unterhalb des Caps: fehlendes lokales `master` meldet Code 2 statt 44; eine einzige Abfrage ohne Vormerkung genügt für 46; rot zählen nur Pflicht-Prüfungen (Plan sagt „jede“); zwei Fehlertexte der Attrappe nicht in gh-probe.md belegt. Bekannt aus dem ersten Lauf: „Save“-Absatz in `CLAUDE.md` gekürzt.
