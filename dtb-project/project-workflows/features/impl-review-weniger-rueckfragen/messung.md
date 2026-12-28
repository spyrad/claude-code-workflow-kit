# Messung: Auswahlfragen in dtb:impl-review

**Erstellt:** 2026-12-28 · **Werkzeug:** `auswertung.py messen` (dieser Ordner)
**Daten:** 12 Läufe in 11 Sitzungen, 2026-11-30 bis 2026-12-28, gelesen aus 35 Projektordnern mit 145 Sitzungen auf diesem Rechner. Stand vor dem Umbau.

## Ausgangswert

**5,50 Aufrufe je Lauf** (Zählung wie `chain-metrics.py`), **6,17 Einzelfragen je Lauf**. In einem Lauf standen bis zu vier Fragen in einem Aufruf, daher der Unterschied. Die 4,2 aus der Idee stammen vom Arbeitsrechner und sind nicht direkt vergleichbar.

| Quelle | Einzelfragen | je Lauf | Anteil | Sorte |
|---|---|---|---|---|
| Einzel, eine Fix-Option | 38 | 3,17 | 51 % | Bestätigung |
| Dreiwahl nach dem Report | 12 | 1,00 | 16 % | Bestätigung |
| Sammelliste | 12 | 1,00 | 16 % | Bestätigung, bleibt bewusst (Sichtkontrolle vor dem Ändern) |
| Einzel, zwei Fix-Optionen | 8 | 0,67 | 11 % | echte Entscheidung |
| Sonstiges | 4 | 0,33 | 5 % | siehe unten |

**Sonstiges:** zwei echte Entscheidungen (Grenzwert und Regel des jeweiligen Plans), eine Anzeigeprobe, eine Commit-Bestätigung nach der Triage. Keine davon stellt der Skill von sich aus.

**Steht schon in Spec oder Plan:** keine der Fragen aus den Quellen des Skills fällt in diese Sorte.

**Ergebnis:** Zwei Drittel der Fragen (50 von 74) sind Bestätigungen, die der Umbau streicht oder bündelt. Der Block für schwere Findings mit einer Fix-Option wirkt am stärksten, die Dreiwahl kommt in jedem Lauf genau einmal vor.

### Je Lauf

| Lauf | Aufrufe | Einzelfragen | Dreiwahl | Einzel, eine Fix-Option | Einzel, zwei Fix-Optionen | Sammelliste | Sonstiges |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 1 | 0 | 0 | 1 | 0 |
| 2 | 2 | 2 | 1 | 0 | 0 | 1 | 0 |
| 3 | 9 | 9 | 1 | 3 | 3 | 1 | 1 |
| 4 | 4 | 11 | 1 | 8 | 1 | 1 | 0 |
| 5 | 6 | 6 | 1 | 3 | 1 | 1 | 0 |
| 6 | 3 | 4 | 1 | 0 | 2 | 1 | 0 |
| 7 | 3 | 3 | 1 | 1 | 0 | 1 | 0 |
| 8 | 6 | 6 | 1 | 4 | 0 | 1 | 0 |
| 9 | 6 | 6 | 1 | 4 | 0 | 1 | 0 |
| 10 | 8 | 8 | 1 | 6 | 0 | 1 | 0 |
| 11 | 10 | 10 | 1 | 5 | 0 | 1 | 3 |
| 12 | 7 | 7 | 1 | 4 | 1 | 1 | 0 |

### Grenzen der Zählung

- Erkannt werden Läufe, die mit dem Befehl oder über das Skill-Werkzeug starten; ein Start über „Lies die SKILL.md und führe sie aus" fehlt
- „Zwei Fix-Optionen" heißt: Der Dialog bot neben den Standard-Antworten eine eigene an
- Fragen, die als Text im Chat stehen, zählen nicht
- Die Sitzungs-Protokolle werden nach etwa 30 Tagen gelöscht; danach lässt sich dieser Wert nicht mehr nachrechnen

## Was die Fragen nebenbei abfangen

| Frage, die entfällt oder gebündelt wird | Was sie nebenbei abfängt | Wo der neue Ablauf es behandelt |
|---|---|---|
| Dreiwahl | Der Report ist lesbar, bevor sich Code ändert | Report steht vor der ersten Triage-Frage; kein Fix ohne Antwort (Schritt 2.1, 2.2) |
| Dreiwahl | Ausstieg ohne Fix („später", „nur speichern") | `Später` in Block und Liste, als Text in der Einzelfrage (2.2) |
| Dreiwahl | Der Stand ist gesichert, bevor die Triage beginnt | `review.md` wird vor der ersten Frage geschrieben (2.1) |
| Angebot der Weiter-Triage | Veralteter Review-Stand, falscher Zeitpunkt | Inhaltsvergleich gegen `Geprueft bis`; Geändertes kommt einzeln mit Vorschau und ⚠-Zeile (2.1) |
| Angebot der Weiter-Triage | Weg zu einem frischen Review | „neu" als Argument oder Text in der ersten Frage, Überschreib-Schutz bleibt (2.1) |
| Einzelfrage mit einer Fix-Option | Vorschau zeigt, was sich wirklich ändert | Problem- und Lösungs-Zeile je Finding; verlangt der Fix mehr als gezeigt, kommt er einzeln (2.2, 2.3) |
| Einzelfrage mit einer Fix-Option | Antwort je Finding (Skip, anders, Lektion) | Text je Nummer oder „Einzeln durchgehen" (2.2) |
| Einzelfrage mit einer Fix-Option | Ein gescheiterter Fix fällt sofort auf | ⚠-Zeile, Grund im `Decision:`-Feld, Finding bleibt offen (2.3) |
| „Fix trotzdem anwenden?" | Unklar, welcher Fix gilt | Frage bleibt bei zwei Fix-Optionen und bei Findings nur vom Zweit-Prüfer (2.3) |
| „Fix trotzdem anwenden?" | Lektion wurde gar nicht erfasst (Worktree, Dublette) | Meldung folgt dem echten Ergebnis, im Worktree Vormerkung in `plan.md` (2.3) |
