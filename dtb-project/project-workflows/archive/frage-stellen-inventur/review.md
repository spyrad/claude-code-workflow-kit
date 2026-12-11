# Review-Snapshot: frage-stellen-inventur
Scope: `skills/CLAUDE.md`, `CLAUDE.md`, `stellen-abgleich.md`, `inbox-entwuerfe.md` (4 Dateien aus 2 Commits) · Geprueft bis: `362a705` · Datum: 2026-12-04
Gesamt-Verdikt: REJECTED

Hinweis zu den Kennungen: Die Findings heißen hier `R1`–`R10` statt `F1`–`F10`, weil `F1`–`F52` in diesem Change schon die Zeilen der Tabelle „Drei Klassen je Frage-Stelle" bezeichnen.

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | PASS |
| Scope Discipline | WARNING |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings

### R1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/CLAUDE.md:433 (Zeile F16), :449 (Zeile F32) gegen :305-309 — Das Ziel liegt quer zum Abgrenzungskriterium der Sektion („sobald die Antwort Scope, Verhalten oder verteilten Code festlegt …, bleibt sie beim Menschen"), die Bedingung nennt es nicht. F16 (Ziel `Modell`) trägt als Grund „Findings koennen Scope festlegen" — genau den Auslöser, der die Stelle beim Menschen hält. F32 (Ziel `Code`) betrifft die Verteilung, also verteilten Code. Schritt 1.3 hat fünf Regeln geprüft, das Abgrenzungskriterium war nicht dabei. Herkunft: Craft, Linse principled, blocking.
Fix: Bedingung F16: „Eval-Set belegt das Urteil; Satz „Die Finding-Entscheidungen selbst bleiben einzeln beim Menschen" geaendert; Abgrenzungskriterium (Scope) geaendert oder Urteil auf Findings ohne Scope-Wirkung begrenzt". Grund F16: „4 von 4 angenommen (Inventur); Vorbehalt: Findings koennen Scope festlegen". Bedingung F32: „Aufruf durch den Menschen gilt als Zustimmung zu Buendel 1; Abgrenzungskriterium („verteilten Code") dafuer geaendert (INBOX #238)". Arbeitsliste und Protokoll der Kanon-Prüfung in `stellen-abgleich.md` nachziehen.
Decision: FIXED

### R2 — Pattern Consistency — [S:Mittel × I:Hoch]
skills/CLAUDE.md:422 (F5), :434 (F17), :445 (F28), :456 (F39), :440-441 (F23, F24); stellen-abgleich.md:127 — Die Regel „liegt das Ziel quer zu einer Regel, nennt die Bedingung sie" ist uneinheitlich angewendet. Nicht genannt sind: F5 „immer Vorschlag + Bestaetigung, nie automatisch" (`idea-review`), F17 „ohne WARN ist sie eine echte Wahl" und Kanon Z7 „bei SOUND unveraendert", F28 „Pflicht-Rueckfrage" (`impl-review`), F39 „Kein Commit ohne Bestaetigung" (`commit-and-push`); F23 und F24 nennen die allgemeine Regel, aber nicht ihre Kanon-Zeile Z9 bzw. Z10. Das Protokoll führt F17 und F28 als „ohne Regel-Konflikt". Herkunft: Craft, Linse principled, non-blocking.
Fix: je Zeile die Regel an die Bedingung anhängen (F5 „…; Satz „nie automatisch" in idea-review geaendert", F17 „…; Kanon Z7 („bei SOUND unveraendert") geaendert", F28 „…; „Pflicht-Rueckfrage" in impl-review geaendert", F39 „…; „Kein Commit ohne Bestaetigung" geaendert", F23 und F24 „…; Kanon Z9 bzw. Z10 geaendert"); Protokoll in `stellen-abgleich.md` berichtigen.
Decision: FIXED

### R3 — Safety & Quality — [S:Mittel × I:Mittel]
skills/CLAUDE.md:446 (F29), :442 (F25); inbox-entwuerfe.md:50 — Die Bedingungen berufen sich auf INBOX #180 für etwas, das dort nicht steht: #180 (b) behält die Sammelfrage und streicht die Dreiwahl nur, wenn es keine Einzel-Findings gibt; der Nachtrag 2026-10-31 warnt vor weniger Hinsehen. „Liste ohne Frage angewendet" und „fester Ausgang Triage jetzt" stammen aus der Inventur. Schritt 3 der empfohlenen Reihenfolge hat damit keinen deckenden Eintrag; #180 fehlt zudem in den Abgrenzungen der Entwürfe. Herkunft: Craft, Linse principled, non-blocking; Drift (Grenzfall).
Fix: in `inbox-entwuerfe.md` einen zweiten „Hinweis für den Orchestrator" ergänzen (Nachtrag zu #180 oder vierter Entwurf — entscheidet der Mensch beim Eintragen) und die Zeile der Nachbar-Tabelle berichtigen; in F25 und F29 „(INBOX #180)" durch „(Nachtrag zu INBOX #180)" ersetzen.
Decision: FIXED

### R4 — Safety & Quality — [S:Mittel × I:Mittel]
inbox-entwuerfe.md:24 (Entwurf 2) — Die Abgrenzung nennt „#98 (Autopilot)" und „Z8 gilt weiter", verschweigt aber, dass die verbindliche Festlegung 2026-09-22 genau diesen Vorschlag abgelehnt hat (`archive/rueckfragen-erhebung/erhebung.md:359`: „keine Bündelung (#98 (f) verworfen); teuerste Rücknahme der Tabelle, L64"). Entwurf 1 legt seine Wiederöffnung offen, Entwurf 2 nicht. Herkunft: Craft, Linse principled, non-blocking.
Fix: Abgrenzung ersetzen durch „#98 (f) (derselbe Vorschlag als Unterpunkt; in der Festlegung 2026-09-22, Zeile 8, verworfen: „keine Bündelung …, teuerste Rücknahme der Tabelle, L64" — diese Idee öffnet die Entscheidung mit der Zählung 12 von 12 wieder)".
Decision: FIXED

### R5 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/CLAUDE.md:396-397 — Der Wert `Auswahlfrage` meint in der Tabelle eine Textfrage mit festen Antworten ohne `AskUserQuestion`; erklärt ist das nur in `plan.md`. Der Bestand benutzt das Wort umgekehrt: `skills/dtb-commit-and-push/SKILL.md:131` „blockierende Auswahlfrage (AskUserQuestion-Tool …)" — genau diese Stelle ist F39 = `Knopf`; ebenso `dtb-worker` und die zitierte Inventur („Auswahlfragen" = `AskUserQuestion`-Aufrufe). F12 und F19 sind bei gleicher Bauart verschieden eingestuft. Herkunft: Craft, Linse principled, non-blocking.
Fix (zwei Optionen): (a) **Empfehlung** — Wert in `Optionsfrage` umbenennen und eine Definitionszeile der Werte ergänzen (`Freitext-Frage` = offene Frage · `Optionsfrage` = feste Antworten im Text, ohne `AskUserQuestion` · `Knopf` = jede `AskUserQuestion` · `Handbefehl` = der Mensch tippt Befehle, kein Skill fragt); F12 und F19 gleich einstufen. (b) Name behalten, nur die Definitionszeile ergänzen — weniger Umbau, die Verwechslung mit Inventur und Skills bleibt.
Decision: FIXED (Option a: umbenannt in Optionsfrage, Werte im Regeltext erklaert, F12 wie F19 eingestuft)

### R6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/CLAUDE.md:404-407 (Pflege-Pflicht) — „`Heute` bekommt den neuen Stand …, `Bedingung` wird „erfuellt"" gilt ohne Einschränkung. Offen bleibt der Umbau, der das Ziel nicht erreicht, und jede `Mensch`-Zeile (Bedingung „—"). Der eigene Entwurf 2 ist dieser Fall: F22 wird umgebaut, das Ziel bleibt `Mensch`. Herkunft: Craft, Linse principled, non-blocking.
Fix: „… `Heute` bekommt den neuen Stand; ist damit das Ziel erreicht, wird `Bedingung` „erfuellt", sonst bleibt sie stehen (bei `Mensch`: „—")."
Decision: FIXED

### R7 — Architecture — [S:Mittel × I:Mittel]
skills/CLAUDE.md:389-394 — Drei Prüffragen und drei Klassen stehen nebeneinander, ohne Zuordnung, welche Antworten zu welcher Klasse führen; das Verhältnis zum Abgrenzungskriterium der Sektion steht nicht im Kanon (die Discovery sagt „ergänzen, ersetzen nichts"). Die Autoren-Pflicht verlangt die Einstufung von jedem künftigen Autor. Herkunft: Craft, Linse torvalds, non-blocking.
Fix (zwei Optionen): (a) **Empfehlung** — nur den Satz ergänzen „Das Abgrenzungskriterium oben gilt weiter und geht vor." (b) zusätzlich eine Zuordnungsregel („(3) ja → Mensch; sonst (1) ja → Code; sonst (2) ja und Eval-Set denkbar → Modell; sonst Mensch") — sie ist neu und gegen die 52 Zeilen nicht geprüft.
Decision: FIXED (Option a: nur Vorrang-Satz)

### R8 — Scope Discipline — [S:Mittel × I:Mittel]
skills/CLAUDE.md:383-384, :439-441; inbox-entwuerfe.md:16, :26; stellen-abgleich.md:155 — Der Satz „„Entwurf n" in der Tabelle meint `inbox-entwuerfe.md` im selben Ordner" kam ohne Plan-Schritt dazu (Selbstprüfung 1.5) und erzeugt eine Folgepflicht ohne Zuständigen: Der Platzhalter „Entwurf 1/2" in F22–F24 soll später durch die INBOX-Nummer ersetzt werden; drei Stellen sagen dazu Verschiedenes, die Hand-off-Liste im Plan nennt es nicht. Herkunft: Drift (EXTRA); Craft, Linse torvalds, non-blocking.
Fix: in der Kopfzeile von `inbox-entwuerfe.md` ergänzen: „Nach dem Eintragen ersetzt der Orchestrator in `skills/CLAUDE.md` (F22, F23, F24) „Entwurf n" durch die vergebene Nummer und streicht dort den Satz „Entwurf n … meint …"."; die Halbsätze in Zeile 16 und 26 streichen; den Punkt in den Hand-off aufnehmen.
Decision: FIXED

### R9 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/CLAUDE.md:440 (F23), :442 (F25), :443 (F26), :446 (F29), :456 (F39) gegen :309 — Die Gründe lauten nur „immer X (Inventur)", also Häufigkeit. Dieselbe Sektion schließt diesen Maßstab aus: „Massstab sind die Ruecknahmekosten der Folge, nicht die Haeufigkeit der Abweichung". F24 macht es richtig („…, vor dem Push umkehrbar"). Herkunft: Craft, Linse principled, non-blocking.
Fix: je Grund die Umkehrbarkeit voranstellen (z. B. F23 „Staging-Set lokal umkehrbar; immer „nur geplantes Set" (Inventur)"; F39 „Commit lokal umkehrbar, Push nicht — nur mit Opt-in (#199)").
Decision: FIXED

### R10 — Architecture — [S:Niedrig × I:Mittel]
skills/CLAUDE.md:336 gegen :400-401 — `Heute` spiegelt für 13 Zeilen mit Schlüssel die Spalte „Jetzt (Form)" der „Verbindlichen Zuordnung (v1)". Die Vorrang-Regel steht nur im neuen Abschnitt; wer dort Z14 ändert, erfährt nichts von F7 und F15. Die Datei verlangt für solche Spiegel einen Hinweis an der Quelle („Kopplungs-Hinweise: Spiegel mitziehen und verifizieren"). Herkunft: Craft, Linse torvalds, non-blocking.
Fix: eine Zeile unter `### Verbindliche Zuordnung (v1)`: „Wer hier eine Zeile aendert, zieht `Heute` der F-Zeilen mit demselben Schluessel mit („Drei Klassen je Frage-Stelle")."
Decision: FIXED

8 weitere Findings unterhalb des Caps (erneut ausfuehren nach Behebung)

## Info
1 Workflow-Artefakte im Diff, bekannt — nicht bewertet
Byte-Grenze des Abschnitts: nach den Fixes 12449 Byte; der Plan setzte 12000. Entscheidung des Menschen 2026-12-04: Grenze auf 12500 gehoben (Abweichung vom Plan, vermerkt in `stellen-abgleich.md`).
Folge-Schritt Platz (in der Sammelliste bestätigt): elfmal „ergaenzt 2026-12-04, ohne Beleg" durch einen Satz im Regeltext ersetzt.

## Triage-Abschluss (2026-12-04)
10 Fixed · 0 Lesson · 0 Skipped — Fixes uncommittet im Arbeitsbaum. Nach den Fixes liefen die Prüfungen beider Phasen erneut grün (Byte-Grenze siehe oben). Die 8 Findings unterhalb des Caps sind nicht behandelt.
