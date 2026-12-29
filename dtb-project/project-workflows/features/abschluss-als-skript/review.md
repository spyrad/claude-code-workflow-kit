# Review-Snapshot: abschluss-als-skript
Scope: 16 Dateien aus 3 Commits (`abschluss.py`, Selbsttests, `dtb:worker`, `dtb:workflow-checkpoint`, Verweise, Kanon) · Geprueft bis: `72054b1` · Datum: 2026-12-29
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | FAIL |
| Scope Discipline | WARNING |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Plan Adherence — [S:Hoch × I:Hoch]
skills/dtb-worker/abschluss.py:255 — Uebernahme per Pull Request wird nicht erkannt, wenn der Haupt-Checkout eigene, noch nicht hochgeladene Commits hat. `git-pruefung.py` zieht dann per Merge nach, der Merge-Commit von GitHub liegt nicht mehr auf der Erst-Eltern-Kette des lokalen Standard-Zweigs. Folge: Lauf 1 meldet Code 2 trotz Uebernahme (kein `weiter:`, kein Klasse-A-Hinweis), `stand` listet den Arbeitsplatz nicht, `abbauen` meldet Code 60. Bei `pull_request: true` normal, weil der Checkpoint Notizen ohne Push committet. Von Drift- und Craft-Agent unabhaengig gemeldet, am Code bestaetigt.
Fix: `merge_commit` sucht zusaetzlich auf der Erst-Eltern-Kette des Remote-Stands des Standard-Zweigs und wertet nur Merge-Commits, die im lokalen Standard-Zweig enthalten sind. Testfall: Notiz-Commit auf dem Standard-Zweig nach dem Abzweig, dann `pr` → Code 0 mit `weiter:`, `stand` listet, `abbauen` → 0.
Decision: FIXED

### F2 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-worker/abschluss.py:534 — `rest_loeschen` loescht einen nicht registrierten Ordner am Konventionspfad, ohne seinen Inhalt zu pruefen. `.dtb-worktrees/` teilen sich alle Nachbar-Repos: Ein Arbeitsplatz gleichen Namens aus einem anderen Repo oder ein nach `git worktree prune` zurueckgekehrter Ordner wird samt nicht committeter Arbeit geloescht, Meldung Code 0. Die Begruendung „nur, was git ohnehin geloescht haette" gilt dort nicht.
Fix: Vor dem Loeschen den Ordner gegen die Zweigspitze vergleichen (temporaerer Index). Alles ausser fehlenden und ignorierten Dateien → Code 63, nichts geloescht. Testfaelle: fremder Ordner, geaenderte Datei, reiner Rest.
Decision: FIXED

### F3 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-worker/abschluss.py:481 — Der Tab wird nur ueber den auf 32 Zeichen gekuerzten Namen, `parent` und `status` bestimmt, sein Arbeitsordner nie geprueft. Zwei Slugs mit gleichen ersten 32 Zeichen: Ist der Tab des ersten schon zu, schliesst `abbauen` den wartenden Tab des zweiten, Meldung Code 0. Der Testhelfer setzt als Vorgabe den Haupt-Checkout und verdeckt die Luecke.
Fix: Fuer das gefundene Terminal einen Arbeitsordner im Worktree verlangen, sonst Code 62. Testhelfer auf den Worktree-Pfad stellen, Fall mit zwei langen Slugs. Danach den Probelauf mit echtem Tab am Endstand wiederholen (Lauf).
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-worker/abschluss.py:589 — Die Pruefung auf offene Aenderungen folgt der git-Einstellung `status.showUntrackedFiles`. Steht sie auf `no`, faellt eine neue, nie hinzugefuegte Datei nicht auf und wird mit dem Worktree geloescht. `git-pruefung.py` setzt fuer dieselbe Frage `--untracked-files=all`.
Fix: `--untracked-files=all` ergaenzen, Testfall mit gesetzter Einstellung.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-worker/abschluss.py:305 — Liegt nur die Hand-off-Datei vor (Senden abgewiesen), geht Lauf 1 still weiter. Der Skill-Text verlangt dann Ausgang (f), das Modell bekommt aber kein Signal. Der Hand-off bliebe ungelesen und verschwaende mit dem Abbau.
Fix: Lauf 1 nennt die Datei auf stderr (`Hand-off-Datei: {pfad}`), wenn `--block-eingetroffen` fehlt; die Zeile zu Code 0 im Skill-Text bindet Ausgang (f) daran. Testfall dazu.
Decision: FIXED

### F6 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:657 — Die Zeilen zu 60 und 63 in Lauf 2 passen nicht zu allen Meldungen des Programms. 60 kommt auch ohne fehlende Commits (leerer Zweig, Fast-Forward, Reflog weg), der Text schickt dann in eine Schleife aus Abnahme und Code 30. Bei 63 hilft „derselbe Aufruf" nur bei einer Sperre. Nach 63 oder 64 nennt `stand` den Rest nie wieder, das sagt der Text nicht.
Fix: 60: zuerst `git log {standard}..{branch}` zeigen, ist es leer, entscheidet der Mensch. 63: „derselbe Aufruf" nur bei `(gesperrt)`, sonst Kurzgrund und stderr zeigen. 63/64: Hinweis, dass der Rest nicht wieder gemeldet wird. Danach Text-Probe A am Endtext wiederholen (Lauf).
Decision: FIXED

### F7 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-worker/abschluss.py:379 — Der Merge-Weg prueft die Kennung, merged aber den Zweignamen; ein Commit in der Luecke oder ein gleichnamiger Tag kaeme ungeprueft hinein. Der `pr`-Weg laedt genau die gepruefte Kennung hoch. Ausserdem heisst jeder abgebrochene Merge „Konflikt", auch wenn ein Hook ihn abgelehnt hat.
Fix: Die gepruefte Kennung mergen, mit der gewohnten Merge-Nachricht; „Konflikt" nur bei Konfliktdateien, sonst „Merge abgelehnt". Testfaelle dazu.
Decision: FIXED

### F8 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-worker/abschluss.py:525 — Die Fehlerbehandlung beim Loeschen wiederholt jeden Aufruf mit nur einem Argument. Unter Linux kann das `os.open` sein: `TypeError` statt Wiederholung, Meldung Code 2 statt 63 mit Pfad.
Fix: Nur `os.unlink` und `os.rmdir` wiederholen, sonst den urspruenglichen Fehler weitergeben. Testfall dazu.
Decision: FIXED

### F9 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-workflow-checkpoint/SKILL.md:1026 — Der zweite Bash-Block in Schritt 5c wiederholt die Aufloesung verkuerzt: ohne `PYTHON-FEHLT`/`PROGRAMM-FEHLT` und ohne die Bedingung fuer das Kit-Repo. In einem Zielprojekt koennte so eine projekteigene Datei am selben Pfad laufen.
Fix: Den vollstaendigen Block aus Punkt 1 wiederholen. Danach Text-Probe B am Endtext wiederholen (Lauf).
Decision: FIXED

### F10 — Scope Discipline — [S:Niedrig × I:Niedrig]
dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md:225 — Zwei Abweichungen von der Spec stehen nirgends fuer den Leser: kein `git worktree prune` (Spec-Randfall verlangt es) und kein Loeschen des Ordnerrests unter Windows mit Python 3.7.
Fix: `prune` als vierte Spec-Korrektur in den Hand-off, die Python-3.7-Grenze in den Docstring von `abschluss.py`.
Decision: FIXED
