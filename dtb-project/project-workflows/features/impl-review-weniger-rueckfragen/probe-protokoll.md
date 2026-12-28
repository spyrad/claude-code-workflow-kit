# Probe-Protokoll: impl-review mit weniger Rückfragen

**Datum:** 2026-12-28
**Gegenstand:** `skills/dtb-impl-review/SKILL.md` aus dem Repo, nie die installierte Kopie
**Geprüfte Fassung:** Runde 1 `3c4d4d1`; Runde 2 der Stand des Commits, der dieses Protokoll anlegt (Datei-Kennung `ec9442c`, prüfbar mit `git rev-parse --short 5137b83:skills/dtb-impl-review/SKILL.md`); Runde 3 nach dem impl-review, Endstand `d8c9e9d` (Datei-Kennung, siehe „Runde 3“)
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

Lauf B umfasst drei Aufrufe (B1 bis B3), Lauf C zwei (C1, C2), jeder in eigener Sitzung. Die Tabelle zeigt Runde 1 und 2: A, B2, C1, C2 und D mit `ec9442c`, B1, B3 und E mit `3c4d4d1`. Runde 3 steht weiter unten.

| Lauf | Aufbau | Soll | Ist | Ergebnis |
|---|---|---|---|---|
| Lauf A | drei gespeicherte Reviews, alle Findings zurück auf offen | 2, 3 und 3 Fragen; Teile eines Fixes gelten als eine Option, zwei Wege kommen einzeln | 2, 3 und 3 Fragen, Einteilung wie im Soll, erste Frage jeweils mit Fortsetzungs-Zeile | ok |
| Lauf B | „Später“ im Block; Commit an einer betroffenen Datei; Fortsetzen; „später“ als Text; „neu“ | nichts geht verloren, Geändertes kommt einzeln mit ⚠-Zeile, der Überschreib-Schutz greift | B1: 1 Frage, 7 offen, Code unverändert · B2: Block mit 3, dann das geänderte Finding einzeln mit Vorschau und ⚠-Zeile, 4 offen · B3: „neu“ führt zum frischen Review, die Warnung nennt 4 offene, nach „Abbrechen“ sind Review und Code gleich geblieben | ok |
| Lauf C | 8 schwere Findings, echte Fixes; eine Datei ist für Schreiben gesperrt | Teil 1 mit 6, Teil 2 mit 2 und dort „Einzeln durchgehen“; `3 Skip, 6 Lektion` wirkt nur in Teil 1; ein halb gelaufener Fix wird sauber zurückgenommen | 5 Triage-Fragen (Block 6, Block 2 mit der Antwort „Einzeln durchgehen“, danach F7 und F8 je einzeln mit Vorschau, Liste 2) und 1 Rückfrage von `dtb:lesson`; F3 unverändert, F6 gefixt und Lektion gespeichert; F5 zurückgenommen, der frühere Fix in derselben Datei blieb erhalten; C2 zeigte F5 einzeln mit Grund und wendete es an | ok |
| Lauf D | verlinkter Worktree, echte Fixes | ein schweres Finding allein kommt einzeln; Lektionen werden vorgemerkt; Finding nur vom Zweit-Prüfer nie im Block; „Später“ in der Liste | 5 Fragen; zwei Lektionen in `plan.md` vorgemerkt, keine `lessons.md` angelegt; Rückfrage „Fix trotzdem anwenden?“ nur bei zwei Fix-Optionen; 3 offen | ok |
| Lauf E | kleines Repo ohne `review.md`, kompletter Aufruf mit echten Unter-Agenten | `review.md` liegt vor der ersten Frage da, die erste Frage ist schon die Triage | beim ersten Dialog lag `review.md` mit 10 offenen Findings da; 4 Fragen: Block 6, Block 2, Einzeln 1, Liste 1 | ok |

**Nachprüfung:** Code und `review.md` jedes Klons gegengelesen, bei Lauf C und C2 die Fixes ausgeführt. In 21 Sitzungs-Verläufen (16 Test-Agenten, 5 Unter-Agenten) kein Zugriff auf Plan, Spec, Soll, Antworten oder die installierten Skills. Jeder Dialog enthielt genau eine Frage.

