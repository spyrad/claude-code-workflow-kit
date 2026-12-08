"""git-pruefung.py - Commit- und Push-Pruefung fuer dtb:commit-and-push und dtb:workflow-checkpoint.

Eine Quelle fuer alle Stopps vor einem Commit bzw. Push. Das Programm entscheidet
deterministisch und meldet jeden Stopp-Grund ueber einen eigenen Exit-Code.

Gegen-Hinweis (Kopplung): Dieses Programm gehoert `dtb:commit-and-push` und wird von
`dtb:workflow-checkpoint` Schritt 5b mitgenutzt - Pfad, Unterbefehle und Exit-Codes nur
mit beiden Seiten aendern.

Aufruf
------
  python git-pruefung.py commit-check --root {root} [--pfad {p}]...
      Sonderzustaende des Roots, Red-Flags und Inhaltspruefung auf den genannten Pfaden.
      Ohne --pfad: alle geaenderten und untracked Pfade des Roots (wie commit-and-push).
      --pfad darf relativ zum Root oder absolut sein und darf ein Verzeichnis nennen.

  python git-pruefung.py push --root {root} [--deploy-on-push]
      Remote-, Tracking-, Sichtbarkeits- und Deploy-Pruefung, danach `git push` ohne
      Optionen (nie --force). Eine Ablehnung wird klassifiziert.

Ausgabe
-------
  stdout: genau eine Zeile `CODE {n} {kurzgrund}`
  stderr: Details (Pfade, Datei:Zeile). Ein Musterwert wird nie ausgegeben.

Exit-Codes
----------
   0  ok (push: `CODE 0 {short-sha} -> {remote}/{branch}`)
   2  Aufruffehler (falsche Argumente, Root ist kein Git-Repo)
  10  Red-Flag (Dateiname, Datei > 1 MB, neu getracktes .claude/settings.local.json)
  11  Merge, Rebase oder Cherry-Pick laeuft
  12  detached HEAD
  13  Inhalts-Treffer (Schluesselmuster in hinzugefuegten Zeilen)
  20  kein Tracking-Branch
  21  fremdes Remote (nicht genau ein Remote `origin`, oder Push-Ziel nicht `origin`)
  22  non-fast-forward (Push abgelehnt, Remote divergiert)
  23  oeffentliches Repo
  24  Sichtbarkeit nicht ermittelbar (keine GitHub-URL, kein gh, Fehler, Timeout 15 s)
  25  Live-Deploy (--deploy-on-push)
  26  Push aus anderem Grund abgelehnt
  30  nichts zu pushen

Plattform: setzt UTF-8 und LF auf stdout/stderr selbst, loest `~` und MSYS-Pfade
(`/c/...`) selbst auf, ruft git mit LC_ALL=C auf (englische Meldungen fuer die
Klassifizierung).
"""

import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys

# ---------------------------------------------------------------------------
# Muster (je eine benannte Liste - die eine Quelle fuer beide Skills)
# ---------------------------------------------------------------------------

# Red-Flags auf den Dateinamen (Basename, ohne Gross-/Kleinschreibung).
RED_FLAG_NAMEN = [
    ".env*", "secrets.*", "credentials.*", "*.pem", "*.key", "id_rsa*",
    "*.p12", "*.pfx", "*.keystore", ".npmrc",
]
# Red-Flag: Datei groesser als diese Grenze (Binaries, DB-Dumps).
RED_FLAG_GROESSE = 1024 * 1024
# Red-Flag: dieser Pfad darf nicht neu getrackt werden (gehoert in .gitignore).
RED_FLAG_NEU_GETRACKT = [".claude/settings.local.json"]

# Inhaltsmuster: nur hochpraezise Praefix-Muster mit Mindestlaenge, geprueft auf
# hinzugefuegte Zeilen. Name -> Regex. Der Treffer-Wert wird nie ausgegeben.
INHALT_MUSTER = {
    "privater Schluessel": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "Anthropic-Schluessel": r"sk-ant-[A-Za-z0-9_\-]{20,}",
    "GitHub-Token": r"ghp_[A-Za-z0-9]{36}",
    "GitHub-PAT": r"github_pat_[A-Za-z0-9_]{22,}",
    "AWS-Zugangsschluessel": r"AKIA[0-9A-Z]{16}",
    "Slack-Token": r"xox[bp]-[A-Za-z0-9\-]{10,}",
}

