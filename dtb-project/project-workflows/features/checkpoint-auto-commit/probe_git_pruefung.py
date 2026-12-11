"""Probe-Suite fuer skills/dtb-commit-and-push/git-pruefung.py (nicht verteilt).

Legt je Fall ein Wegwerf-Repo im Temp-Ordner an (lokales Bare-Remote als origin),
ruft das Programm auf und vergleicht Exit-Code und Kopfzeile. Sichtbarkeit per
Attrappe `gh.cmd` (Windows) bzw. `gh` (POSIX) im PATH. Dazu die drei Unbekannten
aus dem plan-review 2026-11-13:
  (a) echtes gh ohne Anmeldung - Exit-Code und Dauer
  (b) Commit per Pfadangabe mit frisch per add aufgenommenem Monatsordner
  (c) die gh-Attrappe selbst

Schreibt das Ergebnis nach probe.md (neben dieser Datei). Exit 0 nur, wenn jeder
Fall ok ist.

Aufruf:  python -I probe_git_pruefung.py [--behalten]
Isolation: eigene leere globale Git-Config, keine System-Config, eigenes
XDG_CONFIG_HOME (globale Ignore-Liste), eigene gh-Config.
Testdaten mit Schluesselmustern werden zur Laufzeit zusammengesetzt - diese Datei
enthaelt keinen Wert, der selbst anschlaegt.
"""

import datetime
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HIER = Path(__file__).resolve().parent
KIT = HIER.parents[3]
PROG = KIT / "skills" / "dtb-commit-and-push" / "git-pruefung.py"
WINDOWS = os.name == "nt"

BASIS = Path(tempfile.mkdtemp(prefix="git-pruefung-probe-"))
ATTRAPPE = BASIS / "attrappe"
ORIG_PATH = os.environ.get("PATH", "")

ENV = dict(os.environ)
for k in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GH_HOST", "GH_REPO"):
    ENV.pop(k, None)
ENV.update({
    "GIT_CONFIG_GLOBAL": str(BASIS / "leer.gitconfig"),
    "GIT_CONFIG_NOSYSTEM": "1",
    # Default von core.excludesFile ist $XDG_CONFIG_HOME/git/ignore - GIT_CONFIG_GLOBAL
    # schaltet ihn nicht ab; eine globale Ignore-Liste des Nutzers verfaelschte sonst Faelle
    "XDG_CONFIG_HOME": str(BASIS / "xdg"),
    "GIT_AUTHOR_NAME": "Probe", "GIT_AUTHOR_EMAIL": "probe@example.invalid",
    "GIT_COMMITTER_NAME": "Probe", "GIT_COMMITTER_EMAIL": "probe@example.invalid",
    "GIT_TERMINAL_PROMPT": "0",
    "GH_CONFIG_DIR": str(BASIS / "gh-config"),
    "GH_PROMPT_DISABLED": "1",
    "GH_ATTRAPPE": "PRIVATE",
})

ERG = []        # (fall, erwartet, ist, kopf, ok, notiz)
UNBEKANNTE = [] # (punkt, befund, ok)


# ---------------------------------------------------------------------------
# Hilfen
# ---------------------------------------------------------------------------

def schreibe(pfad, text, crlf=False):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as f:
        f.write(text)


def g(cwd, *args, check=True):
    r = subprocess.run(["git", *args], cwd=str(cwd), env=ENV, capture_output=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {r.stderr.strip()}")
    return r


def prog(*args, extra=None, path=None, cwd=None):
    env = dict(ENV)
    env.update(extra or {})
    env["PATH"] = path if path is not None else str(ATTRAPPE) + os.pathsep + ORIG_PATH
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-I", str(PROG), *args], env=env,
                       cwd=str(cwd) if cwd else None,
                       capture_output=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=120)
    dauer = time.monotonic() - t
    zeilen = r.stdout.strip().splitlines()
    return r.returncode, (zeilen[0] if zeilen else ""), r.stdout, r.stderr, dauer


def fall(name, erwartet, ergebnis, zusatz=True, notiz=""):
    code, kopf, _out, _err, _dauer = ergebnis
    ok = code == erwartet and kopf.startswith(f"CODE {erwartet} ") and bool(zusatz)
    ERG.append((name, erwartet, code, kopf, ok, notiz))


N = [0]


GITHUB_URL = "https://github.com/probe/repo.git"
FREMD_URL = "https://example.invalid/probe/repo.git"


