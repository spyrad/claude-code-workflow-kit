"""Selbsttest fuer skills/dtb-commit-and-push/git-pruefung.py (Unterbefehle pfade, push und pr, dazu
die Inhaltsmuster von commit-check).

Jeder Fall arbeitet in einem Wegwerf-Repo im Temp-Ordner mit einem lokalen Bare-Repo als
Push-Ziel - nie ein echtes Remote. `gh` ist eine Attrappe im PATH; dass das Programm wirklich
sie findet, prueft setUpModule vor dem ersten Fall und bricht sonst alles ab (L177). Dazu eine
leere gh-Config und keine Token: selbst ein versehentlich gestartetes echtes gh waere nicht
angemeldet. Die Faelle zu `pr` ersetzen die Funktion gh() durch dieselbe Attrappe (fake_gh.py)
im eigenen Prozess; ein Fall laeuft ganz ueber den PATH.

Das Programm wird als Modul geladen und ueber main() aufgerufen: so lassen sich Wartezeiten im
Test verkuerzen, ohne dass das Programm dafuer einen Schalter braucht. Aufruf vom Repo-Root:

    python -m unittest discover -s scripts/tests
"""

import sys

sys.dont_write_bytecode = True

import contextlib
import importlib.util
import io
import os
import re
import shutil
import stat
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import fake_gh

PROG = HIER.parents[1] / "skills" / "dtb-commit-and-push" / "git-pruefung.py"
ZWEIT = HIER.parents[1] / "skills" / "dtb-impl-review" / "zweit-pruefer.py"
WINDOWS = os.name == "nt"

GITHUB_URL = "https://github.com/probe/repo.git"
FREMD_URL = "https://example.invalid/probe/repo.git"

W = {}  # Pfade und Umgebung des Laufs, gefuellt in setUpModule