GH_TIMEOUT_S = 15
PUSH_TIMEOUT_S = 120


# ---------------------------------------------------------------------------
# Ausgabe
# ---------------------------------------------------------------------------

class Stopp(Exception):
    def __init__(self, code, grund, details=None):
        super().__init__(grund)
        self.code = code
        self.grund = grund
        self.details = details or []


def melde(code, grund, details=None):
    for zeile in details or []:
        sys.stderr.write(zeile + "\n")
    sys.stdout.write(f"CODE {code} {grund}\n")
    sys.stdout.flush()
    sys.stderr.flush()
    return code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        melde(2, "Aufruffehler", [message])
        sys.exit(2)


# ---------------------------------------------------------------------------
# Hilfen
# ---------------------------------------------------------------------------

def pfad_aufloesen(p):
    """`~` und MSYS-Form `/c/...` in einen Pfad wandeln, den Windows-Python oeffnet."""
    p = os.path.expanduser(p)
    if os.name == "nt":
        m = re.match(r"^/([a-zA-Z])(/.*)?$", p)
        if m:
            p = f"{m.group(1).upper()}:{m.group(2) or '/'}"
    return os.path.abspath(p)


def git_env():
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    env["LANG"] = "C"
    env["LANGUAGE"] = "C"
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env


def git(root, *args, timeout=None):
    return subprocess.run(
        ["git", "-C", root, *args],
        capture_output=True, encoding="utf-8", errors="replace",
        env=git_env(), stdin=subprocess.DEVNULL, timeout=timeout,
    )


def git_root(root):
    r = git(root, "rev-parse", "--show-toplevel")
    if r.returncode != 0:
        raise Stopp(2, "Aufruffehler", [f"kein Git-Repo: {root}"])
    return pfad_aufloesen(r.stdout.strip())


def git_pfad(root, name):
    r = git(root, "rev-parse", "--git-path", name)
    p = r.stdout.strip()
    return p if os.path.isabs(p) else os.path.join(root, p)


def sonderzustaende(root):
    for name, art in (("MERGE_HEAD", "Merge"), ("rebase-merge", "Rebase"),
                      ("rebase-apply", "Rebase"), ("CHERRY_PICK_HEAD", "Cherry-Pick")):
        if os.path.exists(git_pfad(root, name)):
            raise Stopp(11, f"{art} laeuft")
    if git(root, "symbolic-ref", "-q", "HEAD").returncode != 0:
        raise Stopp(12, "detached HEAD")


def hat_head(root):
    return git(root, "rev-parse", "--verify", "-q", "HEAD").returncode == 0


def geaenderte_pfade(root, pfade):
    """Liste (status, pfad) aus `git status --porcelain -z`, eingeschraenkt auf pfade."""
    args = ["status", "--porcelain=v1", "-z", "--untracked-files=all"]
    if pfade:
        args += ["--", *pfade]
    r = git(root, *args)
    if r.returncode != 0:
        raise Stopp(2, "Aufruffehler", [r.stderr.strip()])
    teile = r.stdout.split("\0")
    ergebnis = []
    i = 0
    while i < len(teile):
        eintrag = teile[i]
        i += 1
        if len(eintrag) < 4:
            continue
        status, pfad = eintrag[:2], eintrag[3:]
        if "R" in status or "C" in status:
            i += 1  # Quellpfad der Umbenennung ueberspringen
        ergebnis.append((status, pfad))
    return ergebnis


def pfadangabe(root, p):
    """--pfad relativ zum Root oder absolut -> Pfad relativ zum Root (Forward-Slashes)."""
    if os.path.isabs(p) or p.startswith("~") or re.match(r"^/[a-zA-Z]/", p):
        p = os.path.relpath(pfad_aufloesen(p), root)
    return p.replace("\\", "/")


