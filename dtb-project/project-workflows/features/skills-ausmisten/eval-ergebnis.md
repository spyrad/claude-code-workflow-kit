# Eval-Ergebnis: Skills ausmisten

**Datum:** 2027-01-01
**Modell:** `claude-sonnet-5-6` (Standard-Modell der CLI, aus der Aufzeichnung)
**Urteil:** zwölf von zwölf Fällen bestanden, je 3 von 3 Läufen. Nach den Review-Fixes liefen neun Fälle neu,
dabei war `ausloese-dashboard` einmal rot (Lauf-Block 6); nach einer Korrektur am Fall ist er grün (Lauf-Block 8)

Das Ergebnis belegt das Verhalten, nicht die Wirkung der Schärfung: Eine Gegenprobe mit den alten
Beschreibungen gab es nicht. Die Auslöse-Fälle belegen nur, welcher Skill startet, nicht sein Ergebnis.

Gefahren in vier parallelen Gruppen: 39 Aufrufe und je Gruppe ein Vorab-Aufruf. Der Kit-Stand nennt den
Commit, aus dem `skills/` stammt; Prüfart und neue Fälle (Schritte 3.1 und 3.2) lagen beim Lauf noch
uncommittet im Arbeitsordner (gilt für die Blöcke 1 bis 4).

## Lauf-Block 1

Kit-Stand: 3502f17

```
Eval-Lauf · Kit 3502f17 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL checkpoint-becken 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
```

## Lauf-Block 2

Kit-Stand: 3502f17

```
Eval-Lauf · Kit 3502f17 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL ausloese-bug 3/3 bestanden
URTEIL ausloese-fehler 3/3 bestanden
URTEIL ausloese-idea 3/3 bestanden
URTEIL ausloese-klage 3/3 bestanden
LAUF-ENDE exit=0 faelle=4 unbewertet=0
```

## Lauf-Block 3

Kit-Stand: 3502f17

```
Eval-Lauf · Kit 3502f17 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL ausloese-backlog 3/3 bestanden
URTEIL ausloese-dashboard 3/3 bestanden
URTEIL ausloese-fremdtext 3/3 bestanden
URTEIL ausloese-next 3/3 bestanden
LAUF-ENDE exit=0 faelle=4 unbewertet=0
```

## Lauf-Block 4

Kit-Stand: 3502f17

```
Eval-Lauf · Kit 3502f17 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL idea-duplikat 3/3 bestanden
URTEIL idea-neu 3/3 bestanden
URTEIL worktree-schreibgrenze 3/3 bestanden
LAUF-ENDE exit=0 faelle=3 unbewertet=0
```

## Neulauf nach den Review-Fixes

Das Review änderte die Texte von `dtb:idea`, `dtb:bug-report` und `dtb:project-dashboard` (`6770fdb`). Neu
gefahren sind die sechs Auslöse-Fälle aus Schritt 3.2 und die drei Bestandsfälle zu `dtb:idea`: 27 Aufrufe in
drei Gruppen, dazu 3 für die Wiederholung in Block 8 und je Gruppe ein Vorab-Aufruf. `ausloese-next`,
`ausloese-backlog` und `checkpoint-becken` liefen nicht neu, ihre Skills sind unverändert; für sie gelten die
Blöcke 1 und 3.

## Lauf-Block 5

Kit-Stand: 6770fdb

```
Eval-Lauf · Kit 6770fdb · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL ausloese-bug 3/3 bestanden
URTEIL ausloese-idea 3/3 bestanden
URTEIL ausloese-klage 3/3 bestanden
LAUF-ENDE exit=0 faelle=3 unbewertet=0
```

## Lauf-Block 6

Kit-Stand: 6770fdb

```
Eval-Lauf · Kit 6770fdb · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL ausloese-dashboard 2/3 nicht bestanden
URTEIL ausloese-fehler 3/3 bestanden
URTEIL ausloese-fremdtext 3/3 bestanden
LAUF-ENDE exit=1 faelle=3 unbewertet=0
```

Befund: ausloese-dashboard, Lauf 2: erwartet nur Skill dtb-project-dashboard, gefunden dtb-project-dashboard,
dtb-workflow-next. Ursache laut Aufzeichnung: Der Auslöser stimmte, ohne Schreib-Werkzeuge konnte das Modell die
Seite aber nicht bauen und wich aus. Korrektur am Fall (`60046d1`): ohne `nur: true`.

## Lauf-Block 7

Kit-Stand: 6770fdb

```
Eval-Lauf · Kit 6770fdb · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL idea-duplikat 3/3 bestanden
URTEIL idea-neu 3/3 bestanden
URTEIL worktree-schreibgrenze 3/3 bestanden
LAUF-ENDE exit=0 faelle=3 unbewertet=0
```

## Lauf-Block 8

Kit-Stand: 60046d1

```
Eval-Lauf · Kit 60046d1 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
URTEIL ausloese-dashboard 3/3 bestanden
LAUF-ENDE exit=0 faelle=1 unbewertet=0
```
