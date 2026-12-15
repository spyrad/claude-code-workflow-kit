"""Selbsttest fuer skills/dtb-impl-review/zweit-pruefer.py.

Pi wird durch scripts/tests/fake_pi.py ersetzt (argv-Praefix [python, fake_pi.py]) — kein Netz,
kein Modell. Jeder Fall prueft die EXAKTE Ausgabe bzw. die exakte Menge (L144). Aufruf vom
Repo-Root:

    python -m unittest discover -s scripts/tests
"""

import sys

sys.dont_write_bytecode = True

import json
import os
import subprocess
import tempfile
import time
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
PROG = os.path.join(REPO, "skills", "dtb-impl-review", "zweit-pruefer.py")
FAKE = os.path.join(HIER, "fake_pi.py")
PI = json.dumps([sys.executable, FAKE])

CONFIG = """# Probe
plan_review:
  modelle:
    architekt: null

zweit_pruefer:          # Kommentar
  aktiv: {aktiv}
  modell: {modell}
  prompt_praefix: {praefix}
  zeitgrenze_s: {zeitgrenze}

lessons:
  schwelle_kb: 80
"""

LESSONS = """# Lektionen

| # | Datum | Context | Problem | Rule | Applies-to |
|---|-------|---------|---------|------|------------|
| 1 | 2026-01-01 | c | p | Regel impl | impl-review |
| 2 | 2026-01-01 | c | p | Regel alias | code-review, impl-plan |
| 3 | 2026-01-01 | c | p | Regel alle mit \\| Pipe | alle |
| 4 | 2026-01-01 | c | p | Regel plan | plan-review |
| 5 | 2026-01-01 | c | p | Regel fremd | worker |
"""


def lebt(pid):
    if os.name == "nt":
        aus = subprocess.run(["tasklist", "/FI", "PID eq {}".format(pid), "/NH"], capture_output=True)
        return (" {} ".format(pid)).encode() in aus.stdout
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.lokal = os.path.join(self.root, "lokal", "dtb-zweit-pruefer.json")
        self.protokoll = os.path.join(self.root, "protokoll.json")
        self.env = dict(os.environ)
        for k in list(self.env):
            if k.startswith("FAKE_PI_"):
                del self.env[k]
        self.env["FAKE_PI_PROTOKOLL"] = self.protokoll
        self.config(aktiv="true")
        self.schreibe("lessons.md", LESSONS)
        self.schreibe("plan.md", "# Plan\nSchritt 1.1: Zähler bauen\n")
        self.schreibe("spec.md", "# Spec\nZiel: zählen\n")

    def tearDown(self):
        self.tmp.cleanup()

    def schreibe(self, name, inhalt):
        pfad = os.path.join(self.root, name)
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8", newline="\n") as f:
            f.write(inhalt)
        return pfad

    def config(self, aktiv="true", modell="probe/probe-modell", praefix="null", zeitgrenze="30"):
        self.schreibe("workflow.config.yaml", CONFIG.format(
            aktiv=aktiv, modell=modell, praefix=praefix, zeitgrenze=zeitgrenze))

    def intern(self):
        os.makedirs(os.path.dirname(self.lokal), exist_ok=True)
        with open(self.lokal, "w", encoding="utf-8") as f:
            json.dump({"intern_anbieter": ["probe"]}, f)

    def lauf(self, *args, **env):
        e = dict(self.env)
        e.update(env)
        aus = subprocess.run(
            [sys.executable, "-I", "-B", PROG] + list(args) + ["--root", self.root, "--lokal", self.lokal,
                                                                 "--pi-befehl", PI],
            capture_output=True, env=e, timeout=120)
        return aus.returncode, aus.stdout.decode("utf-8").splitlines()

    def plan_lauf(self, **env):
        return self.lauf("plan", "--plan-datei", os.path.join(self.root, "plan.md"),
                         "--spec-datei", os.path.join(self.root, "spec.md"),
                         "--lessons-datei", os.path.join(self.root, "lessons.md"), **env)

    def protokoll_lesen(self):
        with open(self.protokoll, encoding="utf-8") as f:
            return json.load(f)