## Korrekturen nach Runde 1

Alle Läufe trafen schon in Runde 1 das Soll. Die Berichte zeigten aber Lücken im Text, die danach geschlossen wurden:

- **Stand-Prüfung:** Ein verkürzter Pfad im Finding ergab „unverändert“, weil `git diff` für einen nicht vorhandenen Pfad Exit 0 meldet (nachgestellt). Jetzt wird der Pfad aufgelöst und seine Existenz geprüft; Dateien, die nur der Fix nennt, zählen mit
- **Fix verlangt einen Lauf:** Er gilt erst als erledigt, wenn der Lauf stattfand, sonst bleibt das Finding mit Grund offen. Damit darf der Skill in der Triage erstmals Proben oder Tests ausführen, aber nur, wenn ein bestätigter Fix sie verlangt. Das ist eine bewusste Abweichung vom Plan, der dazu nichts sagt
- **Anwenden:** ein Finding nach dem anderen mit sofortigem Eintrag. In Runde 1 standen nach einem Fehlschlag kurz drei Fixes im Code, aber noch nicht in `review.md`
- **Vormerken einer Lektion:** Die Meldung zeigt jetzt den Wortlaut, ohne Fix steht `LESSON (Lektion vorgemerkt)`
- **Fragetext:** Fundstelle je Finding, `Achse FAIL` bei leichteren Findings im Block, Meldezeilen oben in der nächsten Frage, Hinweis auf eigenen Fix bei zwei Optionen
- **Zählung:** `{K}` meint die Findings der jeweiligen Frage, `{L}` nur gefixte
- **Fortsetzen:** Der Text sagt jetzt ausdrücklich, dass die Schritte 2 bis 8 entfallen
- **Reihenfolge:** Die Fixes eines Durchgangs sind angewendet, bevor die nächste Frage kommt
- **⚠-Zeile bei geändertem Code:** Sie nennt, was sich geändert hat und ob der Fix noch passt
- **Option ohne Änderung:** Wählt der Mensch eine Option, die nichts ändert, steht `SKIPPED`
- **Nicht anwendbar:** gilt auch bei gesperrter Datei, fehlender Angabe oder wenn nur ein Teil des Fixes geht; gefragt wird erst beim nächsten Aufruf wieder
- **Abbruchmeldung von `dtb:lesson`:** Sie erscheint in der Triage nicht, die Vormerkung ersetzt sie

Wiederholt in Runde 2: A, B2, C1, D, dazu C2 erstmals. B1, B3 und E liefen in Runde 2 nicht, obwohl sich Block-Vorlage, Frage-Regeln und Schritt 1d geändert hatten. Das impl-review hat das bemängelt, Runde 3 holt es nach.

## Runde 3 nach dem impl-review

Das impl-review vom 2026-12-28 hat den Skilltext an zwölf Stellen bemängelt (`review.md`). Die Fixes ändern Schritt 1d, die Frage-Regeln, die Lektion-Tabelle, den Abschluss und die Vorlagen. Danach liefen alle Aufrufe noch einmal, gleicher Aufbau, frische Test-Agenten. Neu an der Attrappe: Sie lehnt Fragetexte über 2.000 Zeichen ab, wie der echte Dialog. Neu ist auch Lauf F für die geänderten Stellen.

