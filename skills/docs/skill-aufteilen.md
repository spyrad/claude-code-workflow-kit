## Skill aufteilen (Teil-Dateien)

Claude Code laedt `SKILL.md` bei jedem Aufruf ganz. Eine Teil-Datei liest das Modell erst, wenn der
Lauf sie braucht. Erster Anwender: `dtb:workflow-checkpoint`.

**Wann:** Ein Skill ist gross (Richtwert ab 40 KB), und ganze Abschnitte gelten nur unter einer
Bedingung. Nicht aufteilen, was fast jeder Lauf braucht: Jede Teil-Datei ist ein Lesevorgang, den das
Modell vergessen kann. Erst woertlich verschieben, dann in einem eigenen Commit kuerzen.

**In `SKILL.md` bleiben:** Frontmatter, Worktree-Guard (der Lint verlangt ihn dort), Schrittliste und
je Teil-Datei die Bedingung, wann sie gelesen wird.

**Regeln fuer Teil-Dateien:**
- Flach neben `SKILL.md`, ohne Unterordner und ohne Frontmatter; `dtb:kit-sync` verteilt sie mit
- Verweis als Markdown-Link `[ablauf.md](ablauf.md)`. Namen in Backticks meinen Artefakte wie `spec.md`
- **Ordner der Teile ist immer der Ordner der geladenen `SKILL.md`**, absolut eingesetzt, ohne
  Rueckfall auf einen anderen Ort: Eine gleichnamige Datei im Projekt wuerde sonst zur Anleitung
- Vor dem ersten Schreiben prueft ein Bash-Block, dass alle Teile da sind; fehlt einer, haelt der
  Skill an und nennt `/dtb:kit-sync sync`. Nie mit halber Anleitung weiterarbeiten
- „Lies die Datei vollstaendig, bevor du handelst", und nach einer Verdichtung des Verlaufs erneut
- `$0`–`$9` ersetzt Claude Code nur beim Laden von `SKILL.md`; in Teil-Dateien sind sie erlaubt

**Anker anderer Skills:** Sie bleiben in `SKILL.md`, oder der Eintrag in `ANCHORS` nennt die
Teil-Datei (`dtb:name/teil.md`). Vor dem Umbau repo-weit nach dem Skill-Namen suchen und jeden Leser
im selben Change nachziehen. Wortgleiche Bloecke (`BLOCKS`) bleiben in `SKILL.md`.

**Nachweis:** Evals vorher und nachher mit denselben Faellen und demselben Modell
(`scripts/evals/README.md`), dazu je Absatz der alten Datei Ziel und Einstufung (woertlich, gekuerzt,
entfaellt mit Grund).
