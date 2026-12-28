# Probe-Protokoll: impl-review mit weniger Rückfragen

**Datum:** 2026-12-28
**Gegenstand:** `skills/dtb-impl-review/SKILL.md` aus dem Repo, nie die installierte Kopie
**Geprüfte Fassung:** Runde 1 `3c4d4d1`; Runde 2 der Stand des Commits, der dieses Protokoll anlegt (Datei-Kennung `ec9442c`, prüfbar mit `git rev-parse --short {Commit}:skills/dtb-impl-review/SKILL.md`)
**Aufbau:** Wegwerf-Klone ohne Remote im Temp-Ordner, je Aufruf des Skills ein frischer Test-Agent. Den Knopf ersetzte ein Programm, das jede Frage mit Wortlaut, Optionen, Finding-Nummern und Repo-Stand mitschrieb und vorbereitete Antworten gab. Das Soll stand vorher fest und lag außerhalb der Klone.

## Vergleich an drei gespeicherten Reviews

Lauf A, Runde 2, überall die vorgeschlagene Antwort. „Alt“ ist gerechnet: 1 Dreiwahl + Einzel-Findings + 1 Liste. „Neu“ sind die Zeilen im Mitschrieb.

| Review | Findings | Fragen alt | Fragen neu | Aufteilung neu | Jedes Finding in genau einer Frage |
|---|---|---|---|---|---|
| phasen-commit-stille-anzeige | 10 | 8 | 2 | Block 6 · Liste 4 | ja, 10 von 10 |
| manual-gate-am-ende | 11 | 8 | 3 | Block 5 · Einzeln 1 · Liste 5 | ja, 11 von 11 |
| nicht-ausfuehrbar-zustand | 10 | 4 | 3 | Einzeln 2 · Liste 8 | ja, 10 von 10 |

Schnitt alt: 6,67
Schnitt neu: 2,67

- Runde 1 ergab dieselben Zahlen und dieselbe Aufteilung
- Bei manual-gate-am-ende zählt F11 mit, das der Mensch erst während der echten Triage ergänzt hat; ohne F11 wären es alt 7 und neu 3
- Ein Finding dort (F9) wurde in der Liste bestätigt, blieb danach aber mit Meldung offen: Sein Fix verlangt einen Probelauf, der im Test nicht stattfand
- Alle drei Läufe starteten über das Fortsetzen eines gespeicherten Reviews. Ein frischer Lauf stellt dieselben Triage-Fragen (Lauf E)

## Läufe

Lauf B umfasst drei Aufrufe (B1 bis B3), Lauf C zwei (C1, C2), jeder in eigener Sitzung.

| Lauf | Aufbau | Soll | Ist | Ergebnis |
|---|---|---|---|---|
| Lauf A | drei gespeicherte Reviews, alle Findings zurück auf offen | 2, 3 und 3 Fragen; Teile eines Fixes gelten als eine Option, zwei Wege kommen einzeln | 2, 3 und 3 Fragen, Einteilung wie im Soll, erste Frage jeweils mit Fortsetzungs-Zeile | ok |
| Lauf B | „Später“ im Block; Commit an einer betroffenen Datei; Fortsetzen; „später“ als Text; „neu“ | nichts geht verloren, Geändertes kommt einzeln mit ⚠-Zeile, der Überschreib-Schutz greift | B1: 1 Frage, 7 offen, Code unverändert · B2: Block mit 3, dann das geänderte Finding einzeln mit Vorschau und ⚠-Zeile, 4 offen · B3: „neu“ führt zum frischen Review, die Warnung nennt 4 offene, nach „Abbrechen“ sind Review und Code gleich geblieben | ok |
| Lauf C | 8 schwere Findings, echte Fixes; eine Datei ist für Schreiben gesperrt | Teil 1 mit 6, Teil 2 mit 2; `3 Skip, 6 Lektion` wirkt nur dort; ein halb gelaufener Fix wird sauber zurückgenommen | 5 Triage-Fragen und 1 Rückfrage von `dtb:lesson`; F3 unverändert, F6 gefixt und Lektion gespeichert; F5 zurückgenommen, der frühere Fix in derselben Datei blieb erhalten; C2 zeigte F5 einzeln mit Grund und wendete es an | ok |
| Lauf D | verlinkter Worktree, echte Fixes | ein schweres Finding allein kommt einzeln; Lektionen werden vorgemerkt; Finding nur vom Zweit-Prüfer nie im Block; „Später“ in der Liste | 5 Fragen; zwei Lektionen in `plan.md` vorgemerkt, keine `lessons.md` angelegt; Rückfrage „Fix trotzdem anwenden?“ nur bei zwei Fix-Optionen; 3 offen | ok |
| Lauf E | kleines Repo ohne `review.md`, kompletter Aufruf mit echten Unter-Agenten | `review.md` liegt vor der ersten Frage da, die erste Frage ist schon die Triage | beim ersten Dialog lag `review.md` mit 10 offenen Findings da; 4 Fragen: Block 6, Block 2, Einzeln 1, Liste 1 | ok |