def neues_repo(origin="lokal"):
    """origin: 'lokal' (Bare-Pfad als URL - Push erreicht das Bare), 'github' bzw. 'fremd'
    (Upstream ueber das Bare eingerichtet, danach URL auf GitHub bzw. einen fremden Host
    umgestellt - fuer Faelle, die vor dem Push stoppen) oder None (kein Remote)."""
    N[0] += 1
    d = BASIS / f"r{N[0]}"
    bare = BASIS / f"r{N[0]}.git"
    g(BASIS, "init", "-q", "-b", "main", str(d))
    schreibe(d / "a.txt", "eins\n")
    g(d, "add", "a.txt")
    g(d, "commit", "-q", "-m", "start")
    if origin:
        g(BASIS, "init", "-q", "--bare", "-b", "main", str(bare))
        g(d, "remote", "add", "origin", bare.as_posix())
        g(d, "push", "-q", "-u", "origin", "main")
        if origin == "github":
            g(d, "remote", "set-url", "origin", GITHUB_URL)
        elif origin == "fremd":
            g(d, "remote", "set-url", "origin", FREMD_URL)
    return d, bare


def commit(d, datei="b.txt", text="neu\n"):
    schreibe(d / datei, text)
    g(d, "add", datei)
    g(d, "commit", "-q", "-m", f"aendere {datei}")


def konflikt(d):
    """Zweig x und main aendern dieselbe Zeile."""
    g(d, "checkout", "-q", "-b", "x")
    schreibe(d / "a.txt", "x\n")
    g(d, "commit", "-q", "-am", "x")
    g(d, "checkout", "-q", "main")
    schreibe(d / "a.txt", "m\n")
    g(d, "commit", "-q", "-am", "m")


def attrappe_anlegen():
    if WINDOWS:
        schreibe(ATTRAPPE / "gh.cmd", (
            "@echo off\n"
            "if not \"%3\"==\"github.com/probe/repo\" (\n"
            "  echo attrappe: Host fehlt im Repo-Argument 1>&2\n"
            "  exit /b 1\n"
            ")\n"
            "if \"%GH_ATTRAPPE%\"==\"FEHLER\" (\n"
            "  echo attrappe: fehler 1>&2\n"
            "  exit /b 1\n"
            ")\n"
            "if \"%GH_ATTRAPPE%\"==\"SCHLAF\" (\n"
            "  ping -n 21 127.0.0.1 >nul 2>nul\n"
            "  exit /b 0\n"
            ")\n"
            "echo {\"visibility\":\"%GH_ATTRAPPE%\"}\n"
        ), crlf=True)
    else:
        p = ATTRAPPE / "gh"
        schreibe(p, (
            "#!/bin/sh\n"
            "[ \"$3\" = \"github.com/probe/repo\" ] || { echo 'attrappe: Host fehlt' >&2; exit 1; }\n"
            "case \"$GH_ATTRAPPE\" in\n"
            "  FEHLER) echo 'attrappe: fehler' >&2; exit 1;;\n"
            "  SCHLAF) sleep 21; exit 0;;\n"
            "esac\n"
            "printf '{\"visibility\":\"%s\"}\\n' \"$GH_ATTRAPPE\"\n"
        ))
        p.chmod(0o755)


def secret(art):
    """Testwerte zur Laufzeit zusammengesetzt (die Datei selbst schlaegt nicht an)."""
    return {
        "aws": "AKIA" + "ABCDEFGHIJKLMNOP",
        "ant": "sk-" + "ant-" + "a" * 30,
        "ghp": "gh" + "p_" + "b" * 36,
        "pat": "github" + "_pat_" + "c" * 30,
        "slack": "xo" + "xb-" + "1234567890abc",
        "key": "-----BEGIN " + "RSA PRIVATE KEY-----",
    }[art]


# ---------------------------------------------------------------------------
# Faelle
# ---------------------------------------------------------------------------

