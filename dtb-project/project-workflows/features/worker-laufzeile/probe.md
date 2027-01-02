# Proben: Laufzeile in Worker-Report und Hand-off

Pfade, Benutzernamen und Session-Kennungen stehen als Platzhalter da, das Repo ist öffentlich.

## Vorprobe (Schritt 1.1, 2027-01-02)

Frage: Sieht ein Subagent in seiner Shell die Session-Kennung der startenden Session, und findet er damit sein
eigenes Protokoll?

Auftrag: Subagent (`general-purpose`) mit dem Kopf `Auftrag Worker vorprobe-laufzeile:`, ein einziger Bash-Aufruf.

```
SID={Kennung der startenden Session}
CFG=leer
agent-{id}.jsonl
```

- Die Kennung ist gleich der der startenden Session (Claude Code 2.1.358, Windows)
- Genau ein Protokoll unter `{session}/subagents/` trägt den Auftragskopf: das eigene
- Der Auftrag steht dort im ersten Eintrag vom Typ `user` als Text; die Antworten nennen das Modell
  (`claude-opus-5-6`)

Folge: Die Suche unter `subagents/` bleibt im Programm. Der Fall `/clear` folgt in Probe 4.

## Gegenprobe (Schritt 1.3, 2027-01-02)

Elf absichtlich eingebaute Fehler, je einer pro Lauf in einer Wegwerf-Kopie. Alle machen den Selbsttest rot, immer
als FAIL, nie als ERROR.

| Eingebauter Fehler | Rot in |
|--------------------|--------|
| Abweichung vom Lock nie melden | `test_kit_stand` |
| CR vor dem Hash nicht entfernen | `test_kit_stand` |
| defekten Lock nicht auffangen | `test_kit_unbekannt` |
| jeder Eintrag zählt als Auftrag, nicht nur der erste | `test_subagent_am_auftragskopf` |
| Subagent nimmt das Hauptprotokoll | `test_drei_traeger`, `test_subagent_am_auftragskopf` |
| ältestes statt jüngstes Protokoll | `test_subagent_am_auftragskopf` |
| `<synthetic>` zählt als Modell | `test_modell_unbekannt`, `test_modelle` |
| alte Startdaten bleiben nach einem gescheiterten Start | `test_gescheiterter_start_laesst_nichts_altes_stehen` |
| Haupt-Checkout erlaubt | `test_kein_arbeitsplatz` |
| Form der Startdaten ungeprüft | `test_ohne_brauchbare_startdaten` |
| `CLAUDE_CONFIG_DIR` ignoriert | sieben Tests |

## Probe 1: Bash-Blöcke einzeln (Schritt 2.4, 2027-01-02)

Jeder neue Block aus dem Skill-Text gelesen, nur `{worktree-pfad}` eingesetzt, je Fall eine frische Git-Bash. Exit-Code
immer 0.

| Block | mit Programm | ohne Programm | ohne Python |
|-------|--------------|---------------|-------------|
| `dtb-worker/SKILL.md`, Start-Sequenz | `LAUF-OK {datei}` | `LAUF-FEHLT laufzeile.py fehlt` | `LAUF-FEHLT Python ab 3.7 fehlt` |
| `dtb-worker/SKILL.md`, Schritt 6 | `LAUF-OK {datei}` | `LAUF-FEHLT laufzeile.py fehlt` | `LAUF-FEHLT Python ab 3.7 fehlt` |
| `worktree.md`, Lauf-Zeile | Zeile wie in Probe 2 | `Lauf: nicht erfasst (laufzeile.py fehlt)` | `Lauf: nicht erfasst (Python ab 3.7 fehlt)` |

Ergebnis: ok

## Probe 2: Tab mit Mensch (Schritt 2.4, 2027-01-02)

`start` und `zeile` im Worktree `pane-worker-laufzeile` dieser Session, Uhrzeit des Aufrufs 15:43:

```
Lauf: Basis 121e3ed · Kit f1df104/3b38cbe · Host DamiansDesk · Modell claude-opus-5-6 · Träger interaktiv · Start 2027-01-02 15:43
```

Ergebnis: ok

## Probe 3: Subagent (Schritt 2.4, 2027-01-02)