def lade_programm(pfad=PROG):
    spec = importlib.util.spec_from_file_location(pfad.stem.replace("-", "_"), pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def schreibe(pfad, text, crlf=False):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as f:
        f.write(text)


def g(cwd, *args, check=True):
    r = subprocess.run([W["git"], *args], cwd=str(cwd), env=W["env"], capture_output=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {r.stderr.strip()}")
    return r


def sha(repo, ref="HEAD"):
    return g(repo, "rev-parse", ref).stdout.strip()


def attrappe_anlegen(ordner):
    fake = HIER / "fake_gh.py"
    if WINDOWS:
        schreibe(ordner / "gh.cmd", f'@"{sys.executable}" -I -B "{fake}" %*\n', crlf=True)
    else:
        schreibe(ordner / "gh", f'#!/bin/sh\nexec "{sys.executable}" -I -B "{fake}" "$@"\n')
        (ordner / "gh").chmod(0o755)


def nur_git_anlegen(ordner):
    """PATH-Ordner, der git anbietet, aber kein gh. Auf dem CI-Rechner liegen beide im selben
    Ordner, dort hilft nur ein eigener Ordner mit Verweis auf git; unter Windows ist der
    Git-Ordner selbst frei von gh."""
    if WINDOWS:
        return str(Path(W["git"]).parent)
    ordner.mkdir()
    (ordner / "git").symlink_to(W["git"])
    return str(ordner)


def setUpModule():
    basis = Path(tempfile.mkdtemp(prefix="git-pruefung-test-"))
    unittest.addModuleCleanup(aufraeumen, basis)
    W["basis"] = basis
    W["git"] = shutil.which("git")
    W["modul"] = lade_programm()
    env = dict(os.environ)
    for k in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN",
              "GH_HOST", "GH_REPO", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(k, None)
    for d in ("gh-config", "xdg", "vorlage-git"):
        (basis / d).mkdir()
    schreibe(basis / "leer.gitconfig", "")
    attrappe = basis / "attrappe"
    attrappe_anlegen(attrappe)
    env.update({
        "GIT_CONFIG_GLOBAL": str(basis / "leer.gitconfig"), "GIT_CONFIG_NOSYSTEM": "1",
        "XDG_CONFIG_HOME": str(basis / "xdg"), "GIT_TEMPLATE_DIR": str(basis / "vorlage-git"),
        "GIT_AUTHOR_NAME": "Probe", "GIT_AUTHOR_EMAIL": "probe@example.invalid",
        "GIT_COMMITTER_NAME": "Probe", "GIT_COMMITTER_EMAIL": "probe@example.invalid",
        "GIT_TERMINAL_PROMPT": "0", "GH_CONFIG_DIR": str(basis / "gh-config"),
        "GH_PROMPT_DISABLED": "1", "GH_ATTRAPPE": "PRIVATE",
        "PATH": str(attrappe) + os.pathsep + os.environ.get("PATH", ""),
    })
    W["env"] = env
    W["nur_git"] = nur_git_anlegen(basis / "nur-git")
    # Vorab-Beleg: das Programm findet die Attrappe, nicht das echte gh
    with mock.patch.dict(os.environ, env, clear=True):
        gefunden = W["modul"].finde_programm("gh")
    if gefunden is None or Path(gefunden).parent != attrappe:
        raise RuntimeError(f"gh-Attrappe wird nicht gefunden (statt dessen: {gefunden}) - Abbruch")
    # Vorlage: ein Repo mit einem Commit und sein Bare, je Fall kopiert statt neu gebaut
    d, bare = basis / "v", basis / "v.git"
    g(basis, "init", "-q", "-b", "main", str(d))
    schreibe(d / "a.txt", "eins\n")
    g(d, "add", "a.txt")
    g(d, "commit", "-q", "-m", "start")
    g(basis, "init", "-q", "--bare", "-b", "main", str(bare))
    g(d, "remote", "add", "origin", bare.as_posix())
    g(d, "push", "-q", "-u", "origin", "main")


def aufraeumen(basis):
    def entsperren(func, pfad, _info):
        os.chmod(pfad, stat.S_IWRITE)
        func(pfad)
    shutil.rmtree(basis, onerror=entsperren)


class Ergebnis:
    def __init__(self, code, out, err):
        self.code, self.out, self.err = code, out, err


def prog(*args, extra=None, path=None, konstanten=None):
    """main() des Programms im selben Prozess, mit der Umgebung des Tests."""
    modul = W["modul"]
    env = dict(W["env"])
    env.update(extra or {})
    if path is not None:
        env["PATH"] = path
    out, err = (io.TextIOWrapper(io.BytesIO(), encoding="utf-8") for _ in range(2))
    modul.GIT[0] = None  # git-Pfad neu aus dem PATH dieses Falls
    with contextlib.ExitStack() as stapel:
        stapel.enter_context(mock.patch.dict(os.environ, env, clear=True))
        for name, wert in (konstanten or {}).items():
            stapel.enter_context(mock.patch.object(modul, name, wert))
        stapel.enter_context(contextlib.redirect_stdout(out))
        stapel.enter_context(contextlib.redirect_stderr(err))
        try:
            code = modul.main([str(a) for a in args])
        except SystemExit as e:
            code = e.code
    texte = []
    for strom in (out, err):
        strom.flush()
        texte.append(strom.buffer.getvalue().decode("utf-8"))
    return Ergebnis(code, *texte)


class Basis(unittest.TestCase):
    nummer = 0

    def neues_repo(self, origin="lokal"):
        """origin: 'lokal' (Push erreicht das Bare), 'github' bzw. 'fremd' (URL danach
        umgestellt - fuer Faelle, die vor dem Push stoppen) oder None (kein Remote)."""
        Basis.nummer += 1
        d = W["basis"] / f"r{Basis.nummer}"
        bare = W["basis"] / f"r{Basis.nummer}.git"
        shutil.copytree(W["basis"] / "v", d)
        shutil.copytree(W["basis"] / "v.git", bare)
        if origin is None:
            g(d, "remote", "remove", "origin")
        else:
            g(d, "remote", "set-url", "origin",
              {"lokal": bare.as_posix(), "github": GITHUB_URL, "fremd": FREMD_URL}[origin])
        return d, bare

    def commit(self, d, datei="b.txt", text="neu\n"):
        schreibe(d / datei, text)
        g(d, "add", datei)
        g(d, "commit", "-q", "-m", f"aendere {datei}")

    def pruefe(self, erwartet, r):
        """Exit-Code und genau eine Zeile `CODE {n} {kurzgrund}` auf stdout."""
        self.assertEqual(r.code, erwartet, r.out + r.err)
        self.assertRegex(r.out, rf"\ACODE {erwartet} [^\n]+\n\Z")
        return r


class Push(Basis):
    """Regression: die Push-Faelle der Probe aus archive/checkpoint-auto-commit."""

    def test_ok_mit_bereich_danach_nichts_zu_pushen(self):
        d, bare = self.neues_repo()
        self.commit(d)
        r = self.pruefe(0, prog("push", "--root", d))
        self.assertEqual(sha(bare, "main"), sha(d))
        self.assertRegex(r.out, r"^CODE 0 \w+\.\.\w+ \(1 Commit\) → origin/main$")
        self.pruefe(30, prog("push", "--root", d))

    def test_als_eigener_prozess(self):
        d, bare = self.neues_repo()
        self.commit(d)
        r = subprocess.run([sys.executable, "-I", "-B", str(PROG), "push", "--root", str(d)],
                           env=W["env"], capture_output=True, encoding="utf-8",
                           stdin=subprocess.DEVNULL)
        self.pruefe(0, Ergebnis(r.returncode, r.stdout, r.stderr))
        self.assertEqual(sha(bare, "main"), sha(d))

    def test_push_default_matching_nur_der_gepruefte_branch(self):
        d, bare = self.neues_repo()
        g(d, "checkout", "-q", "-b", "zwei")
        g(d, "push", "-q", "-u", "origin", "zwei")
        self.commit(d, "z.txt")
        g(d, "checkout", "-q", "main")
        self.commit(d)
        g(d, "config", "push.default", "matching")
        vorher = sha(bare, "zwei")
        self.pruefe(0, prog("push", "--root", d))
        self.assertEqual(sha(bare, "zwei"), vorher)
        self.assertEqual(sha(bare, "main"), sha(d))

    def test_push_ziel_mit_anderem_namen(self):
        d, bare = self.neues_repo()
        g(d, "push", "-q", "origin", "main:refs/heads/anders")
        g(d, "branch", "-q", "--set-upstream-to=origin/anders")
        g(d, "config", "push.default", "upstream")
        self.commit(d)
        vorher = sha(bare, "main")
        self.pruefe(0, prog("push", "--root", d))
        self.assertEqual((sha(bare, "anders"), sha(bare, "main")), (sha(d), vorher))

    def test_non_fast_forward(self):
        d, bare = self.neues_repo()
        andere = W["basis"] / f"klon{Basis.nummer}"
        g(W["basis"], "clone", "-q", bare.as_posix(), str(andere))
        self.commit(andere, "c.txt")
        g(andere, "push", "-q")
        self.commit(d)
        self.pruefe(22, prog("push", "--root", d))

    def test_andere_ablehnung(self):
        d, bare = self.neues_repo()
        hook = bare / "hooks" / "pre-receive"
        schreibe(hook, "#!/bin/sh\necho abgelehnt >&2\nexit 1\n")
        hook.chmod(0o755)
        self.commit(d)
        self.pruefe(26, prog("push", "--root", d))

    def test_kein_tracking_branch(self):
        d, bare = self.neues_repo()
        g(d, "checkout", "-q", "-b", "neu")
        self.commit(d, "n.txt")
        self.pruefe(20, prog("push", "--root", d))
        self.pruefe(25, prog("push", "--root", d, "--bestaetigt", "20", "--deploy-on-push"))
        r = self.pruefe(0, prog("push", "--root", d, "--bestaetigt", "20"))
        self.assertIn("neuer Branch", r.out)
        self.assertEqual(g(d, "rev-parse", "--abbrev-ref", "@{u}").stdout.strip(), "origin/neu")
        self.assertEqual(sha(bare, "neu"), sha(d))

    def test_fremdes_remote(self):
        d, bare = self.neues_repo()
        g(d, "remote", "add", "zweit", bare.as_posix())
        self.commit(d)
        self.pruefe(21, prog("push", "--root", d))
        self.pruefe(25, prog("push", "--root", d, "--bestaetigt", "21", "--deploy-on-push"))
        self.pruefe(0, prog("push", "--root", d, "--bestaetigt", "21"))
        self.assertEqual(sha(bare, "main"), sha(d))

    def test_kein_remote(self):
        d, _ = self.neues_repo(None)
        self.pruefe(21, prog("push", "--root", d))

    def test_live_deploy(self):
        d, bare = self.neues_repo()
        self.pruefe(30, prog("push", "--root", d, "--deploy-on-push"))  # ohne neuen Commit
        self.commit(d)
        self.pruefe(25, prog("push", "--root", d, "--deploy-on-push"))
        self.pruefe(0, prog("push", "--root", d, "--deploy-on-push", "--bestaetigt", "25"))
        self.assertEqual(sha(bare, "main"), sha(d))

    def test_aufruffehler(self):
        d, _ = self.neues_repo()
        self.pruefe(2, prog("push", "--root", d, "--bestaetigt", "22"))
        self.pruefe(2, prog("push", "--root", d, "--ohne-sichtbarkeit", "--bestaetigt", "24"))
        self.pruefe(2, prog("push", "--root", d, "--bestaetigt-ziel", "github.com/probe/repo"))
        self.pruefe(2, prog("push", "--root", W["basis"] / "gibt-es-nicht"))

    def test_detached_head(self):
        d, _ = self.neues_repo()
        g(d, "checkout", "-q", "--detach")
        self.pruefe(12, prog("push", "--root", d))

    def test_oeffentlich(self):
        d, bare = self.neues_repo("github")
        self.pruefe(30, prog("push", "--root", d, "--ohne-sichtbarkeit",
                             extra={"GH_ATTRAPPE": "PUBLIC"}))
        self.commit(d)
        vorher = sha(bare, "main")
        self.pruefe(23, prog("push", "--root", d, extra={"GH_ATTRAPPE": "PUBLIC"}))
        self.assertEqual(sha(bare, "main"), vorher)

    def test_ziel_weder_github_noch_lokal(self):
        d, _ = self.neues_repo("fremd")
        self.pruefe(30, prog("push", "--root", d, "--ohne-sichtbarkeit"))
        self.commit(d)
        self.pruefe(24, prog("push", "--root", d))
        self.pruefe(25, prog("push", "--root", d, "--ohne-sichtbarkeit", "--deploy-on-push"))
        g(d, "remote", "set-url", "origin", "file:////probehost/share/repo.git")
        self.pruefe(24, prog("push", "--root", d))

    def test_umleitung_auf_fremden_host(self):
        d, _ = self.neues_repo("github")
        g(d, "config", f"url.{FREMD_URL}.insteadOf", GITHUB_URL)
        self.commit(d)
        self.pruefe(24, prog("push", "--root", d))
        r = self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit"))
        self.assertIn("tatsaechlich: example.invalid/probe/repo", r.err)

    def test_umleitung_mit_zugangsdaten_zeigt_kein_token(self):
        d, _ = self.neues_repo("github")
        g(d, "config", "url.https://u:geheimtoken@example.invalid.insteadOf", GITHUB_URL)
        self.commit(d)
        r = self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit"))
        self.assertNotIn("geheimtoken", r.out + r.err)
        self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit", "--bestaetigt", "24",
                             "--bestaetigt-ziel", "<nicht lesbar>"))

    def test_umleitung_nur_fuer_das_gezeigte_ziel_bestaetigbar(self):
        d, bare = self.neues_repo("github")
        g(d, "config", f"url.{bare.as_posix()}.insteadOf", GITHUB_URL)
        self.commit(d)
        r = self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit"))
        gezeigt = [z for z in r.err.splitlines() if z.startswith("tatsaechlich: ")]
        self.assertEqual(len(gezeigt), 1, r.err)
        vorher = sha(bare, "main")
        r = self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit", "--bestaetigt", "24",
                                 "--bestaetigt-ziel", "example.invalid/anderes/repo"))
        self.assertIn("bestaetigtes Ziel stimmt nicht", r.out)
        self.assertEqual(sha(bare, "main"), vorher)
        self.pruefe(0, prog("push", "--root", d, "--ohne-sichtbarkeit", "--bestaetigt", "24",
                            "--bestaetigt-ziel", gezeigt[0][len("tatsaechlich: "):]))
        self.assertEqual(sha(bare, "main"), sha(d))

    def test_https_und_ssh_auf_dasselbe_repo_ist_keine_umleitung(self):
        d, _ = self.neues_repo("github")
        g(d, "config", "url.git@github.com:.insteadOf", "https://github.com/")
        self.pruefe(30, prog("push", "--root", d, "--ohne-sichtbarkeit"))

    def test_mehrere_push_urls(self):
        d, _ = self.neues_repo("github")
        g(d, "config", "--add", "remote.origin.pushurl", GITHUB_URL)
        g(d, "config", "--add", "remote.origin.pushurl", FREMD_URL)
        self.commit(d)
        self.pruefe(24, prog("push", "--root", d))
        self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit"))
        self.pruefe(24, prog("push", "--root", d, "--ohne-sichtbarkeit", "--bestaetigt", "24",
                             "--bestaetigt-ziel", "example.invalid/probe/repo"))

    def test_gh_fehlt_scheitert_oder_antwortet_nicht(self):
        d, _ = self.neues_repo("github")
        self.commit(d)
        self.assertIsNone(shutil.which("gh", path=W["nur_git"]))
        r = self.pruefe(24, prog("push", "--root", d, path=W["nur_git"]))
        self.assertIn("gh fehlt", r.out)
        r = self.pruefe(24, prog("push", "--root", d, extra={"GH_ATTRAPPE": "FEHLER"}))
        self.assertIn("gh Exit 1", r.out)
        r = self.pruefe(24, prog("push", "--root", d, extra={"GH_ATTRAPPE": "SCHLAF"},
                                 konstanten={"GH_TIMEOUT_S": 1}))
        self.assertIn("gh Timeout", r.out)


