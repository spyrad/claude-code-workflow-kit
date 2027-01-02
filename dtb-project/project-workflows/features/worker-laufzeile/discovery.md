# Discovery: Laufzeile in Worker-Report und Hand-off
<!-- resume: done -->

**Erstellt:** 2027-01-02
**Idee-Referenz:** Inbox #237 — "Laufzeile in Worker-Report und Hand-off, per Skript erzeugt"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-02

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-worker/SKILL.md` | Start-Sequenz (beide Träger), Auftrag an den Subagenten, Report-Vorlage (Schritt 8), Liste der Dateien im Verwaltungsordner |
| `skills/dtb-workflow-checkpoint/worktree.md` | Format des Hand-off-Blocks (die eine Quelle), neuer Abschnitt zum Holen der Zeile |
| `skills/dtb-workflow-checkpoint/handoff-empfang.md` | Zuordnung Block → Session-Log |
| `skills/dtb-pane-start/SKILL.md` | führt die Start-Sequenz des Workers per Referenz aus; Text zur Referenz prüfen |
| `skills/docs/fremdtext.md` | Liste der festen Felder eines Hand-off-Blocks |
| `scripts/lint-skills.py` | Register `ANCHORS`: neuer Leser eines Abschnitts in `worktree.md` |
| `scripts/evals/faelle/checkpoint-ende/fall.yaml` | prüft den ausgegebenen Hand-off-Block |
| `CLAUDE.md` | Liste der Python-Programme des Kits |
| `skills/dtb-worker/laufzeile.py` | **Neubau:** Programm, das die Zeile erzeugt |
| `scripts/tests/test_laufzeile.py` | **Neubau:** Selbsttest dazu |

---

## Anforderungen

### Scope
**Enthalten:**
- Ein Programm hält beim Start eines Arbeitsplatzes Basis-Commit, Kit-Stand, Rechner, Träger und Startzeit fest
- Dasselbe Programm gibt am Ende eine fertige Zeile aus, ergänzt um das Modell
- Die Zeile steht im Worker-Report, im Hand-off-Block und danach im Session-Log
- Sie gilt für alle drei Arten von Arbeitsplätzen: Subagent, autonomer Tab, Tab mit Mensch

**Nicht enthalten:**
- Auswertung oder Statistik über die Zeilen
- Kennzahl „Kit-Stand" im Status (Becken #66)
- Konvention für Maschinen-Bezeichnungen (Becken #63)
- Laufdaten der Evals (#231)
- Nachtragen der Zeile in alte Reports und Logs

### Gewuenschtes Verhalten
- Format:
  `Lauf: Basis {sha} · Kit {lock-commit}/{hash} · Host {name} · Modell {id} · Träger {subagent|pane|interaktiv} · Start {YYYY-MM-DD HH:MM}`
- Kein Wert kommt aus dem Gedächtnis des Modells; die Session übernimmt die Zeile wörtlich
- Der Rechnername steht im Klartext (per Veto-Vorlage bestätigt 2027-01-02, mit Hinweis auf das öffentliche Repo)
- Startzeit statt Freigabezeit: Die Uhrzeit der Freigabe hält kein Programm fest. Beide liegen nur in der
  Warteschlange auseinander
- Der Checkpoint übernimmt die Zeile wörtlich in den Kontext des Session-Logs

### Randfaelle
- Startdaten fehlen (Arbeitsplatz von Hand oder vor diesem Change angelegt) → `Lauf: nicht erfasst ({Grund})`
- Python oder Programm fehlt → dieselbe Form, der Worker läuft normal
- Kein Kit-Lock oder unlesbar → `Kit unbekannt`, der Rest der Zeile bleibt
- Installierter Worker-Skill weicht vom Lock ab → `(abweichend)` hinter dem Kit-Stand
- Modell nicht lesbar → `Modell unbekannt`
- Modellwechsel in der Session → alle Modelle in der Reihenfolge ihres Auftretens
- Session-Wechsel per `/clear` → nur die Modelle der letzten Session
- Hand-off-Block ohne Zeile (ältere Fassung) → `Lauf: nicht uebermittelt` im Session-Log, sonst normaler Ablauf
- Zeile in fremder Form → `Lauf: ungueltig im Hand-off` im Session-Log, sonst normaler Ablauf

### Einschraenkungen
- Fehler beim Erfassen halten nie einen Start oder eine Übergabe auf
- Nur Standardbibliothek, ab Python 3.7, Windows und Linux
- Die Startdaten liegen im Git-Verwaltungsordner des Arbeitsplatzes, nie im Arbeitsbaum
- Das Format der Sitzungsprotokolle von Claude Code ist nicht zugesichert; deshalb immer mit Rückfall

### Integrationspunkte
- `dtb:kit-sync` verteilt das Programm über das vorhandene Muster `skills/dtb-*/*.py`
- `~/.claude/dtb-lock.json`: `sourceCommit` und Hash je Datei
- `CLAUDE_CODE_SESSION_ID` (dokumentiert) führt zum Sitzungsprotokoll mit dem Modell

### Erfolgskriterien
- Worker-Report, Hand-off-Block und Session-Log tragen die Zeile
- Alle Werte der Zeile stammen aus dem Programm
- Ein Ausfall der Erfassung ändert am Ablauf des Workers nichts
- Lint und Selbsttests sind grün, unter Windows und Linux

---

## Abhaengigkeiten

- Keine offenen. #219 und #230 sind übernommen; die Zeilenangaben im INBOX-Eintrag gelten deshalb nicht mehr

---

## Offene Punkte

- Sieht ein Subagent in seiner Shell die Session-Kennung der startenden Session? Das Erkennen am Auftragskopf ist
  an einem fremden Subagenten geprobt, aber nicht aus einem Subagenten heraus. Klärt die Vorprobe in Phase 1, vor dem Programmieren

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2027-01-02)
