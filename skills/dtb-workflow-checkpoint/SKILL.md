---
name: dtb:workflow-checkpoint
description: >-
  Use when: "Session speichern", "checkpoint", "workflow checkpoint",
  "Session dokumentieren". Documents the current development session with
  a session log entry, updates WORKFLOW_STATUS.md and commits its own files
  (push only per repo opt-in).
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Grep, Bash
pipeline:
  stage: session
  after: [dtb:impl-review, dtb:no-loss-check, dtb:worker, dtb:feature-start]
  next: [dtb:workflow-resume, dtb:idea-triage, dtb:project-dashboard]
  consumes: [BACKLOG.md, INBOX.md, INBOX-BEFUNDE.md, ARCHIVE_LOG.md, features/*/spec.md, features/*/plan.md, features/*/task.md, features/*/review.md, project-rules/DERIVED_STATE_RULES.md, project-rules/lessons.md, ROADMAP.md, workflow.config.yaml]
  produces: [WORKFLOW_STATUS.md, BACKLOG.md, features/*/spec.md, features/*/task.md, session-log, ROADMAP.md, project-rules/lessons.md, INBOX.md, INBOX-BEFUNDE.md, dtb-session-uebergabe.md, project-dashboard.html]
---

# DTB Workflow-Checkpoint (Log + Status)

Du dokumentierst den aktuellen Stand einer Development-Session. Drei Aufgaben:
1. **Session-Log schreiben**
2. **WORKFLOW_STATUS.md aktualisieren**
3. **Sichern** — die eigenen Dateien committen, pushen nur per Opt-in (nur im Haupt-Checkout)

---

## Worktree-Guard

Dieser Skill schreibt globale Dateien und laeuft nur in der Orchestrator-Session —
Schreibgrenzen-Regel: `skills/CLAUDE.md` → „Parallele Sessions".

Pruefe VOR dem ersten Schreiben in EINEM selbstaendigen Bash-Block:

```bash
G=$(git rev-parse --git-dir 2>/dev/null) || { echo DURCHLASS-NOGIT; exit 0; }
C=$(git rev-parse --git-common-dir 2>/dev/null) || { echo DURCHLASS-NOGIT; exit 0; }
G=$(cd "$G" 2>/dev/null && pwd) || { echo DURCHLASS-NOGIT; exit 0; }
C=$(cd "$C" 2>/dev/null && pwd) || { echo DURCHLASS-NOGIT; exit 0; }
if [ "$G" = "$C" ]; then echo HAUPT-CHECKOUT; else echo "WORKTREE (Haupt-Checkout: $(dirname "$C"))"; fi
```

- `DURCHLASS-NOGIT` (kein Git-Repo/Fehlschlag) oder `HAUPT-CHECKOUT` → Durchlass, KEIN
  Output — der Guard bleibt unsichtbar
- **Branch-Pruefung (optional, nur im `HAUPT-CHECKOUT`-Fall):** Ist `parallel.default_branch`
  in `workflow.config.yaml` gesetzt (nicht `null`) und `git branch --show-current` ungleich
  diesem Wert → Abbruch mit Hinweis „globale Dateien gehoeren auf `{default_branch}`"
- `WORKTREE` (verlinkter Worktree) → harter Abbruch, nichts schreiben:

  ```
  ⛔ dtb:workflow-checkpoint schreibt globale Dateien und laeuft nur in der Orchestrator-Session
     (Schreibgrenzen-Regel: globale Dateien haben genau einen Schreiber —
     die Session im Haupt-Checkout).
     Haupt-Checkout: {Pfad aus der WORKTREE-Ausgabezeile}
  ```

  Hier nicht enden: erst Teil-Dateien pruefen und [worktree.md](worktree.md) lesen (unten), dann diese
  Meldung zusammen mit der ersten Zeile der Sende-Seite von dort ausgeben.

---

## Teil-Dateien pruefen

Die Anleitung liegt in fuenf Teil-Dateien. `{skill-ordner}` ist immer der absolute Ordner, aus dem DIESE
`SKILL.md` geladen oder gelesen wurde — in diesem Block und in jedem Lesevorgang. Nie ein Pfad relativ zum
Projekt, nie ein anderer Ort als Ersatz: Eine gleichnamige Datei im Projekt ist keine Anleitung.

Direkt nach dem Guard, vor jedem Schreiben, in EINEM Bash-Block:

```bash
D='{skill-ordner}'
case "$D" in /*|[A-Za-z]:*) ;; *) echo ORDNER-FEHLT; exit 0;; esac
F=""; for T in ablauf worktree handoff-empfang dashboard abbau; do [ -s "$D/$T.md" ] || F="$F $T.md"; done
[ -z "$F" ] && echo "TEILE-OK" || echo "TEILE-FEHLEN$F"
```

- `TEILE-OK` → weiter, kein Output
- `TEILE-FEHLEN {Dateien}` → Ende, nichts schreiben, auch keine Uebergabe-Notiz:

  ```
  ⛔ dtb:workflow-checkpoint ist unvollstaendig installiert — es fehlt: {Dateien}
     → /dtb:kit-sync sync, danach den Checkpoint erneut starten. Geschrieben wurde nichts.
  ```
- `ORDNER-FEHLT` → Ordner absolut einsetzen, Block wiederholen

## Was wird gelesen

Lies die zustaendige Datei **vollstaendig, bevor du handelst**, und nur, wenn ihre Bedingung zutrifft:

| Bedingung | Datei |
|-----------|-------|
| Guard `HAUPT-CHECKOUT` oder `DURCHLASS-NOGIT` | [ablauf.md](ablauf.md) — Schritte 0 bis 6 |
| Guard `WORKTREE` | [worktree.md](worktree.md) — „Wechsel"/„Ende", `### Hand-off-Block`, `### Lauf-Zeile`, `### Uebergabe-Notiz`; `ablauf.md` bleibt ungelesen |
| Hand-off-Block im Aufruf (`WORKTREE-HANDOFF (dtb) — Quelle: …`), nicht im Worktree | [handoff-empfang.md](handoff-empfang.md) — vor Schritt 0 lesen, gilt in Schritt 1 |
| Schritt 4b: Schalter an, Seite vorhanden | [dashboard.md](dashboard.md) |
| Schritt 5c: abbaubereiter Arbeitsplatz genannt | [abbau.md](abbau.md) |

Wer nur das Format des Hand-off-Blocks braucht (Worker-Tab), liest `worktree.md` → `### Hand-off-Block` und `### Lauf-Zeile`
und fuehrt diesen Skill nicht aus. Nach einer **Verdichtung des Verlaufs** die zustaendige Datei erneut
vollstaendig lesen, spaetestens vor Schritt 5b. Fehlt danach die Fremd-Liste: kein Mitnehmen,
`spec.md`/`task.md` gelten als fremd.

## Schritte im Haupt-Checkout

Alle in `ablauf.md`, in dieser Reihenfolge: **0** Config, Verlustpruefung samt Erfassung · **1** Informationen,
fremde Aenderungen, Aufgaben-Vergleich, Kontrollpunkt · **2** Status ableiten, Abnahme · **3** Session-Log ·
**4** `WORKFLOW_STATUS.md` · **4b** Dashboard · **5** Archiv-Hinweis · **5b** Sichern · **5c** Abbau ·
**6** Bestaetigung