**Nachprüfung:** Code und `review.md` jedes Klons gegengelesen, bei Lauf C und C2 die Fixes ausgeführt. In 21 Sitzungs-Verläufen (16 Test-Agenten, 5 Unter-Agenten) kein Zugriff auf Plan, Spec, Soll, Antworten oder die installierten Skills. Jeder Dialog enthielt genau eine Frage.

## Korrekturen nach Runde 1

Alle Läufe trafen schon in Runde 1 das Soll. Die Berichte zeigten aber Lücken im Text, die danach geschlossen wurden:

- **Stand-Prüfung:** Ein verkürzter Pfad im Finding ergab „unverändert“, weil `git diff` für einen nicht vorhandenen Pfad Exit 0 meldet (nachgestellt). Jetzt wird der Pfad aufgelöst und seine Existenz geprüft; Dateien, die nur der Fix nennt, zählen mit
- **Fix verlangt einen Lauf:** Er gilt erst als erledigt, wenn der Lauf stattfand, sonst bleibt das Finding mit Grund offen
- **Anwenden:** ein Finding nach dem anderen mit sofortigem Eintrag. In Runde 1 standen nach einem Fehlschlag kurz drei Fixes im Code, aber noch nicht in `review.md`
- **Vormerken einer Lektion:** Die Meldung zeigt jetzt den Wortlaut, ohne Fix steht `LESSON (Lektion vorgemerkt)`
- **Fragetext:** Fundstelle je Finding, `Achse FAIL` bei leichteren Findings im Block, Meldezeilen oben in der nächsten Frage, Hinweis auf eigenen Fix bei zwei Optionen
- **Zählung:** `{K}` meint die Findings der jeweiligen Frage, `{L}` nur gefixte

Wiederholt mit dem neuen Text: A, B2, C1, D, dazu C2 erstmals. Nicht wiederholt: B1, B3 und E. Ihr Prüfpunkt (nichts verloren, Überschreib-Schutz, Reihenfolge Report vor Frage) liegt in Textstellen, die sich nicht geändert haben.

## Grenzen

- Die Attrappe zeigt nicht, wie der echte Dialog aussieht. Das prüfen die zwei Probe-Dialoge am Sammel-Gate
- In Lauf A wurden Fixes nur mitgeschrieben. Dort setzten zwei Agenten mehrere Einträge in einem Aufruf, aber in der richtigen Reihenfolge
- Der Zweit-Prüfer selbst lief nicht; geprüft ist nur, wie seine gespeicherten Findings behandelt werden
- Alle Proben sind gebaut oder nachgespielt. Die Wirkung im Alltag zeigt erst das Nachmessen

## Beispiel: Block im Wortlaut

Erste Frage aus Lauf A zu phasen-commit-stille-anzeige, Vorlage für den Probe-Dialog am Sammel-Gate. Optionen: **Alle wie vorgeschlagen (Vorschlag)** · **Einzeln durchgehen** · **Später**