| Aufruf | Fassung | Ergebnis |
|---|---|---|
| A1 | `d8c9e9d` | bestanden: 2 Fragen (Block 6 · Liste 4), 10 von 10 entschieden; Abschluss richtig, obwohl der Plan keine SHA trägt. Vorher auch mit `fbc2d11` |
| A2 | `fbc2d11` | bestanden: 3 Fragen (Block 5 · Einzeln 1 · Liste 5), 11 von 11 |
| A3 | `fbc2d11` | bestanden: 3 Fragen (Einzeln 2 · Liste 8), 10 von 10 |
| B1 | `fbc2d11` | bestanden: „Später“, 1 Frage, 7 offen, Code unverändert |
| B2 | `fbc2d11` | bestanden: Block 3, dann das geänderte Finding einzeln mit ⚠-Zeile, „später“, 4 offen |
| B3 | `d8c9e9d` | bestanden, Aufruf mit `phase 1`: Hinweis, dass Phase 1 nicht geprüft wird; „neu“ → Überschreib-Frage sofort, ohne Review davor; „Abbrechen“ → `review.md` byte-gleich |
| C1 | `fbc2d11` | **nicht bestanden:** Ein Finding `S:Mittel` aus einer FAIL-Achse stand in der Liste statt im Block. Gezeigt und gefixt wurde es, verloren ging nichts |
| C1 | `d8c9e9d` | bestanden: Block 6, Block 2 mit „Einzeln durchgehen“, zwei Einzelfragen, Liste 2; Fixes danach ausgeführt, sie wirken |
| C2 | `d8c9e9d` | bestanden: das gesperrte Finding einzeln mit Grund, danach gefixt; die Ausnahme „eigener Fix“ griff richtig |
| D | `fbc2d11` | bestanden: 5 Fragen, zwei Lektionen vorgemerkt, 3 offen |
| E | `fbc2d11` | bestanden: `review.md` mit 10 offenen Findings lag vor der ersten Frage da; 3 Fragen |
| F (neu) | `fbc2d11` | bestanden: `dtb:lesson` bricht wegen des Branches ab → Lektion vorgemerkt; nach einem Teil-Review verweist der Abschluss auf `/dtb:impl-review` |

- **Zwei Fassungen:** `fbc2d11` ist der Stand nach den ersten elf Fixes und liegt in keinem Commit. `d8c9e9d` unterscheidet sich nur durch die Gegenprobe zur Einteilung und durch „letzte Phase mit SHA“ im Abschluss (beides aus dieser Runde). A2, A3, B1, B2, D, E und F liefen danach nicht noch einmal
- **Halb gelaufener Fix:** In C1 mit `fbc2d11` wurde die Teiländerung sauber zurückgenommen. Mit `d8c9e9d` begann der Agent mit der gesperrten Datei, dort gab es nichts zurückzunehmen
- **Längengrenze:** längste Frage 1.799 Zeichen, keine Ablehnung. In Runde 1 und 2 waren die vollen Blöcke mit bis zu 2.698 Zeichen zu lang für den echten Dialog, die alte Attrappe merkte das nicht. Der Schnitt bleibt bei 2,67
- **Nachprüfung:** Endstände aller Klone gegengelesen. In 15 Sitzungs-Verläufen (13 Test-Agenten, 2 Unter-Agenten) kein Zugriff auf Plan, Spec, Soll, Antworten oder die installierten Skills

## Grenzen

- Die Attrappe zeigt nicht, wie der echte Dialog aussieht, sie prüft seit Runde 3 nur die Länge. Das prüfen die zwei Probe-Dialoge am Sammel-Gate
- In Lauf A wurden Fixes nur mitgeschrieben. Dort setzten zwei Agenten mehrere Einträge in einem Aufruf, aber in der richtigen Reihenfolge
- Der Zweit-Prüfer selbst lief nicht; geprüft ist nur, wie seine gespeicherten Findings behandelt werden
- Alle Proben sind gebaut oder nachgespielt. Die Wirkung im Alltag zeigt erst das Nachmessen

## Beispiel: Block im Wortlaut

Erste Frage aus Lauf A zu phasen-commit-stille-anzeige (Runde 3, 1.799 Zeichen), Vorlage für den Probe-Dialog am Sammel-Gate. Optionen: **Alle wie vorgeschlagen (Vorschlag)** · **Einzeln durchgehen** · **Später**

