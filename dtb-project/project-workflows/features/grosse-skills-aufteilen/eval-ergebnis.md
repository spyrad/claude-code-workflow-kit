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

Der Test mit Steuerzeichen im Dateinamen läuft nur unter Linux: in WSL (Ubuntu-24.04) am 2027-01-01 grün,
14 von 14 Tests der Klasse `Pfade`.

## Verlauf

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
