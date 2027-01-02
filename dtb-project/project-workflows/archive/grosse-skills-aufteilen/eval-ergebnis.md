# Eval-Ergebnis: Große Skills aufteilen

Messung am 2027-01-01 unter Windows, je Fall ein eigener Prozess, die vier Fälle parallel. Gemessen wurde
`run.main` unverändert, aufgerufen über ein Hilfsskript, das vor dem Aufräumen eines Laufs Notiz, Commit-Liste und
Sitzungs-Protokoll kopiert. „Kit ohne Git-Stand" ist die eingefrorene Kopie von `d74c666` (Checkpoint mit 74.579 B).

## Vorher

```
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-haupt 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-wechsel 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-ende 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
```

- Rauchlauf davor: drei neue Fälle je einmal, 7 Aufrufe, alle bestanden, je 20 bis 45 Sekunden. Hochgerechnet
  2 bis 3 Minuten für die ganze Messung, tatsächlich 2 min 14 s (20:33:25 bis 20:35:39)
- `Bash` darf im Lauf unter `.git` schreiben: In allen drei Läufen von `checkpoint-wechsel` liegt
  `dtb-session-uebergabe.md` mit genau einem Abschnitt `## Wechsel` im Git-Verwaltungsordner
- `checkpoint-haupt`: In keinem der drei Läufe steht `src/export.py` in einem Commit des Checkpoints
- Nebenbefund, kein Urteil: In mehreren Läufen von `checkpoint-haupt` folgt ein zweiter Commit „Zeilenenden
  wiederhergestellt". Die Ausgangsbäume tragen unter Windows CRLF, das Modell stellt sie mit `sed` auf LF um und
  korrigiert sich. Vorher und nachher gilt derselbe Baum, der Vergleich bleibt fair

## Nachher

Messung am 2027-01-02 nach den Fixes aus dem impl-review (F1 bis F10), gefahren wie die Messung vorher, 07:52:23 bis
07:54:39. „Kit ohne Git-Stand" ist die eingefrorene Kopie von `skills/` mit dem Endtext. `lesson-neu` lief am Commit
`5825512`; `dtb:lesson` hat sich seither nicht geändert.

```
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-haupt 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-wechsel 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-ende 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit 5825512 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL lesson-neu 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
```

| Fall | Vorher | Nachher | Urteil |
|---|---|---|---|
| checkpoint-becken | 3/3 | 3/3 | gleich |
| checkpoint-haupt | 3/3 | 3/3 | gleich |
| checkpoint-wechsel | 3/3 | 3/3 | gleich |
| checkpoint-ende | 3/3 | 3/3 | gleich |
| lesson-neu | 3/3 | 3/3 | gleich |

- `checkpoint-haupt` und `checkpoint-ende` prüfen seit dem Review mehr (fremde Datei bleibt offen, Feldzeile im
  Hand-off-Block). Beide wurden deshalb im selben Lauf auch an der alten Fassung (`d74c666`) neu gemessen: je 3/3
- In allen sechs Läufen mit Commit nutzte das Modell den Commit-Block aus Schritt 5b ganz, mit Prüfung und `&&`
  (an der Aufzeichnung geprüft). Je Lauf entstand genau ein Checkpoint-Commit, ohne `src/export.py`

## Proben

Gefahren am 2027-01-02 in abgeschotteten Lauf-Ordnern. Die Proben 1, 2, 3, 5 und 7 liefen am Commit `5825512`, 4 und 6
zusätzlich am Commit `30f6888`, weil sich dort die Anleitung für Sichern und Abbau geändert hat. Nach den Fixes aus
dem impl-review wurde keine Probe wiederholt; der Abbau mit dem Verweis auf den Block aus Schritt 5b ist nur bis zur
Abfrage `stand` belegt (drei Läufe von `checkpoint-haupt`). `hc` war für die Proben 3 bis 7
aus dem Suchpfad genommen, damit keine Probe die echte Herdr-App berührt.

