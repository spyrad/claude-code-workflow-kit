# Implementierungsplan: impl-review-weniger-rueckfragen

**Erstellt:** 2026-12-28
**Feature-Spec:** `features/impl-review-weniger-rueckfragen/spec.md`
**Geschaetzte Dauer:** ca. 45–65 min Arbeitszeit von Claude, ohne Wartezeit auf den Menschen
**Status:** Reviewed (plan-review 2026-12-28: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Ausgangswert messen | ca. 5 min | Geplant |
| Phase 2 | Triage umbauen, Kanon nachziehen | ca. 10 min | Geplant |
| Phase 3 | Nachspielen und proben | ca. 30–45 min | Geplant |

Kurzpfade in diesem Plan: `{change}` = `dtb-project/project-workflows/features/impl-review-weniger-rueckfragen`, `{wf}` = `dtb-project/project-workflows`. Alle Kommandos laufen im Wurzelordner des Worktrees in Git Bash.

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-impl-review/SKILL.md` | 606 Zeilen, CRLF. Schritt 1d bietet die Weiter-Triage an; Schritt 8 Dreiwahl (Z. 459) schreibt `review.md` in jedem Ausgang; Schritt 9 hat zwei Durchgänge: Einzel-Findings (`S:Hoch`, FAIL-Achse oder zwei Fix-Optionen) und Sammelliste. Die Sammelliste hat drei Optionen, die Einzelfrage schon vier (Höchstzahl des Dialogs) |
| `skills/CLAUDE.md` | CRLF. Kanon-Zeile 13; Klassen-Zeilen F25–F29; Summen Code 21 · Modell 6 · Mensch 34 (nachgezählt) |
| `skills/dtb-implement/SKILL.md` | Das Sammel-Gate sammelt Review-Fixes über Findings mit `Decision: FIXED` — nur lesen. Die heutige Form `LESSON` (+ ggf. `FIXED`) ist dafür nicht eindeutig |
| `{wf}/archive/frage-stellen-inventur/stellen-abgleich.md` | Herkunft von F25–F29, nur lesen |
| `{wf}/archive/frage-stellen-inventur/inbox-entwuerfe.md` | Hinweis zu F25 und F29, nur lesen |
| `C:/Users/damia/Desktop/Projekte/mega.dev/scripts/chain-metrics.py` | Zählt `AskUserQuestion`-Aufrufe je Lauf ohne Quelle, nur lesen. Leselogik (Sitzung, Segment, Slash-Befehl) ist als Vorbild nutzbar |

**Vorab gesehen (Sichtung 2026-12-28, ersetzt Phase 1 nicht):** 12 Läufe in 11 Sitzungen, rund 5,5 Aufrufe je Lauf. Jeder Lauf hatte genau eine Dreiwahl. Der größte Anteil sind Einzelfragen zu schweren Findings mit einer Fix-Option. In einem Lauf standen bis zu vier Fragen in einem Aufruf.

---

## Phase 1: Ausgangswert messen

### Ziel
Belegen, welche Fragen heute wie oft kommen, bevor etwas geändert wird. **Zuerst ausführen:** Sitzungs-Protokolle werden nach etwa 30 Tagen gelöscht, die ältesten Läufe stammen vom 2026-11-30.

### Schritte

#### Schritt 1.1: Auswerte-Skript, Teil `messen`
- **Zweck:** Fragen je Lauf nach Quelle zählen
- **Dateien:** `{change}/auswertung.py` (neu)
- **Input:** alle `~/.claude/projects/*/*.jsonl` (alle Projektordner, auch die der Worktrees), Leselogik nach `chain-metrics.py`
- **Output:** Markdown-Tabelle je Lauf: Aufrufe, Einzelfragen, Quelle. Quellen am Muster der Optionen erkannt: Dreiwahl, Einzel mit einer Fix-Option, Einzel mit zwei Fix-Optionen, Sammelliste, Lektion-Rückfrage, Zweit-Prüfer-Freigabe, Überschreib-Schutz, Sonstiges. Kopf nennt Zahl der gelesenen Ordner, Sitzungen und Läufe; 0 Läufe → Abbruch mit Fehlercode, ebenso wenn die Summe der Quellen nicht der Zahl der Einzelfragen entspricht. Der Anteil „Sonstiges" steht im Kopf. Ausgabe-Encoding im Skript auf UTF-8 setzen
- **Für das spätere Nachmessen:** `--seit {Datum}` filtert nach dem Start des Laufs, nicht nach der Datei. Auch die neuen Fragen werden erkannt (`Alle wie vorgeschlagen` = Block, Sammelliste mit `Später`). Als Warnsignal zählt das Skript, wie oft im Block „Einzeln durchgehen" oder eine Abweichung je Nummer gewählt wurde
- **Datenschutz:** Das Repo ist öffentlich. Ausgabe enthält nur Zahlen und eine laufende Nummer je Lauf, der Zeitraum steht einmal im Kopf; keine Fragetexte und keine Projektnamen. Teil `datenschutz {Dateien}` gleicht Dateien gegen die Projektnamen aus `~/.claude/projects/` ab (ausgenommen dieses Repo und `mega.dev`) und meldet nur die Trefferzahl; 0 gelesene Namen → Fehlercode

#### Schritt 1.2: Messen und einordnen
- **Zweck:** Ausgangswert festhalten
- **Dateien:** `{change}/messung.md` (neu)
- **Input:** Ausgabe von 1.1
- **Output:** Tabelle nach Quelle, Schnitt je Lauf (Aufrufe wie bei `chain-metrics.py`, daneben Einzelfragen), Sorte je Quelle (Bestätigung / steht schon in Spec oder Plan / echte Entscheidung). „Sonstiges" wird von Hand gesichtet und nur als allgemeine Sorte notiert, ohne Fragetexte, Projekt-, Personen- oder Ordnernamen. Abweichungen von der Vorab-Sichtung oben (12 Läufe, je eine Dreiwahl) werden erklärt

#### Schritt 1.3: Nebenwirkungen der entfallenden Fragen auflisten
- **Zweck:** Jede gestrichene Frage fängt nebenbei Fehler ab; die müssen im neuen Ablauf behandelt sein
- **Dateien:** `{change}/messung.md` (Abschnitt `## Was die Fragen nebenbei abfangen`)
- **Input:** Schritt 8 und 9 des heutigen Skills
- **Output:** je entfallender Frage: was sie abfängt, wo der neue Ablauf es behandelt (mindestens: `review.md` wird vor der ersten Frage geschrieben; Report ist vor dem ersten Fix lesbar; Ausstieg ohne Fix bleibt möglich; veralteter Review-Stand bei der Wiederaufnahme wird erkannt)

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

### Deliverables
- [ ] `auswertung.py` mit den Teilen `messen` und `datenschutz`
- [ ] `messung.md` mit Ausgangswert und Nebenwirkungen

### Checkpoint-Kriterien

#### Automated
- [ ] Skript läuft durch und findet Läufe — `python -B dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/auswertung.py messen > /dev/null; echo $?` → `0`
- [ ] Beide Abschnitte vorhanden — `grep -cE '^## (Ausgangswert|Was die Fragen nebenbei abfangen)' dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/messung.md` → `2`
- [ ] Keine fremden Projektnamen — `python -B dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/auswertung.py datenschutz dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/messung.md` → `Treffer: 0`

---

## Phase 2: Triage umbauen, Kanon nachziehen

### Ziel
Der neue Ablauf steht in `skills/dtb-impl-review/SKILL.md`, der Kanon beschreibt ihn richtig.

### Schritte

#### Schritt 2.1: Einstieg ohne Dreiwahl
- **Zweck:** Triage startet direkt nach dem Report
- **Dateien:** `skills/dtb-impl-review/SKILL.md` (Frontmatter `argument-hint`, Schritt 1a, Schritt 1d, Schritt 8)
- **Input:** Ausgangswert und Nebenwirkungen aus Phase 1
- **Output:** Schritt 8: `review.md` schreiben, dann ohne Frage weiter mit Schritt 9. Schritt 1d: bei `^Decision: PENDING` direkt Schritt 9; die erste Frage beginnt im Fragetext mit `{N} offene Findings aus dem letzten Review — „neu" eintippen = frisches Review`. **Zwei Wege zu „neu":** als Argument `/dtb:impl-review {slug} neu` (Schritt 1a und `argument-hint` ergänzen, mit `phase N` kombinierbar) oder als Freitext in der ersten Frage. Überschreib-Schutz bleibt unverändert und greift bei „neu". **Stand-Prüfung beim Fortsetzen:** je Finding Inhaltsvergleich der betroffenen Datei gegen `Geprueft bis` (`git -C '{root}' diff --quiet {SHA} -- '{Datei}'`, je Repo; leere oder unbekannte SHA gilt als geändert). Unverändert → normal in Block oder Liste. Geändert → Durchgang 2, einzeln mit Vorschau und der Zeile `⚠ Code seit dem Review geändert` im Fragetext. Änderungen durch schon angewendete Fixes desselben Reviews (`Decision: FIXED`) zählen nicht als Abweichung. „ohne Dreiwahl" im 0-Findings-Fall umformulieren

#### Schritt 2.2: Drei Durchgänge in Schritt 9
- **Zweck:** Bestätigungen bündeln, Entscheidungen einzeln lassen
- **Dateien:** `skills/dtb-impl-review/SKILL.md` (Schritt 7 Schreibweise der Fix-Optionen, Schritt 9)
- **Input:** Spec, Abschnitt „Geklaerte Anforderungen"
- **Output:** drei Durchgänge mit festen, einzeiligen Überschriften:
  - `**Durchgang 1 — Block**`: schwere Findings (`S:Hoch` oder FAIL-Achse) mit einer Fix-Option, ohne die nur vom Zweit-Prüfer gemeldeten (`nur {Modell}`, `nicht verortbar`), je Frage höchstens 6, nach Severity; je Finding Nummer, Problem-Zeile, Lösungs-Zeile im Fragetext. Optionen `Alle wie vorgeschlagen (Vorschlag)` · `Einzeln durchgehen` · `Später`. Freitext je Nummer gilt nur für diese Nummer. Genau ein Finding (auch als Rest) → Einzelfrage mit Vorschau
  - `**Durchgang 2 — Einzeln**`: Findings mit zwei Fix-Optionen, schwere Findings nur vom Zweit-Prüfer, Findings mit seither geändertem Code, früher nicht anwendbare Fixes, dazu alle aus „Einzeln durchgehen"; Optionen wie heute, Vorschau wie heute, im Fragetext der Hinweis `„später" eintippen = hier aufhören`
  - `**Durchgang 3 — Liste**`: Sammelliste wie heute, Liste im Fragetext, vierte Option `Später`
  - **Zwei Fix-Optionen erkennen:** Schritt 7 schreibt sie künftig fest als `Option A (Empfehlung): … Option B: …` in der vorhandenen `Fix:`-Zeile. Teile eines einzigen Fixes, z. B. „(a) … (b) …", sind eine Option. Im Zweifel gilt ein Finding als zwei Optionen und kommt einzeln
  - je Dialog genau eine Frage, nie mehrere Findings als getrennte Fragen in einem Aufruf
  - Mengenprobe vor der ersten Frage: Block + Einzeln + Liste = Zahl der offenen Findings

#### Schritt 2.3: Ausgänge „Später", Fehlschlag und Lektion
- **Zweck:** Kein Finding geht verloren, kein Fix wird geraten
- **Dateien:** `skills/dtb-impl-review/SKILL.md` (Schritt 9, Frontmatter `produces` um `features/*/plan.md`)
- **Input:** Spec, Randfälle
- **Output:**
  - „Später" beendet die Triage; alles noch nicht Entschiedene bleibt `PENDING`, dann der vorhandene Abschluss
  - Fix nicht anwendbar → Zeile `⚠ F{n} nicht angewendet: {Grund}`, Feld `Decision: PENDING (nicht anwendbar: {Grund})`, übrige laufen weiter. Der nächste Aufruf zeigt das Finding einzeln mit Grund
  - Fix bricht nach der ersten Änderung ab → nur die eigenen Teiländerungen zurücknehmen, nie die ganze Datei per Git zurücksetzen; geht das nicht, die geänderten Stellen in der ⚠-Zeile nennen
  - Verlangt der Fix beim Anwenden mehr, als die gezeigte Zeile sagt → nicht anwenden, sondern einzeln mit Vorschau zeigen
  - Lektion: Fix folgt ohne Rückfrage; Rückfrage „Fix trotzdem anwenden?" nur bei zwei Fix-Optionen oder einem Finding nur vom Zweit-Prüfer. Bleibt es ohne Fix: `Decision: LESSON`. Die eigenen Rückfragen von `dtb:lesson` bleiben und zählen nicht als Triage-Frage
  - Die Meldung folgt dem echten Ergebnis von `dtb:lesson`:
    - geschrieben → `→ F{n}: Lektion erfasst, Fix angewendet`, `Decision: FIXED (Lektion erfasst)`
    - Abbruch im Worktree → Zeile unter `## Lektion-Kandidaten` in `plan.md` (Format wie `dtb:impl-plan`), `→ F{n}: Lektion vorgemerkt, Fix angewendet`, `Decision: FIXED (Lektion vorgemerkt)`; ohne `plan.md` stattdessen eine ⚠-Zeile mit dem fertigen `/dtb:lesson`-Befehl und `Decision: FIXED`
    - Dublette, vom Menschen abgebrochen → `→ F{n}: Fix angewendet, Lektion steht schon in {Fundstelle}`, `Decision: FIXED`

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

#### Schritt 2.4: Restlichen Skilltext angleichen
- **Zweck:** Keine Stelle beschreibt noch den alten Ablauf
- **Dateien:** `skills/dtb-impl-review/SKILL.md` (Einleitung, Aufzählung der `Decision:`-Werte in Schritt 8, Einstieg und Abgrenzung Einzel/Sammel in Schritt 9, „Nie ohne sichtbare Liste", Abschluss-Summary, Richtlinien „Read-Only ausser Triage-Fix" samt Vormerkung in `plan.md`)
- **Input:** neuer Text aus 2.1–2.3
- **Output:** Einleitung nennt Block, Einzelfragen und Liste; Abschluss-Summary `{X} Fixed (davon {L} mit Lektion) · {Y} Lesson · {Z} Skipped · {P} offen`; Selbstprüfung des ganzen Schritts 9 gegen die Spec; CRLF bleibt erhalten

#### Schritt 2.5: Kanon in `skills/CLAUDE.md`
- **Zweck:** Pflege-Pflicht für geänderte Frage-Stellen
- **Dateien:** `skills/CLAUDE.md`
- **Input:** neuer Ablauf
- **Output:**
  - Zeile 13: neue Form (Block im Fragetext, zwei Fix-Optionen und schwere Findings nur vom Zweit-Prüfer einzeln, Liste mit `Später`), Zusatz in der Legende der Tabelle
  - F25: Heute „entfallen", Bedingung „erfuellt"
  - F26: Heute „Knopf (Block, höchstens 6 je Frage)", Ziel und Bedingung unverändert
  - F28: Heute „Stille Anzeige", Bedingung „erfuellt"
  - F29: Heute ergänzt um `Später`; im Grund: Entscheid 2026-12-28, die Frage bleibt vorerst
  - F62 neu: „Fix trotzdem anwenden?" bei zwei Fix-Optionen oder Finding nur vom Zweit-Prüfer, Freitext-Frage, Mensch, Grund: der Fix wäre geraten
  - Durchgangs-Nummern in F26, F27, F29 anpassen; Datumssatz zu den ergänzten Zeilen; Summen Code 21 · Modell 6 · Mensch 35

### Deliverables
- [ ] Umgebauter Skill
- [ ] Nachgezogener Kanon

### Checkpoint-Kriterien

#### Automated
- [ ] Dreiwahl ist weg — `grep -cE 'Speichern & spaeter|Nur speichern|Dreiwahl' skills/dtb-impl-review/SKILL.md` → `0`
- [ ] Drei Durchgänge — `grep -cE '^\*\*Durchgang [123] — (Block|Einzeln|Liste)\*\*' skills/dtb-impl-review/SKILL.md` → `3`
- [ ] Vorlage von `review.md` unverändert — `git diff $(git merge-base master HEAD) -- skills/dtb-impl-review/SKILL.md | grep -cE '^[-+](Decision: PENDING|### F1 |Gesamt-Verdikt: )'` → `0`
- [ ] Lint grün — `python scripts/lint-skills.py` → Exit 0, `0 FEHLER`
- [ ] Klassen gezählt — `grep -cE '^\| F[0-9]+ \|.*\| Mensch \|' skills/CLAUDE.md` → `35`, dieselbe Zählung mit `Code` → `21`, mit `Modell` → `6`
- [ ] Nur geplante Skill-Dateien geändert — `git diff --name-only $(git merge-base master HEAD) -- skills scripts` → genau `skills/CLAUDE.md` und `skills/dtb-impl-review/SKILL.md`
- [ ] Zeilenenden erhalten — `python -c "import sys;print(all(open(f,'rb').read().count(b'\n')==open(f,'rb').read().count(b'\r\n') for f in sys.argv[1:]))" skills/dtb-impl-review/SKILL.md skills/CLAUDE.md` → `True`

---

## Phase 3: Nachspielen und proben

### Ziel
Zeigen, dass der neue Ablauf weniger fragt und nichts verliert: an 3 gespeicherten Reviews und an gebauten Fällen, jeweils mit frischen Test-Agenten und dem echten Skilltext.

### Schritte

#### Schritt 3.1: Testaufbau
- **Zweck:** Proben, die nichts verraten und nichts nach außen schicken
- **Dateien:** nur im Scratchpad, keine Datei im Repo
- **Input:** drei vorab festgelegte Reviews, gewählt nach Abdeckung und nicht nach Ergebnis:
  - `{wf}/features/phasen-commit-stille-anzeige/review.md` (sechs schwere Findings, voller Block)
  - `{wf}/features/manual-gate-am-ende/review.md` (Block, zwei Fix-Optionen und Liste; Prüffall: F2 hat zwei Optionen, F6 nur eine)
  - `{wf}/archive/nicht-ausfuehrbar-zustand/review.md` (kein Block, zweimal zwei Fix-Optionen)
- **Output:**
  - Wegwerf-Klone am Stand `Geprueft bis`, `review.md` auf `PENDING` zurückgesetzt, in jedem Klon zuerst `git remote remove origin`
  - Kopie von `skills/dtb-impl-review/SKILL.md` aus dem Repo im Scratchpad; die Agenten bekommen nur diesen Pfad, nie die installierte Kopie
  - Attrappe für den Knopf: schreibt je Frage eine Zeile mit Wortlaut, Optionen, Finding-Nummern und Repo-Stand und gibt vorbereitete Antworten
  - Soll-Ergebnisse in einer Datei außerhalb der Klone; die Agenten kennen sie nicht

#### Schritt 3.2: Verhaltensprobe mit frischen Agenten
- **Zweck:** Prüfen, dass der Skilltext so wirkt wie geplant
- **Dateien:** Wegwerf-Klone aus 3.1
- **Input:** Testaufbau aus 3.1
- **Output:** fünf Läufe in sieben Sitzungen, dazu eine eingeplante Wiederholungsrunde nach Korrekturen:
  - A (drei Sitzungen): die drei Reviews, überall die vorgeschlagene Antwort. Fixes werden nur mitgeschrieben, die `Decision:`-Einträge sind echt
  - B: „Später" im Block; danach ein Commit, der eine betroffene Datei ändert; erneuter Aufruf → deren Findings einzeln mit Vorschau und ⚠-Zeile, die übrigen im Block. Dort „später" als Text in der Einzelfrage, zuletzt „neu" → Überschreib-Schutz greift
  - C: gebautes Review mit 8 schweren Findings (6 + 2), echte Fixes: im ersten Block `3 Skip`, ein nicht anwendbarer Fix, der halb durchläuft, einmal Lektion bei einer Fix-Option; im zweiten Block „Einzeln durchgehen"
  - D: im verlinkten Worktree eines Klons, echte Fixes: genau ein schweres Finding mit Lektion (muss vorgemerkt werden), eine Lektion bei zwei Fix-Optionen, ein schweres Finding nur vom Zweit-Prüfer, `Später` in der Liste
  - E: kleines Wegwerf-Repo mit Plan und SHA, ohne `review.md`, kompletter Aufruf → `review.md` liegt vor der ersten Frage auf der Platte, die erste Frage ist schon die Triage. Kann ein Test-Agent keine eigenen Unter-Agenten starten, läuft E als eigene Sitzung mit `claude -p`
- Danach im Sitzungs-Verlauf prüfen, dass kein Agent Plan, Spec oder Soll dieses Changes gelesen hat; sonst zählt der Lauf nicht

#### Schritt 3.3: Protokoll, Vergleich und Hand-off-Notiz
- **Zweck:** Belege dauerhaft ablegen, Nachmessen nicht vergessen
- **Dateien:** `{change}/probe-protokoll.md` (neu)
- **Input:** Mitschriebe aus 3.2
- **Output:**
  - Tabelle je Review aus Lauf A: Fragen alt (1 Dreiwahl + Einzel-Findings + 1 Liste), Fragen neu (Zeilen im Mitschrieb), Mengenprobe: jedes Finding genau einmal entschieden; darunter die Zeile `Schnitt neu: {Zahl mit zwei Nachkommastellen}`
  - Tabelle je Lauf mit Soll, Ist und Ergebnis, geprüfte Fassung als SHA. Wird der Skilltext danach noch geändert, die betroffenen Läufe und den Normalfall A wiederholen
  - Abschnitt `## Hand-off` mit fertigem INBOX-Text: Fragen je Lauf an echten Läufen nachmessen mit `auswertung.py messen --seit {Tag der Verteilung}`, spätestens 30 Tage nach der Verteilung (danach sind die Protokolle gelöscht), Vergleichswert aus `messung.md`

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung

### Deliverables
- [ ] `probe-protokoll.md` mit Vergleich, Läufen und Hand-off-Text

### Checkpoint-Kriterien

#### Automated
- [ ] Höchstens 3 Fragen im Schnitt — `grep -cE '^Schnitt neu: ([0-2],[0-9]{2}|3,00)$' dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/probe-protokoll.md` → `1`
- [ ] Alle fünf Läufe bestanden — `grep -cE '^\| Lauf [ABCDE] \|.*\| ok \|$' dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/probe-protokoll.md` → `5`
- [ ] Nachmessen festgehalten — `grep -cE '^## Hand-off$' dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/probe-protokoll.md` → `1`
- [ ] Keine fremden Projektnamen — `python -B dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/auswertung.py datenschutz dtb-project/project-workflows/features/impl-review-weniger-rueckfragen/probe-protokoll.md` → `Treffer: 0`
- [ ] Lint grün — `python scripts/lint-skills.py` → Exit 0, `0 FEHLER`

#### Manual
- [ ] Probe-Dialog Block: die sechs echten schweren Findings aus `phasen-commit-stille-anzeige/review.md` (F1, F2, F3, F4, F6, F10) sind vollständig sichtbar, und die zwei Zeilen je Finding reichen für ein Ja (Claude öffnet den Dialog am Sammel-Gate, er ändert nichts)
- [ ] Probe-Dialog Liste: 15 Findings in echter Textlänge sind vollständig sichtbar; wenn nicht, bekommt auch die Liste eine Obergrenze je Frage
- [ ] Die Vergleichstabelle in `probe-protokoll.md` überzeugt: weniger Fragen, kein Finding verloren

---

## Rueckweg

Der Skill wirkt nach `dtb:kit-sync` sofort in allen Projekten. Zurück geht es per Pull Request mit einem Revert von `skills/dtb-impl-review/SKILL.md` und `skills/CLAUDE.md`, danach `/dtb:kit-sync sync` auf jedem Rechner. Offene `review.md`-Dateien bleiben lesbar, ihr Format ändert sich nicht.

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Reihenfolge der Durchgänge | zwei Fix-Optionen vor oder nach dem Block | nach dem Block, vor der Liste | Annahme, nicht in der Discovery: Dort steht nur „erst der Block, danach die Liste" |
| „Später" bei der Einzelfrage | Option ersetzen oder per Text | per Text, Hinweis im Fragetext | Annahme, nicht in der Discovery: Die Einzelfrage hat schon vier Optionen, mehr erlaubt der Dialog nicht |
| Einzelne Nummern im Block abweichend beantworten | nur über „Einzeln durchgehen" oder auch per Text | auch per Text, z. B. `3 Skip` | Annahme, nicht in der Discovery: Freitext ist im Dialog ohnehin möglich und braucht eine Bedeutung |
| Liste der leichten Findings | im Chat davor oder im Fragetext | im Fragetext | Annahme, nicht in der Discovery: Dort steht der Fragetext nur beim Block; das Erfolgskriterium verlangt Sichtbarkeit für jedes Finding |
| Wiederaufnahme offener Findings | anbieten oder direkt fortsetzen | direkt fortsetzen; „neu" als Argument oder Freitext in der ersten Frage führt zum frischen Review | Entscheid im plan-review 2026-12-28; der Hinweis steht im Fragetext, weil Text vor dem Dialog gekürzt ankommen kann |
| Code seit dem Review geändert | direkt fortsetzen, einmal fragen oder betroffene einzeln zeigen | betroffene einzeln mit Vorschau | Entscheid im plan-review 2026-12-28: Die gestrichene Rückfrage fing den veralteten Stand nebenbei ab |
| Schwere Findings nur vom Zweit-Prüfer | im Block oder einzeln | einzeln mit Vorschau | Entscheid im plan-review 2026-12-28: In der Liste stehen fremde Findings auf Skip, im Block hätten die schweren den lockereren Default |
| Lektion lässt sich nicht erfassen | Finding offen lassen, Befehl ausgeben oder vormerken | Fix anwenden, Lektion unter `## Lektion-Kandidaten` in `plan.md` vormerken | Entscheid im plan-review 2026-12-28: `dtb:no-loss-check` und der Checkpoint lesen die Stelle schon |
| Nachweis für „höchstens 3 Fragen" | Nachspiel-Skript oder Probelauf | Probelauf A mit dem echten Skilltext | Entscheid im plan-review 2026-12-28: Ein Skript prüfte nur seine eigene Nachbildung der Regeln |
| Feld nach Lektion mit Fix | `LESSON` + `FIXED` oder `FIXED (Lektion erfasst)` | `FIXED (Lektion erfasst)` | `dtb:implement` sucht `Decision: FIXED`; Klammer-Zusätze gibt es dort schon |
| Zählgröße | Aufrufe oder Einzelfragen | Aufrufe, Einzelfragen daneben | Vergleichbar mit den 4,2 aus der Idee; im neuen Ablauf ist beides gleich |
| Ort des Skripts | `scripts/` oder Change-Ordner | Change-Ordner | In der Discovery festgelegt; wird nicht verteilt |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Auswerte-Skript Teil messen — `6ebde9f`
- [x] 1.2 Messen und einordnen — `6ebde9f`
- [x] 1.3 Nebenwirkungen auflisten — `6ebde9f`
- [x] 2.1 Einstieg ohne Dreiwahl — `3c4d4d1`
- [x] 2.2 Drei Durchgänge — `3c4d4d1`
- [x] 2.3 Später, Fehlschlag, Lektion — `3c4d4d1`
- [x] 2.4 Restlichen Skilltext angleichen — `3c4d4d1`
- [x] 2.5 Kanon nachziehen — `3c4d4d1`
- [x] 3.1 Testaufbau — `5137b83`
- [x] 3.2 Verhaltensprobe — `5137b83`
- [x] 3.3 Protokoll und Vergleich — `5137b83`

---

## Umsetzung

Umsetzung mit `/dtb:implement impl-review-weniger-rueckfragen` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/impl-review-weniger-rueckfragen/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2026-12-28
- Stand: `d710e22`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 3 manuelle Pruefungen, davon 0 nicht ausfuehrbar
