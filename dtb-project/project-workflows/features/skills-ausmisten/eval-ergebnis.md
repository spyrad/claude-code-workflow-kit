# Eval-Ergebnis: Skills ausmisten

**Datum:** 2027-01-01
**Modell:** `claude-sonnet-5-6` (Standard-Modell der CLI, aus der Aufzeichnung)
**Urteil:** zwölf von zwölf Fällen bestanden, je 3 von 3 Läufen; keine Nachbesserung an einem Skill-Text

Das Ergebnis belegt das Verhalten, nicht die Wirkung der Schärfung: Eine Gegenprobe mit den alten
Beschreibungen gab es nicht. Die Auslöse-Fälle belegen nur, welcher Skill startet, nicht sein Ergebnis.

Gefahren in vier parallelen Gruppen: 39 Aufrufe und je Gruppe ein Vorab-Aufruf. Der Kit-Stand nennt den
Commit, aus dem `skills/` stammt; Prüfart und neue Fälle (Schritte 3.1 und 3.2) lagen beim Lauf noch
uncommittet im Arbeitsordner.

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
