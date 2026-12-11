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

  python git-pruefung.py push --root {root} [--deploy-on-push] [--ohne-sichtbarkeit]
                              [--bestaetigt 20|21|24|25]... [--bestaetigt-ziel {host/pfad}]
      Remote-, Tracking-, Sichtbarkeits- und Deploy-Pruefung, danach
      `git push origin HEAD:refs/heads/{ziel}` - genau der gepruefte Branch, nie --force.
      Eine Ablehnung wird klassifiziert. Sichtbarkeit: nur die tatsaechliche Push-URL zaehlt;
      GitHub -> gh, lokaler Pfad -> keine Veroeffentlichung, sonst Code 24.
      Mehr als eine Push-URL (zweite pushurl/url) -> Code 24: gepusht wuerde an alle,
      geprueft waere nur eine.
      --ohne-sichtbarkeit: oeffentlich (23) und „kein GitHub-Ziel" (24) sind kein Stopp -
      nur fuer einen vom Menschen aufgerufenen Push (dtb:commit-and-push); der Auto-Push des
      Checkpoints setzt den Schalter nie. Auch mit Schalter bleibt Code 24, wenn die
      tatsaechliche Push-URL auf einen anderen Host oder ein anderes Repo zeigt als die
      eingetragene (insteadOf/pushInsteadOf - eine verdeckte Umleitung; https<->ssh auf
      dasselbe Repo ist keine) oder es mehrere Push-URLs gibt. Alle uebrigen Stopps gelten.
      --bestaetigt 20|21|24|25: der Mensch hat genau diesen Stopp (kein Tracking-Branch, fremdes
      Remote, umgeleitete Push-URL bzw. Live-Deploy) bestaetigt - nur er entfaellt, alle
      uebrigen Pruefungen und der explizite Refspec gelten weiter (dtb:commit-and-push nach `ja`;
      der Checkpoint setzt ihn nie). Bei 20 pusht das Programm mit -u auf einen Branch gleichen
      Namens am Push-Remote. 24 wirkt nur mit --ohne-sichtbarkeit und nur auf die Umleitung
      (stderr nennt eingetragenes und tatsaechliches Ziel); mehrere Push-URLs bleiben ein Stopp.
      --bestaetigt-ziel {host/pfad}: Pflicht zu --bestaetigt 24 (sonst Code 2) - die
      `tatsaechlich:`-Zeile, die der Mensch bestaetigt hat. Gepusht wird nur, wenn das
      tatsaechliche Ziel genau dieses ist; sonst Code 24. Ein Ziel `<nicht lesbar>` ist nicht
      bestaetigbar.

Ausgabe
-------
  stdout: genau eine Zeile `CODE {n} {kurzgrund}`
  stderr: Details (Pfade, Datei:Zeile). Ein Musterwert wird nie ausgegeben.

Exit-Codes
----------
   0  ok (push: `CODE 0 {alt}..{neu} ({n} Commits) → {remote}/{branch}`, bei einem neuen
      Remote-Branch `CODE 0 {neu} ({n} Commits, neuer Branch) → {remote}/{branch}`)
   2  Aufruffehler (falsche Argumente, Root ist kein Git-Repo)
  10  Red-Flag (Dateiname, Datei > 1 MB, neu getracktes .claude/settings.local.json
      in jedem Ordner)
  11  Merge, Rebase, Cherry-Pick oder Revert laeuft
  12  detached HEAD
  13  Inhalts-Treffer (Schluesselmuster in hinzugefuegten Zeilen, auch Binaerinhalt;
      eine unlesbare Datei zaehlt als Treffer) - hat Vorrang vor 10; beide Pruefungen
      laufen immer ueber alle Pfade, stderr nennt die Treffer beider
  20  kein Tracking-Branch
  21  fremdes Remote (nicht genau ein Remote `origin`, oder Push-Ziel nicht `origin`)
  22  non-fast-forward (Push abgelehnt, Remote divergiert)
  23  oeffentliches Repo
  24  Sichtbarkeit nicht ermittelbar (Ziel weder GitHub noch lokal, kein gh, Fehler,
      Timeout 15 s)
  25  Live-Deploy (--deploy-on-push)
  26  Push aus anderem Grund abgelehnt
  30  nichts zu pushen

Unerwartete Fehler enden als Code 2 (Aufruffehler) mit Fehlertyp auf stderr - nie ohne
CODE-Zeile.