def faelle_commit_check():
    d, _ = neues_repo(None)
    schreibe(d / "a.txt", "zwei\n")
    fall("commit-check sauber", 0, prog("commit-check", "--root", str(d)))

    fall("Aufruf ohne Unterbefehl", 2, prog())
    fall("commit-check ohne --root", 2, prog("commit-check"))
    kein = BASIS / "kein-repo"
    kein.mkdir()
    fall("Root ist kein Git-Repo", 2, prog("commit-check", "--root", str(kein)))

    # 10 Red-Flags
    d, _ = neues_repo(None)
    schreibe(d / ".env", "X=1\n")
    r = prog("commit-check", "--root", str(d))
    fall("Red-Flag Dateiname .env", 10, r, ".env" in r[3])
    d, _ = neues_repo(None)
    with open(d / "gross.bin", "wb") as f:
        f.write(b"x" * (1024 * 1024 + 10))
    r = prog("commit-check", "--root", str(d))
    fall("Red-Flag Datei > 1 MB", 10, r, "gross.bin" in r[3])
    d, _ = neues_repo(None)
    schreibe(d / ".claude" / "settings.local.json", "{}\n")
    r = prog("commit-check", "--root", str(d))
    fall("Red-Flag settings.local.json neu", 10, r, "settings.local.json" in r[3])
    d, _ = neues_repo(None)
    schreibe(d / "paket" / ".claude" / "settings.local.json", "{}\n")
    r = prog("commit-check", "--root", str(d))
    fall("Red-Flag settings.local.json im Unterordner", 10, r, "paket/.claude" in r[3])
    d, _ = neues_repo(None)
    schreibe(d / ".gitignore", ".env\n")
    schreibe(d / ".env", "X=1\n")
    fall("Red-Flag ignoriert -> kein Stopp (L11)", 0, prog("commit-check", "--root", str(d)))

    # 11 Sonderzustaende
    d, _ = neues_repo(None)
    konflikt(d)
    g(d, "merge", "x", check=False)
    fall("Merge laeuft", 11, prog("commit-check", "--root", str(d)))
    g(d, "merge", "--abort")
    g(d, "rebase", "x", check=False)
    fall("Rebase laeuft", 11, prog("commit-check", "--root", str(d)))
    g(d, "rebase", "--abort")
    g(d, "cherry-pick", "x", check=False)
    fall("Cherry-Pick laeuft", 11, prog("commit-check", "--root", str(d)))
    g(d, "cherry-pick", "--abort")
    d, _ = neues_repo(None)
    git_dir = g(d, "rev-parse", "--absolute-git-dir").stdout.strip()
    schreibe(Path(git_dir) / "REVERT_HEAD", g(d, "rev-parse", "HEAD").stdout)
    fall("Revert laeuft (REVERT_HEAD)", 11, prog("commit-check", "--root", str(d)))
    (Path(git_dir) / "REVERT_HEAD").unlink()
    (Path(git_dir) / "sequencer").mkdir()
    fall("Sequencer laeuft (Cherry-Pick/Revert-Folge)", 11, prog("commit-check", "--root", str(d)))

    # 12 detached HEAD
    d, _ = neues_repo(None)
    g(d, "checkout", "-q", "--detach")
    fall("detached HEAD", 12, prog("commit-check", "--root", str(d)))

    # 13 Inhalt
    d, _ = neues_repo(None)
    wert = secret("aws")
    schreibe(d / "neu.txt", f"harmlos\nkey = {wert}\n")
    r = prog("commit-check", "--root", str(d))
    fall("Inhalt: neue Datei", 13, r, "neu.txt:2:" in r[3])
    fall("Inhalt: Ausgabe ohne Musterwert", 13, r, wert not in r[2] + r[3])

    # Red-Flag-Pfad mit Schluessel: Inhaltspruefung laeuft trotzdem, 13 vor 10 (Review 2026-12-11 F1)
    d, _ = neues_repo(None)
    schreibe(d / ".env", f"KEY={secret('aws')}\n")
    r = prog("commit-check", "--root", str(d))
    fall("Inhalt: .env mit Schluessel -> 13 vor 10, beide gemeldet", 13, r,
         ".env:1:" in r[3] and "Red-Flag" in r[3])

    # UTF-16LE mit BOM (PowerShell 5.1 `>`): NUL zwischen den Zeichen (Review 2026-12-11 F2)
    d, _ = neues_repo(None)
    with open(d / "dump.txt", "wb") as f:
        f.write(f"harmlos\r\nkey = {secret('aws')}\r\n".encode("utf-16"))
    fall("Inhalt: UTF-16LE-Datei mit Schluessel", 13, prog("commit-check", "--root", str(d)))

    d, _ = neues_repo(None)
    schreibe(d / "a.txt", "eins\nzwei\n" + secret("ant") + "\n")
    r = prog("commit-check", "--root", str(d))
    fall("Inhalt: geaenderte Datei, Zeilennummer", 13, r, "a.txt:3:" in r[3])

    # Umgehungswege aus dem Sicherheits-Review der Probelaeufe (Phase 4)
    d, _ = neues_repo(None)
    with open(d / "a.txt", "ab") as f:
        f.write(b"x\x0b" + secret("ant").encode() + b"\n")
    fall("Inhalt: Treffer hinter \\v in derselben Zeile", 13, prog("commit-check", "--root", str(d)))
    d, _ = neues_repo(None)
    with open(d / "a.txt", "ab") as f:
        f.write(b"x\r" + secret("ant").encode() + b"\n")
    fall("Inhalt: Treffer hinter einzelnem \\r", 13, prog("commit-check", "--root", str(d)))
    d, _ = neues_repo(None)
    with open(d / "a.txt", "a", encoding="utf-8", newline="\n") as f:
        f.write("++" + secret("ghp") + "\n")
    fall("Inhalt: hinzugefuegte Zeile beginnt mit ++", 13, prog("commit-check", "--root", str(d)))
    d, _ = neues_repo(None)
    schreibe(d / ".gitattributes", "a.txt diff=leer\n")
    g(d, "add", ".gitattributes")
    g(d, "commit", "-q", "-m", "attr")
    g(d, "config", "diff.leer.textconv", "true")  # Umwandlung liefert leeren Text
    with open(d / "a.txt", "a", encoding="utf-8", newline="\n") as f:
        f.write(secret("ghp") + "\n")
    fall("Inhalt: textconv verdeckt nichts (--no-textconv)", 13,
         prog("commit-check", "--root", str(d)))
    if WINDOWS:
        laufwerk = "Q:" if not str(d).upper().startswith("Q:") else "R:"
        r = prog("commit-check", "--root", str(d), "--pfad", f"{laufwerk}/x.txt")
        fall("Unerwarteter Fehler -> CODE 2 statt Traceback", 2, r,
             "Traceback" not in r[3], "kein Traceback")
    d, _ = neues_repo(None)
    schreibe(d / "lokal.json", "{}\n")
    g(d, "add", "lokal.json")
    g(d, "commit", "-q", "-m", "json")
    (d / ".claude").mkdir()
    g(d, "mv", "lokal.json", ".claude/settings.local.json")
    r = prog("commit-check", "--root", str(d))
    fall("Red-Flag settings.local.json per Umbenennen", 10, r, "settings.local.json" in r[3])

    d, _ = neues_repo(None)
    schreibe(d / "alt.txt", "eins\n" + secret("ghp") + "\n")
    g(d, "add", "alt.txt")
    g(d, "commit", "-q", "-m", "altlast")
    schreibe(d / "alt.txt", "eins\n")
    fall("Inhalt: Treffer nur in entfernter Zeile -> kein Stopp", 0,
         prog("commit-check", "--root", str(d)))

    d, _ = neues_repo(None)
    schreibe(d / "geheim.txt", secret("pat") + "\n")
    schreibe(d / "a.txt", "zwei\n")
    fall("Inhalt: Treffer ausserhalb --pfad -> kein Stopp", 0,
         prog("commit-check", "--root", str(d), "--pfad", "a.txt"))

    d, _ = neues_repo(None)
    schreibe(d / "alle.txt", "\n".join(secret(a) for a in
                                       ("aws", "ant", "ghp", "pat", "slack", "key")) + "\n")
    r = prog("commit-check", "--root", str(d))
    treffer = [z for z in r[3].splitlines() if z.startswith("alle.txt:")]
    fall("Inhalt: alle sechs Muster", 13, r, len(treffer) == 6, f"{len(treffer)} Treffer")

    d, _ = neues_repo(None)
    with open(d / "daten.bin", "wb") as f:
        f.write(b"\x00\x01\x02binaer\x00" + secret("aws").encode() + b"\x00\xff")
    r = prog("commit-check", "--root", str(d))
    fall("Inhalt: Binaerdatei wird mitgeprueft", 13, r, "daten.bin:" in r[3])

    d, _ = neues_repo(None)
    schreibe(d / "b.txt", "eins\n")
    g(d, "add", "b.txt")
    g(d, "commit", "-q", "-m", "b")
    with open(d / "b.txt", "wb") as f:
        f.write(b"eins\n\x00bin\x00 " + secret("ghp").encode() + b"\n")
    r = prog("commit-check", "--root", str(d))
    fall("Inhalt: getrackte Datei wird binaer", 13, r, "b.txt:" in r[3])

    # Suchpfad: ein git im aktuellen Verzeichnis (PATH-Eintrag ".") darf nie starten
    d, _ = neues_repo(None)
    falle = BASIS / "falle"
    if WINDOWS:
        # git.cmd trifft den PATH-Eintrag ".", git.exe die CreateProcess-Suche im
        # aktuellen Verzeichnis (dort sucht Windows nur nach .exe) - eine Kopie von
        # whoami.exe: als git aufgerufen scheitert sie, der Fall endete dann mit Code 2
        schreibe(falle / "git.cmd", "@echo off\necho CODE 0 FALLE\nexit /b 0\n", crlf=True)
        whoami = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "whoami.exe"
        if whoami.is_file():
            shutil.copy(whoami, falle / "git.exe")
    else:
        schreibe(falle / "git", "#!/bin/sh\necho 'CODE 0 FALLE'\nexit 0\n")
        (falle / "git").chmod(0o755)
    schreibe(d / ".env", "X=1\n")
    r = prog("commit-check", "--root", str(d), cwd=falle, path="." + os.pathsep + ORIG_PATH)
    fall("Suchpfad: git aus dem aktuellen Verzeichnis wird ignoriert", 10, r,
         "FALLE" not in r[2])


