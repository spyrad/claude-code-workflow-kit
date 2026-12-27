# Bug: Skill-Argument-Ersetzung

**Erstellt:** 2026-12-27
**Severity:** Mittel
**Status:** Behoben
**Betroffene Komponente:** `skills/dtb-commit-and-push/SKILL.md`, `skills/dtb-kit-sync/SKILL.md`, `skills/dtb-lesson-curate/SKILL.md`, `skills/dtb-worker/SKILL.md`

---

## Symptom

Wird ein Skill mit Argumenten aufgerufen, ersetzt Claude Code `$0` bis `$9` im geladenen
Skill-Text durch die Wörter des Arguments, gezählt ab 0. Shell- und awk-Befehle im Skill, die
selbst `$1` oder `$2` benutzen, sind danach kaputt. Die Skill-Datei auf der Platte bleibt korrekt.

Beleg 2026-12-24: `/dtb:commit-and-push nur den vorhandenen Commit, …` machte in der Abfrage des
Standard-Branches aus `print $2` den Text `print vorhandenen`. Die Folge wäre die falsche Meldung
„GitHub nicht erreichbar“ gewesen.

## Erwartetes Verhalten

Die Befehle im Skill kommen unverändert an, egal ob und mit welchem Zusatztext der Skill
aufgerufen wird.

## Reproduktion

1. `/dtb:commit-and-push` mit mindestens drei Wörtern Zusatztext aufrufen
2. Im geladenen Skill-Text die `awk`-Zeile zur Abfrage des Standard-Branches ansehen (`ls-remote --symref`)
3. Statt `$2` steht dort das dritte Wort des Zusatztexts

Gegenprobe 2026-12-27: `/dtb:kit-sync` ohne Argumente geladen, `"$1"` in `kithash` blieb unverändert.

## Kontext

- **Umgebung:** Claude Code unter Windows 11; ob andere Umgebungen betroffen sind, ist nicht geprüft
- **Erstmals bemerkt:** 2026-12-24 beim Abschluss von #264
- **Frequenz:** Einmal beobachtet; ob immer, ist nicht geprüft
- **Fundstellen** (Suche nach `$` plus Ziffer in `skills/` und `agents/`, 2026-12-27):
  - `dtb-commit-and-push` Zeile 214: `$2`; Fehler belegt
  - `dtb-kit-sync` Zeilen 104 und 188: `"$1"` in `kithash`; nicht erprobt, Aufruf üblicherweise mit `check`, `sync` oder `install`
  - `dtb-lesson-curate` Zeilen 102, 103 und 542: `$2`, `$3`; nicht erprobt, der Skill sieht keine Argumente vor
  - `dtb-worker` Zeilen 367 und 621: `$2`; nicht erprobt, Aufruf mit `[slug | liste]`
- **Workaround:** `/dtb:commit-and-push` ohne Zusatztext aufrufen
- **Ideen aus dem Befund (nicht geprüft):** Befehle ohne `$n`, Maskierung nach Doku oder Auslagern in ein Programm; dazu ein Lint-Check in `scripts/lint-skills.py`
- **Herkunft:** Befund #265 in `INBOX-BEFUNDE.md`; vom Ausbau-Stopp des Kit-Umbaus (#259) ausgenommen, weil er die Arbeit behindert

---

## Analyse

**Analysiert:** 2026-12-27
**Status:** Offen → Analysiert

### Root-Cause-Hypothesen

| # | Hypothese | Wo (Datei:Zeile) | Evidenz | Staerke |
|---|-----------|------------------|---------|---------|
| 1 | Claude Code ersetzt `$N` im geladenen Skill-Text, auch in Code-Blöcken, sobald es das N-te Wort (ab 0) im Argument gibt | `skills/dtb-commit-and-push/SKILL.md:214`, `skills/dtb-worker/SKILL.md:367` und `:621`, `skills/dtb-kit-sync/SKILL.md:104` und `:188`, `skills/dtb-lesson-curate/SKILL.md:102`, `:103`, `:542` | Probe 2026-12-27 mit Wegwerf-Skill (Claude Code 2.1.358): ohne Argument blieb alles stehen, mit einem Wort wurde nur `$0` ersetzt, mit vier Wörtern `$0` bis `$3`, `$7` blieb | STRONG |

**Begründung:** Aus `print $2` wird das dritte Wort des Arguments, awk liest es als leere Variable und gibt nichts Brauchbares aus.
**Prüfung:** Skill mit genügend Wörtern laden und den geladenen Text mit der Datei vergleichen.

**Folge je Skill** (aus der Regel abgeleitet, nur `commit-and-push` im echten Lauf gesehen): `commit-and-push` bricht ab drei
Wörtern, `worker` schon bei einem Slug (`index($0,t)` findet den Tab nicht, er wird weder benannt noch geschlossen), `kit-sync`
ab zwei, `lesson-curate` ab drei.

**Lösung:** Klammer-Schreibweise, `$(2)` in awk und `"${1}"` in Bash. Beide blieben in der Probe unverändert und verhalten sich
gleich. Verworfen: der Backslash aus der Doku (`\$2`), denn er wirkt nur beim Laden als Skill; wer die Datei per Referenz liest
(`dtb:project-health` → `kithash`), bekäme den Backslash mit.

---

## Fix-Schritte

> **Diese Checkliste ist die Status-Quelle** (DERIVED_STATE_RULES §1.5): 0 abgehakt = Analysiert, teilweise = In Arbeit, alle = Behoben.

- [x] Acht Zeilen in den vier Skills auf die Klammer-Schreibweise umstellen
- [x] `scripts/lint-skills.py`: Regel `dollar-ziffer` (FEHLER, auch mit Backslash)
- [x] `scripts/tests/test_lint_skills.py`: Tests für rot und grün
- [x] `skills/CLAUDE.md`: Regel mit Grund ergänzen

**Regressionsrisiko:** Klein, es ändert sich nur die Schreibweise. Der Lint verbietet künftig auch Beträge wie `$5` im Skill-Text.

## Testplan

- [x] Lint meldet am alten Stand genau die acht Zeilen, danach keine; Selbsttests grün bis auf einen: `test_alte_reste_werden_entfernt` scheitert auf diesem Rechner auch ohne die Änderung (fremder Ordner `_avg_` im Temp-Ordner)
- [x] Geänderte Befehle liefern alt und neu dieselbe Ausgabe
- [x] Die vier Skills mit vier Wörtern geladen: Text gleich der Datei; Gegenprobe mit den alten Fassungen zeigt die acht Zeilen als abweichend

---

**Erfasst mit:** `/dtb:bug-report`
**Analysiert mit:** `/dtb:debug-plan`
