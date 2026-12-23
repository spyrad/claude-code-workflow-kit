"""Selbsttest fuer skills/dtb-kit-sync/git-sperren.py.

Soll-Seite ist der echte Seed (settings.json im Repo-Root), Projekt und HOME sind Wegwerf-Ordner.
Jeder Fall prueft die EXAKTE Ausgabe (L144) und dass kein Ordner veraendert wurde. Aufruf vom
Repo-Root:

    python -m unittest discover -s scripts/tests
"""

import sys

sys.dont_write_bytecode = True

import copy
import json
import os
import subprocess
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
PROG = os.path.join(REPO, "skills", "dtb-kit-sync", "git-sperren.py")
SEED = os.path.join(REPO, "settings.json")

VOLL = "GIT-SPERREN=VOLLSTAENDIG\n"
PUSH = "Bash(git push *)"
RESET = "Bash(git reset *--hard*)"


def abbild(wurzel):
    """Jeder Pfad unter wurzel mit Inhalt und mtime."""
    stand = {}
    for ordner, _, dateien in os.walk(wurzel):
        stand[ordner] = None
        for name in dateien:
            pfad = os.path.join(ordner, name)
            with open(pfad, "rb") as datei:
                stand[pfad] = (datei.read(), os.stat(pfad).st_mtime_ns)
    return stand


class GitSperren(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.projekt = os.path.join(self.tmp.name, "mein projekt")
        self.home = os.path.join(self.tmp.name, "home")
        os.makedirs(self.projekt)
        os.makedirs(self.home)
        with open(SEED, encoding="utf-8") as datei:
            self.seed = json.load(datei)
        rechte = self.seed["permissions"]
        self.git = {liste: sorted(r for r in rechte[liste] if "(git " in r) for liste in ("deny", "ask")}
        self.alle = ["{}={}".format(liste, r) for liste in ("deny", "ask") for r in self.git[liste]]

    def fehlen(self, *zeilen):
        kopf = ["GIT-SPERREN=FEHLEN", "fehlend={}".format(len(zeilen)), "gesamt={}".format(len(self.alle))]
        return "\n".join(kopf + list(zeilen)) + "\n"

    def schreibe(self, ordner, inhalt, name="settings.json"):
        ziel = os.path.join(ordner, ".claude")
        os.makedirs(ziel, exist_ok=True)
        pfad = os.path.join(ziel, name)
        with open(pfad, "w", encoding="utf-8", newline="\n") as datei:
            datei.write(inhalt if isinstance(inhalt, str) else json.dumps(inhalt))
        return pfad

    def pruefe(self, erwartet, code=0, soll=SEED):
        vorher = abbild(self.tmp.name)
        lauf = subprocess.run(
            [sys.executable, "-I", PROG, "--soll", soll, "--projekt", self.projekt, "--home", self.home],
            capture_output=True,
        )
        self.assertEqual(lauf.stderr.decode("utf-8"), "")
        self.assertEqual(lauf.stdout.decode("utf-8"), erwartet)
        self.assertEqual(lauf.returncode, code)
        self.assertEqual(abbild(self.tmp.name), vorher)

    def geaendert(self, aendern):
        daten = copy.deepcopy(self.seed)
        aendern(daten["permissions"])
        return daten

    def test_seed_hat_beide_werkzeuge_gleich(self):
        self.assertGreaterEqual(len(self.alle), 34)
        for liste, regeln in self.git.items():
            muster = {
                werkzeug: [r[len(werkzeug):] for r in regeln if r.startswith(werkzeug + "(")]
                for werkzeug in ("Bash", "PowerShell")
            }
            self.assertEqual(muster["Bash"], muster["PowerShell"], liste)
            self.assertEqual(len(muster["Bash"]) + len(muster["PowerShell"]), len(regeln), liste)

    def test_ohne_settings_fehlt_alles(self):
        self.pruefe(self.fehlen(*self.alle))

    def test_seed_im_projekt(self):
        self.schreibe(self.projekt, self.seed)
        self.pruefe(VOLL)

    def test_seed_nur_im_home(self):
        self.schreibe(self.home, self.seed)
        self.pruefe(VOLL)

    def test_regeln_auf_projekt_und_home_verteilt(self):
        rechte = self.seed["permissions"]
        self.schreibe(self.projekt, {"permissions": {"deny": rechte["deny"]}})
        self.schreibe(self.home, {"permissions": {"ask": rechte["ask"]}})
        self.pruefe(VOLL)

    def test_eine_sperre_entfernt(self):
        self.schreibe(self.projekt, self.geaendert(lambda r: r["deny"].remove(RESET)))
        self.pruefe(self.fehlen("deny=" + RESET))

    def test_push_nur_in_allow_zaehlt_nicht(self):
        def aendern(rechte):
            rechte["ask"].remove(PUSH)
            rechte["allow"].append(PUSH)

        self.schreibe(self.projekt, self.geaendert(aendern))
        self.pruefe(self.fehlen("ask=" + PUSH))

    def test_push_in_deny_ist_strenger(self):
        def aendern(rechte):
            rechte["ask"].remove(PUSH)
            rechte["deny"].append(PUSH)

        self.schreibe(self.projekt, self.geaendert(aendern))
        self.pruefe(VOLL)

    def test_sperre_nur_in_ask_zaehlt_nicht(self):
        def aendern(rechte):
            rechte["deny"].remove(RESET)
            rechte["ask"].append(RESET)

        self.schreibe(self.projekt, self.geaendert(aendern))
        self.pruefe(self.fehlen("deny=" + RESET))

    def test_doppelpunkt_schreibweise(self):
        def aendern(rechte):
            rechte["ask"][rechte["ask"].index(PUSH)] = "Bash(git push:*)"

        self.schreibe(self.projekt, self.geaendert(aendern))
        self.pruefe(VOLL)

    def test_settings_local_zaehlt_nicht(self):
        self.schreibe(self.projekt, self.seed, name="settings.local.json")
        self.pruefe(self.fehlen(*self.alle))

    def test_bom_ist_kein_fehler(self):
        self.schreibe(self.projekt, "\ufeff" + json.dumps(self.seed))
        self.pruefe(VOLL)

    def test_leere_sollliste(self):
        soll = self.schreibe(self.tmp.name, {"permissions": {"deny": ["Read(./.env)"]}})
        self.pruefe("WERKZEUG-FEHLSCHLAG: Kit-Seite ohne Git-Regeln ({})\n".format(soll), 1, soll)

    def test_kit_seite_fehlt(self):
        soll = os.path.join(self.tmp.name, "fehlt.json")
        self.pruefe("WERKZEUG-FEHLSCHLAG: Kit-Seite fehlt ({})\n".format(soll), 1, soll)

    def test_ungueltiges_json(self):
        pfad = self.schreibe(self.home, "{ kaputt")
        self.pruefe("WERKZEUG-FEHLSCHLAG: ungueltiges JSON ({})\n".format(pfad), 1)

    def test_unerwarteter_aufbau(self):
        pfad = self.schreibe(self.projekt, {"permissions": {"deny": "Bash(git push *)"}})
        self.pruefe("WERKZEUG-FEHLSCHLAG: unerwarteter Aufbau ({}, deny)\n".format(pfad), 1)


if __name__ == "__main__":
    unittest.main()
