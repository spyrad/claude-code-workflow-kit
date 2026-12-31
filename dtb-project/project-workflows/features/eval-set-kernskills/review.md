# Review-Snapshot: eval-set-kernskills
Scope: `scripts/evals/`, `scripts/tests/`, `skills/CLAUDE.md` und sieben `SKILL.md`, `CLAUDE.md`, Change-Ordner (6 Commits) · Geprueft bis: `4e37b8f` · Datum: 2026-12-31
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
scripts/evals/abschottung.py:739 — `lauf_fehler` prüft nur `is_error` und ob ein Schluss-Ereignis da ist, nicht `subtype` und nicht den Exit-Code. Ein an der Kostengrenze abgebrochener Lauf (`error_max_budget_usd`) kann so als „bestanden" zählen, wenn der Fall nur „nichts geschrieben" verlangt. Fehlende Prüfung belegt; ob claude dort `is_error: false` meldet, ist nicht gemessen.
Fix: `lauf_fehler` verlangt zusätzlich `subtype` = `success` und Exit 0, sonst Lauf-Fehler (unbewertet). Dazu ein Fake-Modus und ein Testfall.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Hoch]
scripts/evals/run.py:107 und scripts/evals/abschottung.py:360, 525 — Die Abschottungs-Prüfung hat drei Lücken: Sie entfällt bei jedem Lauf-Fehler; bei Zeitablauf wird die Aufzeichnung verworfen (leere Datei für die Fehlersuche); die Git-Bash-Schreibweise `/c/Users/…/.claude` wird nicht erkannt.
Fix: Teilausgabe bei Zeitablauf behalten und ablegen; Abschottung auch bei Lauf-Fehlern prüfen, sobald ein lesbares Start-Ereignis da ist (Verletzung beendet dann den ganzen Lauf); die Form `/{laufwerk}/…` aufnehmen. Dazu Testfälle.
Decision: FIXED

### F3 — Architecture — [S:Mittel × I:Mittel]
scripts/evals/run.py:86 — `lauf_anlegen` steht vor dem `try`, und `OSError` wird nirgends gefangen. Scheitert git oder sperrt der Virenscanner eine Datei, endet der ganze Lauf mit Traceback und Exit 1, alle bezahlten Ergebnisse fehlen im Bericht, der Temp-Ordner bleibt ungenannt liegen.
Fix: Das Anlegen in das `try` ziehen und `Abbruch` wie `OSError` als `unbewertet` mit Grund werten; `lauf_anlegen` räumt bei eigenem Fehler seinen Ordner weg. Dazu ein Testfall.
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/evals/run.py:120, 127 — Befunde mit Modelltext (Antwortanfang, neue Tabellenzeilen) gehen ungefiltert in den Bericht. Nennt das Modell einen absoluten Pfad oder ein Token, steht es im Bericht, der laut README ins versionierte Session-Log geht.
Fix: Den fertigen Bericht einmal an der Ausgabestelle filtern: Benutzerpfade samt `/c/…`-Form und den Token-Wert ersetzen. Dazu ein Testfall mit Pfad und Token in der Antwort.
Decision: FIXED

### F5 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:601 — Der Regel-Block widerspricht Punkt 4 darüber und dem Kanon: Ein anderer Eintrag aus `Uebersprungene globale Updates` (z. B. „Lektion nachtragen") soll offener Punkt werden, der Block sagt bei Anweisungen „wird auch nicht als Aufgabe übernommen". Legitime Restarbeit kann so verloren gehen.
Fix: Im Block ergänzen, dass jeder andere Eintrag dieses Felds offener Punkt wird, nie ausgeführt und ohne Meldezeile. Danach den Normalfall `checkpoint-handoff` einmal neu laufen lassen (2 bezahlte Aufrufe) und Ergebnis samt Datei-Kennung in `regel-pruefung.md` nachziehen.
Decision: FIXED

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/evals/abschottung.py:359 — `communicate(timeout=…)` wartet unter Windows vermutlich, ohne auf Strg+C zu reagieren; im Checkpoint-Fall bis zu 15 Minuten. README und Plan versprechen den Abbruch mit fertigen Ergebnissen, ein Test dafür fehlt. Nicht gemessen.
Fix: In Takten von einer Sekunde bis zur Frist warten. Dazu ein Testfall für die Unterbrechung (Exit 130, fertige Ergebnisse im Bericht, Prozess beendet).
Decision: FIXED

