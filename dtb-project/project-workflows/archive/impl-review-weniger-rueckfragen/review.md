# Review-Snapshot: impl-review-weniger-rueckfragen
Scope: `skills/dtb-impl-review/SKILL.md`, `skills/CLAUDE.md`, Change-Ordner (`auswertung.py`, `messung.md`, `probe-protokoll.md`, `discovery.md`, `spec.md`); 7 Dateien aus 3 Commits · Geprueft bis: `5137b83` · Datum: 2026-12-28
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | WARNING |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | PASS |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:657-673 — Die Tabelle der Lektion-Ausgänge kennt nur gespeichert, Worktree-Abbruch und Dublette. Es fehlen: Abbruch von `dtb:lesson` im Haupt-Checkout auf falschem Branch (`parallel.default_branch` gesetzt) und Lektion gespeichert, aber Fix nicht anwendbar. Folge: Lektion geht verloren oder die Meldung behauptet „Fix angewendet"
Fix: Zeile 2 der Tabelle auf „Abbruch des Guards (Worktree oder Branch)" erweitern; dazu ein Satz: Ist der Fix nicht anwendbar, gilt `PENDING (nicht anwendbar: …)`, und die Zeile meldet nur die Lektion
Decision: FIXED
### F2 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:94-96, 527-532 — Bei „neu" kommt die Überschreib-Warnung erst nach dem ganzen frischen Review. Was nach „Abbrechen" oder „Erst Triage fortsetzen" mit dem frischen Report geschieht, ist nicht geregelt; Entscheidungen zu neuen Findings könnten unter gleicher Nummer in der alten `review.md` landen. Im Protokoll als „bewusst nicht umgesetzt" vermerkt, dort aber nur als vergeblicher Aufwand
Fix: Option A (Empfehlung): Die Überschreib-Frage bei „neu" schon in Schritt 1d stellen, vor Schritt 2; „Erst Triage fortsetzen" führt in Schritt 9, „Abbrechen" beendet den Lauf. Option B: Zeitpunkt lassen und in Schritt 8 nur festlegen, dass der frische Report dann verworfen wird und nichts davon in die alte `review.md` kommt
Decision: FIXED
### F3 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:110-114 — Die Ausnahme „eigener Fix" der Stand-Prüfung gilt nach dem Wortlaut auch bei leerer oder unbekannter SHA und bei falschem Pfad. Dort liefert ihr `git log` leere Ausgabe, und das Finding gilt fälschlich als unverändert, ohne Vorschau und ohne ⚠-Zeile
Fix: Ausnahme nur zulassen, wenn SHA und Pfad gefunden wurden (beide `cat-file -e` erfolgreich) und allein `git diff --quiet` eine Abweichung meldet; der Bash-Block gibt dafür `STAND UNBEKANNT` getrennt von `STAND GEAENDERT` aus
Decision: FIXED
### F4 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:85-96, 440 — Sind Findings offen, wird ein übergebenes `phase N` still verworfen; der Mensch sieht die Triage des alten Reviews, ohne Hinweis. Auch der eigene Rat „kleiner pruefen: … phase N" läuft dann ins Leere
Fix: Weicht `phase N` vom `Teil-Scope:` des Snapshots ab, ergänzt die Fortsetzungs-Zeile `Phase {N} wird jetzt nicht geprueft — „neu" eintippen = Review von Phase {N}`; in Zeile 440 `neu` an den Befehl hängen
Decision: FIXED
### F5 — Scope Discipline — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:30-32, 565, 635, 639-641, 713-715 — Phase 3 erlaubt Läufe, die ein bestätigter Fix verlangt; das stand nicht im Plan und ist im Protokoll nur halb belegt. Die Einleitung sagt weiter ausnahmslos „keine Verifikations-Läufe". „Nach allen anderen Fixes" widerspricht „die Fixes eines Durchgangs sind angewendet, bevor die nächste Frage kommt", und ein roter Lauf ist nicht geregelt
Fix: Zeile 639-641: Lauf nach den anderen Fixes desselben Durchgangs, vor der nächsten Frage; `FIXED` nur bei erfolgreichem Lauf, sonst `PENDING (nicht anwendbar: Lauf fehlgeschlagen — {Ergebnis})`. In der Einleitung auf die Ausnahmen in den Richtlinien verweisen, im Protokoll die Ausnahme als bewusste Abweichung nennen
Decision: FIXED
### F6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:687-697 — Der Abschluss erkennt „kein Review für den Endstand" nur am Argument `phase N`. Ein fortgesetzter Lauf hat es meist nicht, auch wenn der Snapshot `Teil-Scope:` trägt oder vor der letzten Phase endet; der Skill schickt dann zum Sammel-Gate statt zum fehlenden Review
Fix: Bedingung am Snapshot festmachen: `Teil-Scope:` im Kopf oder `Geprueft bis` enthält die letzte Phase nicht → `→ Weiter mit: /dtb:impl-review {slug}`
Decision: FIXED
### F7 — Plan Adherence — [S:Mittel × I:Mittel]
dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/probe-protokoll.md:28-51 — Die Läufe B1, B3 und E sind nur mit der Fassung vor den Korrekturen belegt; die Begründung „Textstellen, die sich nicht geändert haben" stimmt für Block-Vorlage, Frage-Regeln und Schritt 1d nicht. Sechs Textänderungen aus Phase 3 fehlen in der Korrekturliste. Für Lauf C ist nicht belegt, dass „Einzeln durchgehen" gewählt wurde. Fixes aus dieser Triage ändern den Skilltext erneut, der Plan verlangt dann eine Wiederholung samt Normalfall A
Fix: Option A (Empfehlung): Protokoll ergänzen (sechs Änderungen, Fassung je Lauf, Beleg Lauf C) und nach allen Fixes A, B3 und E mit der endgültigen Fassung wiederholen. Option B: nur das Protokoll ergänzen und offen sagen, welche Läufe mit welcher Fassung liefen, ohne Wiederholung
Decision: FIXED
### F8 — Plan Adherence — [S:Niedrig × I:Mittel]
skills/CLAUDE.md:372, 375, 470, 472 — F29 zeigt in `Heute` nicht das geplante `Später`. Einzelfragen mit einer Fix-Option in Durchgang 2 haben keine Zeile. Z16 und C nennen `impl-review` nicht als dritten Schreiber von `## Lektion-Kandidaten`; gleiches gilt für `dtb-lesson` und `dtb-no-loss-check`
Fix: In `skills/CLAUDE.md` F29 `Heute` um `Später` ergänzen, F27 auf alle Einzelfragen aus Durchgang 2 erweitern, Z16 und C um `impl-review` ergänzen; `dtb-lesson` und `dtb-no-loss-check` nur im Hand-off-Abschnitt des Protokolls als Folgeaufgabe nennen (das Phase-2-Kriterium erlaubt nur zwei geänderte Skill-Dateien)
Decision: FIXED
### F9 — Plan Adherence — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/SKILL.md:469, 511 — Beide Vorlagen zeigen für zwei Fix-Optionen noch nicht die feste Schreibweise, an der die Triage die Entscheidung erkennt
Fix: In beiden Vorlagen `Fix: {konkreter Vorschlag | bei zwei Optionen: Option A (Empfehlung): … Option B: …}` einsetzen
Decision: FIXED
### F10 — Safety & Quality — [S:Niedrig × I:Niedrig]
dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/auswertung.py:72, 107-108 — Beim Nachmessen zählt „neu" im Block als Abweichung, und ein getippter Nebenbefehl wie `/dtb:lesson` beendet die Zählung des Laufs; beides verfälscht den Vergleich leicht. Der vermutete Fall über das Skill-Werkzeug ist an den Protokollen nicht belegt
Fix: Befehle, die mitten in einer Triage vorkommen (`lesson`, `open-question`, `no-loss-check`), beenden den Lauf nicht mehr (ein Filter auf `CHAIN` zählte Fragen von `commit-and-push` und `kit-sync` mit, beim Gegenmessen aufgefallen); „neu" nicht als Abweichung zählen, Kopfkommentar anpassen, danach `messen` einmal laufen lassen und den Ausgangswert in `messung.md` gegenprüfen
Decision: FIXED
### F11 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-impl-review/SKILL.md:576-578, 586 — Während dieser Triage aufgefallen: Der echte Dialog lehnt Fragetexte ab etwa 2.000 Zeichen ab (2.133 Zeichen abgelehnt, 1.553 angenommen). Der Skill kennt keine Längengrenze, verlangt aber alles im Fragetext. In den Proben waren die vollen Blöcke 2.177 und 2.698 Zeichen lang; die Attrappe prüfte die Länge nicht, der Dialog hätte beide abgelehnt
Fix: Grenze von 1.800 Zeichen je Fragetext in „Fuer jede Frage gilt": erst Problem, Fix und Fundstelle kürzen, reicht das nicht, weniger Findings je Frage und der Rest in der nächsten (auch bei der Liste); lange Vorschau in den Chat. Die Attrappe lehnt in der Wiederholung der Proben ab 2.000 Zeichen ab
Decision: FIXED
### F12 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md:574-575, 707-712 — In der Wiederholung der Proben aufgefallen: In Lauf C landete ein mittelschweres Finding aus einer FAIL-Achse in der Liste statt im Block; die Mengenprobe zählt nur und erkennt eine falsche Einteilung nicht. In Lauf A trug `## Progress` keine SHA; der Abschluss (Fix zu F6) regelt diesen Fall nicht und verwiese nach dem Wortlaut wieder auf das Review
Fix: Gegenprobe zur Mengenprobe: In Durchgang 3 steht kein Finding mit `S:Hoch` und keines, dessen Achse laut Tabelle FAIL trägt, sonst neu einteilen. Im Abschluss „letzte Phase mit SHA"; trägt keine eine SHA, entfällt die Prüfung. Danach A1, B3, C1 und C2 mit der neuen Fassung laufen lassen
Decision: FIXED
