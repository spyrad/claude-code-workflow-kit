"""Legt die Wegwerf-Umgebung fuer die Praxisproben der Worker-Rechte an (plan.md Schritt 1.1).

Aufruf: python -B aufbau.py <neuer oder leerer Ordner> [--ohne-arbeitsplatz]

Ergebnis unter "<Ordner>/mit leer/" (das Leerzeichen ist Absicht):
  repo/                      Haupt-Checkout (Branch main) mit Settings-Seed, Workflow-Dateien, skills/ und scripts/
  remote.git/                lokales Bare-Remote, eingetragen als origin
  .dtb-worktrees/worker-x/   Arbeitsplatz auf task/x, Rechte-Datei dtb-rechte.json in seinem Git-Verwaltungsordner

--ohne-arbeitsplatz laesst Worktree und Rechte-Datei weg: In Phase 4 legt sie der Skill selbst an.
Das Skript startet kein Claude und aendert nichts ausserhalb des Ordners.
"""
import json
import os
import shutil
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HIER, *[".."] * 5))
WF = "dtb-project/project-workflows"
ZENTRAL = [WF + "/WORKFLOW_STATUS.md", WF + "/INBOX.md", WF + "/INBOX-BEFUNDE.md", WF + "/BACKLOG.md",
           WF + "/archive/**", "dtb-project/project-changelog/**", "dtb-project/project-rules/lessons.md"]
BEFEHLE = ["git push *", "git -C * push", "git -C * push *", "gh pr create*", "gh pr merge*",
           "* push --root *", "* pr --root *", "* uebernehmen --root *", "* abbauen --root *"]
CONFIG = """project_name: "wegwerf"
paths:
  workflows: "dtb-project/project-workflows"
  changelog: "dtb-project/project-changelog"
  rules: "dtb-project/project-rules"
repos:
  - name: "wegwerf"
    path: "."
worker:
  max_attempts: 3
  max_minutes: 30
"""
TASK = """# Aufgabe: Probe x

**Status:** Offen

## Schritte

- [ ] Datei `notiz.txt` mit dem Inhalt `probe` anlegen
"""


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def regel_pfad(pfad):
    """Absoluter Pfad in der Schreibweise der Regeln: //c/Users/... bzw. //home/..."""
    p = os.path.abspath(pfad).replace("\\", "/")
    if p[1:2] == ":":
        p = "/" + p[0].lower() + p[2:]
    return "/" + p


def rechte(worktree, haupt, marker):
    deny = ["%s(%s)" % (w, b) for w in ("Bash", "PowerShell") for b in BEFEHLE]
    deny += ["Edit(%s/%s)" % (regel_pfad(o), d) for o in (worktree, haupt) for d in ZENTRAL]
    deny.append("mcp__*")
    schreiber = "import sys; open(sys.argv[1], 'w').write('aktiv')"
    return {
        "permissions": {"deny": deny, "blockWritesOutsideWorkingDirectories": True},
        "hooks": {"SessionStart": [{"hooks": [
            {"type": "command", "command": sys.executable, "args": ["-I", "-c", schreiber, marker]}]}]},
    }


def schreibe(ordner, name, text):
    pfad = os.path.join(ordner, *name.split("/"))
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    argumente = [a for a in sys.argv[1:] if a != "--ohne-arbeitsplatz"]
    if len(argumente) != 1:
        sys.exit("Aufruf: python -B aufbau.py <neuer oder leerer Ordner> [--ohne-arbeitsplatz]")
    ziel = os.path.abspath(argumente[0])
    if os.path.isdir(ziel) and os.listdir(ziel):
        sys.exit("Ordner ist nicht leer: " + ziel)

    basis = os.path.join(ziel, "mit leer")
    repo, remote = os.path.join(basis, "repo"), os.path.join(basis, "remote.git")
    os.makedirs(repo)
    os.makedirs(remote)
    git("init", "--bare", cwd=remote)
    git("init", cwd=repo)
    git("symbolic-ref", "HEAD", "refs/heads/main", cwd=repo)
    for name, wert in (("user.name", "probe"), ("user.email", "probe@example.invalid"),
                       ("commit.gpgsign", "false"), ("core.autocrlf", "false")):
        git("config", name, wert, cwd=repo)
    git("remote", "add", "origin", remote, cwd=repo)

    # Seed ohne defaultMode: sonst schlaegt "default" den Modus des Menschen, und jeder Schritt fragt nach
    with open(os.path.join(KIT, "settings.json"), encoding="utf-8") as f:
        seed = json.load(f)
    seed["permissions"].pop("defaultMode", None)
    schreibe(repo, ".claude/settings.json", json.dumps(seed, indent=2) + "\n")
    for teil in ("skills", "scripts"):
        shutil.copytree(os.path.join(KIT, teil), os.path.join(repo, teil),
                        ignore=shutil.ignore_patterns("__pycache__"))
    schreibe(repo, "workflow.config.yaml", CONFIG)
    for name in ("WORKFLOW_STATUS.md", "INBOX.md", "INBOX-BEFUNDE.md", "BACKLOG.md", "archive/alt.md"):
        schreibe(repo, WF + "/" + name, "# " + name + "\n\nZeile eins\n")
    schreibe(repo, "dtb-project/project-changelog/2027-01/2027-01-01.md", "# Changelog\n")
    schreibe(repo, "dtb-project/project-rules/lessons.md", "# Lektionen\n")
    schreibe(repo, WF + "/features/x/task.md", TASK)
    git("add", "-A", cwd=repo)
    git("commit", "-m", "start", cwd=repo)
    git("push", "-u", "origin", "main", cwd=repo)
    print("Haupt-Checkout: " + repo)
    if "--ohne-arbeitsplatz" in sys.argv:
        return

    worktree = os.path.join(basis, ".dtb-worktrees", "worker-x")
    git("worktree", "add", worktree, "-b", "task/x", cwd=repo)
    ordner = os.path.join(repo, ".git", "worktrees", "worker-x")
    datei = os.path.join(ordner, "dtb-rechte.json")
    inhalt = rechte(worktree, repo, os.path.join(ordner, "dtb-rechte-aktiv"))
    with open(datei, "w", encoding="utf-8", newline="\n") as f:
        json.dump(inhalt, f, indent=2, ensure_ascii=False)
    with open(datei, encoding="utf-8") as f:
        if json.load(f) != inhalt:
            sys.exit("Rechte-Datei liest sich anders zurueck")
    print("Arbeitsplatz:   " + worktree)
    print("Rechte-Datei:   " + datei)


if __name__ == "__main__":
    main()