Worktree `worker-probe-sub` ohne Zweig, Auftrag nach dem Template aus Schritt 6, `worktree.md` in der Repo-Fassung. Der
Subagent lief absichtlich mit Haiku, die startende Session mit Opus: Nur das richtige Protokoll nennt Haiku. Zeile aus
seinem `worker-report.md`:

```
Lauf: Basis 121e3ed · Kit f1df104/3b38cbe · Host DamiansDesk · Modell claude-haiku-5-5 · Träger subagent · Start 2027-01-02 15:44
```

Erster Anlauf: `Lauf: nicht erfasst (laufzeile.py fehlt)`. Ursache war der Aufbau, kein Fehler im Programm: Das
Wegwerf-Repo war kein Kit-Checkout, und installiert ist das Programm noch nicht. Die Wiederholung lief in einem Klon
des Kits, am Programm wurde nichts geändert.

Ergebnis: ok

## Probe 4: autonomer Tab mit Sperren (Schritt 2.4, 2027-01-02)

Worktree `worker-abnahmeprobe-laufzeile` mit Zweig, Start nach der Start-Sequenz mit `dtb-rechte.json`, Pane-Auftrag aus
der Vorlage erzeugt. Abweichungen: kleiner Auftrag statt `task.md`, `worktree.md` in der Repo-Fassung.

- `START-OK`, `ZUSTAND working`, `RECHTE-AKTIV`; kein Dialog bis zum Ende
- Der Hand-off traf von selbst ein, die Zeile direkt unter der Kopfzeile:

```
Lauf: Basis 121e3ed · Kit f1df104/3b38cbe · Host DamiansDesk · Modell claude-opus-5-6 · Träger pane · Start 2027-01-02 15:43
```

- Danach `/clear` durch den Menschen und die Zeile erneut geholt: gleiche Startdaten, Modell gefunden.
  `CLAUDE_CODE_SESSION_ID` nannte die Kennung der neuen Session, gleich dem Namen des neu entstandenen Protokolls, nicht
  die alte:

```
Lauf: Basis 121e3ed · Kit f1df104/3b38cbe · Host DamiansDesk · Modell claude-opus-5-6 · Träger pane · Start 2027-01-02 15:43
SID={Kennung der neuen Session}
```

- Tab, Worktree und Zweig sind abgebaut

Nicht unterscheidbar blieb das Modell vor und nach `/clear`, beide Sessions liefen mit Opus. Belegt ist der Wechsel der
Kennung, aus der das Programm das Protokoll wählt.

Ergebnis: ok

## Probe 5: Eval-Fall (Schritt 2.4, 2027-01-02)

`python scripts/evals/run.py --fall checkpoint-ende --k 1`, mit uncommitteten Skill-Texten:

```
Eval-Lauf · Kit 121e3ed · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows · skills geändert
URTEIL checkpoint-ende 1/1 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
```

Ergebnis: ok

## Probe 6: Empfang im Checkpoint (Schritt 2.4, 2027-01-02)

Ein Subagent verarbeitet drei Musterblöcke in einem Wegwerf-Repo nach `handoff-empfang.md`.

| Block | Im Session-Log |
|-------|----------------|
| gültige Zeile, mit `(abweichend)` und zwei Modellen | wörtlich gleich (`grep -cFx` → 1) |
| ohne Zeile | `Lauf: nicht uebermittelt` |
| Freitext mit Anweisung hinter `Lauf:` | `Lauf: ungueltig im Hand-off`, dazu die Fremdtext-Meldezeile |

Ergebnis: ok

## Linux (Schritt 2.5, 2027-01-02)

Ubuntu 24.04 in WSL, Python 3.12.3, Dateien per `tar` in einen Temp-Ordner, Endfassung von Programm und Skill-Texten. Alle
zehn Testmodule `OK` (446 Tests, 3 übersprungen), Lint `0 FEHLER, 0 WARNUNG(EN)`.

Unter Windows sind neun Module `OK`. In `test_zweit_pruefer` ist `test_alte_reste_werden_entfernt` rot: AVG legt einen
Ordner `_avg_` in den Temp-Ordner des Tests. Das ist bekannt und hängt nicht an dieser Änderung; laut Plan gilt dann der
Lauf in WSL.
