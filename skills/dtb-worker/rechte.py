"""rechte.py - Rechte-Datei fuer einen Pane-Worker (dtb:worker, Hinweg: Start-Sequenz).

Schreibt die Settings, mit denen `claude --settings {datei}` startet: kein Push, kein Pull Request,
keine zentralen Dateien, keine MCP-Dienste, Datei-Werkzeuge nur im eigenen Worktree. Sie gelten nur
fuer diese eine Session; ~/.claude/settings.json und die Projekt-Settings bleiben unberuehrt.

Keine lueckenlose Grenze: Befehle in anderer Form (`sh -c`, voller Programmpfad, eigenes Skript)
erkennen die Regeln nicht. Belege: features/worker-rechte-in-code/probe.md (spaeter im Archiv).

Aufruf
------
  python rechte.py --worktree {W} --haupt {H} --workflows {P} --changelog {P} --rules {P} --ausgabe {datei}
      Schreibt die Datei, liest sie zurueck und meldet genau eine Zeile auf stdout:
      `RECHTE-OK {datei}` (Exit 0) oder `RECHTE-FEHLT {grund}` (Exit 1).
      {P} ist relativ zum Repo-Root. {datei} liegt im Git-Verwaltungsordner des Worktrees.

  python rechte.py --nur-version
      `VERSION-OK {version}` (Exit 0) oder `RECHTE-FEHLT {grund}` (Exit 1).

  python rechte.py --marker {datei}
      Ruft der SessionStart-Hook der Rechte-Datei auf: legt den Beleg ab, dass sie geladen ist.

Nur Standardbibliothek, ab Python 3.7.
"""

import argparse
import json
import os
import re
import subprocess
import sys

MIN_VERSION = (2, 1, 314)  # ab hier gibt es permissions.blockWritesOutsideWorkingDirectories
MARKER = "dtb-rechte-aktiv"

# Die letzten vier treffen die Kit-Programme git-pruefung.py und abschluss.py an ihrer Aufrufform:
# Die Skills rufen `"$PROG" push --root ...` auf, der Dateiname steht dort nicht.
BEFEHLE = (
    "git push *",
    "git -C * push",
    "git -C * push *",
    "gh pr create*",
    "gh pr new*",  # eingebauter Alias von create
    "gh pr merge*",
    "gh pr -* create*",  # -R {repo} darf vor dem Unterbefehl stehen
    "gh pr -* new*",
    "gh pr -* merge*",
    "* push --root *",
    "* pr --root *",
    "* uebernehmen --root *",
    "* abbauen --root *",
)


class Fehlt(Exception):
    """Kein Start; die Nachricht ist der Grund fuer den Menschen."""


def finde_programm(name):
    """Absoluter Pfad aus PATH, wie finde_programm in git-pruefung.py: nie das aktuelle Verzeichnis,
    unter Windows mit PATHEXT (claude ist dort eine Batch-Huelle)."""
    endungen = [""]
    if os.name == "nt":
        endungen = [e for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if e]
    for ordner in os.environ.get("PATH", "").split(os.pathsep):
        ordner = ordner.strip().strip('"')
        if not ordner or not os.path.isabs(ordner):
            continue
        for endung in endungen:
            pfad = os.path.join(ordner, name + endung)
            if os.path.isfile(pfad) and (os.name == "nt" or os.access(pfad, os.X_OK)):
                return pfad
    return None


