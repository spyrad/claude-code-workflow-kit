# Schritt 5c: Abbau uebernommener Arbeitsplaetze (Punkte 2 und 3)

> Teil von `dtb:workflow-checkpoint`, gelesen aus dem Ordner seiner `SKILL.md`, wenn Punkt 1 in `ablauf.md` einen abbaubereiten Arbeitsplatz nennt.

2. **Je genanntem Slug entscheiden:**
   - Dieser Lauf hat den Hand-off-Block des Slugs verarbeitet (Empfangsseite in Schritt 1, Kopfzeile
     `WORKTREE-HANDOFF (dtb) — Quelle: {slug} …`) **und** Schritt 5b meldet fuer den eigenen Root keinen
     gestoppten oder gescheiterten Checkpoint-Commit → Punkt 3. Grund: Der Abbau ist nicht umkehrbar, der
     Hand-off muss vorher gesichert sein. `↷ nichts zu committen` zaehlt nicht als Stopp
   - sonst (Altbestand, von Hand uebernommen, Hand-off in einem frueheren Lauf, Commit gestoppt) → nur die
     Zeile `→ Abbau möglich: {slug} (auf Zuruf: dtb:worker „Abschluss", Lauf 2)`. Nie im Session-Log nach
     einem alten Hand-off suchen
3. **Abbauen**, je Slug ein eigener Bash-Aufruf mit fester Zeitgrenze 300 Sekunden (`timeout: 300000`):
   ```bash
   PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
   [ -n "$PY" ] || { echo PYTHON-FEHLT; exit 0; }
   PROG="$HOME/.claude/skills/dtb-worker/abschluss.py"
   [ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-worker/abschluss.py"; }
   [ -f "$PROG" ] || { echo PROGRAMM-FEHLT; exit 0; }
   "$PY" -I "$PROG" abbauen --root "{root}" --slug "{slug}"
   ```
   - `CODE 0` → `✔ Abbau {slug}: {kurzgrund}` (`{kurzgrund}` = der ganze Text nach `CODE {n} `)
   - anderer Code → `⚠ Abbau {slug}: {kurzgrund} → dtb:worker „Abschluss", Lauf 2`. Nichts selbst
     nachhelfen, nie `--bestaetigt`, nie `--force` oder `git branch -D`
   - keine `CODE`-Zeile (Zeitgrenze, Absturz) → `⚠ Abbau {slug}: keine Meldung des Programms → dtb:worker
     „Abschluss", Lauf 2`, danach kein weiterer Slug in diesem Lauf

   Alle Zeilen sammeln sich fuer Schritt 6.

> **Wartungs-Hinweis (Kopplung):** Programm, Aufloesungsblock und Codes gehoeren `dtb:worker`
> („Abschluss", Lauf 2). Aenderung dort → hier mitziehen. Dieser Skill ruft nur `stand` und `abbauen`
> auf, nie `uebernehmen`.
