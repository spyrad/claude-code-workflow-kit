"""Selbsttest fuer skills/dtb-worker/rechte.py.

Die Laeufe starten das echte Programm mit einer `claude`-Attrappe im PATH; Ausgabe und Exit-Code
werden exakt verglichen. Die Regelliste steht hier noch einmal von Hand: Faellt im Programm eine
Regel weg, wird der Test rot. Aufruf vom Repo-Root:

    python -m unittest discover -s scripts/tests -p test_rechte.py
"""

import sys

sys.dont_write_bytecode = True

import importlib.util
import json
import os
import subprocess
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
PROG = os.path.join(REPO, "skills", "dtb-worker", "rechte.py")
WINDOWS = os.name == "nt"

BEFEHLE = [
    "git push *", "git -C * push", "git -C * push *", "gh pr create*", "gh pr new*", "gh pr merge*",
    "gh pr -* create*", "gh pr -* new*", "gh pr -* merge*",
    "* push --root *", "* pr --root *", "* uebernehmen --root *", "* abbauen --root *",
]
ZENTRAL = [
    "wf/WORKFLOW_STATUS.md", "wf/INBOX.md", "wf/INBOX-BEFUNDE.md", "wf/BACKLOG.md", "wf/archive/**",
    "log/**", "regeln/lessons.md",
]


def lade():
    spec = importlib.util.spec_from_file_location("rechte", PROG)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


R = lade()


def regel(pfad):
    """Erwartete Schreibweise, unabhaengig vom Programm gebildet."""
    pfad = pfad.replace(os.sep, "/")
    return "//" + pfad[0].lower() + pfad[2:] if WINDOWS else "/" + pfad


class Regeln(unittest.TestCase):
    def test_regel_pfad(self):
        for pfad, erwartet in {
            "C:\\Users\\a b\\Übung": "//c/Users/a b/Übung",
            "D:/x/y": "//d/x/y",
            "/home/a b/repo": "//home/a b/repo",
        }.items():
            with self.subTest(pfad=pfad):
                self.assertEqual(R.regel_pfad(pfad), erwartet)

    def test_version_reicht(self):
        for text in ("2.1.314 (Claude Code)\n", "2.1.358 (Claude Code)", "2.2.0", "3.0.0", "10.0.1"):
            with self.subTest(text=text):
                self.assertEqual(R.version_pruefen(text), text.split()[0])

    def test_version_reicht_nicht(self):
        for text, grund in {
            "2.1.313 (Claude Code)": "Claude Code 2.1.313 ist zu alt, noetig ist 2.1.314 -> claude update",
            "1.9.999": "Claude Code 1.9.999 ist zu alt, noetig ist 2.1.314 -> claude update",
            "": "Version von Claude Code nicht lesbar: ''",
            "unbekannt\n": "Version von Claude Code nicht lesbar: 'unbekannt'",
        }.items():
            with self.subTest(text=text), self.assertRaises(R.Fehlt) as fehler:
                R.version_pruefen(text)
            self.assertEqual(str(fehler.exception), grund)

    @unittest.skipUnless(WINDOWS, "Netzwerkpfade gibt es nur unter Windows")
    def test_netzwerkpfad(self):
        pfad = "\\\\localhost\\C$\\Windows"
        if not os.path.isdir(pfad):
            self.skipTest("Freigabe nicht erreichbar")
        with self.assertRaises(R.Fehlt) as fehler:
            R.wurzel(pfad, "Worktree")
        self.assertEqual(str(fehler.exception), "Worktree ist ein Netzwerkpfad: " + pfad)