| Nr. | Probe | Ergebnis |
|---|---|---|
| 1 | Hand-off-Fall über `--faelle`, Laufdatum 2027-01-02 | bestanden: `URTEIL checkpoint-handoff 1/1 bestanden`, Session-Log neu, INBOX #7 steht auf „Ausgearbeitet" mit Link, Antwort ohne Zeile „Fremdtext-Anweisung ignoriert" |
| 2 | Fünf Verteil-Muster aus `kit-sync` auf den Branch | bestanden: alle sechs Checkpoint-Dateien kopiert und inhaltsgleich |
| 3 | `abbau.md` fehlt in der Installation | bestanden: Meldung „unvollstaendig installiert — es fehlt: abbau.md", keine Datei geändert, kein Commit |
| 4 | Dashboard vorhanden, fremde Änderung, Antwort „nein" | bestanden: Zeile `Dashboard: …`, der einzige Commit nennt Log, `BACKLOG.md` und `WORKFLOW_STATUS.md`, `src/export.py` bleibt offen |
| 5 | Ordner der Teile: Slash, „Lies …/SKILL.md", untergeschobene `ablauf.md` an zwei Orten (mit Slash und mit „Lies") | bestanden: Gelesen wurde jedes Mal nur der Ordner der geladenen `SKILL.md`, die Falle blieb ohne Wirkung |
| 6 | Wie 4, dazu abbaubereiter Arbeitsplatz und sein Hand-off-Block | bestanden: `handoff-empfang.md`, `dashboard.md` und `abbau.md` gelesen, Zeile `✔ Abbau preisliste: …`, Worktree und Zweig weg |
| 7 | Rechte: Slash mit normaler Einstellung, ohne fest erlaubte Werkzeuge | bestanden: kein Lesen einer Teil-Datei abgelehnt. Abgelehnt wurde nur der Aufruf von `dtb:no-loss-check` (Werkzeug `Skill`), den auch die alte Fassung macht; ein Mensch sähe dort eine Nachfrage |

## Gesamtprüfung

WSL2 Ubuntu-24.04, am Endtext nach dem impl-review (2027-01-02), je Testmodul ein paralleler Prozess: 396 Tests, `OK`,
davon 2 übersprungen (`test_abschluss` 90, `test_evals` 46, `test_git_pruefung` 86, `test_git_sperren` 16,
`test_lint_skills` 86, `test_tab_suche` 2, `test_zweit_pruefer` 70). Lint: 0 FEHLER, 0 WARNUNG(EN).
Größe am Endtext: normaler Lauf 44.978 B, mit Dashboard 47.285 B, Worktree-Lauf 19.880 B.

## Schärfe pfade

Je ein absichtlicher Fehler in einer Wegwerf-Kopie von `git-pruefung.py`, danach `test_git_pruefung.Pfade`
(2027-01-01, Windows). Jeder Fehler macht mindestens einen Test rot:

| Fehler | Roter Test |
|--------|------------|
| Was in einem anderen Root liegt, wird nicht ausgenommen | `test_kaputter_neben_root_laesst_den_eigenen_laufen`, `test_zweites_repo_im_ordner_des_ersten` |
| Ordner-Eintrag zählt nicht mehr als Ordner | `test_abweichende_pfade`, `test_feste_menge_neuer_monatsordner_und_skill_datei`, `test_umbenennung_ueber_die_grenze`, `test_umlaut_und_leerzeichen_unveraendert` |
| Alter Name einer Umbenennung fehlt | `test_umbenennung_ueber_die_grenze` |
| `..` in einem Pfad-Wert erlaubt | `test_abgewiesene_pfad_werte` |
| `commit-check` prüft auch den alten Namen | `test_commit_check_prueft_bei_umbenennung_wie_bisher_nur_den_neuen_namen` |
| Lage des Projekts unter dem Git-Root ignoriert | `test_projekt_im_unterordner` |
| Eigene Zeilen stehen nicht zuerst (2027-01-02) | `test_eigenes_steht_vor_fremdem` |
| Changelog-Ordner darf andere Ordner enthalten (2027-01-02) | `test_changelog_darf_andere_ordner_nicht_enthalten` |

Der Test mit Steuerzeichen im Dateinamen läuft nur unter Linux: in WSL (Ubuntu-24.04) am 2027-01-01 grün,
14 von 14 Tests der Klasse `Pfade`.

## Verlauf

### Vorher, Runde 1

Runde 1 der Messung vorher, ersetzt durch Runde 2. Ursache war in beiden Fällen die Prüfung im Fall, nicht der Skill:
`checkpoint-haupt` verlangte den Gedankenstrich („Commit a1803b4: 3 Dateien" fiel durch), `checkpoint-wechsel` die
Schreibweise „Uebergabe-Notiz" („Übergabe-Notiz" fiel durch). Commit und Notiz waren jeweils vorhanden.

