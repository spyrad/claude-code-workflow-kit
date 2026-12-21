# Task: kit INBOX #236 — retry of `hc send` as a fixed Bash loop instead of prose

Repository: this worktree of claude-code-workflow-kit (German-language Claude Code skills).
Read `CLAUDE.md` and `skills/CLAUDE.md` first; they are binding.

## Goal
Today the pane worker's send retry is prose the model must interpret. Replace it with one
fixed shell loop the model runs verbatim, so attempts, wait time and exit-code branching no
longer depend on reading a sentence correctly.

## Files you may change (only these two)
1. `skills/dtb-worker/SKILL.md`, section `### Pane-Auftrag`, inside the fenced template of the
   order text (starts `Du bist Worker-Session fuer den Change`). Today it says:
   "Endet der Befehl mit Exit 9 (beim Orchestrator steht ein Dialog offen), warte 30 Sekunden
   und wiederhole ihn — hoechstens drei Wiederholungen, also vier Versuche insgesamt; NIE
   --force. ..." and, for the one-line message, "schicke stattdessen genau eine Zeile, mit
   derselben Wiederholungs-Regel: hc send {orchestrator} "WORKER-MELDUNG (dtb) — ...""
2. `skills/dtb-workflow-resume/SKILL.md`, section `### Schritt 2a: Pane-Uebergabe`, bullet
   **Rueckweg-Zeile** — its line `hc send {orchestrator} "$(cat '{handoff-datei}')"` and the
   following line "Darunter eine Zeile: `Exit 9 = beim Orchestrator steht ein Dialog offen → ...`"
   mirror the worker text (see the `Kopplungs-Hinweis` there) and must change the same way.

## Required behaviour of the loop (both places, identical loop text)
- Message in a variable: hand-off `M="$(cat '{handoff-datei}')"`; one-line message
  `M="WORKER-MELDUNG (dtb) — {slug}: {ein Satz, was los ist}"`.
- At most 4 attempts. Exit 0 → print `SEND-OK`, stop. Exit 9 → wait 30 s, retry, unless it
  was the 4th attempt. Any other exit code → print `SEND-FEHLT <code>`, no retry.
  After four times exit 9 → `SEND-FEHLT 9`. Never `--force`.
- Reference loop (use it unless you find a real bug, then say why):
  `for i in 1 2 3 4; do hc send {orchestrator} "$M" && { echo SEND-OK; break; }; rc=$?; [ $rc -eq 9 ] && [ $i -lt 4 ] || { echo "SEND-FEHLT $rc"; break; }; sleep 30; done`
- Keep a short German sentence around it: run the block verbatim; on `SEND-FEHLT` stop,
  the file stays where it is and the orchestrator reads it. Keep "NIE --force".
- The worker template is already inside a ``` fence: do NOT open a nested ``` fence there;
  put the loop on its own line(s) of the template.

## Style
German prose, ASCII umlauts (ae/oe/ue/ss) like the surrounding text. Minimal edits; keep all
other wording, anchors and line style. No new files, no other sections.

## Checks (must pass before finish)
- `python3 scripts/lint-skills.py` exits 0
- `python3 -m unittest discover -s scripts/tests` passes
- `git diff --stat` shows only the two files above

## Limits
Commit on your job branch with a message like `fix(dtb-worker): hc-send-Wiederholung als festen Bash-Block (#236)`.
No push, no merge, no other branch, no `--force`/`--no-verify`. Do not edit spec/ or .agents/.
If something is unclear, stop and say so in your final message instead of guessing.
In the final message: what changed (both files), check results, anything you doubt.