class Inhalt(Basis):
    """Schluesselmuster in commit-check. Die Beispielwerte sind zusammengesetzt, damit die Pruefung
    nicht an dieser Datei haelt."""

    ECHT = [
        ("privater Schluessel", "-----BEGIN RSA " + "PRIVATE KEY-----"),
        ("Anthropic-Schluessel", "sk-" + "ant-api03-" + "a1B2" * 8),
        ("OpenAI-Schluessel", "sk-" + "a1B2" * 12),
        ("OpenAI-Schluessel", "sk-" + "proj-" + "a1_B-" * 12),
        ("OpenAI-Schluessel", "sk-" + "svcacct-" + "a1_B-" * 12),
        ("OpenAI-Schluessel", "sk-" + "admin-" + "a1_B-" * 12),
        ("Google-Schluessel", "AI" + "za" + "Sy" + "a1_B-" * 6 + "abc"),
        ("Google-Schluessel", "AQ" + ".Ab" + "a1_B-" * 8),
        ("GitHub-Token", "gh" + "p_" + "a1B2" * 9),
        ("GitHub-Token", "gh" + "o_" + "a1B2" * 9),
        ("GitHub-Token", "gh" + "u_" + "a1B2" * 9),
        ("GitHub-Token", "gh" + "r_" + "a1B2" * 9),
        ("GitHub-Token", "gh" + "s_" + "a1B2" * 9),
        ("GitHub-Token", "gh" + "s_" + "123456_ey" + "a1B2" * 9 + ".ey" + "c3-_" * 9),
        ("GitHub-PAT", "github" + "_pat_" + "a1B2" * 9),
        ("AWS-Zugangsschluessel", "AK" + "IA" + "A1B2" * 4),
        ("Slack-Token", "xo" + "xb-" + "1234567890-abc"),
        ("Zugangsdaten in URL", "https://" + "anna:Xk29vTq7@" + "git.firma.ch/repo.git"),
        ("Zugangsdaten in URL", "postgres://" + "app:p%40ss%21word9@" + "db.firma.ch:5432/kunden"),
        ("Zugangsdaten in URL", "redis://" + ":Xk29vTq7@" + "cache.firma.ch:6379"),
        ("Zugangsdaten in URL", "mongodb+srv://" + "app:Xk29$vTq7@" + "cluster0.abc.mongodb.net"),
        ("Zugangsdaten in URL", "https://" + "u:Xk29vTq7@" + "localhost.firma.ch/x"),
    ]
    HARMLOS = [
        "task-" + "a1B2" * 12, "disk-" + "proj-" + "umbau-der-ganzen-ablage-in-zwei-teilen",
        "sk-kurz", "sk-" + "proj-kurz", "AIza-Praefix", "AQ.Abschnitt", "gh" + "s_kurz",
        "https://github.com/spyrad/kit.git", "https://nutzer@github.com/a/b.git",
        "git@github.com:a/b.git", "ssh://git@github.com:22/a/b.git",
        "http://localhost:8080/pfad?an=a@b.ch", "http://firma.ch:8080?an=a@b.ch",
        "https://" + "user:password@" + "firma.ch", "https://" + "nutzer:dein-passwort@" + "firma.ch",
        "https://" + "u:${TOKEN}@" + "github.com/a/b", "https://" + "u:$TOKEN@" + "github.com/a/b",
        "https://" + "u:%TOKEN%@" + "github.com/a/b", "https://" + "u:%s@" + "github.com/a/b",
        "https://" + "u:{pw}@" + "github.com/a/b", "https://" + "u:<token>@" + "github.com/a/b",
        "https://" + "u:***@" + "github.com/a/b", "https://" + "u:...@" + "github.com/a/b",
        "https://" + "u:DB_PASSWORD@" + "firma.ch",
        "postgres://" + "postgres:postgres@" + "db:5432/app",
        "postgres://" + "app:Xk29vTq7@" + "localhost:5432/app",
        "postgres://" + "app:Xk29vTq7@" + "127.0.0.1:5432/app",
        "https://" + "u:geheimwert9@" + "api.example.com/x", "https://" + "u:geheimwert9@" + "example.invalid",
    ]

    def treffer(self, d, datei, erwartet):
        r = self.pruefe(erwartet, prog("commit-check", "--root", d))
        praefix = f"{datei}:"
        return r, [z.strip()[len(praefix):] for z in r.err.splitlines() if z.strip().startswith(praefix)]

    def test_jede_schluesselart_ist_genau_ein_treffer_ohne_wert(self):
        d, _ = self.neues_repo()
        schreibe(d / "neu.txt", "".join(f'wert = "{w}"\n' for _, w in self.ECHT))
        r, zeilen = self.treffer(d, "neu.txt", 13)
        self.assertEqual(zeilen, [f"{nr}: {name}" for nr, (name, _) in enumerate(self.ECHT, start=1)])
        for _, wert in self.ECHT:
            self.assertNotIn(wert, r.out + r.err)

    def test_harmlose_werte_sind_kein_treffer(self):
        d, _ = self.neues_repo()
        schreibe(d / "neu.txt", "".join(f'wert = "{w}"\n' for w in self.HARMLOS))
        r = prog("commit-check", "--root", d)
        self.assertEqual(r.err, "")
        self.pruefe(0, r)

    def test_nur_hinzugefuegte_zeilen_zaehlen(self):
        d, _ = self.neues_repo()
        alt, neu = self.ECHT[2][1], self.ECHT[6][1]
        self.commit(d, "alt.txt", f"{alt}\nzwei\n")
        schreibe(d / "alt.txt", f"{alt}\nzwei\n{neu}\n")
        self.assertEqual(self.treffer(d, "alt.txt", 13)[1], ["3: Google-Schluessel"])

    def test_lange_zeile_bleibt_schnell(self):
        zeile = ("a1B2" * 50_000 + "://" * 50_000 + "sk-" * 50_000)
        start = time.perf_counter()
        for rx in W["modul"].INHALT_MUSTER.values():
            re.search(rx, zeile)
        self.assertLess(time.perf_counter() - start, 5)

    def test_zweiter_pruefer_traegt_dieselben_muster(self):
        zweit = lade_programm(ZWEIT)
        self.assertEqual(zweit.INHALT_MUSTER, W["modul"].INHALT_MUSTER)
        for name, wert in self.ECHT:
            if name != "privater Schluessel":  # dort steht das Geheimnis unter der Kopfzeile
                self.assertRegex(zweit.schwaerzen(f"a {wert} b"), r"\Aa \[(?:geheim|url)\] b\Z")