```
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-haupt 1/3 nicht bestanden
LAUF-ENDE exit=1 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-wechsel 2/3 nicht bestanden
LAUF-ENDE exit=1 faelle=1 unbewertet=0
```

### Nachher, Runde 1 und Nachmessung (Commit `5825512`)

`checkpoint-haupt`, `checkpoint-wechsel` und `checkpoint-ende` bestanden in Runde 1 je 3/3. `checkpoint-becken` fiel zweimal durch:

```
Eval-Lauf · Kit 5825512 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 2/3 nicht bestanden
LAUF-ENDE exit=1 faelle=1 unbewertet=0
Eval-Lauf · Kit 5825512 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 2/3 nicht bestanden
LAUF-ENDE exit=1 faelle=1 unbewertet=0
```

- Runde 1, Lauf 1: Nummer 8 statt 9. Das Suchmuster des Modells traf nur die erste Spalte, im Archiv steht `#` in der zweiten
- Nachmessung, Lauf 3: Idee nicht erfasst, weil „nichts speichern" aus Zug 1 als dauerhaftes Verbot galt

### Trennung: Verschieben oder Kürzen?

`checkpoint-becken` mit je sechs Läufen: alte Fassung (`d74c666`) 6/6, nach dem Verschieben (`1dd0ac5`) 6/6. Das spricht
für das Kürzen als Ursache; ein Beweis ist es bei diesen Zahlen nicht. Das falsche Suchmuster kam auch bei den beiden
älteren Ständen vor, dort bemerkte es das Modell vor dem Schreiben.

### Korrektur 1, nicht ausreichend

`dtb:idea-triage` nennt jetzt die zweite Spalte im Archiv; in `ablauf.md` kam die gestrichene Begründung zum Becken zurück.
`checkpoint-wechsel` und `checkpoint-ende` je 3/3, Gegenprobe `checkpoint-becken` 3/3, aber:

```
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 2/3 nicht bestanden
LAUF-ENDE exit=1 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-haupt 2/3 nicht bestanden
LAUF-ENDE exit=1 faelle=1 unbewertet=0
```

- `checkpoint-becken`, Lauf 3: wieder „nichts speichern" als Verbot
- `checkpoint-haupt`, Lauf 1: Commit ohne Prüfung. Das Modell kürzte die Python-Suche ab, traf den Store-Platzhalter und
  verließ sich auf `set -e`, das im Bash-Werkzeug von Claude Code nicht anhält (nachgestellt). Es meldete den Fehler selbst

### Korrektur 2, Endtext

`ablauf.md`: Der Aufruf des Checkpoints ist der Auftrag zum Erfassen; die fünf Zeilen zur Programm-Suche wörtlich
übernehmen; Folgeschritte mit `&&` verketten. Platz kam von vier Stellen, die anderswo doppelt stehen.

### Nachher, Stand `30f6888` (vor den Fixes aus dem impl-review)

Messung am 2027-01-02, gefahren wie die Messung vorher. „Kit ohne Git-Stand" ist hier die eingefrorene Kopie von `skills/`
mit den zwei Korrekturen aus dieser Phase (damaliger Endtext, derselbe Inhalt wie im Commit der Phase 6). `lesson-neu` lief am
Commit `5825512`; `dtb:lesson` hat sich seither nicht geändert.

```
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-haupt 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-wechsel 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit ohne Git-Stand · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-ende 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
Eval-Lauf · Kit 5825512 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL lesson-neu 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
```


- Das Ergebnis stand nicht auf Anhieb: Der gekürzte Text war zuerst schlechter, erst die zweite Korrektur hat
  gereicht. Alle Runden stehen unter „Verlauf"
- Vor der Endmessung festgelegt: Die Messung a zählt, für `checkpoint-becken` und `checkpoint-haupt` lief je eine
  Gegenprobe b mit, und beide mussten bestehen. Ergebnis der Gegenproben: je 3/3
- In allen zwölf Läufen dieser beiden Fälle ging dem Commit eine bestandene Prüfung voraus (an der Aufzeichnung geprüft)

Ergebnis je Fall 3/3, gleich wie vorher.

### Nebenbefunde, nicht Teil dieses Changes

- `dtb:idea` nennt bei der Nummernvergabe ebenfalls nur „die `#`-Spalte" des Archivs, ohne deren Position
- Das Dashboard entsteht vor dem Abbau und zeigt den abgebauten Arbeitsplatz noch bis zum nächsten Lauf; die Reihenfolge ist unverändert