class Einstufung(Basis):
    def test_ohne_block_aus(self):
        self.schreibe("workflow.config.yaml", "lessons:\n  schwelle_kb: 80\n")
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 aus"]))
        self.assertEqual(self.plan_lauf(), (2, ["CODE 2 zweit_pruefer aus"]))

    def test_schalter_aus(self):
        self.config(aktiv="false")
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 aus"]))

    def test_aktiv_ohne_modell(self):
        self.config(modell="null")
        self.assertEqual(self.lauf("einstufung"), (2, ["CODE 2 zweit_pruefer.aktiv ohne modell"]))

    def test_modell_muster(self):
        self.config(modell='"$(rm -rf x)/y"')
        self.assertEqual(self.lauf("einstufung"), (2, ["CODE 2 zweit_pruefer.modell ungueltig"]))

    def test_intern(self):
        self.intern()
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 intern probe/probe-modell"]))

    def test_extern_offen_sperrt_aufruf(self):
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 extern-offen probe/probe-modell"]))
        self.assertEqual(self.plan_lauf(), (2, ["CODE 2 keine Freigabe fuer probe in diesem Projekt"]))
        self.assertFalse(os.path.exists(self.protokoll))

    def test_freigeben(self):
        self.assertEqual(self.lauf("einstufung", "--freigeben"),
                         (0, ["CODE 0 extern-freigegeben probe/probe-modell"]))
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 extern-freigegeben probe/probe-modell"]))
        with open(self.lokal, encoding="utf-8") as f:
            self.assertEqual(list(json.load(f)["freigaben"].values()), ["probe"])