# ---------------------------------------------------------------------------
# commit-check
# ---------------------------------------------------------------------------

def red_flags(root, eintraege):
    treffer = []
    for status, pfad in eintraege:
        if "D" in status:
            continue  # Loeschung bringt nichts in die Historie
        name = pfad.rsplit("/", 1)[-1].lower()
        if any(fnmatch.fnmatchcase(name, m.lower()) for m in RED_FLAG_NAMEN):
            treffer.append(f"{pfad}: Dateiname (Red-Flag-Muster)")
            continue
        voll = os.path.join(root, pfad)
        if os.path.isfile(voll) and os.path.getsize(voll) > RED_FLAG_GROESSE:
            treffer.append(f"{pfad}: Datei groesser als 1 MB")
            continue
        if pfad in RED_FLAG_NEU_GETRACKT and status in ("??", "A ", "AM"):
            treffer.append(f"{pfad}: neu getrackt (gehoert in .gitignore)")
    return treffer


def hinzugefuegte_zeilen(root, status, pfad, mit_head):
    """(Zeilennummer, Text) aller Zeilen, die der Commit neu in die Historie bringt."""
    voll = os.path.join(root, pfad)
    if status == "??" or not mit_head or status.startswith("A"):
        try:
            with open(voll, "rb") as f:
                daten = f.read()
        except OSError:
            return []
        if b"\0" in daten[:8192]:
            return []
        text = daten.decode("utf-8", errors="replace")
        return list(enumerate(text.splitlines(), start=1))
    r = git(root, "diff", "--no-color", "--no-ext-diff", "-U0", "HEAD", "--", pfad)
    zeilen = []
    neu = 0
    for zeile in r.stdout.splitlines():
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", zeile)
        if m:
            neu = int(m.group(1))
            continue
        if zeile.startswith("+++") or zeile.startswith("---"):
            continue
        if zeile.startswith("+"):
            zeilen.append((neu, zeile[1:]))
            neu += 1
    return zeilen


def inhalts_treffer(root, eintraege):
    mit_head = hat_head(root)
    muster = {name: re.compile(rx) for name, rx in INHALT_MUSTER.items()}
    treffer = []
    for status, pfad in eintraege:
        if "D" in status:
            continue
        for nr, text in hinzugefuegte_zeilen(root, status, pfad, mit_head):
            for name, rx in muster.items():
                if rx.search(text):
                    treffer.append(f"{pfad}:{nr}: {name}")
    return treffer


def commit_check(args):
    root = git_root(pfad_aufloesen(args.root))
    sonderzustaende(root)
    pfade = [pfadangabe(root, p) for p in (args.pfad or [])]
    eintraege = geaenderte_pfade(root, pfade)
    rf = red_flags(root, eintraege)
    if rf:
        raise Stopp(10, "Red-Flag", rf)
    it = inhalts_treffer(root, eintraege)
    if it:
        raise Stopp(13, "Inhalts-Treffer (Schluesselmuster)", it)
    return melde(0, f"ok ({len(eintraege)} Pfade geprueft)")


# ---------------------------------------------------------------------------
# push
# ---------------------------------------------------------------------------

def github_repo(url):
    url = url.strip()
    for rx in (r"^https?://(?:[^@/]+@)?github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
               r"^(?:ssh://)?git@github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$"):
        m = re.match(rx, url)
        if m:
            return f"{m.group(1)}/{m.group(2)}"
    return None


def push_urls(root):
    """Push-URL von origin: zuerst expandiert (insteadOf/pushInsteadOf angewandt), dann
    wie konfiguriert. Geht der Push zu GitHub, ist die expandierte URL eine GitHub-URL
    und wird geprueft; nur wenn sie es nicht ist, zaehlt die konfigurierte."""
    urls = []
    r = git(root, "remote", "get-url", "--push", "origin")
    if r.returncode == 0 and r.stdout.strip():
        urls.append(r.stdout.strip())
    for schluessel in ("remote.origin.pushurl", "remote.origin.url"):
        c = git(root, "config", "--get", schluessel)
        if c.returncode == 0 and c.stdout.strip():
            urls.append(c.stdout.strip())
            break
    return urls