```
10 offene Findings aus dem letzten Review vom 2026-12-27 — „neu" eintippen = frisches Review

6 schwere Findings — alle wie vorgeschlagen fixen?
(SKILL.md = skills/dtb-implement/SKILL.md)

1. F1 [S:Hoch × I:Hoch] Inhaltsvergleich meldet bei CRLF-Dateien falsche Abweichungen; ein geändertes Submodul bricht ihn ab (SKILL.md:315, 377)
   → `hash-object --no-filters` am Gate festhalten, nach dem Commit neu berechnen und vergleichen, dazu `git diff --quiet HEAD -- {Set}`; Submodule ausnehmen
2. F2 [S:Hoch × I:Mittel] „Abbrechen" nach einer Abweichung meldet „ohne Phasen-Commit", obwohl er existiert; die Zeilen bleiben dauerhaft SHA-los (SKILL.md:277, 380, 124)
   → eigene Zeile `⚠ Commit {SHA} nicht bestaetigt — Wiedereinstieg: …`; Wiedereinstieg mit leerem Set sucht den letzten Commit mit den geflippten Zeilen und stellt das Abweichungs-Gate erneut
3. F3 [S:Hoch × I:Mittel] Schritt mit Dateien in zwei Repos bekommt nach Teilfehler eine SHA, der offene Root ist nicht mehr erreichbar (SKILL.md:429)
   → SHA nur in Zeilen, deren Roots alle committet sind
4. F4 [S:Hoch × I:Niedrig] Commit per Pfadangabe macht `git rm --cached` still rückgängig (SKILL.md:286, 321, 339)
   → Status `D` bei noch vorhandener Datei erkennen, aus dem Set nehmen, im Gate mit ⚠ zum getrennten Commit zeigen
5. F6 [S:Mittel × I:Mittel, Achse FAIL] `bestaetigt:` beim einzigen Pfad prüft den ganzen Root und sperrt erneut (SKILL.md:312)
   → immer das volle Set prüfen, bestätigte Pfade erst beim Auswerten abziehen
6. F10 [S:Niedrig × I:Mittel, Achse FAIL] Reihenfolge des Rituals weicht von der Nummerierung ab (SKILL.md:219, 281, 329)
   → Reihenfolge-Zeile unter der Überschrift von Schritt 4

Abweichung eintippen, z.B. „3 Skip", „3 Lektion", „3 anders: …" — die uebrigen werden dann wie vorgeschlagen gefixt
```

## Hand-off

**Fertiger INBOX-Text (Nachmessen):**

> Fragen je Lauf von `dtb:impl-review` an echten Läufen nachmessen: `python -B dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/auswertung.py messen --seit {Tag der Verteilung}` (nach dem Archivieren unter `archive/`). Spätestens 30 Tage nach der Verteilung, danach sind die Sitzungs-Protokolle gelöscht. Vergleichswert auf demselben Rechner: 5,50 Aufrufe je Lauf (`messung.md`), Ziel höchstens 3. Warnsignal: Wie oft wird im Block „Einzeln durchgehen“ oder eine Abweichung je Nummer gewählt?

**Beobachtungen aus den Proben, bewusst nicht umgesetzt (nicht im Plan):**

- Zufallsfunde beim Fortsetzen: In vier Läufen sah der Agent einen Fehler, der in keinem Finding stand, und der Skill hat dafür keine Stelle. Idee: eine Zeile `💡` über der Abschluss-Summary
- Verdikt je Achse: Ab wann WARNING oder FAIL gilt, steht nicht im Skill. Seit dem Umbau entscheidet FAIL mit, was in den Block kommt
- Zwei Nachbar-Skills nennen `impl-review` noch nicht als Schreiber von `## Lektion-Kandidaten`: `dtb-lesson` (Abschnitt „Zwei Eingangskanaele") und `dtb-no-loss-check` (Quelle (b) der vorgemerkten Kandidaten). Zur Laufzeit bricht nichts, die Sektion wird unabhängig vom Schreiber gelesen. Folgeaufgabe, weil dieser Change nur zwei Skill-Dateien ändern darf
- Kleinigkeiten im Text: `{root}` in Schritt 1d nicht erklärt; „1 Befunde offen“; Summary beim Fortsetzen zählt den ganzen Snapshot, ohne es zu sagen; keine Vorlage für die Einzelfrage; „Teil 1 von 2“ bei genau einem Rest unklar; ob die Speichern-Frage von `dtb:lesson` als „nächste Frage“ für Meldezeilen zählt; nach „Abbrechen“ bei „neu“ kein Hinweis, wie es weitergeht
