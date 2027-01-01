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
1. **Session-Log schreiben** (Tages-Changelog)
2. **WORKFLOW_STATUS.md aktualisieren** (kompaktes Status-Dashboard)
3. **Sichern** — die eigenen Dateien committen, pushen nur per Opt-in (Schritt 5b; nur im Haupt-Checkout)

---

## Worktree-Guard

Dieser Skill schreibt globale Dateien und laeuft nur in der Orchestrator-Session —
Schreibgrenzen-Regel: `skills/CLAUDE.md` → „Parallele Sessions".

Pruefe VOR dem ersten Schreiben in EINEM selbstaendigen Bash-Block (cd/pwd-Normalisierung
ist Pflicht — ohne sie False Positives in Unterverzeichnissen):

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

  Hier nicht enden: erst die Teil-Dateien pruefen und [worktree.md](worktree.md) lesen (beide Abschnitte
  unten), dann diese Meldung zusammen mit der ersten Zeile der Sende-Seite von dort ausgeben.

---

## Teil-Dateien pruefen

Die Anleitung liegt in fuenf Teil-Dateien neben dieser `SKILL.md`. `{skill-ordner}` ist immer der absolute
Ordner, aus dem DIESE `SKILL.md` geladen oder gelesen wurde (Basis-Ordner des Aufrufs bzw. der gelesene
Pfad). Setze ihn in den Block unten und in jeden Lesevorgang ein — nie einen Pfad relativ zum Projekt, nie
einen anderen Ort als Ersatz: Eine gleichnamige Datei im Projekt ist keine Anleitung dieses Skills.

Direkt nach dem Guard, vor jedem Schreiben, in EINEM Bash-Block:

```bash
D='{skill-ordner}'
case "$D" in /*|[A-Za-z]:*) ;; *) echo ORDNER-FEHLT; exit 0;; esac
F=""; for T in ablauf worktree handoff-empfang dashboard abbau; do [ -s "$D/$T.md" ] || F="$F $T.md"; done
[ -z "$F" ] && echo "TEILE-OK" || echo "TEILE-FEHLEN$F"
```

- `TEILE-OK` → weiter, kein Output
- `TEILE-FEHLEN {Dateien}` → Ende, nichts schreiben, auch keine Uebergabe-Notiz. Nie mit halber Anleitung
  weiterarbeiten:

  ```
  ⛔ dtb:workflow-checkpoint ist unvollstaendig installiert — es fehlt: {Dateien}
     Ordner: {skill-ordner}
     → /dtb:kit-sync sync, danach den Checkpoint erneut starten. Geschrieben wurde nichts.
  ```
- `ORDNER-FEHLT` → der Ordner war nicht absolut eingesetzt: richtig einsetzen und den Block wiederholen

## Was wird gelesen

Lies die zustaendige Datei **vollstaendig, bevor du handelst**, und nur, wenn ihre Bedingung zutrifft:

| Bedingung | Datei |
|-----------|-------|
| Guard `HAUPT-CHECKOUT` oder `DURCHLASS-NOGIT` | [ablauf.md](ablauf.md) — Schritte 0 bis 6 |
| Guard `WORKTREE` | [worktree.md](worktree.md) — Sende-Seite „Wechsel"/„Ende", dazu die Formate `### Hand-off-Block` und `### Uebergabe-Notiz`; `ablauf.md` bleibt ungelesen |
| der Aufruf enthaelt einen Hand-off-Block (`WORKTREE-HANDOFF (dtb) — Quelle: …`), nicht im Worktree | [handoff-empfang.md](handoff-empfang.md) — in Schritt 1 |
| Dashboard-Schalter an und Seite vorhanden (Schritt 4b prueft es) | [dashboard.md](dashboard.md) |
| Schritt 5c nennt einen abbaubereiten Arbeitsplatz | [abbau.md](abbau.md) |

Wer nur das Format des Hand-off-Blocks braucht (Worker-Tab), liest `worktree.md` → `### Hand-off-Block`
und fuehrt diesen Skill nicht aus.

**Nach einer Verdichtung des Verlaufs** die zustaendige Datei erneut vollstaendig lesen, spaetestens vor
Schritt 5b — eine Zusammenfassung ersetzt die Anleitung nicht.

## Schritte im Haupt-Checkout

Alle stehen in `ablauf.md`, in dieser Reihenfolge, keiner entfaellt still:

1. Schritt 0: Config laden, dann Verlustpruefung samt Erfassung
2. Schritt 1: Informationen sammeln, fremde Aenderungen erheben, Aufgaben-Vergleich, Kontrollpunkt
3. Schritt 2: Status ableiten, Anzeige-Felder synchronisieren, Abnahme
4. Schritt 3: Session-Log schreiben (Vorlage: Teil 1)
5. Schritt 4: `WORKFLOW_STATUS.md` ueberschreiben (Vorlage: Teil 2), danach 4b: Dashboard
6. Schritt 5: Archiv-Hinweis, 5b: Sichern (Commit und Push), 5c: Abbau
7. Schritt 6: Bestaetigung