def sichtbarkeit(root):
    repo = next((x for x in map(github_repo, push_urls(root)) if x), None)
    if not repo:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (keine GitHub-URL)")
    gh = shutil.which("gh")
    if not gh:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (gh fehlt)")
    env = dict(os.environ)
    env["GH_PROMPT_DISABLED"] = "1"
    try:
        g = subprocess.run(
            [gh, "repo", "view", repo, "--json", "visibility"],
            capture_output=True, encoding="utf-8", errors="replace",
            env=env, stdin=subprocess.DEVNULL, timeout=GH_TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        raise Stopp(24, f"Sichtbarkeit nicht ermittelbar (gh Timeout {GH_TIMEOUT_S} s)")
    except OSError as e:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (gh nicht startbar)", [str(e)])
    if g.returncode != 0:
        erste = (g.stderr.strip().splitlines() or [""])[0]
        raise Stopp(24, f"Sichtbarkeit nicht ermittelbar (gh Exit {g.returncode})", [erste])
    try:
        wert = str(json.loads(g.stdout).get("visibility", "")).upper()
    except (ValueError, AttributeError):
        wert = ""
    if wert == "PUBLIC":
        raise Stopp(23, f"oeffentliches Repo ({repo})")
    if wert not in ("PRIVATE", "INTERNAL"):
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (unbekannte Antwort)")


def push(args):
    root = git_root(pfad_aufloesen(args.root))
    sonderzustaende(root)
    remotes = [z for z in git(root, "remote").stdout.split() if z]
    if remotes != ["origin"]:
        raise Stopp(21, "fremdes Remote", [f"Remotes: {', '.join(remotes) or '(keins)'}"])
    branch = git(root, "branch", "--show-current").stdout.strip()
    up = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if up.returncode != 0 or not up.stdout.strip():
        raise Stopp(20, "kein Tracking-Branch", [f"Branch: {branch}"])
    ziel = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{push}")
    ziel_name = ziel.stdout.strip() if ziel.returncode == 0 else up.stdout.strip()
    if not ziel_name.startswith("origin/"):
        raise Stopp(21, "fremdes Remote", [f"Push-Ziel: {ziel_name}"])
    if args.deploy_on_push:
        raise Stopp(25, "Live-Deploy (deploy_on_push)")
    sichtbarkeit(root)
    ahead = git(root, "rev-list", "--count", "@{u}..HEAD").stdout.strip()
    if ahead in ("", "0"):
        raise Stopp(30, "nichts zu pushen")
    try:
        p = git(root, "push", timeout=PUSH_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise Stopp(26, f"Push abgelehnt (Timeout {PUSH_TIMEOUT_S} s)")
    if p.returncode != 0:
        aus = p.stderr
        erste = [z for z in aus.splitlines() if z.strip()][:3]
        if "non-fast-forward" in aus or "fetch first" in aus:
            raise Stopp(22, "non-fast-forward", erste)
        raise Stopp(26, "Push abgelehnt", erste)
    sha = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    return melde(0, f"{sha} → {ziel_name}")


# ---------------------------------------------------------------------------

def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        strom.reconfigure(encoding="utf-8", newline="\n")
    parser = Parser(prog="git-pruefung.py")
    sub = parser.add_subparsers(dest="befehl", required=True, parser_class=Parser)
    cc = sub.add_parser("commit-check")
    cc.add_argument("--root", required=True)
    cc.add_argument("--pfad", action="append")
    pu = sub.add_parser("push")
    pu.add_argument("--root", required=True)
    pu.add_argument("--deploy-on-push", action="store_true")
    args = parser.parse_args(argv)
    try:
        return commit_check(args) if args.befehl == "commit-check" else push(args)
    except Stopp as s:
        return melde(s.code, s.grund, s.details)


if __name__ == "__main__":
    sys.exit(main())