class Laeufe(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # realpath: unter macOS und mit 8.3-Namen zeigt der Temp-Ordner sonst woanders hin
        self.basis = os.path.join(os.path.realpath(tmp.name), "mit leer Übung")
        self.w, self.h = os.path.join(self.basis, "w"), os.path.join(self.basis, "h")
        self.g = os.path.join(self.h, ".git", "worktrees", "w")
        for ordner in (self.w, self.g):
            os.makedirs(ordner)
        self.datei = os.path.join(self.g, "dtb-rechte.json")
        self.attrappe("2.1.358 (Claude Code)")

    def attrappe(self, ausgabe):
        self.bin = os.path.join(self.basis, "bin")
        os.makedirs(self.bin, exist_ok=True)
        if WINDOWS:
            pfad, text = os.path.join(self.bin, "claude.cmd"), "@echo off\r\necho {}\r\n".format(ausgabe)
        else:
            pfad, text = os.path.join(self.bin, "claude"), "#!/bin/sh\necho '{}'\n".format(ausgabe)
        with open(pfad, "w", encoding="utf-8", newline="") as datei:
            datei.write(text)
        os.chmod(pfad, 0o755)

    def lauf(self, *args, path=None):
        env = dict(os.environ, PATH=self.bin if path is None else path)
        p = subprocess.run([sys.executable, "-I", PROG, *args], capture_output=True, env=env)
        self.assertEqual(p.stderr.decode("utf-8"), "")
        return p.stdout.decode("utf-8"), p.returncode

    def start(self, **anders):
        werte = dict(worktree=self.w, haupt=self.h, workflows="wf", changelog="log", rules="regeln",
                     ausgabe=self.datei)
        werte.update(anders)
        path = werte.pop("path", None)
        return self.lauf(*[t for k, v in werte.items() for t in ("--" + k, v)], path=path)

    def test_normalfall(self):
        self.assertEqual(self.start(), ("RECHTE-OK " + self.datei + "\n", 0))
        with open(self.datei, encoding="utf-8") as datei:
            inhalt = json.load(datei)
        deny = ["{}({})".format(w, b) for w in ("Bash", "PowerShell") for b in BEFEHLE]
        deny += ["Edit({}/{})".format(regel(o), z) for o in (self.w, self.h) for z in ZENTRAL]
        deny.append("mcp__*")
        marker = os.path.join(self.g, "dtb-rechte-aktiv")
        self.assertEqual(inhalt, {
            "permissions": {"deny": deny, "blockWritesOutsideWorkingDirectories": True},
            "hooks": {"SessionStart": [{"hooks": [
                {"type": "command", "command": sys.executable, "args": ["-I", PROG, "--marker", marker]}]}]},
        })

    def test_hook_legt_den_marker_an(self):
        self.start()
        with open(self.datei, encoding="utf-8") as datei:
            hook = json.load(datei)["hooks"]["SessionStart"][0]["hooks"][0]
        p = subprocess.run([hook["command"], *hook["args"]], input=b"{}", capture_output=True)
        self.assertEqual((p.returncode, p.stdout, p.stderr), (0, b"", b""))
        self.assertTrue(os.path.getsize(os.path.join(self.g, "dtb-rechte-aktiv")))

    def test_nur_version(self):
        self.assertEqual(self.lauf("--nur-version"), ("VERSION-OK 2.1.358\n", 0))
        self.attrappe("2.1.300 (Claude Code)")
        self.assertEqual(self.lauf("--nur-version"), (
            "RECHTE-FEHLT Claude Code 2.1.300 ist zu alt, noetig ist 2.1.314 -> claude update\n", 1))

    def fehlt(self, grund, **anders):
        self.assertEqual(self.start(**anders), ("RECHTE-FEHLT " + grund + "\n", 1))
        self.assertFalse(os.path.exists(self.datei))

    def test_kein_start(self):
        self.fehlt("Angabe fehlt: --rules", rules="")
        self.fehlt("Worktree und Haupt-Checkout sind derselbe Ordner", haupt=self.w)
        self.fehlt("Worktree ist kein Ordner: {worktree}", worktree="{worktree}")
        self.fehlt("Version von Claude Code nicht lesbar: claude nicht im PATH", path=self.g)
        self.attrappe("2.1.313 (Claude Code)")
        self.fehlt("Claude Code 2.1.313 ist zu alt, noetig ist 2.1.314 -> claude update")

    def test_muster_zeichen_im_pfad(self):
        for zeichen in "[]" if WINDOWS else "[]*?":
            ordner = os.path.join(self.basis, "a" + zeichen)
            os.makedirs(ordner)
            with self.subTest(zeichen=zeichen):
                self.fehlt("Pfad enthaelt *, ?, [ oder ]: " + os.path.join(ordner, "wf"), worktree=ordner)
        self.fehlt("Pfad enthaelt *, ?, [ oder ]: " + os.path.join(self.w, "[wf]"), workflows="[wf]")

    def test_ausgabe_nicht_schreibbar(self):
        weg = os.path.join(self.basis, "gibt-es-nicht", "r.json")
        self.fehlt("Rechte-Datei nicht schreibbar: {} (FileNotFoundError)".format(weg), ausgabe=weg)

    def test_ruecklesen_ungleich(self):
        with self.assertRaises(R.Fehlt) as fehler:
            R.schreiben(self.datei, {"deny": ("a",)})  # ein Tupel kommt als Liste zurueck
        self.assertEqual(str(fehler.exception), "Rechte-Datei liest sich anders zurueck: " + self.datei)


if __name__ == "__main__":
    unittest.main()