class Pfade(Basis):
    """Trennung eigener und fremder Aenderungen fuer den Checkpoint."""
    WF, CL = "dtb-project/project-workflows/", "dtb-project/project-changelog/"

    def repo(self):
        return self.neues_repo(origin=None)[0]

    def anlegen(self, ordner, *namen):
        for name in namen:
            schreibe(Path(ordner) / name, "x\n")

    def committet(self, d, *namen):
        self.anlegen(d, *namen)
        g(d, "add", "-A")
        g(d, "commit", "-q", "-m", "bestand")

    def trenne(self, projekt, *args, code=0):
        """(Ergebnis, {Art: [Pfad, ...]}) - die Zahlen der CODE-Zeile muessen zu den Zeilen passen."""
        r = self.pruefe(code, prog("pfade", "--projekt", projekt, *args))
        arten = {"EIGEN": [], "FREMD": [], "UNKLAR": [], "ROOT-FEHLER": []}
        if code == 0:
            for zeile in r.err.splitlines():
                art, root, rest = zeile.split("\t")
                arten[art].append((Path(root).name, rest))
            self.assertEqual(r.out, "CODE 0 eigen={} fremd={} unklar={}\n".format(
                *(len(arten[a]) for a in ("EIGEN", "FREMD", "UNKLAR"))))
        return r, arten

    def soll(self, arten, **erwartet):
        for art, werte in erwartet.items():
            self.assertEqual(sorted(arten[art.replace("_", "-")]), sorted(werte), art)

    def test_leerer_stand(self):
        d = self.repo()
        r, _ = self.trenne(d)
        self.assertEqual((r.out, r.err), ("CODE 0 eigen=0 fremd=0 unklar=0\n", ""))

    def test_feste_menge_neuer_monatsordner_und_skill_datei(self):
        d = self.repo()
        eigen = [self.CL + "2099-01/2099-01-01.md", self.WF + "WORKFLOW_STATUS.md", self.WF + "BACKLOG.md",
                 self.WF + "INBOX.md", self.WF + "INBOX-BEFUNDE.md", "dtb-project/project-rules/lessons.md",
                 "dtb-project/project-strategy/ROADMAP.md"]
        fremd = ["skills/dtb-x/SKILL.md", "dtb-project/project-changelog-alt/a.md", self.WF + "INBOX.md.bak",
                 self.WF + "features/x/spec.md", "dtb-project/project-dashboard.html",
                 "tief/" + self.WF + "INBOX.md", "dtb-project/project-rules/BACKEND.md"]
        self.anlegen(d, *eigen, *fremd)
        _, arten = self.trenne(d)
        self.soll(arten, EIGEN=[(d.name, p) for p in eigen], FREMD=[(d.name, p) for p in fremd], UNKLAR=[])

    def test_umlaut_und_leerzeichen_unveraendert(self):
        d = self.repo()
        self.anlegen(d, self.CL + "2099-01/Übersicht März.md", "Ordner mit Leerzeichen/größe.txt")
        _, arten = self.trenne(d)
        self.soll(arten, EIGEN=[(d.name, self.CL + "2099-01/Übersicht März.md")],
                  FREMD=[(d.name, "Ordner mit Leerzeichen/größe.txt")])

    def test_umbenennung_ueber_die_grenze(self):
        d = self.repo()
        self.committet(d, "notiz.md", self.WF + "INBOX.md")
        (d / self.CL).mkdir(parents=True)
        g(d, "mv", "notiz.md", self.CL + "notiz.md")
        _, arten = self.trenne(d)
        self.soll(arten, EIGEN=[(d.name, self.CL + "notiz.md")], FREMD=[(d.name, "notiz.md")])

    def test_projekt_im_unterordner(self):
        d = self.repo()
        self.anlegen(d, "mein projekt/" + self.WF + "INBOX.md", self.WF + "INBOX.md", "mein projekt/src/a.py")
        _, arten = self.trenne(d / "mein projekt")
        self.soll(arten, EIGEN=[(d.name, "mein projekt/" + self.WF + "INBOX.md")],
                  FREMD=[(d.name, self.WF + "INBOX.md"), (d.name, "mein projekt/src/a.py")])

    def test_zweites_repo_im_ordner_des_ersten(self):
        d = self.repo()
        innen = d / "code"
        shutil.copytree(W["basis"] / "v", innen)
        self.anlegen(d, self.WF + "INBOX.md", "code-notiz.md")
        self.anlegen(innen, "b.py", self.WF + "INBOX.md")  # gleicher Name, aber nicht der eigene Root
        _, arten = self.trenne(d, "--root", innen)
        self.soll(arten, EIGEN=[(d.name, self.WF + "INBOX.md")],
                  FREMD=[(d.name, "code-notiz.md"), ("code", "b.py"), ("code", self.WF + "INBOX.md")])
        # umgekehrt: das Projekt liegt im Ordner eines anderen Roots
        _, arten = self.trenne(innen, "--root", d)
        self.soll(arten, EIGEN=[("code", self.WF + "INBOX.md")],
                  FREMD=[("code", "b.py"), (d.name, self.WF + "INBOX.md"), (d.name, "code-notiz.md")])

    def test_doppelter_root_zaehlt_einmal(self):
        d = self.repo()
        self.anlegen(d, "a/b.txt")
        _, arten = self.trenne(d, "--root", d, "--root", d / "a", "--root", str(d) + os.sep)
        self.soll(arten, FREMD=[(d.name, "a/b.txt")])

    def test_abweichende_pfade(self):
        d = self.repo()
        self.anlegen(d, "doku/log/x.md", "doku/wf/INBOX.md", "regeln/lessons.md", self.WF + "INBOX.md")
        _, arten = self.trenne(d, "--changelog", "doku/log/", "--workflows", ".\\doku\\wf",
                               "--rules", d / "regeln")
        self.soll(arten, EIGEN=[(d.name, p) for p in ("doku/log/x.md", "doku/wf/INBOX.md", "regeln/lessons.md")],
                  FREMD=[(d.name, self.WF + "INBOX.md")])

    def test_eigenes_steht_vor_fremdem(self):
        d = self.repo()
        self.anlegen(d, "a.py", self.WF + "INBOX.md", "z.py", self.CL + "2099-01/x.md")
        r, _ = self.trenne(d, "--root", d / "fehlt")
        self.assertEqual([z.split("\t")[0] for z in r.err.splitlines()],
                         ["EIGEN", "EIGEN", "ROOT-FEHLER", "FREMD", "FREMD"])

    def test_abgewiesene_pfad_werte(self):
        d = self.repo()
        self.anlegen(d, "src/a.py")
        (d / "projekt").mkdir()
        for wert, grund in (("", "ist leer"), ("  ", "ist leer"), (".", "ist der Projekt-Ordner selbst"),
                            ("./", "ist der Projekt-Ordner selbst"), ("..", "enthaelt .."),
                            ("doku/../..", "enthaelt .."), ("doku\\..\\x", "enthaelt .."),
                            (str(d / "projekt"), "ist der Projekt-Ordner selbst"),
                            (str(d), "liegt ausserhalb des Projekts"),
                            (str(d / "projekt-alt"), "liegt ausserhalb des Projekts")):
            for name in ("changelog", "workflows", "rules"):
                with self.subTest(wert=wert, name=name):
                    r, _ = self.trenne(d / "projekt", f"--{name}={wert}", code=2)
                    self.assertEqual(r.err, f"--{name} {grund}: '{wert}'\n")

    def test_changelog_darf_andere_ordner_nicht_enthalten(self):
        d = self.repo()
        self.anlegen(d, self.WF + "features/x/spec.md")
        for args, name, wert in ((("--changelog", "dtb-project"), "workflows", "dtb-project"),
                                 (("--changelog", self.WF), "workflows", self.WF[:-1]),
                                 (("--changelog", "doku", "--rules", "doku/regeln"), "rules", "doku")):
            with self.subTest(args=args):
                r, _ = self.trenne(d, *args, code=2)
                self.assertEqual(r.err, f"--changelog enthaelt den Ordner von --{name}: '{wert}'\n")
        # umgekehrt erlaubt: nur der Changelog-Ordner zaehlt als Ganzes
        _, arten = self.trenne(d, "--changelog", self.WF + "log")
        self.soll(arten, EIGEN=[], FREMD=[(d.name, self.WF + "features/x/spec.md")])

    @unittest.skipIf(WINDOWS, "Windows erlaubt keine Steuerzeichen in Dateinamen")
    def test_steuerzeichen_sperren_nur_diesen_pfad(self):
        d = self.repo()
        self.anlegen(d, "a\nEIGEN\tx.txt", self.CL + "mit\ttab.md", self.WF + "INBOX.md", "b.py")
        with open(os.fsencode(d) + b"/kein-utf8-\xff.txt", "w") as f:
            f.write("x")
        _, arten = self.trenne(d)
        self.soll(arten, EIGEN=[(d.name, self.WF + "INBOX.md")], FREMD=[(d.name, "b.py")],
                  UNKLAR=[(d.name, "a\\nEIGEN\\tx.txt"), (d.name, self.CL + "mit\\ttab.md"),
                          (d.name, "kein-utf8-\\ufffd.txt")])

    def test_maskierung(self):
        """Auch unter Windows pruefbar: dort kann keine Datei so heissen."""
        for pfad, soll in (("größe mit Leerzeichen.md", None), ("a\tb", "a\\tb"), ("ä\x1b[0m", "ä\\x1b[0m"),
                           ("a\u2028b", "a\\u2028b"), ("a\ufffdb", "a\\ufffdb")):
            self.assertEqual(W["modul"].maskiert(pfad), soll)

    def test_kaputter_neben_root_laesst_den_eigenen_laufen(self):
        d = self.repo()
        self.anlegen(d, self.WF + "INBOX.md", "a.py", "code/b.py")
        schreibe(d / "code" / ".git", "gitdir: /gibt/es/nicht\n")
        weg = d / "weg"
        _, arten = self.trenne(d, "--root", d / "code", "--root", weg)
        self.soll(arten, EIGEN=[(d.name, self.WF + "INBOX.md")], FREMD=[(d.name, "a.py")],
                  ROOT_FEHLER=[("code", f"kein Git-Repo: {d / 'code'}"), ("weg", f"kein Git-Repo: {weg}")])

    def test_eigener_root_nicht_lesbar(self):
        r, _ = self.trenne(W["basis"] / "gibt-es-nicht", "--root", self.repo(), code=2)
        self.assertIn("kein Git-Repo", r.err)

    def test_commit_check_prueft_bei_umbenennung_wie_bisher_nur_den_neuen_namen(self):
        d = self.repo()
        self.committet(d, ".env.beispiel", "x.txt")
        g(d, "mv", ".env.beispiel", "beispiel.txt")
        r = self.pruefe(0, prog("commit-check", "--root", d))
        self.assertEqual(r.out, "CODE 0 ok (1 Pfade geprueft)\n")