def faelle_push():
    # 0 und 30 (lokales Ziel: keine Veroeffentlichung, kein gh noetig)
    d, bare = neues_repo("lokal")
    commit(d)
    r = prog("push", "--root", str(d))
    lokal = g(d, "rev-parse", "HEAD").stdout.strip()
    remote = g(bare, "rev-parse", "main").stdout.strip()
    fall("push ok (lokales Ziel)", 0, r, lokal == remote and "origin/main" in r[1])
    # Review 2026-12-11 F4: Kurzgrund nennt den Bereich, nicht nur HEAD
    fall("push: Kurzgrund mit Bereich und Anzahl", 0, r,
         ".." in r[1] and "(1 Commit)" in r[1], r[1])
    fall("nichts zu pushen", 30, prog("push", "--root", str(d)))

    # nur der gepruefte Branch geht raus, auch bei push.default=matching
    d, bare = neues_repo("lokal")
    g(d, "checkout", "-q", "-b", "zwei")
    g(d, "push", "-q", "-u", "origin", "zwei")
    commit(d, "z.txt")
    g(d, "checkout", "-q", "main")
    commit(d)
    g(d, "config", "push.default", "matching")
    zwei_vorher = g(bare, "rev-parse", "zwei").stdout.strip()
    r = prog("push", "--root", str(d))
    zwei_nachher = g(bare, "rev-parse", "zwei").stdout.strip()
    fall("push.default=matching: nur der gepruefte Branch", 0, r, zwei_vorher == zwei_nachher,
         "Remote-Branch zwei unveraendert")

    # 22 non-fast-forward
    d, bare = neues_repo("lokal")
    andere = BASIS / f"klon{N[0]}"
    g(BASIS, "clone", "-q", bare.as_posix(), str(andere))
    commit(andere, "c.txt")
    g(andere, "push", "-q")
    commit(d)
    fall("non-fast-forward", 22, prog("push", "--root", str(d)))

    # 26 andere Ablehnung (pre-receive-Hook)
    d, bare = neues_repo("lokal")
    hook = bare / "hooks" / "pre-receive"
    schreibe(hook, "#!/bin/sh\necho abgelehnt >&2\nexit 1\n")
    hook.chmod(0o755)
    commit(d)
    fall("Push aus anderem Grund abgelehnt", 26, prog("push", "--root", str(d)))

    # 20 kein Tracking-Branch
    d, _ = neues_repo("github")
    g(d, "checkout", "-q", "-b", "neu")
    fall("kein Tracking-Branch", 20, prog("push", "--root", str(d)))
    # Review 2026-12-11 F3: --bestaetigt 20 pusht durchs Programm, mit -u und Refspec
    d, bare = neues_repo("lokal")
    g(d, "checkout", "-q", "-b", "neu")
    commit(d, "n.txt")
    r = prog("push", "--root", str(d), "--bestaetigt", "20")
    up = g(d, "rev-parse", "--abbrev-ref", "@{u}").stdout.strip()
    fall("--bestaetigt 20: neuer Branch gepusht, Upstream gesetzt", 0, r,
         up == "origin/neu" and g(bare, "rev-parse", "neu").stdout == g(d, "rev-parse", "HEAD").stdout
         and "neuer Branch" in r[1], r[1])
    d, _ = neues_repo("lokal")
    g(d, "checkout", "-q", "-b", "neu")
    commit(d, "n.txt")
    fall("--bestaetigt 20: Deploy-Stopp gilt weiter", 25,
         prog("push", "--root", str(d), "--bestaetigt", "20", "--deploy-on-push"))

    # 21 fremdes Remote
    d, bare = neues_repo("github")
    g(d, "remote", "add", "zweit", bare.as_posix())
    fall("zweites Remote", 21, prog("push", "--root", str(d)))
    d, _ = neues_repo(None)
    fall("kein Remote", 21, prog("push", "--root", str(d)))

    # 25 Live-Deploy
    d, _ = neues_repo("github")
    commit(d)
    fall("Live-Deploy", 25, prog("push", "--root", str(d), "--deploy-on-push"))
    # F10: ohne neuen Commit ist Live-Deploy kein Befund - "nichts zu pushen" kommt zuerst
    d, _ = neues_repo("github")
    fall("Live-Deploy ohne neuen Commit -> 30", 30,
         prog("push", "--root", str(d), "--deploy-on-push"))
    # F4: --bestaetigt ueberspringt nur den bestaetigten Stopp
    d, bare = neues_repo("lokal")
    commit(d)
    r = prog("push", "--root", str(d), "--deploy-on-push", "--bestaetigt", "25")
    fall("--bestaetigt 25: Live-Deploy bestaetigt -> gepusht", 0, r,
         g(bare, "rev-parse", "main").stdout == g(d, "rev-parse", "HEAD").stdout, "Remote = HEAD")
    d, bare = neues_repo("lokal")
    g(d, "remote", "add", "zweit", bare.as_posix())
    commit(d)
    fall("--bestaetigt 21: Deploy-Stopp gilt weiter", 25,
         prog("push", "--root", str(d), "--bestaetigt", "21", "--deploy-on-push"))
    r = prog("push", "--root", str(d), "--bestaetigt", "21")
    fall("--bestaetigt 21: zweites Remote bestaetigt -> gepusht", 0, r,
         g(bare, "rev-parse", "main").stdout == g(d, "rev-parse", "HEAD").stdout, "Remote = HEAD")
    fall("--bestaetigt nur 20/21/24/25", 2, prog("push", "--root", str(d), "--bestaetigt", "22"))

    # 23 oeffentlich
    d, bare = neues_repo("github")
    commit(d)
    vorher = g(bare, "rev-parse", "main").stdout.strip()
    r = prog("push", "--root", str(d), extra={"GH_ATTRAPPE": "PUBLIC"})
    nachher = g(bare, "rev-parse", "main").stdout.strip()
    fall("oeffentliches Repo", 23, r, vorher == nachher, "Remote unveraendert")
    # --ohne-sichtbarkeit (Handlauf commit-and-push): die Sichtbarkeit entfaellt. Ohne
    # Netzzugriff belegt: ein Repo ohne neuen Commit stoppt ohne Schalter mit 23 bzw. 24
    # (Sichtbarkeit vor "nichts zu pushen"), mit Schalter erst bei 30 - die Pruefung lief nicht
    d, _ = neues_repo("github")
    fall("--ohne-sichtbarkeit: oeffentlich -> weiter bis 30", 30,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit", extra={"GH_ATTRAPPE": "PUBLIC"}))
    d, _ = neues_repo("fremd")
    fall("--ohne-sichtbarkeit: nicht ermittelbar -> weiter bis 30", 30,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit"))
    commit(d)  # Deploy ist erst mit neuem Commit ein Befund (Code 30 kommt vorher)
    fall("--ohne-sichtbarkeit: Live-Deploy stoppt weiter", 25,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--deploy-on-push"))

    # 24 nicht ermittelbar
    d, _ = neues_repo("fremd")
    commit(d)
    fall("Sichtbarkeit: Ziel weder GitHub noch lokal", 24, prog("push", "--root", str(d)))
    d, _ = neues_repo("lokal")
    g(d, "remote", "set-url", "origin", "file:////probehost/share/repo.git")
    commit(d)
    fall("Sichtbarkeit: file:////-UNC ist kein lokaler Pfad", 24, prog("push", "--root", str(d)))
    # konfigurierte GitHub-URL, per insteadOf auf einen fremden Host umgeleitet: das
    # Urteil ueber GitHub darf das tatsaechliche Ziel nicht erben
    d, _ = neues_repo("github")
    g(d, "config", f"url.{FREMD_URL}.insteadOf", GITHUB_URL)
    commit(d)
    fall("Sichtbarkeit: GitHub-URL per insteadOf umgeleitet", 24,
         prog("push", "--root", str(d), extra={"GH_ATTRAPPE": "PRIVATE"}))
    # Mit --ohne-sichtbarkeit bleibt die verdeckte Umleitung ein Stopp (Sicherheits-Review p3)
    r = prog("push", "--root", str(d), "--ohne-sichtbarkeit")
    fall("--ohne-sichtbarkeit: Push-URL umgeleitet", 24, r,
         "tatsaechlich: example.invalid/probe/repo" in r[3], "stderr nennt das tatsaechliche Ziel")
    # Sicherheitspruefung 2026-12-11: Umleitung auf eine URL mit Zugangsdaten und ohne Pfad -
    # stderr darf das Token nie zeigen
    d, _ = neues_repo("github")
    g(d, "config", "url.https://u:geheimtoken@example.invalid.insteadOf", GITHUB_URL)
    commit(d)
    r = prog("push", "--root", str(d), "--ohne-sichtbarkeit")
    fall("--ohne-sichtbarkeit: Umleitung mit Zugangsdaten, kein Token auf stderr", 24, r,
         "geheimtoken" not in r[2] + r[3], "Token nicht ausgegeben")
    fall("--bestaetigt 24: nicht lesbares Ziel nicht bestaetigbar", 24,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--bestaetigt", "24",
              "--bestaetigt-ziel", "<nicht lesbar>"))
    # Review 2026-12-11 F9: Umleitung ist bestaetigbar (eigener Kurzalias) - Ziel hier das Bare
    d, bare = neues_repo("github")
    g(d, "config", f"url.{bare.as_posix()}.insteadOf", GITHUB_URL)
    commit(d)
    r = prog("push", "--root", str(d), "--ohne-sichtbarkeit")
    fall("--bestaetigt 24 ohne Bestaetigung: Stopp", 24, r)
    # Sicherheitspruefung 2026-12-11: Bestaetigung an das gezeigte Ziel gebunden
    gezeigt = next((z[len("tatsaechlich: "):] for z in r[3].splitlines()
                    if z.startswith("tatsaechlich: ")), "")
    fall("--bestaetigt 24 ohne --bestaetigt-ziel: Aufruffehler", 2,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--bestaetigt", "24"))
    fall("--bestaetigt-ziel ohne --bestaetigt 24: Aufruffehler", 2,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--bestaetigt-ziel", gezeigt))
    r = prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--bestaetigt", "24",
             "--bestaetigt-ziel", "example.invalid/anderes/repo")
    fall("--bestaetigt 24: anderes Ziel bestaetigt -> Stopp", 24, r,
         "bestaetigtes Ziel stimmt nicht" in r[2]
         and g(bare, "rev-parse", "main").stdout != g(d, "rev-parse", "HEAD").stdout,
         "nichts gepusht")
    r = prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--bestaetigt", "24",
             "--bestaetigt-ziel", gezeigt)
    fall("--bestaetigt 24: gezeigtes Ziel bestaetigt -> gepusht", 0, r,
         bool(gezeigt) and g(bare, "rev-parse", "main").stdout == g(d, "rev-parse", "HEAD").stdout,
         "Remote = HEAD")
    # F3: https -> ssh auf dasselbe Repo ist keine Umleitung
    d, _ = neues_repo("github")
    g(d, "config", "url.git@github.com:.insteadOf", "https://github.com/")
    fall("--ohne-sichtbarkeit: https->ssh dasselbe Repo -> weiter bis 30", 30,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit"))
    # Zweite pushurl auf einen oeffentlichen Host: gepusht wuerde an beide, geprueft nur eine
    d, _ = neues_repo("github")
    g(d, "config", "--add", "remote.origin.pushurl", GITHUB_URL)
    g(d, "config", "--add", "remote.origin.pushurl", FREMD_URL)
    commit(d)
    fall("Sichtbarkeit: mehrere Push-URLs", 24,
         prog("push", "--root", str(d), extra={"GH_ATTRAPPE": "PRIVATE"}))
    fall("--ohne-sichtbarkeit: mehrere Push-URLs", 24,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit"))
    fall("--bestaetigt 24: mehrere Push-URLs bleiben ein Stopp", 24,
         prog("push", "--root", str(d), "--ohne-sichtbarkeit", "--bestaetigt", "24",
              "--bestaetigt-ziel", "example.invalid/probe/repo"))
    d, _ = neues_repo("github")
    commit(d)
    git_dir = os.path.dirname(shutil.which("git") or "")
    ohne_gh = shutil.which("gh", path=git_dir) is None
    fall("Sichtbarkeit: gh fehlt", 24, prog("push", "--root", str(d), path=git_dir),
         ohne_gh, "PATH nur Git-Ordner")
    fall("Sichtbarkeit: gh Fehler", 24,
         prog("push", "--root", str(d), extra={"GH_ATTRAPPE": "FEHLER"}))
    r = prog("push", "--root", str(d), extra={"GH_ATTRAPPE": "SCHLAF"})
    fall("Sichtbarkeit: gh Timeout", 24, r, r[4] >= 14, f"Dauer {r[4]:.1f} s")

    # 12 auch im push
    d, _ = neues_repo("github")
    g(d, "checkout", "-q", "--detach")
    fall("push: detached HEAD", 12, prog("push", "--root", str(d)))


def unbekannte():
    # (a) echtes gh ohne Anmeldung
    echt = shutil.which("gh", path=ORIG_PATH)
    if not echt:
        UNBEKANNTE.append(("(a) gh ohne Anmeldung", "gh nicht installiert - nicht messbar", True))
    else:
        t = time.monotonic()
        r = subprocess.run([echt, "repo", "view", "probe/repo", "--json", "visibility"],
                           env=ENV, capture_output=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=60)
        dauer = time.monotonic() - t
        d, _ = neues_repo("github")
        commit(d)
        p = prog("push", "--root", str(d), path=ORIG_PATH)
        ok = r.returncode != 0 and p[0] == 24
        UNBEKANNTE.append(("(a) gh ohne Anmeldung",
                           f"gh Exit {r.returncode} nach {dauer:.1f} s; Programm: {p[1]}", ok))

    # (b) Commit per Pfadangabe mit neuem Monatsordner, Fremdes vorab gestaged
    d, _ = neues_repo(None)
    schreibe(d / "fremd.txt", "fremd\n")
    g(d, "add", "fremd.txt")
    log = "dtb-project/project-changelog/2026-12"
    schreibe(d / log / "2026-12-08.md", "# Session\n")
    g(d, "add", "--", log)
    schreibe(BASIS / "msg.txt", "docs(session): Checkpoint 2026-12-08 S1 - Probe\n")
    c = g(d, "commit", "-q", "-F", str(BASIS / "msg.txt"), "--", log, check=False)
    im_commit = g(d, "show", "--name-only", "--format=", "HEAD").stdout.split()
    gestaged = g(d, "diff", "--cached", "--name-only").stdout.split()
    ok = (c.returncode == 0 and im_commit == [f"{log}/2026-12-08.md"]
          and gestaged == ["fremd.txt"])
    UNBEKANNTE.append(("(b) Commit per Pfadangabe, neuer Monatsordner",
                       f"Exit {c.returncode}; im Commit: {im_commit}; danach gestaged: {gestaged}", ok))

    # (c) Attrappe
    env = dict(ENV)
    env["PATH"] = str(ATTRAPPE) + os.pathsep + ORIG_PATH
    gefunden = shutil.which("gh", path=env["PATH"])
    a = subprocess.run([gefunden, "repo", "view", "github.com/probe/repo", "--json", "visibility"],
                       env=env,
                       capture_output=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=30)
    try:
        wert = json.loads(a.stdout).get("visibility")
    except ValueError:
        wert = None
    ok = gefunden is not None and Path(gefunden).parent == ATTRAPPE and wert == "PRIVATE"
    UNBEKANNTE.append(("(c) gh-Attrappe", f"gefunden: {Path(gefunden).name if gefunden else '-'}; "
                       f"Antwort visibility={wert}", ok))


# ---------------------------------------------------------------------------
# Bericht
# ---------------------------------------------------------------------------

def bericht():
    alle_codes = [0, 2, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 26, 30]
    belegt = [c for c in alle_codes
              if any(e[1] == c for e in ERG) and all(e[4] for e in ERG if e[1] == c)]
    gesamt_ok = all(e[4] for e in ERG) and all(u[2] for u in UNBEKANNTE) and belegt == alle_codes

    zeilen = ["| Fall | erwartet | ist | Kopfzeile | Ergebnis |", "|---|---|---|---|---|"]
    for name, erw, ist, kopf, ok, notiz in ERG:
        n = f" ({notiz})" if notiz else ""
        zeilen.append(f"| {name}{n} | {erw} | {ist} | `{kopf}` | {'ok' if ok else 'FEHLER'} |")
    unb = [f"- {p}: {b} — {'ok' if ok else 'FEHLER'}" for p, b, ok in UNBEKANNTE]

    git_v = g(BASIS, "--version").stdout.strip()
    text = "\n".join([
        "# Probe: git-pruefung.py",
        "",
        f"**Lauf:** {datetime.date.today().isoformat()} · {platform.system()} {platform.release()} · "
        f"Python {platform.python_version()} · {git_v}",
        "**Aufruf:** `python -I dtb-project/project-workflows/features/checkpoint-auto-commit/probe_git_pruefung.py`"
        " (schreibt diese Datei neu)",
        "",
        f"**Belegzeile:** Belegte Codes: {', '.join(str(c) for c in belegt)}"
        f" — {'alle ok' if gesamt_ok else 'NICHT vollstaendig'}",
        "",
        "## Faelle",
        "",
        *zeilen,
        "",
        "## Unbekannte aus dem plan-review",
        "",
        *unb,
        "",
    ])
    schreibe(HIER / "probe.md", text)

    for name, erw, ist, kopf, ok, notiz in ERG:
        print(f"{'ok    ' if ok else 'FEHLER'} {name}: erwartet {erw}, ist {ist} | {kopf}"
              + (f" | {notiz}" if notiz else ""))
    for p, b, ok in UNBEKANNTE:
        print(f"{'ok    ' if ok else 'FEHLER'} {p}: {b}")
    print(f"Belegte Codes: {', '.join(str(c) for c in belegt)}")
    print("GESAMT: ok" if gesamt_ok else "GESAMT: FEHLER")
    return 0 if gesamt_ok else 1


def aufraeumen():
    def entsperren(func, pfad, _info):
        os.chmod(pfad, stat.S_IWRITE)
        func(pfad)
    shutil.rmtree(BASIS, onerror=entsperren)


def main():
    for strom in (sys.stdout, sys.stderr):
        strom.reconfigure(encoding="utf-8", newline="\n")
    schreibe(BASIS / "leer.gitconfig", "")
    (BASIS / "gh-config").mkdir()
    attrappe_anlegen()
    try:
        faelle_commit_check()
        faelle_push()
        unbekannte()
        return bericht()
    finally:
        if "--behalten" in sys.argv:
            print(f"Probe-Ordner behalten: {BASIS}")
        else:
            aufraeumen()


if __name__ == "__main__":
    sys.exit(main())