Plattform: setzt UTF-8 und LF auf stdout/stderr selbst, loest `~` und MSYS-Pfade
(`/c/...`) selbst auf, ruft git mit LC_ALL=C auf (englische Meldungen fuer die
Klassifizierung). git und gh werden nur aus absoluten PATH-Eintraegen gestartet, nie aus
dem aktuellen Verzeichnis.
"""

import argparse
import fnmatch
import json
import os
import re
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


def finde_programm(name):
    """Absoluter Pfad eines Programms aus PATH. Nur absolute PATH-Eintraege zaehlen, nie das
    aktuelle Verzeichnis: ein `git.exe`/`gh.cmd` im Projekt koennte sonst die Pruefung ersetzen
    (Windows-CreateProcess und shutil.which unter Windows suchen dort zuerst)."""
    exts = [""]
    if os.name == "nt":
        exts = [e for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if e]
    for d in os.environ.get("PATH", "").split(os.pathsep):
        d = d.strip().strip('"')
        if not d or not os.path.isabs(d):
            continue
        for e in exts:
            p = os.path.join(d, name + e)
            if os.path.isfile(p) and (os.name == "nt" or os.access(p, os.X_OK)):
                return p
    return None


GIT = [None]


def git_env():
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    env["LANG"] = "C"
    env["LANGUAGE"] = "C"
    env["GIT_TERMINAL_PROMPT"] = "0"
    # kein GUI-Dialog des Git Credential Manager: unter Windows haelt er die Pipes offen,
    # der Timeout greift dann nicht und der Checkpoint haengt
    env["GCM_INTERACTIVE"] = "never"
    return env


def git(root, *args, timeout=None, roh=False, env_extra=None):
    """roh=True: stdout als Bytes, ohne Zeilenende-Uebersetzung - der Textmodus machte aus
    einem einzelnen \r einen Zeilenumbruch und teilte so eine hinzugefuegte Zeile."""
    if GIT[0] is None:
        GIT[0] = finde_programm("git")
        if GIT[0] is None:
            raise Stopp(2, "Aufruffehler", ["git nicht gefunden (PATH)"])
    text = {} if roh else {"encoding": "utf-8", "errors": "replace"}
    env = git_env()
    env.update(env_extra or {})
    return subprocess.run(
        [GIT[0], "-C", root, *args],
        capture_output=True, env=env, stdin=subprocess.DEVNULL, timeout=timeout,
        **text,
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
                      ("rebase-apply", "Rebase"), ("CHERRY_PICK_HEAD", "Cherry-Pick"),
                      ("REVERT_HEAD", "Revert"), ("sequencer", "Cherry-Pick/Revert")):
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
        if "D" in status and not os.path.lexists(os.path.join(root, pfad)):
            continue  # Loeschung bringt nichts in die Historie
        name = pfad.rsplit("/", 1)[-1].lower()
        if any(fnmatch.fnmatchcase(name, m.lower()) for m in RED_FLAG_NAMEN):
            treffer.append(f"{pfad}: Dateiname (Red-Flag-Muster)")
            continue
        voll = os.path.join(root, pfad)
        if os.path.isfile(voll) and os.path.getsize(voll) > RED_FLAG_GROESSE:
            treffer.append(f"{pfad}: Datei groesser als 1 MB")
            continue
        # neu im Baum: untracked, hinzugefuegt, oder per Umbenennen/Kopieren entstanden
        neu_getrackt = status == "??" or status[0] in "ARC"
        if neu_getrackt and any(pfad == m or pfad.endswith("/" + m) for m in RED_FLAG_NEU_GETRACKT):
            treffer.append(f"{pfad}: neu getrackt (gehoert in .gitignore)")
    return treffer


class NichtLesbar(Exception):
    pass


def hinzugefuegte_zeilen(root, status, pfad, mit_head):
    """(Zeilennummer, Text) aller Zeilen, die der Commit neu in die Historie bringt.
    Binaerinhalt und UTF-16 werden mitgeprueft (die Muster sind ASCII; NUL-Bytes entfernt
    inhalts_treffer vor dem Abgleich), nie uebersprungen; eine
    unlesbare Datei ist ein Treffer, kein Durchlass."""
    voll = os.path.join(root, pfad)
    if status == "??" or not mit_head or status.startswith("A"):
        try:
            with open(voll, "rb") as f:
                daten = f.read()
        except OSError as e:
            raise NichtLesbar(str(e))
        text = daten.decode("utf-8", errors="replace")
        return list(enumerate(text.split("\n"), start=1))
    # --no-textconv: gepruft werden die Bytes, die committet werden, nicht eine Umwandlung
    r = git(root, "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--text", "-U0",
            "HEAD", "--", pfad, roh=True)
    if r.returncode != 0:  # ein git-Fehler ist kein "keine Zeilen" - fail-closed
        raise NichtLesbar(r.stderr.decode("utf-8", errors="replace").strip())
    zeilen = []
    neu = 0
    im_hunk = False
    # nur an \n teilen (git trennt Diff-Zeilen nur dort) - splitlines() teilte auch an \r,
    # \v, \f, \u2028 usw. und liess den Rest einer hinzugefuegten Zeile ungeprueft
    for zeile in r.stdout.decode("utf-8", errors="replace").split("\n"):
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", zeile)
        if m:
            neu = int(m.group(1))
            im_hunk = True
            continue
        if not im_hunk:
            continue  # Kopf (diff/index/---/+++) - nur vor dem ersten Hunk; danach ist
            # eine Zeile `+++…` eine hinzugefuegte Zeile, die mit `++` beginnt
        if zeile.startswith("+"):
            zeilen.append((neu, zeile[1:]))
            neu += 1
    return zeilen


def inhalts_treffer(root, eintraege):
    mit_head = hat_head(root)
    muster = {name: re.compile(rx) for name, rx in INHALT_MUSTER.items()}
    treffer = []
    for status, pfad in eintraege:
        if "D" in status and not os.path.lexists(os.path.join(root, pfad)):
            continue
        try:
            zeilen = hinzugefuegte_zeilen(root, status, pfad, mit_head)
        except NichtLesbar:
            treffer.append(f"{pfad}: nicht lesbar - Inhalt nicht pruefbar")
            continue
        for nr, text in zeilen:
            text = text.replace("\x00", "")  # UTF-16 (PowerShell 5.1 `>`/Out-File): NUL zwischen den Zeichen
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
    it = inhalts_treffer(root, eintraege)  # immer - auch Red-Flag-Pfade (z.B. .env) auf Schluessel pruefen
    if it:
        raise Stopp(13, "Inhalts-Treffer (Schluesselmuster)", it + rf)
    if rf:
        raise Stopp(10, "Red-Flag", rf)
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


def lokaler_pfad(url):
    """Push-Ziel ist ein Pfad auf dieser Maschine (keine Veroeffentlichung). Netzwerkpfade
    (UNC `\\\\host`, `//host`) und jede Form mit Host zaehlen nicht dazu."""
    if url.startswith(("\\\\", "//")):
        return False
    if url.startswith("file:///"):
        rest = url[len("file:///"):]
        return not rest.startswith(("/", "\\"))  # file:////host/share ist ein Netzpfad
    if re.match(r"^[A-Za-z]:[\\/]", url) or url.startswith(("/", "./", "../")):
        return True
    return False


def push_urls(root, remote):
    """Tatsaechliche Push-URLs des Remotes (insteadOf/pushInsteadOf angewandt) und die
    eingetragenen Rohwerte (pushurl, sonst url). Mehr als eine tatsaechliche URL -> Code 24."""
    r = git(root, "remote", "get-url", "--push", "--all", remote)
    eff = [z.strip() for z in r.stdout.splitlines() if z.strip()] if r.returncode == 0 else []
    if len(eff) > 1:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (mehrere Push-URLs)",
                    [f"{len(eff)} Push-URLs fuer origin"])
    def werte(schluessel):  # zeilenweise: lokale Pfade duerfen Leerzeichen enthalten
        out = git(root, "config", "--get-all", schluessel).stdout
        return [z.strip() for z in out.splitlines() if z.strip()]
    roh = werte(f"remote.{remote}.pushurl") or werte(f"remote.{remote}.url")
    return eff, roh


def ziel_kennung(url):
    """(Host, Pfad) eines Push-Ziels, Schreibweise egal: https://github.com/a/b.git und
    git@github.com:a/b bezeichnen dasselbe Repo. Lokale Pfade -> ("lokal", Pfad)."""
    url = url.strip()
    repo = github_repo(url)
    if repo:
        return ("github.com", repo.lower())
    if lokaler_pfad(url):
        pfad = url[len("file://"):] if url.startswith("file://") else url
        if re.match(r"^/[A-Za-z]:", pfad):  # file:///C:/… -> C:/…
            pfad = pfad[1:]
        return ("lokal", os.path.normcase(os.path.abspath(pfad)))
    m = re.match(r"^[a-z][a-z0-9+.-]*://(?:[^@/]+@)?([^/:]+)(?::\d+)?(?:/(.*))?$", url, re.I) \
        or (None if "://" in url else re.match(r"^(?:[^@/]+@)?([^/:]+):(.*)$", url))
    if m:
        pfad = re.sub(r"(\.git)?/*$", "", m.group(2) or "").strip("/")
        kennung = (m.group(1).lower(), pfad.lower())
        if not any("@" in teil for teil in kennung):
            return kennung
    return ("?", url)  # nur zum Vergleich - angezeigt wird es ueber anzeige()


def anzeige(kennung):
    """Kennung fuer stderr: nie Zugangsdaten (user:token@) - eine nicht lesbare URL wird
    geschwaerzt statt ausgegeben."""
    host, pfad = kennung
    if host == "?" or "@" in host or "@" in pfad:
        return "<nicht lesbar>"
    return f"{host}/{pfad}"


def umleitung(root, remote, bestaetigt_ziel=None):
    """Mit --ohne-sichtbarkeit: nur noch die verdeckte Umleitung (anderer Host oder anderes
    Repo als eingetragen) und mehrere Push-URLs stoppen; https<->ssh auf dasselbe Repo und
    ein normales Ziel ohne GitHub (z.B. GitLab) laufen durch. Die Umleitung ist mit
    --bestaetigt 24 --bestaetigt-ziel {host/pfad} bestaetigbar (z.B. ein eigener
    insteadOf-Kurzalias) - der Stopp nennt dafuer beide Ziele als Host/Pfad (nie Zugangsdaten).
    Die Bestaetigung gilt nur fuer genau das gezeigte Ziel: weicht das tatsaechliche Ziel beim
    zweiten Aufruf ab, bleibt es Code 24. Ein nicht lesbares Ziel und mehrere Push-URLs sind
    nicht bestaetigbar."""
    eff, roh = push_urls(root, remote)
    soll = {ziel_kennung(u) for u in roh}
    ist = [ziel_kennung(u) for u in eff]
    umgeleitet = [k for k in ist if k not in soll]
    if not umgeleitet:
        return
    if bestaetigt_ziel is None:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (Push-URL umgeleitet)",
                    [f"eingetragen: {anzeige(k)}" for k in sorted(soll)]
                    + [f"tatsaechlich: {anzeige(k)}" for k in ist])
    falsch = [k for k in umgeleitet
              if anzeige(k) == "<nicht lesbar>" or anzeige(k) != bestaetigt_ziel.strip()]
    if falsch:
        gezeigt = "<nicht lesbar>" if "@" in bestaetigt_ziel else bestaetigt_ziel.strip()
        raise Stopp(24, "Push-URL umgeleitet, bestaetigtes Ziel stimmt nicht",
                    [f"bestaetigt: {gezeigt}"] + [f"tatsaechlich: {anzeige(k)}" for k in falsch])


def sichtbarkeit(root, remote):
    """Geprueft wird nur die tatsaechliche Push-URL (`get-url --push`, insteadOf und
    pushInsteadOf angewandt) - nie die konfigurierte: deren Urteil darf ein anderes Ziel
    nicht erben. GitHub -> Sichtbarkeit per gh; lokaler Pfad -> keine Veroeffentlichung;
    alles andere -> nicht ermittelbar."""
    eff, _ = push_urls(root, remote)
    url = eff[0] if eff else ""
    repo = github_repo(url)
    if not repo:
        if url and lokaler_pfad(url):
            return
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (kein GitHub- oder lokales Ziel)")
    gh = finde_programm("gh")
    if not gh:
        raise Stopp(24, "Sichtbarkeit nicht ermittelbar (gh fehlt)")
    env = dict(os.environ)
    env["GH_PROMPT_DISABLED"] = "1"
    for k in ("GH_HOST", "GH_REPO"):
        env.pop(k, None)  # Host steht explizit im Argument
    try:
        g = subprocess.run(
            [gh, "repo", "view", f"github.com/{repo}", "--json", "visibility"],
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


def push_remote(root, branch):
    """Das Remote, an das `git push` diesen Branch schickt (pushRemote, pushDefault, remote)."""
    for schluessel in (f"branch.{branch}.pushRemote", "remote.pushDefault",
                       f"branch.{branch}.remote"):
        wert = git(root, "config", "--get", schluessel).stdout.strip()
        if wert:
            return wert
    return "origin"


def push(args):
    root = git_root(pfad_aufloesen(args.root))
    bestaetigt = set(args.bestaetigt or [])
    if (24 in bestaetigt) != (args.bestaetigt_ziel is not None):
        raise Stopp(2, "Aufruffehler", ["--bestaetigt 24 und --bestaetigt-ziel nur zusammen"])
    sonderzustaende(root)
    remotes = [z for z in git(root, "remote").stdout.split() if z]
    if remotes != ["origin"] and 21 not in bestaetigt:
        raise Stopp(21, "fremdes Remote", [f"Remotes: {', '.join(remotes) or '(keins)'}"])
    branch = git(root, "branch", "--show-current").stdout.strip()
    up = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    remote = push_remote(root, branch)
    upstream_setzen = up.returncode != 0 or not up.stdout.strip()
    if upstream_setzen:
        if 20 not in bestaetigt:
            raise Stopp(20, "kein Tracking-Branch", [f"Branch: {branch}"])
        ziel_name = f"{remote}/{branch}"  # bestaetigt: Upstream gleichen Namens anlegen (-u)
    else:
        ziel = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{push}")
        ziel_name = ziel.stdout.strip() if ziel.returncode == 0 else up.stdout.strip()
        if not ziel_name.startswith(remote + "/"):
            raise Stopp(26, "Push abgelehnt (Push-Ziel nicht ermittelbar)", [f"Ziel: {ziel_name}"])
    if remote != "origin" and 21 not in bestaetigt:
        raise Stopp(21, "fremdes Remote", [f"Push-Ziel: {ziel_name}"])
    # "nichts zu pushen" vor Deploy und Sichtbarkeit: ohne neuen Commit ist keiner der beiden
    # Stopps ein Befund, und der gh-Aufruf entfaellt. Ein neuer Remote-Branch ist immer ein
    # Push (er legt den Branch an), auch ohne eigenen Commit.
    alt = git(root, "rev-parse", "--short", "--verify", "--quiet", ziel_name).stdout.strip()
    if alt:
        a = git(root, "rev-list", "--count", f"{ziel_name}..HEAD")
        if a.returncode != 0:
            a = git(root, "rev-list", "--count", "@{u}..HEAD")
        n = a.stdout.strip()
        if n in ("", "0"):
            raise Stopp(30, "nichts zu pushen")
    else:
        n = git(root, "rev-list", "--count", "HEAD", "--not", f"--remotes={remote}").stdout.strip() or "?"
    if args.deploy_on_push and 25 not in bestaetigt:
        raise Stopp(25, "Live-Deploy (deploy_on_push)")
    if args.ohne_sichtbarkeit:
        umleitung(root, remote, args.bestaetigt_ziel)
    else:
        sichtbarkeit(root, remote)
    # Expliziter Refspec: genau der gepruefte Branch geht zum geprueften Ziel - unabhaengig
    # von push.default (bei `matching` schickte ein nacktes `git push` alle Branches mit)
    ziel_branch = ziel_name[len(remote) + 1:]
    # kein Passphrasen-Prompt von ssh - ausser der Nutzer hat ssh selbst konfiguriert
    ssh = {}
    if not (os.environ.get("GIT_SSH_COMMAND") or os.environ.get("GIT_SSH")
            or git(root, "config", "--get", "core.sshCommand").stdout.strip()):
        ssh = {"GIT_SSH_COMMAND": "ssh -o BatchMode=yes"}
    try:
        p = git(root, "push", *(["-u"] if upstream_setzen else []), remote,
                f"HEAD:refs/heads/{ziel_branch}", timeout=PUSH_TIMEOUT_S, env_extra=ssh)
    except subprocess.TimeoutExpired:
        raise Stopp(26, f"Push abgelehnt (Timeout {PUSH_TIMEOUT_S} s)")
    if p.returncode != 0:
        aus = p.stderr
        erste = [z for z in aus.splitlines() if z.strip()][:3]
        if "non-fast-forward" in aus or "fetch first" in aus:
            raise Stopp(22, "non-fast-forward", erste)
        raise Stopp(26, "Push abgelehnt", erste)
    sha = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    # Bereich statt nur HEAD: mitgeschickt werden alle lokal vorausliegenden Commits
    anzahl = f"{n} Commit" + ("" if n == "1" else "s")
    bereich = f"{alt}..{sha} ({anzahl})" if alt else f"{sha} ({anzahl}, neuer Branch)"
    return melde(0, f"{bereich} → {ziel_name}")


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
    pu.add_argument("--ohne-sichtbarkeit", action="store_true")
    pu.add_argument("--bestaetigt", type=int, choices=(20, 21, 24, 25), action="append")
    pu.add_argument("--bestaetigt-ziel")
    args = parser.parse_args(argv)
    try:
        return commit_check(args) if args.befehl == "commit-check" else push(args)
    except Stopp as s:
        return melde(s.code, s.grund, s.details)
    except Exception as e:  # nie ohne CODE-Zeile enden (Vertrag beider Skills)
        return melde(2, "Aufruffehler", [f"{type(e).__name__}: {e}"])


if __name__ == "__main__":
    sys.exit(main())