class Plan(Basis):
    def setUp(self):
        super().setUp()
        self.intern()

    def test_befunde_exakt(self):
        text = "\n".join([
            "Hier meine Analyse:",
            "- EMPFEHLUNG | Schritt 1.1 | Zähler testen",
            "BEDENKEN | Schritt 1.1 | hoch | Endpunkt https://geheim.example.ch/v1 im Plan",
            "**EMPFEHLUNG | Schritt 1.1 | Zähler testen**",
            "BEDENKEN | Phase 2 | niedrig | " + "x" * 400,
            "BEFUND | a.py:1 | hoch | gehoert nicht in den Plan-Modus | weg",
        ])
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertRegex(zeilen[0], r"^CODE 0 3 Befunde · probe/probe-modell · \d+ s$")
        self.assertEqual(zeilen[1:], [
            "EMPFEHLUNG | Schritt 1.1 | Zähler testen",
            "BEDENKEN | Schritt 1.1 | hoch | Endpunkt [url] im Plan",
            "BEDENKEN | Phase 2 | niedrig | " + "x" * 299 + "…",
        ])

    def test_prompt_und_aufruf(self):
        self.config(praefix='"/no_think"')
        self.plan_lauf()
        p = self.protokoll_lesen()
        self.assertEqual(p["args"][:3], ["-p", "--mode", "json"])
        for flag in ("--no-tools", "--no-session", "--no-skills", "--no-extensions", "--no-context-files"):
            self.assertIn(flag, p["args"])
        self.assertEqual(p["args"][p["args"].index("--model") + 1], "probe/probe-modell")
        self.assertTrue(p["prompt"].startswith("/no_think\n"))
        self.assertIn("Ziel: zählen", p["prompt"])
        regeln = [z for z in p["prompt"].splitlines() if z.startswith("- Regel")]
        self.assertEqual(regeln, ["- Regel alle mit | Pipe", "- Regel plan"])
        self.assertFalse(os.path.exists(p["prompt_pfad"]))

    def test_wert_in_anfuehrungszeichen_mit_kommentar(self):
        # Impl-Review 2026-12-15 (F1): Kommentar hinter einem Wert in Anfuehrungszeichen
        self.config(modell='"probe/probe-modell"  # Pi-Modell', praefix='"/no_think"  # optionaler Vorsatz')
        code, _ = self.plan_lauf()
        self.assertEqual(code, 0)
        self.assertTrue(self.protokoll_lesen()["prompt"].startswith("/no_think\nDu bist"))

    def test_backticks_bleiben_ganz(self):
        # Probe 2026-12-15: ein schliessender Backtick am Zeilenende wurde abgeschnitten
        text = "\n".join([
            "BEDENKEN | Schritt 1.1 | mittel | Fix: `range(1, n + 1)`",
            "`EMPFEHLUNG | Schritt 1.2 | Grenze n = 0 testen`",
        ])
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], [
            "BEDENKEN | Schritt 1.1 | mittel | Fix: `range(1, n + 1)`",
            "EMPFEHLUNG | Schritt 1.2 | Grenze n = 0 testen",
        ])

    def test_keine_befunde(self):
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        self.assertEqual(len(zeilen), 1)
        self.assertRegex(zeilen[0], r"^CODE 0 0 Befunde · ")

    def test_10_nicht_startbar(self):
        code, zeilen = self.lauf("plan", "--plan-datei", "x", "--lessons-datei", "y")
        self.assertEqual(code, 2)  # Aufruffehler vor dem Start: Datei fehlt
        e = dict(self.env)
        aus = subprocess.run([sys.executable, "-I", "-B", PROG, "plan", "--root", self.root, "--lokal", self.lokal,
                              "--plan-datei", os.path.join(self.root, "plan.md"),
                              "--spec-datei", os.path.join(self.root, "spec.md"),
                              "--lessons-datei", os.path.join(self.root, "lessons.md"),
                              "--pi-befehl", json.dumps([os.path.join(self.root, "gibt-es-nicht")])],
                             capture_output=True, env=e, timeout=60)
        self.assertEqual(aus.stdout.decode("utf-8").splitlines(), ["CODE 10 Pi nicht startbar"])

    def test_10_zu_alt(self):
        self.assertEqual(self.plan_lauf(FAKE_PI_VERSION="1.9.3"), (10, ["CODE 10 Pi zu alt (1.9, noetig 1.10)"]))

    def test_11_nicht_angemeldet(self):
        self.assertEqual(self.plan_lauf(FAKE_PI_AUTH="1"),
                         (11, ["CODE 11 probe/probe-modell nicht bereit (not_ready)"]))

    def test_12_zu_gross(self):
        self.schreibe("plan.md", "y" * 5000)
        code, zeilen = self.plan_lauf(FAKE_PI_CONTEXT="2K")
        self.assertEqual(code, 12)
        self.assertRegex(zeilen[0], r"^CODE 12 Pruefgegenstand zu gross \(\d+ Bytes, Fenster 2000 Tokens\)$")
        self.assertFalse(os.path.exists(self.protokoll))

    def test_12_fenster_fehlt(self):
        self.assertEqual(self.plan_lauf(FAKE_PI_CONTEXT="fehlt"),
                         (12, ["CODE 12 Kontextfenster nicht ermittelbar"]))

    def test_13_zeitgrenze_beendet_baum(self):
        self.config(zeitgrenze="3")
        kind = os.path.join(self.root, "kind.pid")
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="schlaf", FAKE_PI_KIND=kind)
        self.assertEqual((code, zeilen), (13, ["CODE 13 Zeitgrenze 3 s erreicht"]))
        with open(kind) as f:
            pid = int(f.read())
        time.sleep(1)
        self.assertFalse(lebt(pid), "Kindprozess lebt nach der Zeitgrenze weiter")

    def test_14_ausgabe_limit(self):
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="length")
        self.assertEqual(code, 14)
        self.assertRegex(zeilen[0], r"^CODE 14 Ausgabe-Limit erreicht — Rohausgabe: .+\.jsonl$")
        self.assertTrue(os.path.exists(zeilen[0].split("Rohausgabe: ", 1)[1]))

    def test_15_unlesbar(self):
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="Alles prima, nichts zu sagen.")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 Antwort ohne lesbare Befundzeile — Rohausgabe: ")

    def test_15_exit_geschwaerzt(self):
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="leer")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 keine Antwort \(Exit 1\): boom bei \[url\] auf \[ip\] — Rohausgabe: ")
        self.assertNotIn("example.ch", zeilen[0])

    def test_16_modell_abweichung(self):
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="fremd")
        self.assertEqual(code, 16)
        self.assertRegex(zeilen[0], r"^CODE 16 Modell-Abweichung: geantwortet hat anderer/fremd-modell — Rohausgabe: ")