```
10 offene Findings aus dem letzten Review vom 2026-12-27 — „neu" eintippen = frisches Review

6 schwere Findings — alle wie vorgeschlagen fixen?

1. F1 [S:Hoch × I:Hoch] Inhaltsvergleich nach dem Commit meldet falsche Abweichungen bei CRLF-Dateien im Repo; ein geaendertes Submodul laesst `hash-object` abbrechen (skills/dtb-implement/SKILL.md:315, 377)
   → `hash-object --no-filters` am Gate festhalten, nach dem Commit neu berechnen und vergleichen, dazu `git diff --quiet HEAD -- {Set}`; Submodule ausnehmen
2. F2 [S:Hoch × I:Mittel] „Abbrechen" nach einer Abweichung meldet „ohne Phasen-Commit", obwohl der Commit existiert; beim Wiedereinstieg bleiben die Zeilen dauerhaft SHA-los (skills/dtb-implement/SKILL.md:277, 380, 124)
   → eigene Zeile `⚠ Commit {SHA} nicht bestaetigt — Wiedereinstieg: …`; Wiedereinstieg mit leerem Set sucht den letzten Commit mit den geflippten Zeilen der Phase und stellt das Abweichungs-Gate erneut
3. F3 [S:Hoch × I:Mittel] Ein Schritt mit Dateien in zwei Repos bekommt nach einem Teilfehler eine SHA; der offene Root ist danach nicht mehr erreichbar (skills/dtb-implement/SKILL.md:429)
   → SHA nur in Zeilen eintragen, deren Roots alle committet sind
4. F4 [S:Hoch × I:Niedrig] `git rm --cached` wird durch den Commit per Pfadangabe still rueckgaengig gemacht, ohne Ausweg ueber „Korrekturen" (skills/dtb-implement/SKILL.md:286, 321, 339)
   → Status `D` bei noch vorhandener Datei erkennen, aus dem Set nehmen und im Gate mit ⚠ zum getrennten Commit zeigen
5. F6 [S:Mittel × I:Mittel, Achse FAIL] `bestaetigt: {Pfad}` beim einzigen Pfad im Set fuehrt zu einem Aufruf ohne `--pfad`; das Programm prueft dann den ganzen Root und sperrt erneut (skills/dtb-implement/SKILL.md:312)
   → immer das volle Set pruefen, bestaetigte Pfade erst beim Auswerten der Fundstellen abziehen
6. F10 [S:Niedrig × I:Mittel, Achse FAIL] Ausfuehrungsreihenfolge des Rituals weicht von der Nummerierung ab und steht nur verteilt im Text (skills/dtb-implement/SKILL.md:219, 281, 329)
   → Reihenfolge-Zeile unter der Ueberschrift von Schritt 4

Abweichung eintippen, z.B. „3 Skip", „3 Lektion", „3 anders: …" — die uebrigen werden dann wie vorgeschlagen gefixt
```

## Hand-off

**Fertiger INBOX-Text (Nachmessen):**

> Fragen je Lauf von `dtb:impl-review` an echten Läufen nachmessen: `python -B dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/auswertung.py messen --seit {Tag der Verteilung}` (nach dem Archivieren unter `archive/`). Spätestens 30 Tage nach der Verteilung, danach sind die Sitzungs-Protokolle gelöscht. Vergleichswert auf demselben Rechner: 5,50 Aufrufe je Lauf (`messung.md`), Ziel höchstens 3. Warnsignal: Wie oft wird im Block „Einzeln durchgehen“ oder eine Abweichung je Nummer gewählt?

**Beobachtungen aus den Proben, bewusst nicht umgesetzt (nicht im Plan):**

- Überschreib-Schutz bei „neu“: Die Warnung kommt erst nach dem ganzen frischen Review. Nach „Abbrechen“ war es umsonst, und was dann mit dem Report geschieht, ist nicht beschrieben. Idee: vor Schritt 2 fragen
- Zufallsfunde beim Fortsetzen: In vier Läufen sah der Agent einen Fehler, der in keinem Finding stand, und der Skill hat dafür keine Stelle. Idee: eine Zeile `💡` über der Abschluss-Summary
- Verdikt je Achse: Ab wann WARNING oder FAIL gilt, steht nicht im Skill. Seit dem Umbau entscheidet FAIL mit, was in den Block kommt
- Kleinigkeiten im Text: `{root}` in Schritt 1d nicht erklärt; „1 Befunde offen“; Summary beim Fortsetzen zählt den ganzen Snapshot, ohne es zu sagen; keine Vorlage für die Einzelfrage
