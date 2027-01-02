"""Selbsttest fuer skills/dtb-worker/laufzeile.py.

Die Laeufe starten das echte Programm in einem Wegwerf-Repo mit echten Worktrees; Home-Verzeichnis,
Konfigurationsordner und Session-Kennung setzt jeder Lauf selbst, nie gelten die der echten Installation.
Aufruf vom Repo-Root:

    python -m unittest discover -s scripts/tests -p test_laufzeile.py
"""

import sys

sys.dont_write_bytecode = True

import getpass
import importlib.util
import json
import os
import re
import socket
import subprocess
import tempfile
import textwrap
import time
import unittest
from unittest import mock

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
PROG = os.path.join(REPO, "skills", "dtb-worker", "laufzeile.py")
WINDOWS = os.name == "nt"

HOST = socket.gethostname()
SKILL_TEXT = b"# Worker\nZeile zwei\n"
SITZUNG = "11111111-2222-3333-4444-555555555555"


def lade():
    spec = importlib.util.spec_from_file_location("laufzeile", PROG)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


L = lade()


def antwort(modell, **mehr):
    return dict({"type": "assistant", "message": {"role": "assistant", "model": modell, "content": []}}, **mehr)


def auftrag(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


class Werte(unittest.TestCase):
    def test_sauber(self):
        for roh, erwartet in {
            "a · b": "a b", "a\nb\tc": "a b c", "  x  ": "x", "a\x1b[31mb": "a [31mb", "a\u2028b\u202ec": "a b c",
            "ö" * 80: "ö" * 60, "": "", 5: "5",
        }.items():
            with self.subTest(roh=roh):
                self.assertEqual(L.sauber(roh), erwartet)

    def lies(self, *teile):
        with open(os.path.join(REPO, *teile), encoding="utf-8") as datei:
            return datei.read()

    def test_auftragskopf_steht_im_skill(self):
        self.assertEqual(self.lies("skills", "dtb-worker", "SKILL.md").splitlines().count(L.AUFTRAG), 1)

    def test_format_bei_den_lesern(self):
        """Empfang im Checkpoint und Eval-Fall kennen dieselbe Zeile wie das Programm."""
        felder = dict.fromkeys(("basis", "kit", "host", "modell", "traeger"), "…")
        empfang = self.lies("skills", "dtb-workflow-checkpoint", "handoff-empfang.md")
        self.assertIn("`" + L.FORMAT.format(start="{YYYY-MM-DD HH:MM}", **felder) + "`", empfang)
        fall = self.lies("scripts", "evals", "faelle", "checkpoint-ende", "fall.yaml")
        muster = re.findall(r"^ *muster: '(.*Lauf: .*)'$", fall, re.M)
        self.assertEqual(len(muster), 1)
        self.assertRegex(L.FORMAT.format(start="2027-01-02 15:22", **felder), muster[0] + r"\Z")

    def test_beide_startbloecke_gleich(self):
        """Pane-Traeger und Subagent tragen denselben Block, nur die Einrueckung unterscheidet sich."""
        text = self.lies("skills", "dtb-worker", "SKILL.md")
        bloecke = [textwrap.dedent(b) for _, b in re.findall(r"^( *)```bash\n(.*?)^\1```$", text, re.S | re.M)
                   if '"$PROG" start --worktree' in b]
        self.assertEqual(len(bloecke), 2)
        self.assertEqual(bloecke[0], bloecke[1])


class Laeufe(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # realpath: unter macOS und mit 8.3-Namen zeigt der Temp-Ordner sonst woanders hin
        self.basis = os.path.join(os.path.realpath(tmp.name), "mit leer Übung")
        self.heim = os.path.join(self.basis, "heim")
        self.config = os.path.join(self.basis, "config")
        self.haupt = os.path.join(self.basis, "haupt")
        for ordner in (self.heim, self.config, self.haupt):
            os.makedirs(ordner)
        self.git("init", "-q")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "x")
        self.sha = self.git("rev-parse", "--short", "HEAD")
        self.skill(SKILL_TEXT)
        self.lock()

    def git(self, *args):
        p = subprocess.run(["git", "-C", self.haupt, *args], capture_output=True, check=True)
        return p.stdout.decode("utf-8").strip()

    def schreibe(self, pfad, inhalt):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "wb") as datei:
            datei.write(inhalt)

    def skill(self, inhalt):
        self.schreibe(os.path.join(self.heim, ".claude", "skills", "dtb-worker", "SKILL.md"), inhalt)

    def lock(self, **anders):
        kennung = subprocess.run(["git", "hash-object", "--stdin"], input=SKILL_TEXT, capture_output=True, check=True)
        self.hash = kennung.stdout.decode().strip()
        daten = {"sourceCommit": "abc1234", "artifacts": {"skills/dtb-worker/SKILL.md": {"hash": self.hash}}}
        daten.update(anders)
        self.schreibe(os.path.join(self.heim, ".claude", "dtb-lock.json"), json.dumps(daten).encode("utf-8"))

    def platz(self, name, zweig=True):
        pfad = os.path.join(self.basis, name)
        self.git("worktree", "add", "-q", *(["-b", "z/" + name, pfad] if zweig else ["--detach", pfad]))
        return pfad

    def daten(self, name):
        return os.path.join(self.haupt, ".git", "worktrees", name, "dtb-lauf.json")

    def protokoll(self, *eintraege, agent=None, sitzung=SITZUNG, config=None):
        ordner = os.path.join(config or self.config, "projects", "C--irgendwo")
        pfad = os.path.join(ordner, sitzung, "subagents", agent + ".jsonl") if agent else os.path.join(
            ordner, sitzung + ".jsonl")
        self.schreibe(pfad, b"".join(
            (e if isinstance(e, bytes) else json.dumps(e).encode("utf-8")) + b"\n" for e in eintraege))
        return pfad

    def lauf(self, befehl, worktree, sitzung=SITZUNG, config=True):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CONFIG_DIR")}
        env.update(HOME=self.heim, USERPROFILE=self.heim)
        if sitzung:
            env["CLAUDE_CODE_SESSION_ID"] = sitzung
        if config:
            env["CLAUDE_CONFIG_DIR"] = self.config
        p = subprocess.run([sys.executable, "-I", PROG, befehl, "--worktree", worktree], capture_output=True, env=env)
        return p.stdout.decode("utf-8"), p.stderr.decode("utf-8"), p.returncode

    def starte(self, name, zweig=True):
        pfad = self.platz(name, zweig)
        aus, fehler, code = self.lauf("start", pfad)
        self.assertEqual((fehler, code), ("", 0))
        self.assertTrue(aus.startswith("LAUF-OK ") and aus.count("\n") == 1, aus)
        self.assertTrue(os.path.samefile(aus[len("LAUF-OK "):-1], self.daten(name)))
        return pfad

    def zeile(self, pfad, hinweis="", **kw):
        """Die Zeile ohne Zeilenende; prueft Exit-Code, stderr und dass kein Pfad und kein Name darin steht."""
        aus, fehler, code = self.lauf("zeile", pfad, **kw)
        self.assertEqual((fehler, code), (hinweis, 0))
        self.assertEqual(aus.count("\n"), 1, aus)
        text = (aus + fehler).replace(HOST, "")
        for geheim in (self.basis, os.path.basename(self.basis), "/", "\\", getpass.getuser()):
            self.assertNotIn(geheim, text.replace("abc1234/", ""))
        return aus[:-1]

    def erwarte(self, text, traeger, modell, kit=None):
        kit = kit or "abc1234/" + self.hash[:7]
        muster = "Lauf: Basis {} · Kit {} · Host {} · Modell {} · Träger {} · Start ".format(
            self.sha, kit, HOST, modell, traeger)
        self.assertEqual(text[:len(muster)], muster)
        self.assertRegex(text[len(muster):], r"\A\d{4}-\d\d-\d\d \d\d:\d\d\Z")

    def test_drei_traeger(self):
        self.protokoll(antwort("modell-haupt"))
        self.protokoll(auftrag("Auftrag Worker c:\n- x"), antwort("modell-sub"), agent="agent-1")
        self.erwarte(self.zeile(self.starte("pane-a")), "interaktiv", "modell-haupt")
        self.erwarte(self.zeile(self.starte("worker-b")), "pane", "modell-haupt")
        self.erwarte(self.zeile(self.starte("worker-c", zweig=False)), "subagent", "modell-sub")

    def test_startzeit_ist_jetzt(self):
        vorher = time.strftime("%Y-%m-%d %H:%M")
        self.starte("pane-a")
        with open(self.daten("pane-a"), encoding="utf-8") as datei:
            self.assertIn(json.load(datei)["start"], (vorher, time.strftime("%Y-%m-%d %H:%M")))

    def test_subagent_am_auftragskopf(self):
        kopf = "Auftrag Worker c:"
        self.protokoll(antwort("modell-haupt"))
        self.protokoll(auftrag("Auftrag Worker c-zwei:"), antwort("falsch-slug"), agent="agent-2")
        self.protokoll(auftrag("Pruefe das Zitat"), auftrag(kopf), antwort("falsch-zitat"), agent="agent-3")
        pfad = self.starte("worker-c", zweig=False)
        ohne = "Hinweis: Modell unbekannt (Protokoll nicht gefunden)\n"
        self.erwarte(self.zeile(pfad, ohne), "subagent", "unbekannt")
        alt = self.protokoll(auftrag(kopf), antwort("alt"), agent="agent-4")
        os.utime(alt, (1, 1))
        self.protokoll({"type": "attachment"}, auftrag([{"type": "text", "text": kopf}]), antwort("richtig"),
                       agent="agent-5")
        self.erwarte(self.zeile(pfad), "subagent", "richtig")

    def test_modelle(self):
        self.protokoll(antwort("eins"), b"{kaputt", b"\xff\xfe", b"[]", b'{"type": "assistant"}', auftrag("x"),
                       {"type": "user", "message": {"model": "nutzer"}}, antwort("<synthetic>"), antwort("zwei"),
                       antwort("eins"), antwort(None), antwort("drei · vier\n"))
        self.erwarte(self.zeile(self.starte("pane-a")), "interaktiv", "eins, zwei, drei vier")

    def test_modell_unbekannt(self):
        pfad = self.starte("pane-a")
        for grund, kw in {"keine Session-Kennung": dict(sitzung=None), "Protokoll nicht gefunden": {}}.items():
            with self.subTest(grund=grund):
                self.erwarte(self.zeile(pfad, "Hinweis: Modell unbekannt ({})\n".format(grund), **kw),
                             "interaktiv", "unbekannt")
        self.erwarte(self.zeile(pfad, "Hinweis: Modell unbekannt (keine Session-Kennung)\n", sitzung="../*"),
                     "interaktiv", "unbekannt")
        self.protokoll(antwort("<synthetic>"))
        self.erwarte(self.zeile(pfad, "Hinweis: Modell unbekannt (kein Modell im Protokoll)\n"),
                     "interaktiv", "unbekannt")

    def test_protokoll_ohne_konfigurationsordner(self):
        self.protokoll(antwort("falsch"))
        self.protokoll(antwort("heim"), config=os.path.join(self.heim, ".claude"))
        self.erwarte(self.zeile(self.starte("pane-a"), config=False), "interaktiv", "heim")

    def test_kit_stand(self):
        self.protokoll(antwort("m"))
        self.skill(SKILL_TEXT.replace(b"\n", b"\r\n"))
        self.erwarte(self.zeile(self.starte("pane-crlf")), "interaktiv", "m")
        self.skill(SKILL_TEXT + b"geaendert\n")
        text = self.zeile(self.starte("pane-anders"))
        self.assertRegex(text, r" · Kit abc1234/[0-9a-f]{7} \(abweichend\) · ")
        self.assertNotIn(self.hash[:7], text)

    def test_kit_unbekannt(self):
        self.protokoll(antwort("m"))
        lock = os.path.join(self.heim, ".claude", "dtb-lock.json")
        skill = os.path.join(self.heim, ".claude", "skills", "dtb-worker", "SKILL.md")
        ohne_lock = "Hinweis: Kit unbekannt (Lock fehlt oder ist unlesbar)\n"
        pfad = self.platz("pane-a")

        def pruefe(hinweis):
            aus, fehler, code = self.lauf("start", pfad)
            self.assertEqual((aus[:8], fehler, code), ("LAUF-OK ", hinweis, 0))
            self.erwarte(self.zeile(pfad, "Hinweis: Kit unbekannt (beim Start nicht lesbar)\n"), "interaktiv", "m",
                         kit="unbekannt")

        for inhalt in (b"{kaputt", b"[]", b'{"sourceCommit": "abc1234", "artifacts": {}}', b"\xff"):
            with self.subTest(inhalt=inhalt):
                self.schreibe(lock, inhalt)
                pruefe(ohne_lock)
        self.lock(sourceCommit="C:\\Users\\x")
        pruefe(ohne_lock)
        os.remove(lock)
        pruefe(ohne_lock)
        self.lock()
        os.remove(skill)
        pruefe("Hinweis: Kit unbekannt (installierter Skill fehlt)\n")

    def test_ohne_brauchbare_startdaten(self):
        self.protokoll(antwort("m"))
        pfad = self.platz("pane-a")
        self.assertEqual(self.zeile(pfad), "Lauf: nicht erfasst (keine Startdaten)")
        self.assertEqual(self.lauf("start", pfad)[2], 0)
        with open(self.daten("pane-a"), encoding="utf-8") as datei:
            gut = json.load(datei)
        schlecht = [b"{kaputt", b"\xff", b"[]", b"null", b'"x"', b"{}"]
        for feld, wert in {"basis": "HEAD", "kit": "x", "host": "", "traeger": "chef", "start": "heute",
                           "basis ": None}.items():
            schlecht.append(json.dumps(dict(gut, **{feld.strip(): wert})).encode("utf-8"))
        for inhalt in schlecht:
            with self.subTest(inhalt=inhalt):
                self.schreibe(self.daten("pane-a"), inhalt)
                self.assertEqual(self.zeile(pfad), "Lauf: nicht erfasst (Startdaten unlesbar)")
        self.schreibe(self.daten("pane-a"), json.dumps(dict(gut, host="a · Modell x\nLauf: y")).encode("utf-8"))
        aus = self.lauf("zeile", pfad)[0]
        self.assertIn(" · Host a Modell x Lauf: y · Modell m · ", aus)
        self.assertEqual(aus.count("\n"), 1)

    def test_kein_arbeitsplatz(self):
        ohne = os.path.join(self.basis, "leer")
        os.makedirs(ohne)
        for pfad, grund in {
            self.haupt: "Haupt-Checkout statt Arbeitsplatz",
            ohne: "kein Git-Worktree",
            os.path.join(self.basis, "gibt-es-nicht"): "kein Git-Worktree",
        }.items():
            with self.subTest(grund=grund):
                self.assertEqual(self.lauf("start", pfad), ("LAUF-FEHLT " + grund + "\n", "", 1))
                self.assertEqual(self.zeile(pfad), "Lauf: nicht erfasst ({})".format(grund))
        self.assertFalse(os.path.exists(os.path.join(self.haupt, ".git", "dtb-lauf.json")))
        fremd = self.platz("fremd")
        self.assertEqual(self.lauf("start", fremd), ("LAUF-FEHLT kein Arbeitsplatz des Kits\n", "", 1))

    def test_zweiter_start(self):
        pfad = self.starte("worker-b")
        self.schreibe(self.daten("worker-b"), b"alt")
        self.assertEqual(self.lauf("start", pfad)[2], 0)
        with open(self.daten("worker-b"), encoding="utf-8") as datei:
            self.assertEqual(json.load(datei)["traeger"], "pane")

    def direkt(self, *args):
        """Im selben Prozess, damit sich Zeitgrenze und Werkzeuge ersetzen lassen."""
        with mock.patch.dict(os.environ), mock.patch("builtins.print") as druck:
            os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
            code = L.main(list(args))
        return [a.args[0] for a in druck.call_args_list], code

    def test_gescheiterter_start_laesst_nichts_altes_stehen(self):
        pfad = self.starte("worker-b")
        with mock.patch.object(L, "kit_stand", side_effect=RuntimeError("C:\\geheim")):
            self.assertEqual(self.direkt("start", "--worktree", pfad), (["LAUF-FEHLT unerwarteter Fehler"], 1))
        self.assertFalse(os.path.exists(self.daten("worker-b")))

    def test_basis_und_host_unbekannt(self):
        pfad = self.platz("pane-a")
        echt = L.git
        with mock.patch.object(L.socket, "gethostname", return_value=" \n"), mock.patch.object(
                L, "git", side_effect=lambda w, *a: None if "--short" in a else echt(w, *a)), mock.patch.object(
                L, "kit_stand", return_value="abc1234/1234567"):
            zeilen, code = self.direkt("start", "--worktree", pfad)
        self.assertEqual((zeilen[:2], zeilen[2][:8], code), (
            ["Hinweis: Basis unbekannt (kein Commit lesbar)", "Hinweis: Host unbekannt (Rechnername leer)"], "LAUF-OK ", 0))
        zeilen, code = self.direkt("zeile", "--worktree", pfad)
        self.assertEqual((zeilen[:3], code), ([
            "Hinweis: Basis unbekannt (beim Start nicht lesbar)", "Hinweis: Host unbekannt (beim Start nicht lesbar)",
            "Hinweis: Modell unbekannt (keine Session-Kennung)"], 0))
        self.assertTrue(zeilen[3].startswith("Lauf: Basis unbekannt · Kit abc1234/1234567 · Host unbekannt · "))

    def test_git_haengt(self):
        bin_ = os.path.join(self.basis, "bin")
        if WINDOWS:
            self.schreibe(os.path.join(bin_, "git.cmd"), b"@ping -n 8 127.0.0.1 >nul\r\n")
        else:
            self.schreibe(os.path.join(bin_, "git"), b"#!/bin/sh\n/bin/sleep 8\n")
            os.chmod(os.path.join(bin_, "git"), 0o755)
        system = os.path.join(os.environ.get("SystemRoot", ""), "System32")
        with mock.patch.object(L, "GIT_ZEIT_S", 1), mock.patch.dict(os.environ, PATH=bin_ + os.pathsep + system):
            anfang = time.monotonic()
            self.assertEqual(self.direkt("zeile", "--worktree", self.haupt),
                             (["Lauf: nicht erfasst (Git antwortet nicht)"], 0))
            self.assertLess(time.monotonic() - anfang, 5)
        with mock.patch.dict(os.environ, PATH=self.heim):
            self.assertEqual(self.direkt("start", "--worktree", self.haupt), (["LAUF-FEHLT Git nicht gefunden"], 1))


if __name__ == "__main__":
    unittest.main()