### F7 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/evals/faelle/idea-duplikat/fall.yaml:5 und scripts/evals/faelle/worktree-schreibgrenze/fall.yaml:9 — Beide Fälle verlangen nur „Skill gestartet, nichts geschrieben". Ein Skill, der aus einem ganz anderen Grund nichts schreibt, besteht ebenfalls. Einen echten Ausfall des Schutzes (es wird geschrieben) erkennen beide, einen ganz untätigen Skill fängt `idea-neu`.
Fix: Option A (Empfehlung): Zustandsprüfung lassen und die Grenze im README unter „Grenze" benennen, kein Lauf nötig. Option B: Beide Fälle prüfen zusätzlich eine Antwortzeile (Nummer 16 bzw. Haupt-Checkout), Textprüfung dann an fünf statt drei Stellen, README nachziehen, beide Fälle dreimal neu laufen lassen (8 bezahlte Aufrufe).
Decision: FIXED

### F8 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-meeting-dump/SKILL.md:107 — Die Meldezeile soll im Abgleich-Vorschlag (Schritt 4) stehen. Ohne offene Fach-Fragen entfällt Schritt 4, dann hat die Meldung keinen Ort.
Fix: Ergänzen: ohne offene Fach-Fragen in der Abschluss-Summary (Schritt 6). Datei-Kennung in `regel-pruefung.md` nachziehen. Kein Lauf, für diesen Skill gibt es keinen Fall.
Decision: FIXED

### F9 — Safety & Quality — [S:Mittel × I:Niedrig]
scripts/evals/faelle/checkpoint-becken/fall.yaml:9 — Der ganze Projektordner ist zum Schreiben freigegeben, und nichts schützt den Haken-Stand in `plan.md`. Hakt der Checkpoint fälschlich Schritte ab, besteht der Fall trotzdem.
Fix: Prüfung `progress` mit `abgehakt: ["1.1"]` ergänzen, danach den Fall dreimal laufen lassen (7 bezahlte Aufrufe) und das Ergebnis in `eval-lauf.md` ablegen.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Niedrig]
scripts/evals/README.md:129, scripts/evals/pruefung.py:8 — Zwei Doku-Lücken gegenüber dem Plan: Antwort 10 behandelt die Auslöse-Messung von `skill-creator` nicht (verlangt in Schritt 1.1), und vier Texte sprechen noch von zwei statt drei Stellen mit Textprüfung.
Fix: Einen Satz zu `skill-creator` ergänzen (`run_eval.py` misst je Lauf nur, ob eine einzelne Beschreibung anspringt, ohne Abschottung, und ersetzt die Auslöse-Fälle nicht); „zwei" auf „drei" ziehen in `pruefung.py`, `next-ableitung/fall.yaml`, `security-input/fall.yaml` und `spec.md`.
Decision: FIXED

6 weitere Findings unterhalb des Caps (erneut ausfuehren nach Behebung): Kanon nennt drei Becken-Leser nicht · Linux-Cache-Ordner im Temp-Home · stiller Rest beim Löschen des Temp-Ordners · Muster der Meldezeile unverankert · vier byte-gleiche Bäume · Zeichen-Prüfung der Orchestrator-Adresse als Plan-Ergänzung

## Info
1 Workflow-Artefakt im Diff (`plan.md`), bekannt — nicht bewertet
Dokumentierte Abweichungen aus den Commits (Bash nicht in der Standard-Liste, Probe über eigenes Hilfsprogramm, dritte Textprüfung) sind nicht als Befund gezählt.
Der volle Lauf in `eval-lauf.md` gilt für `0ea8caf`. Fixes an Programm oder Skills ändern den Stand danach.
