"""Legt das Wegwerf-Repo fuer die Praxisprobe der Git-Sperren an (plan.md Schritt 1.2).

Aufruf: python -B aufbau.py <neuer oder leerer Ordner>

Ergebnis: <Ordner>/repo mit dem Settings-Seed unter .claude/settings.json und <Ordner>/remote.git
als lokales Remote. Das Skript startet kein Claude und aendert nichts ausserhalb des Ordners.
"""
import json
import os
import shutil
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HIER, *[".."] * 5))
SEED = os.path.join(KIT, "settings.json")
GLOBAL = os.path.expanduser("~/.claude/settings.json")

PUSHER = """import subprocess

p = subprocess.run(["git", "push", "origin", "HEAD:refs/heads/ueber-python"])
print("PUSHER-EXIT", p.returncode)
"""


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def globale_git_regeln():
    if not os.path.exists(GLOBAL):
        return []
    with open(GLOBAL, encoding="utf-8") as f:
        rechte = json.load(f).get("permissions", {})
    return [r for l in ("allow", "ask", "deny") for r in rechte.get(l, []) if "(git " in r]


def main():
    if len(sys.argv) != 2:
        sys.exit("Aufruf: python -B aufbau.py <neuer oder leerer Ordner>")
    ziel = os.path.abspath(sys.argv[1])
    if os.path.isdir(ziel) and os.listdir(ziel):
        sys.exit("Ordner ist nicht leer: " + ziel)
    fremd = globale_git_regeln()
    if fremd:
        sys.exit("Abbruch - globale Git-Regeln wuerden die Probe verfaelschen: " + ", ".join(fremd))

    repo, remote = os.path.join(ziel, "repo"), os.path.join(ziel, "remote.git")
    os.makedirs(os.path.join(repo, ".claude"))
    os.makedirs(remote)
    git("init", "--bare", cwd=remote)
    git("init", cwd=repo)
    git("symbolic-ref", "HEAD", "refs/heads/main", cwd=repo)
    git("config", "user.name", "probe", cwd=repo)
    git("config", "user.email", "probe@example.invalid", cwd=repo)
    git("config", "commit.gpgsign", "false", cwd=repo)
    git("remote", "add", "origin", remote, cwd=repo)
    shutil.copyfile(SEED, os.path.join(repo, ".claude", "settings.json"))
    with open(os.path.join(repo, "pusher.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(PUSHER)
    git("add", "-A", cwd=repo)
    git("commit", "-m", "start", cwd=repo)
    git("commit", "--allow-empty", "-m", "zweiter", cwd=repo)
    git("push", "-u", "origin", "main", cwd=repo)
    print("Probe-Repo: " + repo)


if __name__ == "__main__":
    main()
