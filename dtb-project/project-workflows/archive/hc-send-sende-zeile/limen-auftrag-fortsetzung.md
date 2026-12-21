Follow-up on your #236 commit. Two review findings; fix both in one new commit on the same branch.

1. Third copy missed: `skills/dtb-pane-start/SKILL.md` still has the old prose rule in its
   order template (block starting "Rueckweg (am Ende der Arbeit, nicht vorher)": the line
   `hc send {orchestrator} "$(cat '{handoff-datei}')"` and the sentences "Endet der Befehl mit
   Exit 9 … NICHT wiederholen — aufhoeren und dem Menschen sagen; die Datei bleibt liegen.").
   Change it the same way as in dtb-worker. Keep its own endings ("dem Menschen sagen",
   "der Orchestrator liest sie auf „Stand?"").
2. Empty-message bug: `M=…` and the loop are on separate lines. If a model runs them in two
   separate Bash calls (shell state does not persist), M is empty, `hc send` delivers an empty
   message and the loop prints SEND-OK. In ALL places (dtb-worker twice, dtb-workflow-resume,
   dtb-pane-start) put assignment, guard and loop on ONE line, identical except for the message:
   `M="$(cat '{handoff-datei}')"; if [ -z "$M" ]; then echo "SEND-FEHLT leer"; else for i in 1 2 3 4; do hc send {orchestrator} "$M" && { echo SEND-OK; break; }; rc=$?; [ $rc -eq 9 ] && [ $i -lt 4 ] || { echo "SEND-FEHLT $rc"; break; }; sleep 30; done; fi`
   (for WORKER-MELDUNG: `M="WORKER-MELDUNG (dtb) — {slug}: {ein Satz, was los ist}"; if …`).
   Adjust the surrounding German sentences: run the line verbatim in ONE Bash call; any
   `SEND-FEHLT` (including `SEND-FEHLT leer`) means stop.
   In dtb-workflow-resume the Rueckweg-Zeile becomes this one inline-code line.

Allowed files: exactly these three: skills/dtb-worker/SKILL.md, skills/dtb-workflow-resume/SKILL.md,
skills/dtb-pane-start/SKILL.md. Same style rules and limits as before (German, ASCII umlauts,
minimal edits, no nested ``` fence inside a template, no push/merge/--force/--no-verify).
Checks before finish: `python3 scripts/lint-skills.py` exit 0; `python3 -m unittest discover -s scripts/tests` OK;
`git diff --stat HEAD~1` only the three files. Test the line with a shell FUNCTION stub named hc
(never a real hc): exit 0, 9, 3 and an empty message.
Commit message like: `fix(dtb-worker): Sende-Zeile in einem Aufruf, Leer-Schutz, pane-start mitgezogen (#236)`.
Final message: what changed per file, check output, doubts.