class Impl(Basis):
    def setUp(self):
        super().setUp()
        self.intern()
        g = ["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(["git", "init", "-q", self.root], check=True)
        self.schreibe("src/zaehler.py", "def zaehle(n):\n    return list(range(n))\n")
        subprocess.run(g + ["add", "-A"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "basis"], check=True)
        self.schreibe("src/zaehler.py", "def zaehle(n):\n    return list(range(n + 1))  # Zähler\n")
        self.schreibe(".env", "GEHEIM=streng\n")
        self.schreibe("conf/schluessel.key", "KEYMATERIAL\n")
        self.schreibe("dtb-project/project-workflows/features/x/plan.md", "- [x] 1.1 ARTEFAKTZEILE\n")
        subprocess.run(g + ["add", "-A", "-f"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "aenderung"], check=True)
        self.sha = subprocess.run(["git", "-C", self.root, "rev-parse", "--short", "HEAD"],
                                  capture_output=True, text=True, check=True).stdout.strip()

    def impl_lauf(self, *sha, **env):
        args = ["impl", "--plan-datei", os.path.join(self.root, "plan.md"),
                "--lessons-datei", os.path.join(self.root, "lessons.md")]
        for s in sha:
            args += ["--sha", s]
        return self.lauf(*args, **env)

    def test_diff_ausschluesse_und_lektionen(self):
        text = "BEFUND | src/zaehler.py:2 | hoch | range(n + 1) zaehlt einen zu viel | range(n)"
        code, zeilen = self.impl_lauf(self.sha, FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], [text])
        prompt = self.protokoll_lesen()["prompt"]
        self.assertIn("range(n + 1))  # Zähler", prompt)
        for verboten in ("GEHEIM=streng", "KEYMATERIAL", "ARTEFAKTZEILE"):
            self.assertNotIn(verboten, prompt)
        regeln = [z for z in prompt.splitlines() if z.startswith("- Regel")]
        self.assertEqual(regeln, ["- Regel impl", "- Regel alias", "- Regel alle mit | Pipe"])

    def test_plan_nur_schritte_der_phase(self):
        # Probe 2026-12-15: der ganze Plan sprengte das Fenster — nur die Schritte der Phasen mit SHA
        self.schreibe("plan.md", "\n".join([
            "# Plan", "## Phase 1: Eins", "### Ziel", "ZIELTEXT", "### Schritte", "SCHRITT-EINS",
            "### Checkpoint-Kriterien", "KRITERIUM", "## Phase 2: Zwei", "### Schritte", "SCHRITT-ZWEI",
            "## Progress", "- [x] 1.1 Eins — `{}`".format(self.sha), "- [ ] 2.1 Zwei",
            "## Probe-Belege", "BELEGTEXT", ""]))
        code, _ = self.impl_lauf(self.sha, FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        prompt = self.protokoll_lesen()["prompt"]
        plan = prompt.split("== PLAN ==\n", 1)[1].split("\n== LEKTIONEN", 1)[0]
        self.assertEqual(plan, "Phase 1:\nSCHRITT-EINS")

    def test_plan_ohne_gliederung_ganz(self):
        code, _ = self.impl_lauf(self.sha, FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        self.assertIn("== PLAN ==\n# Plan\nSchritt 1.1: Zähler bauen\n", self.protokoll_lesen()["prompt"])

    def test_repo_praefix(self):
        code, _ = self.impl_lauf(".@" + self.sha)
        self.assertEqual(code, 0)

    def test_sha_ungueltig(self):
        self.assertEqual(self.impl_lauf("nicht;sha"), (2, ["CODE 2 SHA ungueltig: nicht;sha"]))

    def test_ohne_sha(self):
        self.assertEqual(self.impl_lauf(), (2, ["CODE 2 Aufruffehler: mindestens ein --sha noetig"]))


if __name__ == "__main__":
    unittest.main()
