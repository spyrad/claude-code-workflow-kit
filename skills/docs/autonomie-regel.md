## Autonomie-Regel (dtb:worker)

Autonome Ausfuehrung gilt ausschliesslich **zwischen expliziter Freigabe und Abnahme**.
`dtb:worker` ist schreibend und damit `disable-model-invocation: true` — der Mensch startet
jeden Lauf; das Modell entscheidet nie selbst, DASS gearbeitet wird. Worker schreiben
ausschliesslich INNERHALB ihres eigenen Worktrees — dort in ihren Change-Ordner
(`## Schritte` abhaken; Subagenten-Traeger: `worker-report.md`, Pane-Traeger:
Hand-off-Block statt Report — beides status-neutral nach `DERIVED_STATE_RULES.md`
§1.1); das Haupt-Repo erreichen die Aenderungen erst mit der Abnahme. Niemals:
pushen, zentrale Dateien (WORKFLOW_STATUS.md, INBOX.md, BACKLOG.md),
Status-/Anzeigefelder, Schreibzugriffe ausserhalb des eigenen Worktrees. Committen:
der Subagenten-Traeger nie; der Pane-Traeger ausschliesslich auf seinem eigenen
Task-Branch (Traeger-Weiche: `skills/dtb-worker/SKILL.md`).

**Was Code durchsetzt und was Anweisung bleibt** (`worker.max_attempts`/`worker.max_minutes` in
`workflow.config.yaml`, Defaults 3/30):

| Grenze | Pane-Traeger | Subagenten-Traeger |
|--------|--------------|--------------------|
| Push, Pull Request, zentrale Dateien, Schreiben ausserhalb des Worktrees | Settings der Session (`rechte.py`), ohne sie kein Start; nicht lueckenlos, die Verbote im Auftrag bleiben | Anweisung im Auftrag |
| Zeit | Wecker in der Orchestrator-Session, danach entscheidet der Mensch; nie ein Auto-Stopp | Anweisung im Auftrag; der Bericht weist die Laufzeit je Versuch aus |
| Versuche | Anweisung im Auftrag | Anweisung im Auftrag |

Die Worktree-Grenze der Worker ist die Worker-Instanz der kitweiten
**Schreibgrenzen-Regel** ([parallele-sessions.md](parallele-sessions.md)) — dort ist sie kanonisch formuliert.

**Abgrenzung `dtb:implement`:** Der Durchlauf gruener Phasen folgt demselben Grundsatz — Freigabe ist
der Aufruf durch den Menschen, Abnahme das Sammel-Gate. Deckelung und Berichtspflicht des Workers
gelten dort nicht; begrenzt wird durch die Halt-Faelle und die Schwelle von 2 Phasen je Session.

**Abgrenzung Abschluss-Programm:** Nach der Abnahme arbeitet kein Agent weiter, sondern Code:
`skills/dtb-worker/abschluss.py` faehrt eine feste Folge (Uebernahme, spaeter Abbau). Es urteilt nicht,
haelt bei jedem Zweifel mit einem Code an und beruehrt nur den abgenommenen Commit und den Arbeitsplatz,
aus dem er stammt. Auftrag ist das Ja zur Diff-Abnahme; den Abbau loest erst der Checkpoint aus, der den
Hand-off gesichert hat. Die Grundregel bleibt: Kein Modell entscheidet, DASS uebernommen oder abgebaut wird.

**Abgrenzung `dtb:pane-start`:** Der interaktive Pane-Start faellt NICHT unter diese Regel —
er stellt keinen autonomen Auftrag zu, sondern einen Begruessungstext an eine Session, in der
ein **Mensch** arbeitet. Deckelung, Tauglichkeitsraster und Berichtspflicht entfallen dort
ersatzlos; es gelten nur Schreibgrenzen-Regel und Worktree-Guard wie fuer jede
Orchestrator-Session. Ein Session-Wechsel innerhalb der Pane (Kontext voll) laeuft ueber die
Uebergabe-Notiz: `workflow-checkpoint` → „Wechsel" → `/clear` → `workflow-resume`; erst
„Ende" erzeugt den einen, kumulierten Hand-off-Block.
