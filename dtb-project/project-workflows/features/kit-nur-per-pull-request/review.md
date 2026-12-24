# Review-Snapshot: kit-nur-per-pull-request
Scope: 14 Dateien aus 2 Commits (git-pruefung.py, Tests, lint-skills.yml, sechs Skills, zwei CLAUDE.md, Config, gh-probe.md) · Geprueft bis: `721840b` · Datum: 2026-12-24
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-commit-and-push/SKILL.md:217 — „Ein Arbeits-Branch wird nie zur Uebernahme vorgemerkt" stimmt nach `pr --branch` mit Code 40 oder 42 nicht: Die Vormerkung bleibt aktiv. Ruft der Tab danach `/dtb:commit-and-push` auf, landet auch nicht abgenommene Arbeit im vorgemerkten Pull Request und kommt bei Gruen auf `master`.
Fix: `push` bekommt den Schalter `--pull-request` (gesetzt bei `pull_request: true`): Ist ein offener Pull Request dieses Branches vorgemerkt, Stopp mit neuem Code 27, nichts hochladen; Verweis auf den Abschluss in `dtb:worker`. GitHub nicht erreichbar → 43. Zeile zu 40/42 in `dtb:worker` nennt die aktive Vormerkung und den Stopp-Befehl. Tests dazu.
Decision: FIXED

### F2 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:875 — `pr --branch` meldet Code 0 („uebernommen") auch fuer einen Branch ohne eigene Commits, wenn seine Spitze ein inzwischen hochgeladener Notizen-Commit ist oder nur `master` nachzuziehen war. `dtb:worker` liest 0 als Freigabe fuer den Abbau von Tab und Worktree.
Fix: Bei einem Arbeits-Branch nur dann 0, wenn GitHub einen uebernommenen Pull Request dieses Branches mit genau diesem Stand kennt; sonst nachziehen und 30 melden. Beide Faelle als Test.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:828 — Nimmt der Mensch die Vormerkung waehrend des Wartens zurueck, setzt das Programm sie bei der naechsten Abfrage von selbst wieder. Das hebelt den Stopp-Befehl aus, den es selbst ausgibt.
Fix: Je Aufruf nur einmal erfolgreich vormerken; ist die Vormerkung danach weg, mit Code 43 und Grund „Vormerkung zurueckgenommen" enden. Test dazu.
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:725 — `commits()` macht aus einem gescheiterten `git rev-list` eine leere Liste. Dann greift der Stopp 47 nicht, und der Branch wird samt noch nicht freigegebener Notizen hochgeladen.
Fix: Exit ≠ 0 → Stopp mit Code 2. Test dazu.
Decision: FIXED

### F5 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/SKILL.md:260 und skills/dtb-worker/SKILL.md:666 — Zu Code 43 steht „alles bleibt lokal" bzw. „der Branch bleibt lokal". Das Programm meldet 43 aber auch nach dem Hochladen (Pull Request nicht angelegt, nicht vorgemerkt, Stand noch nicht sichtbar).
Fix: Beide Zeilen unterscheiden: Kurzgrund beginnt mit „GitHub nicht erreichbar" → alles nur lokal; sonst liegt der Branch schon auf GitHub, Link zeigen, spaeter erneut aufrufen.
Decision: FIXED

### F6 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/git-pruefung.py:799 — Nach `gh run rerun --failed` kann der sofortige zweite `pr`-Aufruf wieder 40 liefern, weil jeder rote Lauf gleichen Namens zaehlt und der Commit derselbe bleibt. Ob das alte Ergebnis neben dem neuen stehen bleibt, ist nicht belegt (gh-probe.md, Phase 3).
Fix: Je Workflow und Name nur den zuletzt gestarteten Lauf werten (`startedAt`, vorher lesend belegen); Test „alt rot, neu laeuft". Skill-Texte: nach dem Neustart erst weiter, wenn der neue Lauf sichtbar ist.
Decision: FIXED

### F7 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/SKILL.md:257 und skills/dtb-worker/SKILL.md:663 — `gh run view` und `gh run rerun` ohne Repo-Angabe. Bei mehreren Repos sucht `gh` im Repo des aktuellen Verzeichnisses, also im falschen.
Fix: `-R {owner/repo}` ergaenzen, Wert aus dem Link auf stderr.
Decision: FIXED

### F8 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-worker/SKILL.md:630 — Der Abbau loescht fest `task/{slug}`, Punkt 1 kennt aber auch `feature/{slug}` (Arbeitsplatz von `dtb:pane-start`). Dort bleibt der Branch liegen.
Fix: `git branch -d {branch}`.
Decision: FIXED

### F9 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:744 — Ob `git merge --abort` gelang, wird nicht geprueft; scheitert es, bleibt das Repo mitten im Merge und gemeldet wird nur „Konflikt". Auch ein abgelehnter Merge-Hook heisst „Konflikt".
Fix: Exit-Code pruefen und „Merge laeuft noch, von Hand abbrechen" melden; ohne Konfliktdateien stderr des Merges zeigen.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Niedrig]
CLAUDE.md:21, skills/dtb-commit-and-push/git-pruefung.py:1, :115, :952, skills/dtb-commit-and-push/SKILL.md:264 — Reste der alten Fassung: „both"/„beide Skills" bei jetzt drei Nutzern; Code 47 ohne naechsten Schritt.
Fix: Stellen auf drei Nutzer ziehen; Zeile 47 um „erst den Standard-Branch per `/dtb:commit-and-push` hochladen" ergaenzen.
Decision: FIXED