def version_lesen():
    claude = finde_programm("claude")
    if claude is None:
        raise Fehlt("Version von Claude Code nicht lesbar: claude nicht im PATH")
    try:
        lauf = subprocess.run([claude, "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.SubprocessError) as fehler:
        raise Fehlt("Version von Claude Code nicht lesbar: {}".format(type(fehler).__name__))
    return lauf.stdout.decode("utf-8", "replace")


def version_pruefen(text):
    """Version als Text, wenn sie reicht."""
    treffer = re.match(r"\s*(\d+)\.(\d+)\.(\d+)", text)
    if not treffer:
        raise Fehlt("Version von Claude Code nicht lesbar: {!r}".format(text.strip()[:60]))
    version = ".".join(treffer.groups())
    if tuple(int(t) for t in treffer.groups()) < MIN_VERSION:
        raise Fehlt("Claude Code {} ist zu alt, noetig ist {} -> claude update".format(
            version, ".".join(str(t) for t in MIN_VERSION)))
    return version


def regel_pfad(pfad):
    """Absoluter Pfad in der Schreibweise der Regeln: //c/Users/... unter Windows, sonst //home/..."""
    laufwerk = re.match(r"([A-Za-z]):[\\/]", pfad)
    if laufwerk:
        return "//" + laufwerk.group(1).lower() + pfad[2:].replace("\\", "/")
    return "/" + pfad


def wurzel(pfad, name):
    voll = os.path.abspath(pfad)
    if not os.path.isdir(voll):
        raise Fehlt("{} ist kein Ordner: {}".format(name, pfad))
    if voll.startswith("\\\\"):
        raise Fehlt("{} ist ein Netzwerkpfad: {}".format(name, pfad))
    return voll


def gleich(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def rechte(worktree, haupt, workflows, changelog, rules, ausgabe):
    """Inhalt der Rechte-Datei."""
    worktree, haupt = wurzel(worktree, "Worktree"), wurzel(haupt, "Haupt-Checkout")
    if gleich(worktree, haupt):
        raise Fehlt("Worktree und Haupt-Checkout sind derselbe Ordner")
    zentral = [(workflows, n) for n in ("WORKFLOW_STATUS.md", "INBOX.md", "INBOX-BEFUNDE.md", "BACKLOG.md", "archive/**")]
    zentral += [(changelog, "**"), (rules, "lessons.md")]
    dateien = []
    for ort in (worktree, haupt):
        for ordner, name in zentral:
            pfad = os.path.normpath(os.path.join(ort, ordner))
            # In den Regeln sind das Muster-Zeichen: eine Sperre ginge still ins Leere
            if re.search(r"[*?\[\]]", pfad):
                raise Fehlt("Pfad enthaelt *, ?, [ oder ]: {}".format(pfad))
            dateien.append("Edit({}/{})".format(regel_pfad(pfad), name))
    befehle = ["{}({})".format(w, b) for w in ("Bash", "PowerShell") for b in BEFEHLE]
    marker = os.path.join(os.path.dirname(os.path.abspath(ausgabe)), MARKER)
    return {
        "permissions": {
            "deny": befehle + dateien + ["mcp__*"],
            "blockWritesOutsideWorkingDirectories": True,
        },
        "hooks": {"SessionStart": [{"hooks": [{
            "type": "command",
            "command": sys.executable,  # mit args startet Claude Code das Programm direkt, ohne Shell
            "args": ["-I", os.path.abspath(__file__), "--marker", marker],
        }]}]},
    }


def schreiben(ausgabe, inhalt):
    try:
        with open(ausgabe, "w", encoding="utf-8", newline="\n") as datei:
            json.dump(inhalt, datei, indent=2, ensure_ascii=False)
            datei.write("\n")
        with open(ausgabe, encoding="utf-8") as datei:
            zurueck = json.load(datei)
    except (OSError, ValueError) as fehler:
        raise Fehlt("Rechte-Datei nicht schreibbar: {} ({})".format(ausgabe, type(fehler).__name__))
    if zurueck != inhalt:
        raise Fehlt("Rechte-Datei liest sich anders zurueck: {}".format(ausgabe))


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        if hasattr(strom, "reconfigure"):
            strom.reconfigure(encoding="utf-8", newline="\n")
    parser = argparse.ArgumentParser(prog="rechte.py")
    parser.add_argument("--nur-version", action="store_true")
    parser.add_argument("--marker")
    felder = ("worktree", "haupt", "workflows", "changelog", "rules", "ausgabe")
    for feld in felder:
        parser.add_argument("--" + feld)
    args = parser.parse_args(argv)
    if args.marker:
        with open(args.marker, "w", encoding="utf-8") as datei:
            datei.write("aktiv\n")
        return 0
    try:
        if not args.nur_version:
            leer = [f for f in felder if not getattr(args, f)]
            if leer:
                raise Fehlt("Angabe fehlt: {}".format(", ".join("--" + f for f in leer)))
        version = version_pruefen(version_lesen())
        if args.nur_version:
            print("VERSION-OK " + version)
            return 0
        schreiben(args.ausgabe, rechte(args.worktree, args.haupt, args.workflows, args.changelog,
                                       args.rules, args.ausgabe))
    except Fehlt as grund:
        print("RECHTE-FEHLT {}".format(grund))
        return 1
    print("RECHTE-OK " + args.ausgabe)
    return 0


if __name__ == "__main__":
    sys.exit(main())