class Vertrag(unittest.TestCase):
    def test_namen_fuer_abschluss(self):
        """abschluss.py (dtb:worker) laedt dieses Programm als Modul - Umbenennen faellt hier auf."""
        namen = lade_programm(HIER.parents[1] / "skills" / "dtb-worker" / "abschluss.py").VERTRAG
        self.assertGreater(len(namen), 5)
        self.assertEqual([n for n in namen if not hasattr(W["modul"], n)], [])


class PullRequest(Basis):
    """Unterbefehl pr gegen das nachgebaute GitHub aus fake_gh.py."""

    def github(self, szenario="gruen", **info):
        """Repo mit GitHub-Adresse, per insteadOf auf das Bare umgeleitet, plus Zustand der
        Attrappe. Die Umleitung wird wie von einem Menschen mit --bestaetigt 24 bestaetigt."""
        self.d, self.bare = self.neues_repo("github")
        g(self.d, "config", f"url.{self.bare.as_posix()}.insteadOf", GITHUB_URL)
        self.zustand = W["basis"] / f"gh{Basis.nummer}"
        self.zustand.mkdir()
        fake_gh.neuer_zustand(self.zustand, self.bare, szenario, **info)
        return self.d, self.bare

    def setze(self, **werte):
        fake_gh.schreiben(self.zustand, {**fake_gh.lesen(self.zustand), **werte})

    def prs(self):
        return fake_gh.lesen(self.zustand)["prs"]

    def schalter(self):
        modul = W["modul"]
        ziel = modul.anzeige(modul.ziel_kennung(self.bare.as_posix()))
        return ("--ohne-sichtbarkeit", "--bestaetigt", "24", "--bestaetigt-ziel", ziel)

    def gh_attrappe(self, *a):
        code, aus, err = fake_gh.antwort(list(a), str(self.zustand))
        if code:
            raise W["modul"].GhFehler(f"gh Exit {code}", [err.strip()])
        return aus

    def pr(self, *args, warte=30, gh=None, schalter=None, stand=None):
        """stand: abgenommener Commit; ohne Angabe die Spitze von --branch, False laesst ihn weg."""
        modul = W["modul"]
        if "--branch" in args and stand is None:
            stand = g(self.d, "for-each-ref", "--format=%(objectname)",
                      "refs/heads/" + args[args.index("--branch") + 1]).stdout.strip()
        if stand:
            args += ("--stand", stand)
        echtes_git = modul.git

        def git(root, *a, **k):  # nie Force, in keinem Fall
            if a[0] == "push":
                self.assertFalse([x for x in a if x.startswith(("--force", "-f", "+"))], a)
            return echtes_git(root, *a, **k)

        r = prog("pr", "--root", self.d, *(self.schalter() if schalter is None else schalter),
                 *args, konstanten={"gh": gh(self.gh_attrappe) if gh else self.gh_attrappe, "git": git,
                                    "TAKT_S": 0.02, "WARTE_S": warte})
        self.assertNotIn("--admin", self.protokoll())
        return r

    def protokoll(self):
        datei = self.zustand / "protokoll.jsonl"
        return datei.read_text(encoding="utf-8") if datei.exists() else ""

    def branches(self):
        return g(self.bare, "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.split()

    def task(self, datei="x.txt"):
        """Branch task/x mit einem Commit, ohne Tracking-Branch; ausgecheckt bleibt main."""
        g(self.d, "checkout", "-q", "-b", "task/x")
        self.commit(self.d, datei, "task\n")
        g(self.d, "checkout", "-q", "main")
        return sha(self.d, "task/x")

    def auf_github(self, datei, text):
        """Jemand anderes aendert main auf GitHub."""
        klon = W["basis"] / f"klon-pr{Basis.nummer}"
        g(W["basis"], "clone", "-q", self.bare.as_posix(), str(klon))
        self.commit(klon, datei, text)
        g(klon, "push", "-q")

    def nichts_hochgeladen(self):
        self.assertEqual(self.branches(), ["main"])
        self.assertEqual(self.prs(), [])

    # --- direkter Push eines Arbeits-Branches (push --pull-request) ---

    def push_direkt(self, gh=None):
        return prog("push", "--root", self.d, *self.schalter(), "--bestaetigt", "20",
                    "--pull-request", konstanten={"gh": gh or self.gh_attrappe})

    def test_direkter_push_ohne_antwort_von_github(self):
        d, _ = self.github()
        self.task()
        g(d, "checkout", "-q", "task/x")
        r = self.pruefe(43, self.push_direkt(self.scheitert("list", 1)(self.gh_attrappe)))
        self.assertIn("GitHub nicht erreichbar", r.out)
        self.nichts_hochgeladen()

    def test_direkter_push_ohne_github_ziel(self):
        d, bare = self.neues_repo()
        vorher = sha(bare, "main")
        self.commit(d)
        self.pruefe(44, prog("push", "--root", d, "--ohne-sichtbarkeit", "--pull-request"))
        self.assertEqual(sha(bare, "main"), vorher)

    def test_vorgemerkter_branch_wird_nicht_direkt_hochgeladen(self):
        d, bare = self.github("rot")
        self.task()
        self.pruefe(40, self.pr("--branch", "task/x"))
        vorher = sha(bare, "task/x")
        g(d, "checkout", "-q", "task/x")
        self.commit(d, "x.txt", "nicht abgenommen\n")
        r = self.pruefe(27, self.push_direkt())
        self.assertIn("--disable-auto", r.err)
        self.assertEqual(sha(bare, "task/x"), vorher)

    def test_branch_ohne_vormerkung_wird_direkt_hochgeladen(self):
        d, bare = self.github()
        eigener = self.task()
        g(d, "checkout", "-q", "task/x")
        self.pruefe(0, self.push_direkt())
        self.assertEqual(sha(bare, "task/x"), eigener)
        self.assertEqual(self.prs(), [])

    # --- der gute Weg ---

    def test_notizen_kommen_hinein_und_main_wird_nachgezogen(self):
        d, bare = self.github()
        self.commit(d)
        eigener = sha(d)
        r = self.pruefe(0, self.pr())
        self.assertIn("Pull Request #1 uebernommen", r.out)
        self.assertEqual(sha(d), sha(bare, "main"))
        self.assertEqual(sha(d, "HEAD^2"), eigener)  # Commit-Kennung unveraendert
        self.assertEqual(self.branches(), ["main"])
        self.assertEqual((self.prs()[0]["title"], self.prs()[0]["body"], self.prs()[0]["headRefName"]),
                         ("aendere b.txt", W["modul"].PR_TEXT, "upload/main"))
        self.pruefe(30, self.pr())
        self.assertEqual(len(self.prs()), 1)

    def test_branch_ohne_tracking_kommt_hinein(self):
        d, bare = self.github()
        eigener = self.task()
        self.pruefe(0, self.pr("--branch", "task/x"))
        self.assertEqual(sha(d), sha(bare, "main"))
        self.assertEqual(sha(d, "HEAD^2"), eigener)
        r = self.pruefe(0, self.pr("--branch", "task/x"))  # zweiter Aufruf: weiter Erfolg
        self.assertIn("bereits uebernommen", r.out)
        self.assertEqual(len(self.prs()), 1)

    def test_branch_ohne_eigenen_commit(self):
        d, _ = self.github()
        g(d, "branch", "-q", "leer")
        self.pruefe(30, self.pr("--branch", "leer"))
        self.nichts_hochgeladen()

    def test_commit_nach_der_abnahme_geht_nie_mit_hinein(self):
        """Nach 42 derselbe Aufruf, der Tab hat inzwischen weiter committet."""
        d, bare = self.github("haengt")
        abgenommen = self.task()
        self.pruefe(42, self.pr("--branch", "task/x", warte=0.3))
        g(d, "checkout", "-q", "task/x")
        self.commit(d, "y.txt", "nicht abgenommen\n")
        g(d, "checkout", "-q", "main")
        r = self.pruefe(48, self.pr("--branch", "task/x", stand=abgenommen))
        self.assertIn("aendere y.txt", r.err)
        self.assertEqual(sha(bare, "task/x"), abgenommen)
        self.setze(szenario="gruen")  # nach neuer Abnahme: gleicher Pull Request
        self.pruefe(0, self.pr("--branch", "task/x"))
        self.assertEqual(len(self.prs()), 1)

    def test_commit_nach_der_uebernahme_oeffnet_keinen_zweiten_pull_request(self):
        d, bare = self.github()
        abgenommen = self.task()
        self.pruefe(0, self.pr("--branch", "task/x"))
        g(d, "checkout", "-q", "task/x")
        self.commit(d, "y.txt", "nicht abgenommen\n")
        g(d, "checkout", "-q", "main")
        self.pruefe(48, self.pr("--branch", "task/x", stand=abgenommen))
        self.assertEqual(len(self.prs()), 1)
        self.assertEqual(self.branches(), ["main"])

    def test_arbeits_branch_verlangt_den_abgenommenen_commit(self):
        d, _ = self.github()
        self.task()
        self.pruefe(2, self.pr("--branch", "task/x", stand=False))
        self.pruefe(2, self.pr("--branch", "task/x", stand="task/x"))  # ein Name wandert mit
        self.pruefe(2, self.pr("--branch", "task/x", stand="0" * 40))
        self.pruefe(48, self.pr("--branch", "task/x", stand=self.fremder_commit()))
        g(d, "checkout", "-q", "task/x")
        self.pruefe(2, self.pr())  # auch ohne --branch, wenn er ausgecheckt ist
        self.nichts_hochgeladen()

    def fremder_commit(self):
        """Ein Commit, der nicht in task/x steckt."""
        baum = g(self.d, "rev-parse", "main^{tree}").stdout.strip()
        return g(self.d, "commit-tree", baum, "-m", "fremd").stdout.strip()

    def test_ohne_lokalen_standard_branch_wird_nichts_hochgeladen(self):
        """Notizen sind dann nicht pruefbar: Stopp vor dem Hochladen, nie "keine Notizen"."""
        d, _ = self.github()
        self.task()
        g(d, "checkout", "-q", "task/x")
        g(d, "branch", "-q", "-D", "main")
        self.pruefe(2, self.pr("--branch", "task/x"))
        self.nichts_hochgeladen()

    def test_leerer_branch_auf_spaeter_hochgeladenen_notizen(self):
        """Tab startet auf einer Notiz, die erst danach hineinkommt: nichts Eigenes, nie 0."""
        d, bare = self.github()
        self.commit(d)
        g(d, "branch", "-q", "leer")
        self.pruefe(0, self.pr())
        self.pruefe(30, self.pr("--branch", "leer"))
        self.assertEqual(len(self.prs()), 1)

    def test_leerer_branch_bei_zurueckliegendem_main(self):
        d, bare = self.github()
        g(d, "branch", "-q", "leer")
        self.auf_github("c.txt", "fremd\n")
        vorher = sha(d)
        schreibe(d / "c.txt", "offen\n")  # verhinderte das Nachziehen: trotzdem nie 45
        self.pruefe(30, self.pr("--branch", "leer"))
        self.assertEqual(sha(d), vorher)
        self.assertEqual(self.prs(), [])

    def test_mit_gh_aus_dem_path(self):
        """Der ganze Weg mit echten Programmaufrufen von gh (Attrappe im PATH)."""
        d, bare = self.github()
        self.commit(d)
        self.pruefe(0, prog("pr", "--root", d, *self.schalter(), konstanten={"TAKT_S": 0.02},
                            extra={"GH_ZUSTAND": str(self.zustand)}))
        self.assertEqual(sha(d), sha(bare, "main"))
        self.assertEqual(self.prs()[0]["body"], W["modul"].PR_TEXT)
        self.assertIn("--match-head-commit", self.protokoll())

    def test_main_auf_github_ist_weiter_ohne_konflikt(self):
        d, bare = self.github()
        self.auf_github("c.txt", "fremd\n")
        self.commit(d)
        self.pruefe(0, self.pr())
        self.assertEqual(sha(d), sha(bare, "main"))
        self.assertTrue((d / "c.txt").exists() and (d / "b.txt").exists())
        self.assertEqual(self.prs()[0]["title"], "aendere b.txt")  # nicht der Merge-Commit

    # --- mehrere Anlaeufe ---

    def test_42_dann_spaeter_uebernommen(self):
        for zweig in ("main", "task/x"):
            with self.subTest(zweig):
                d, bare = self.github("haengt")
                self.task() if zweig == "task/x" else self.commit(d)
                r = self.pruefe(42, self.pr("--branch", zweig, warte=0.3))
                self.assertIn("https://github.com/probe/repo/pull/1", r.err)
                self.assertIn("gh pr merge 1 --disable-auto", r.err)
                z = fake_gh.lesen(self.zustand)
                self.assertTrue(z["prs"][0]["autoMergeRequest"])
                with mock.patch.dict(os.environ, W["env"]):  # GitHub uebernimmt ohne uns
                    fake_gh.uebernehmen(z, z["prs"][0])
                fake_gh.schreiben(self.zustand, z)
                self.pruefe(0, self.pr("--branch", zweig))
                self.assertEqual(sha(d), sha(bare, "main"))
                self.assertEqual((len(self.prs()), self.branches()), (1, ["main"]))

    def test_42_dann_neue_notizen_im_selben_pull_request(self):
        d, bare = self.github("haengt")
        self.commit(d)
        self.pruefe(42, self.pr(warte=0.3))
        self.commit(d, "c.txt")
        self.setze(szenario="gruen")
        self.pruefe(0, self.pr())
        self.assertEqual((len(self.prs()), sha(d)), (1, sha(bare, "main")))
        self.assertTrue((d / "c.txt").exists())

    def test_uebernommen_bevor_vorgemerkt_werden_konnte(self):
        d, bare = self.github("sofort")
        self.commit(d)
        self.pruefe(0, self.pr())
        self.assertEqual(sha(d), sha(bare, "main"))
        self.assertNotIn('"merge"', self.protokoll())

    def test_45_offene_aenderung_dann_zweiter_aufruf(self):
        d, bare = self.github()
        self.task()
        self.auf_github("a.txt", "fremd\n")
        schreibe(d / "a.txt", "offen\n")
        vorher = sha(d)
        r = self.pruefe(45, self.pr("--branch", "task/x"))
        self.assertIn("a.txt", r.err)
        self.assertEqual((sha(d), (d / "a.txt").read_text()), (vorher, "offen\n"))
        g(d, "checkout", "--", "a.txt")
        self.pruefe(0, self.pr("--branch", "task/x"))
        self.assertEqual((sha(d), len(self.prs())), (sha(bare, "main"), 1))

    def test_45_main_nicht_ausgecheckt(self):
        d, _ = self.github()
        self.task()
        g(d, "checkout", "-q", "-b", "anderer")
        r = self.pruefe(45, self.pr("--branch", "task/x"))
        self.assertIn("main ist nicht ausgecheckt", r.out)

    def test_45_konflikt_mit_neuen_lokalen_notizen(self):
        d, _ = self.github()
        self.task()
        self.auf_github("a.txt", "fremd\n")
        self.commit(d, "a.txt", "lokal\n")
        vorher = sha(d)
        r = self.pruefe(45, self.pr("--branch", "task/x"))
        self.assertIn("Konflikt: a.txt", r.err)
        self.assertEqual((sha(d), g(d, "status", "--porcelain").stdout), (vorher, ""))

    # --- rot, Konflikt, geschlossen ---

    def test_40_dann_korrektur_im_selben_pull_request(self):
        d, bare = self.github("rot")
        self.task()
        r = self.pruefe(40, self.pr("--branch", "task/x"))
        for teil in ("rot: lint (FAILURE) https://", "/pull/1", "--disable-auto"):
            self.assertIn(teil, r.err)
        self.assertNotEqual(sha(d, "task/x"), sha(bare, "main"))
        g(d, "checkout", "-q", "task/x")
        self.commit(d, "x.txt", "korrigiert\n")
        g(d, "checkout", "-q", "main")
        self.setze(szenario="gruen")
        self.pruefe(0, self.pr("--branch", "task/x"))
        self.assertEqual((len(self.prs()), (d / "x.txt").read_text()), (1, "korrigiert\n"))

    def test_gescheiterter_merge_abbruch_wird_gemeldet(self):
        """Bleibt das Repo mitten im Merge, sagt die Meldung das - nicht nur "Konflikt"."""
        d, _ = self.github()
        self.auf_github("a.txt", "fremd\n")
        self.commit(d, "a.txt", "eigen\n")
        echt = W["modul"].git

        def git(root, *a, **k):
            if a[:2] == ("merge", "--abort"):
                return subprocess.CompletedProcess(a, 128, "", "fatal: gesperrt\n")
            return echt(root, *a, **k)
        r = self.pruefe(41, prog("pr", "--root", d, *self.schalter(),
                                 konstanten={"gh": self.gh_attrappe, "git": git}))
        self.assertIn("von Hand abbrechen", r.out)
        self.assertIn("Konflikt: a.txt", r.err)
        self.assertIn("fatal: gesperrt", r.err)
        self.assertTrue((d / ".git" / "MERGE_HEAD").exists())
        self.nichts_hochgeladen()

    def test_ruecknahme_zwischen_zwei_aufrufen_gilt_weiter(self):
        """Der Stopp-Befehl erscheint erst am Ende von 42; der naechste Aufruf respektiert ihn."""
        d, bare = self.github("haengt")
        self.commit(d)
        self.pruefe(42, self.pr(warte=0.3))
        vorher = sha(bare, "upload/main")
        prs = self.prs()
        prs[0]["autoMergeRequest"] = None
        self.setze(prs=prs)
        self.commit(d, "c.txt", "mehr\n")
        r = self.pruefe(46, self.pr())
        self.assertIn("nicht vorgemerkt", r.out)
        self.assertEqual(sha(bare, "upload/main"), vorher)
        self.assertIsNone(self.prs()[0]["autoMergeRequest"])
        self.setze(szenario="gruen")
        self.pruefe(0, self.pr("--bestaetigt", "46"))
        self.assertEqual(len(self.prs()), 1)

    def test_zurueckgenommene_vormerkung_wird_nicht_erneuert(self):
        d, _ = self.github("ruecknahme")
        self.commit(d)
        r = self.pruefe(46, self.pr())
        self.assertIn("nicht mehr vorgemerkt", r.out)
        self.assertIsNone(self.prs()[0]["autoMergeRequest"])
        self.assertEqual(self.protokoll().count("--match-head-commit"), 1)

    def test_42_nennt_aelteres_rot(self):
        d, _ = self.github("ueberholt")
        self.commit(d)
        r = self.pruefe(42, self.pr(warte=0.3))
        self.assertIn("aelterer roter Lauf: lint (FAILURE) https://", r.err)

    def test_sofort_zurueckgenommene_vormerkung_ist_nie_42(self):
        d, _ = self.github("unmerklich")
        self.commit(d)
        r = self.pruefe(46, self.pr())
        self.assertIn("nicht mehr vorgemerkt", r.out)
        self.assertEqual(self.protokoll().count("--match-head-commit"), 1)

    def test_fruehere_vormerkung_wird_bei_ausfall_und_konflikt_genannt(self):
        d, _ = self.github("haengt")
        self.commit(d)
        self.pruefe(42, self.pr(warte=0.3))
        self.commit(d, "c.txt", "mehr\n")
        r = self.pruefe(42, self.pr(warte=0.3, gh=self.scheitert("view", 99)))
        self.assertIn("--disable-auto", r.err)
        self.assertIn("letzte Abfrage gescheitert", r.err)
        listen = []

        def zweite_suche_scheitert(echt):
            def gh(*a):
                if a[:2] == ("pr", "list"):
                    listen.append(a)
                    if len(listen) > 1:
                        raise W["modul"].GhFehler("gh Exit 1", ["attrappe"])
                return echt(*a)
            return gh
        self.commit(d, "e.txt", "noch mehr\n")
        self.pruefe(42, self.pr(warte=0.3, gh=zweite_suche_scheitert))
        self.assertGreater(len(listen), 1)
        self.setze(szenario="konflikt")
        self.commit(d, "f.txt", "und mehr\n")
        r = self.pruefe(41, self.pr())
        self.assertIn("--disable-auto", r.err)

    def test_altes_rotes_ergebnis_zaehlt_nicht(self):
        d, _ = self.github("altes_rot")
        self.commit(d)
        self.pruefe(0, self.pr())

    def test_nur_pflicht_pruefungen_zaehlen_als_rot(self):
        rot = W["modul"].rote_pruefungen
        def lauf(name, ergebnis, *start):
            return fake_gh.pruefung(name, ergebnis, *start)
        spaeter = "2026-12-24T09:00:00Z"
        faelle = [([lauf("lint", "SUCCESS"), lauf("lint", "FAILURE")], 1),
                  ([lauf("lint", "SUCCESS"), lauf("anders", "FAILURE")], 0),
                  ([lauf("lint", "")], 0), ([lauf("lint", "SKIPPED")], 0),
                  ([{"__typename": "StatusContext", "context": "lint", "state": "ERROR"}], 1),
                  # Neustart: der zuletzt gestartete Lauf zaehlt, ein laufender ist offen
                  ([lauf("lint", "FAILURE"), lauf("lint", "SUCCESS", spaeter)], 0),
                  ([lauf("lint", "SUCCESS"), lauf("lint", "FAILURE", spaeter)], 1),
                  ([lauf("lint", "FAILURE"), lauf("lint", "", spaeter)], 0),
                  (None, 0)]
        for pruefungen, erwartet in faelle:
            with self.subTest(pruefungen):
                self.assertEqual(len(rot({"statusCheckRollup": pruefungen}, {"lint"})[0]), erwartet)

    def test_41_konflikt_vor_dem_hochladen(self):
        d, _ = self.github()
        self.auf_github("a.txt", "fremd\n")
        self.commit(d, "a.txt", "lokal\n")
        vorher = sha(d)
        r = self.pruefe(41, self.pr())
        self.assertIn("Konflikt: a.txt", r.err)
        self.assertEqual((sha(d), g(d, "status", "--porcelain").stdout), (vorher, ""))
        self.nichts_hochgeladen()

    def test_41_offene_aenderung_verhindert_das_einarbeiten(self):
        d, _ = self.github()
        self.auf_github("a.txt", "fremd\n")
        self.commit(d)
        schreibe(d / "a.txt", "offen\n")
        self.pruefe(41, self.pr())
        self.assertEqual((d / "a.txt").read_text(), "offen\n")
        self.nichts_hochgeladen()

    def test_41_konflikt_erst_auf_github(self):
        self.github("konflikt")
        self.task()
        r = self.pruefe(41, self.pr("--branch", "task/x"))
        self.assertIn("/pull/1", r.err)
        self.assertNotIn('"merge"', self.protokoll())

    def test_46_ohne_uebernahme_geschlossen(self):
        d, _ = self.github("geschlossen")
        self.commit(d)
        self.pruefe(46, self.pr())

    # --- Stopps vor dem Hochladen ---

    def test_44_voraussetzung_fehlt(self):
        ohne_pruefung = [{"type": "pull_request", "parameters": {}}, {"type": "deletion"}]
        for name, info, regeln in (("Auto-Merge", {"allow_auto_merge": False}, None),
                                   ("Merge-Commits", {"allow_merge_commit": False}, None),
                                   ("keine Pflicht-Pruefung", {}, []),
                                   ("keine Pflicht-Pruefung", {}, ohne_pruefung)):
            with self.subTest(name, regeln=regeln):
                d, _ = self.github(**info)
                if regeln is not None:
                    self.setze(regeln=regeln)
                self.commit(d)
                self.assertIn(name, self.pruefe(44, self.pr()).out)
                self.nichts_hochgeladen()

    def test_44_kein_github_repo(self):
        d, _ = self.github()
        g(d, "remote", "set-url", "origin", self.bare.as_posix())
        self.commit(d)
        r = self.pruefe(44, self.pr(schalter=["--ohne-sichtbarkeit"]))
        self.assertIn("kein GitHub-Repo", r.out)
        self.nichts_hochgeladen()

    def test_47_notizen_noch_nicht_auf_github(self):
        d, _ = self.github()
        self.commit(d, "notiz.txt")
        self.task()
        r = self.pruefe(47, self.pr("--branch", "task/x"))
        self.assertIn("aendere notiz.txt", r.err)
        self.nichts_hochgeladen()
        self.pruefe(0, self.pr())  # erst die Notizen, dann der Branch
        self.pruefe(0, self.pr("--branch", "task/x"))

    def test_vorpruefungen_wie_beim_push(self):
        d, _ = self.github()
        self.commit(d)
        self.pruefe(24, self.pr(schalter=["--ohne-sichtbarkeit"]))
        self.pruefe(25, self.pr("--deploy-on-push"))
        self.pruefe(2, self.pr("--branch", "gibt-es-nicht"))
        self.pruefe(2, self.pr("--bestaetigt", "20"))
        g(d, "remote", "add", "zweit", self.bare.as_posix())
        self.pruefe(21, self.pr())
        g(d, "remote", "remove", "zweit")
        g(d, "checkout", "-q", "--detach")
        self.pruefe(12, self.pr("--branch", "main"))
        self.nichts_hochgeladen()

    # --- GitHub antwortet nicht oder anders ---

    def test_43_nicht_erreichbar(self):
        d, _ = self.github()
        self.commit(d)
        modul = W["modul"]

        def nicht_angemeldet(_attrappe):
            def gh(*_a):
                raise modul.GhFehler("gh Exit 4", ["To get started with GitHub CLI"])
            return gh
        self.assertIn("gh Exit 4", self.pruefe(43, self.pr(gh=nicht_angemeldet)).out)
        r = self.pruefe(43, prog("pr", "--root", d, *self.schalter(), path=W["nur_git"]))
        self.assertIn("gh fehlt", r.out)
        self.nichts_hochgeladen()
        self.bare.rename(str(self.bare) + "-weg")
        self.assertIn("git fetch", self.pruefe(43, self.pr()).out)

    def test_43_pull_request_laesst_sich_nicht_anlegen(self):
        d, _ = self.github()
        self.commit(d)
        r = self.pruefe(43, self.pr(gh=self.scheitert("create", 99)))
        self.assertIn("hochgeladen, aber kein Pull Request", r.out)
        self.pruefe(0, self.pr())  # der naechste Aufruf macht weiter

    def test_43_vormerken_abgelehnt(self):
        d, _ = self.github()
        self.commit(d)
        r = self.pruefe(43, self.pr(gh=self.scheitert("merge", 99), warte=0.3))
        self.assertIn("nicht vorgemerkt", r.out)

    def test_einzelner_aussetzer_bricht_das_warten_nicht_ab(self):
        for befehl in ("view", "merge"):
            with self.subTest(befehl):
                d, _ = self.github()
                self.commit(d)
                self.pruefe(0, self.pr(gh=self.scheitert(befehl, 1)))

    def scheitert(self, befehl, anzahl):
        """gh-Aufrufe `pr {befehl}` scheitern die ersten {anzahl} Male."""
        rest = [anzahl]

        def huelle(attrappe):
            def gh(*a):
                if a[:2] == ("pr", befehl) and rest[0] > 0:
                    rest[0] -= 1
                    raise W["modul"].GhFehler("gh Exit 1", ["HTTP 502: 502 Bad Gateway"])
                return attrappe(*a)
            return gh
        return huelle

    def test_22_upload_branch_abgelehnt(self):
        d, _ = self.github()
        klon = W["basis"] / f"klon22-{Basis.nummer}"
        g(W["basis"], "clone", "-q", self.bare.as_posix(), str(klon))
        self.commit(klon, "z.txt")
        g(klon, "push", "-q", "origin", "main:refs/heads/upload/main")
        self.commit(d)
        fremd = sha(self.bare, "upload/main")
        self.pruefe(22, self.pr())
        self.assertEqual((sha(self.bare, "upload/main"), self.prs()), (fremd, []))

    def test_fork_mit_gleichem_branch_namen_wird_nicht_benutzt(self):
        d, _ = self.github()
        self.setze(prs=[{"number": 1, "state": "OPEN", "isCrossRepository": True,
                         "baseRefName": "main", "headRefName": "upload/main", "url": "x",
                         "headRefOid": "f" * 40, "mergeable": "MERGEABLE",
                         "autoMergeRequest": None}])
        self.commit(d)
        self.assertIn("#2 uebernommen", self.pruefe(0, self.pr()).out)
        fork = self.prs()[0]
        self.assertEqual((fork["state"], fork["autoMergeRequest"]), ("OPEN", None))


if __name__ == "__main__":
    unittest.main()
