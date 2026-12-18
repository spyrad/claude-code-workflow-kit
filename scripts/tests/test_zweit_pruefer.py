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
| 6 | 2026-01-01 | c | p mit | Pipe | Regel sieben Zellen | alle |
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
        self.temp = os.path.join(self.root, "temp")  # Rohausgaben verschwinden mit dem Testordner
        os.mkdir(self.temp)
        self.env.update(TEMP=self.temp, TMP=self.temp, TMPDIR=self.temp)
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

    def lauf(self, *args, pi=PI, cwd=None, **env):
        e = dict(self.env)
        e.update(env)
        befehl = [sys.executable, "-I", "-B", PROG] + list(args) + ["--root", self.root, "--lokal", self.lokal]
        if pi is not None:
            befehl += ["--pi-befehl", pi]
        aus = subprocess.run(befehl, capture_output=True, env=e, cwd=cwd, timeout=120)
        return aus.returncode, aus.stdout.decode("utf-8").splitlines()

    def plan_lauf(self, pi=PI, cwd=None, **env):
        return self.lauf("plan", "--plan-datei", os.path.join(self.root, "plan.md"),
                         "--spec-datei", os.path.join(self.root, "spec.md"),
                         "--lessons-datei", os.path.join(self.root, "lessons.md"), pi=pi, cwd=cwd, **env)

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
        self.assertEqual(self.lauf("einstufung", "--freigeben", "probe"),
                         (0, ["CODE 0 extern-freigegeben probe/probe-modell"]))
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 extern-freigegeben probe/probe-modell"]))
        with open(self.lokal, encoding="utf-8") as f:
            self.assertEqual(list(json.load(f)["freigaben"].values()), ["probe"])

    def test_freigabe_gilt_nur_fuer_dieses_projekt(self):
        # Probe 4.1 (2026-12-16): Git < 2.31 gibt --path-format als Text zurueck, der Schluessel
        # war dadurch in jedem Projekt gleich
        def git(*args):
            subprocess.run(["git"] + list(args), check=True, capture_output=True)

        projekte = [os.path.join(self.root, n) for n in ("a", "b")]
        for p in projekte:
            git("init", "-q", p)
            git("-C", p, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                "commit", "-q", "--allow-empty", "-m", "x")
        git("-C", projekte[0], "worktree", "add", "-q", os.path.join(self.root, "a-wt"))
        config = os.path.join(self.root, "workflow.config.yaml")

        def stand(root, *args):
            aus = subprocess.run(
                [sys.executable, "-I", PROG, "einstufung", "--root", root, "--config", config,
                 "--lokal", self.lokal] + list(args), capture_output=True, text=True, env=self.env)
            return aus.stdout.split()[2]

        self.assertEqual(stand(projekte[0], "--freigeben", "probe"), "extern-freigegeben")
        with open(self.lokal, encoding="utf-8") as f:
            schluessel = list(json.load(f)["freigaben"])
        self.assertEqual(schluessel, [os.path.normcase(os.path.realpath(os.path.join(projekte[0], ".git")))])
        os.mkdir(os.path.join(projekte[0], "unter"))
        self.assertEqual(stand(projekte[0]), "extern-freigegeben")
        self.assertEqual(stand(os.path.join(projekte[0], "unter")), "extern-freigegeben")
        self.assertEqual(stand(os.path.join(self.root, "a-wt")), "extern-freigegeben")
        self.assertEqual(stand(projekte[1]), "extern-offen")

    def test_freigabe_nur_fuer_gezeigten_anbieter(self):
        # End-Review 2026-12-16 (F6): das Ja galt dem Anbieter, der beim zweiten Aufruf in der Config stand
        self.assertEqual(self.lauf("einstufung", "--freigeben", "anderer"),
                         (2, ["CODE 2 Freigabe passt nicht: gezeigt anderer, Config nennt probe"]))
        self.assertFalse(os.path.exists(self.lokal))

    def test_explizite_config_fehlt(self):
        # Impl-Review 2026-12-15 (F18): nur der Standardpfad darf fehlen
        self.assertEqual(self.lauf("einstufung", "--config", os.path.join(self.root, "gibt-es-nicht.yaml")),
                         (2, ["CODE 2 Config nicht lesbar: gibt-es-nicht.yaml"]))

    def test_standard_config_fehlt_aus(self):
        os.remove(os.path.join(self.root, "workflow.config.yaml"))
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 aus"]))

    def test_lokale_datei_mit_bom(self):
        # End-Review 2026-12-16 (U1): PowerShell 5.1 schreibt UTF-8 mit BOM
        os.makedirs(os.path.dirname(self.lokal), exist_ok=True)
        with open(self.lokal, "w", encoding="utf-8-sig") as f:
            json.dump({"intern_anbieter": ["probe"]}, f)
        self.assertEqual(self.lauf("einstufung"), (0, ["CODE 0 intern probe/probe-modell"]))

    def test_lokale_datei_kaputt_wird_gemeldet(self):
        # End-Review 2026-12-16 (U1): galt still als leer → interner Anbieter als extern gemeldet
        for inhalt in ('{"intern_anbieter": ["probe",', '["probe"]'):
            self.schreibe("lokal/dtb-zweit-pruefer.json", inhalt)
            self.assertEqual(self.lauf("einstufung"), (2, ["CODE 2 lokale Einstufungsdatei unlesbar"]))

    def test_leerer_wert_mit_kommentar(self):
        # End-Review 2026-12-16 (K10)
        self.config(modell="  # noch offen")
        self.assertEqual(self.lauf("einstufung"), (2, ["CODE 2 zweit_pruefer.aktiv ohne modell"]))

    def test_freigeben_kaputte_datei_bleibt(self):
        # Impl-Review 2026-12-15 (F8): kaputte lokale Datei wird nicht ueberschrieben
        os.makedirs(os.path.dirname(self.lokal), exist_ok=True)
        with open(self.lokal, "w", encoding="utf-8") as f:
            f.write('{"intern_anbieter": ["probe",')
        self.assertEqual(self.lauf("einstufung", "--freigeben", "probe"),
                         (2, ["CODE 2 lokale Einstufungsdatei unlesbar"]))
        with open(self.lokal, encoding="utf-8") as f:
            self.assertEqual(f.read(), '{"intern_anbieter": ["probe",')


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
        self.assertRegex(zeilen[0], r"^CODE 0 3 Befunde · probe/probe-modell · \d+ s · 1 unlesbar$")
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
        self.assertEqual(regeln, ["- Regel alle mit | Pipe", "- Regel plan", "- Regel sieben Zellen"])
        self.assertFalse(os.path.exists(p["prompt_pfad"]))

    def test_pi_laeuft_ausserhalb_des_projekts(self):
        # End-Review 2026-12-16 (F3): Pi startete im geprueften Repo (Projektpfad im System-Prompt,
        # .pi/SYSTEM.md aus dem Repo in vertrauten Projekten)
        orte = os.path.join(self.root, "orte.txt")
        code, _ = self.plan_lauf(FAKE_PI_ORTE=orte)
        self.assertEqual(code, 0)
        with open(orte, encoding="utf-8") as f:
            gesehen = [os.path.realpath(z) for z in f.read().splitlines()]
        self.assertEqual(len(gesehen), 4)  # --version, auth check, --list-models, -p
        self.assertEqual(len(set(gesehen)), 1)
        p = self.protokoll_lesen()
        self.assertEqual(gesehen[0], os.path.realpath(os.path.dirname(p["prompt_pfad"])))
        self.assertEqual(os.path.dirname(gesehen[0]), os.path.realpath(self.temp))
        self.assertFalse(os.path.exists(gesehen[0]))
        self.assertIn("--no-approve", p["args"])

    def test_geheimnis_im_inhalt_stoppt(self):
        # End-Review 2026-12-16 (F1): auch Plan, Spec und Lektionen werden geprueft
        self.schreibe("spec.md", "Ziel\n" + "gh" + "p_" + "a" * 36 + "\n")
        self.assertEqual(self.plan_lauf(),
                         (2, ["CODE 2 moegliches Geheimnis im Pruefgegenstand: GitHub-Token (Abschnitt SPEC)"]))
        self.assertFalse(os.path.exists(self.protokoll))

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
            "`EMPFEHLUNG` | Schritt 1.3 | `range(n)` pruefen`",
        ])
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], [
            "BEDENKEN | Schritt 1.1 | mittel | Fix: `range(1, n + 1)`",
            "EMPFEHLUNG | Schritt 1.2 | Grenze n = 0 testen",
            "EMPFEHLUNG | Schritt 1.3 | `range(n)` pruefen",
        ])

    def test_feldzahl_je_art(self):
        # Impl-Review 2026-12-15 (F7): ein `|` im letzten Feld bleibt drin, zu kurze Zeilen fallen weg
        text = "\n".join([
            "EMPFEHLUNG | Schritt 1.1 | a | b",
            "BEDENKEN | Schritt 1.1 | hoch",
            "EMPFEHLUNG | Schritt 1.2 |",
        ])
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], ["EMPFEHLUNG | Schritt 1.1 | a | b"])

    def test_andere_zeilenformen_und_unlesbare(self):
        # End-Review 2026-12-16 (F8): nummerierte und Tabellen-Zeilen fielen ohne Meldung weg
        text = "\n".join([
            "1. EMPFEHLUNG | Schritt 1.1 | a",
            "2) **EMPFEHLUNG** | Schritt 1.2 | b",
            "| EMPFEHLUNG | Schritt 1.3 | c |",
            "| --- | --- | --- |",
            "BEDENKEN | Schritt 1.4 | hoch",
            "Meine Empfehlung ist, alles so zu lassen.",
        ])
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertRegex(zeilen[0], r"^CODE 0 3 Befunde · probe/probe-modell · \d+ s · 1 unlesbar$")
        self.assertEqual(zeilen[1:], ["EMPFEHLUNG | Schritt 1.1 | a", "EMPFEHLUNG | Schritt 1.2 | b",
                                      "EMPFEHLUNG | Schritt 1.3 | c"])
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="KEINE BEFUNDE\nBEDENKEN | Schritt 1.4 | hoch")
        self.assertEqual((code, len(zeilen)), (0, 1))
        self.assertRegex(zeilen[0], r"^CODE 0 0 Befunde · .* · 1 unlesbar$")

    def test_tabelle_mit_kopfzeile_ist_kein_befund(self):
        # Folgelauf 2026-12-16 (F5): die Kopfzeile zaehlte als Befund, die echten Zeilen fielen weg
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="\n".join([
            "| BEDENKEN | Abschnitt | Schwere | Bedenken |", "| --- | --- | --- | --- |",
            "| Schritt 1.1 | hoch | echt |"]))
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 Antwort ohne lesbare Befundzeile — ")

    def test_schwere_und_verworfene_zeilen(self):
        # Folgelauf 2026-12-16 (F5): jede Zeile mit Artwort wird uebernommen oder gezaehlt
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="\n".join([
            "BEDENKEN | Schritt 1.1 | **Hoch** | a", "BEDENKEN | Schritt 1.2 | schlimm | b",
            "BEDENKEN 3 | Schritt 1.3 | hoch | c", "Bedenken: keine weiteren."]))
        self.assertEqual(code, 0)
        self.assertRegex(zeilen[0], r"^CODE 0 1 Befunde · .* · 2 unlesbar$")
        self.assertEqual(zeilen[1:], ["BEDENKEN | Schritt 1.1 | hoch | a"])

    def test_geheimnis_in_meldung_geschwaerzt(self):
        # Folgelauf 2026-12-16 (F9)
        code, zeilen = self.plan_lauf(FAKE_PI_AUTH="1", FAKE_PI_AUTH_TEXT="ungueltig: " + "sk-" + "ant-" + "c" * 24)
        self.assertEqual((code, zeilen), (11, ["CODE 11 probe/probe-modell nicht bereit (ungueltig: [geheim])"]))

    def test_kurzer_benutzerordner_nur_als_ganzer_pfad(self):
        # Folgelauf 2026-12-16 (U2): HOME=/root machte aus src/root/a.py ein src~/a.py
        code, zeilen = self.plan_lauf(HOME="/root", USERPROFILE="/root",
                                      FAKE_PI_TEXT="BEDENKEN | src/root/a.py:3 | hoch | liest /root/x und (/root)")
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], ["BEDENKEN | src/root/a.py:3 | hoch | liest ~/x und (~)"])

    def test_benutzerordner_wird_ersetzt(self):
        # End-Review 2026-12-16 (K4): Kurzgruende landen in der versionierten review.md
        heim = os.path.expanduser("~")
        code, zeilen = self.plan_lauf(FAKE_PI_AUTH="1", FAKE_PI_AUTH_TEXT="fehlt: " + os.path.join(heim, "x", "auth"))
        self.assertEqual((code, zeilen), (11, ["CODE 11 probe/probe-modell nicht bereit (fehlt: {})".format(
            os.path.join("~", "x", "auth"))]))

    def test_nur_zu_kurze_zeilen_unlesbar(self):
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="BEDENKEN | Schritt 1.1 | hoch")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 Antwort ohne lesbare Befundzeile — ")

    def test_interner_fehler_mit_code_zeile(self):
        # Impl-Review 2026-12-15 (F5): unerwartete Ausnahme → CODE 15 statt Traceback
        with open(os.path.join(self.root, "lessons.md"), "wb") as f:
            f.write(b"| 1 | x | y | z | Regel \xff | alle |\n")
        self.assertEqual(self.plan_lauf(), (15, ["CODE 15 interner Fehler: UnicodeDecodeError"]))

    def test_pi_nicht_aus_arbeitsverzeichnis(self):
        # Impl-Review 2026-12-15 (F2): ein pi im geprueften Repo zaehlt nicht
        for name in ("pi", "pi.cmd", "pi.bat", "pi.exe"):
            pfad = self.schreibe(name, "@echo off\necho 1.10.0\n")
            os.chmod(pfad, 0o755)
        self.assertEqual(self.plan_lauf(pi=None, cwd=self.root, PATH=os.path.dirname(sys.executable)),
                         (10, ["CODE 10 Pi nicht gefunden"]))

    def test_keine_befunde(self):
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        self.assertEqual(len(zeilen), 1)
        self.assertRegex(zeilen[0], r"^CODE 0 0 Befunde · ")

    def test_10_nicht_startbar(self):
        self.assertEqual(self.plan_lauf(pi=json.dumps([os.path.join(self.root, "gibt-es-nicht")])),
                         (10, ["CODE 10 Pi nicht startbar"]))

    def test_2_plan_datei_fehlt(self):
        self.assertEqual(self.lauf("plan", "--plan-datei", os.path.join(self.root, "fehlt.md"),
                                   "--spec-datei", os.path.join(self.root, "spec.md"),
                                   "--lessons-datei", os.path.join(self.root, "lessons.md")),
                         (2, ["CODE 2 Datei nicht lesbar: fehlt.md"]))

    def test_10_zu_alt(self):
        self.assertEqual(self.plan_lauf(FAKE_PI_VERSION="1.9.3"), (10, ["CODE 10 Pi zu alt (1.9, noetig 1.10)"]))

    def test_11_nicht_angemeldet(self):
        self.assertEqual(self.plan_lauf(FAKE_PI_AUTH="1"),
                         (11, ["CODE 11 probe/probe-modell nicht bereit (not_ready)"]))

    def test_11_grund_einzeilig_geschwaerzt(self):
        # Impl-Review 2026-12-15 (F9)
        code, zeilen = self.plan_lauf(FAKE_PI_AUTH="1", FAKE_PI_AUTH_TEXT="not_ready\nsiehe https://login.example.ch/x")
        self.assertEqual((code, zeilen),
                         (11, ["CODE 11 probe/probe-modell nicht bereit (not_ready siehe [url])"]))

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

    @unittest.skipUnless(os.name == "nt", "taskkill gibt es nur unter Windows")
    def test_13_taskkill_nicht_aus_arbeitsverzeichnis(self):
        # End-Review 2026-12-16 (F5): CreateProcess sucht im aktuellen Verzeichnis vor System32
        # die Variable schaltet diese Suche ab und ist in manchen Umgebungen gesetzt (z.B. Claude Code)
        for k in list(self.env):
            if k.lower() == "nodefaultcurrentdirectoryinexepath":
                del self.env[k]
        self.schreibe("taskkill.exe", "kein Programm")
        self.config(zeitgrenze="3")
        kind = os.path.join(self.root, "kind.pid")
        code, _ = self.plan_lauf(FAKE_PI_MODUS="schlaf", FAKE_PI_KIND=kind, cwd=self.root)
        self.assertEqual(code, 13)
        with open(kind) as f:
            pid = int(f.read())
        time.sleep(1)
        try:
            self.assertFalse(lebt(pid), "Kindprozess lebt: taskkill kam aus dem Arbeitsverzeichnis")
        finally:
            if lebt(pid):
                subprocess.run([os.path.join(os.environ["SystemRoot"], "System32", "taskkill.exe"),
                                "/F", "/PID", str(pid)], capture_output=True)

    def test_15_fehlergrund(self):
        # End-Review 2026-12-16 (U5)
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="fehler")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 Abbruchgrund error: 429 von \[url\] zu viele Anfragen — ")

    def test_14_ausgabe_limit(self):
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="length")
        self.assertEqual(code, 14)
        # End-Review 2026-12-16 (K4): nur der Dateiname — der Temp-Pfad traegt den Benutzernamen
        self.assertRegex(zeilen[0], r"^CODE 14 Ausgabe-Limit erreicht — Rohausgabe im Temp-Ordner: [^/\\]+\.jsonl$")
        self.assertTrue(os.path.exists(os.path.join(self.temp, zeilen[0].rsplit(": ", 1)[1])))

    def test_alte_reste_werden_entfernt(self):
        # End-Review 2026-12-16 (K11): nur eigene Reste, nur aelter als 7 Tage
        alt, jung = time.time() - 8 * 86400, time.time() - 6 * 86400
        for name, zeit in (("dtb-zweit-pruefer-roh-alt.jsonl", alt), ("dtb-zweit-pruefer-roh-jung.jsonl", jung),
                           ("fremd-alt.jsonl", alt)):
            os.utime(self.schreibe("temp/" + name, "x"), (zeit, zeit))
        self.schreibe("temp/dtb-zweit-pruefer-rest/prompt.md", "x")
        os.utime(os.path.join(self.temp, "dtb-zweit-pruefer-rest"), (alt, alt))
        # Folgelauf 2026-12-16 (F6): auch nach einem Lauf ohne Ausfall
        self.assertEqual(self.plan_lauf()[0], 0)
        self.assertEqual(sorted(os.listdir(self.temp)), ["dtb-zweit-pruefer-roh-jung.jsonl", "fremd-alt.jsonl"])

    def test_15_unlesbar(self):
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT="Alles prima, nichts zu sagen.")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 Antwort ohne lesbare Befundzeile — Rohausgabe im Temp-Ordner: ")

    def test_15_exit_geschwaerzt(self):
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="leer")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 keine Antwort \(Exit 1\): boom bei \[url\] auf \[ip\] — Rohausgabe im Temp-Ordner: ")
        self.assertNotIn("example.ch", zeilen[0])

    def test_15_exit_trotz_antwort(self):
        # Impl-Review 2026-12-15 (F3): Werkzeug-Exit != 0 trotz lesbarer Antwort
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="ok-exit1")
        self.assertEqual(code, 15)
        self.assertRegex(zeilen[0], r"^CODE 15 Werkzeug-Exit 1: Absturz nach der Antwort — Rohausgabe im Temp-Ordner: ")

    def test_16_vor_14(self):
        # Impl-Review 2026-12-15 (F17): fremdes Modell im Ausgabe-Limit ist eine Modell-Abweichung
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="fremd-length")
        self.assertEqual(code, 16)
        self.assertRegex(zeilen[0], r"^CODE 16 Modell-Abweichung: geantwortet hat anderer/fremd-modell — ")

    def test_schwaerzen_laesst_dateinamen(self):
        # Impl-Review 2026-12-15 (F16): Dateinamen mit Host-Endung bleiben verortbar
        text = "BEDENKEN | settings.local.json:3 | mittel | ruft intern.example.ch. und api.example.com:8443 auf"
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], ["BEDENKEN | settings.local.json:3 | mittel | ruft [host]. und [host] auf"])

    def test_schwaerzen_laesst_aufrufe(self):
        # End-Review 2026-12-16 (U6): Code-Bezeichner mit Host-Endung
        text = "BEDENKEN | a.py:3 | mittel | threading.local() fehlt, Ziel db.intern.local"
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], ["BEDENKEN | a.py:3 | mittel | threading.local() fehlt, Ziel [host]"])

    def test_schwaerzen_host_vor_klammer(self):
        # Nachtrag 2026-12-18: nur .local/.internal vor "(" gelten als Aufruf
        text = "BEDENKEN | a.py:3 | mittel | db.example.ch(443) und os.internal() pruefen"
        code, zeilen = self.plan_lauf(FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], ["BEDENKEN | a.py:3 | mittel | [host](443) und os.internal() pruefen"])

    def test_16_modell_abweichung(self):
        code, zeilen = self.plan_lauf(FAKE_PI_MODUS="fremd")
        self.assertEqual(code, 16)
        self.assertRegex(zeilen[0], r"^CODE 16 Modell-Abweichung: geantwortet hat anderer/fremd-modell — Rohausgabe im Temp-Ordner: ")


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

    def commit(self, root, betreff):
        g = ["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(g + ["add", "-A", "-f"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-q", "-m", betreff], check=True, capture_output=True)
        return subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()

    def test_geheimnis_in_geloeschter_zeile_stoppt(self):
        # End-Review 2026-12-16 (F1): der Diff traegt auch entfernte Zeilen
        self.schreibe("src/client.py", 'KEY = "' + "sk-" + "ant-" + "b" * 24 + '"\n')
        self.commit(self.root, "fest")
        self.schreibe("src/client.py", 'KEY = os.environ["KEY"]\n')
        sha = self.commit(self.root, "entfernt")
        self.assertEqual(self.impl_lauf(sha),
                         (2, ["CODE 2 moegliches Geheimnis im Pruefgegenstand: Anthropic-Schluessel (Abschnitt DIFF)"]))
        self.assertFalse(os.path.exists(self.protokoll))

    def test_diff_ohne_textconv(self):
        # End-Review 2026-12-16 (F2): textconv (z.B. git-crypt) lieferte Klartext
        subprocess.run(["git", "-C", self.root, "config", "diff.geheim.textconv",
                        "sed s/CHIFFRE/KLARTEXT/"], check=True)
        subprocess.run(["git", "-C", self.root, "config", "color.ui", "always"], check=True)
        self.schreibe(".gitattributes", "*.enc.yaml diff=geheim\n")
        self.schreibe("prod.enc.yaml", "CHIFFRE 1\n")
        code, _ = self.impl_lauf(self.commit(self.root, "enc"), FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        prompt = self.protokoll_lesen()["prompt"]
        self.assertIn("\n+CHIFFRE 1\n", prompt)
        self.assertNotIn("KLARTEXT", prompt)
        self.assertNotIn("\x1b[", prompt)

    def test_freigabe_je_repo(self):
        # End-Review 2026-12-16 (K2): die Freigabe fuer --root deckte auch andere Repos aus --sha
        os.remove(self.lokal)
        fremd = os.path.join(self.root, "fremd-repo")
        subprocess.run(["git", "init", "-q", fremd], check=True)
        self.schreibe("fremd-repo/a.py", "FREMD = 1\n")
        sha = self.commit(fremd, "fremd")
        config = os.path.join(self.root, "workflow.config.yaml")
        self.assertEqual(self.lauf("einstufung", "--freigeben", "probe")[0], 0)
        for angabe in ("fremd-repo@" + sha, fremd + "@" + sha):
            self.assertEqual(self.impl_lauf(self.sha, angabe),
                             (2, ["CODE 2 keine Freigabe fuer probe im Repo fremd-repo"]))
        self.assertFalse(os.path.exists(self.protokoll))
        aus = subprocess.run([sys.executable, "-I", "-B", PROG, "einstufung", "--root", fremd, "--config", config,
                              "--lokal", self.lokal, "--freigeben", "probe"], capture_output=True, env=self.env)
        self.assertEqual(aus.returncode, 0)
        code, _ = self.impl_lauf(self.sha, "fremd-repo@" + sha, FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        self.assertIn("FREMD = 1", self.protokoll_lesen()["prompt"])

    def test_diff_ausschluesse_und_lektionen(self):
        self.config(praefix='"/no_think"')
        text = "BEFUND | src/zaehler.py:2 | hoch | range(n + 1) zaehlt einen zu viel | range(n)"
        code, zeilen = self.impl_lauf(self.sha, FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], [text])
        prompt = self.protokoll_lesen()["prompt"]
        self.assertTrue(prompt.startswith("/no_think\nDu bist"))
        self.assertIn("range(n + 1))  # Zähler", prompt)
        for verboten in ("GEHEIM=streng", "KEYMATERIAL", "ARTEFAKTZEILE"):
            self.assertNotIn(verboten, prompt)
        regeln = [z for z in prompt.splitlines() if z.startswith("- Regel")]
        self.assertEqual(regeln, ["- Regel impl", "- Regel alias", "- Regel alle mit | Pipe",
                                  "- Regel sieben Zellen"])

    def test_geheimnisse_wie_red_flag_namen(self):
        # Impl-Review 2026-12-15 (F4): Spiegel von RED_FLAG_NAMEN, ohne Gross-/Kleinschreibung
        g = ["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        geheim = {"conf/Credentials.json": "G1", "id_rsa": "G2", ".npmrc": "G3", "x/SECRETS.yaml": "G4",
                  "a/secrets/token.txt": "G5", "k/store.KEYSTORE": "G6", "c/zert.P12": "G7"}
        for pfad, inhalt in geheim.items():
            self.schreibe(pfad, "GEHEIMWERT_{}\n".format(inhalt))
        self.schreibe("src/offen.py", "OFFENER_WERT = 1\n")
        subprocess.run(g + ["add", "-A", "-f"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "geheim"], check=True)
        sha = subprocess.run(["git", "-C", self.root, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, check=True).stdout.strip()
        code, _ = self.impl_lauf(sha, FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        prompt = self.protokoll_lesen()["prompt"]
        self.assertIn("OFFENER_WERT = 1", prompt)
        self.assertNotIn("GEHEIMWERT_", prompt)

    def test_nicht_ascii_pfad(self):
        # Impl-Review 2026-12-15 (F6): Nicht-ASCII-Pfade fielen still aus dem Diff
        g = ["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        self.schreibe("src/größe.py", "GROESSENINHALT = 1\n")
        self.schreibe("geheimnis-ü/.env", "GEHEIM_UMLAUT=1\n")
        subprocess.run(g + ["add", "-A", "-f"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "umlaut"], check=True)
        sha = subprocess.run(["git", "-C", self.root, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, check=True).stdout.strip()
        code, _ = self.impl_lauf(sha, FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        prompt = self.protokoll_lesen()["prompt"]
        self.assertIn("GROESSENINHALT = 1", prompt)
        self.assertNotIn("GEHEIM_UMLAUT", prompt)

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

    def test_plan_schritte_verliert_keine_phase(self):
        # End-Review 2026-12-16 (K5): SHA nicht am Zeilenende, Ueberschrift im Codeblock
        def plan(progress):
            return "\n".join([
                "# Plan", "## Phase 1: Eins", "### Schritte", "SCHRITT-EINS-A", "```", "## Phase 9: Beispiel",
                "### Schritte", "```", "SCHRITT-EINS-B", "### Deliverables", "LIEFERUNG", "## Phase 2: Zwei",
                "### Schritte", "SCHRITT-ZWEI", "## Progress"] + progress + [""])

        def gesendet():
            self.assertEqual(self.impl_lauf(self.sha, FAKE_PI_TEXT="KEINE BEFUNDE")[0], 0)
            return self.protokoll_lesen()["prompt"].split("== PLAN ==\n", 1)[1].split("\n== LEKTIONEN", 1)[0]

        self.schreibe("plan.md", plan(["- [x] 1.1 Eins — `{}` (Nacharbeit `x.py`)".format(self.sha)]))
        self.assertEqual(gesendet(), "Phase 1:\nSCHRITT-EINS-A\n```\n## Phase 9: Beispiel\n### Schritte\n```\nSCHRITT-EINS-B")
        # Folgelauf 2026-12-16 (U1): Dreier-Zaun in einem Vierer-Zaun
        self.schreibe("plan.md", plan(["- [x] 1.1 Eins — `{}`".format(self.sha)]).replace(
            "```\n## Phase 9", "````markdown\n```\n## Phase 9").replace("### Schritte\n```\n", "### Schritte\n```\n````\n"))
        self.assertTrue(gesendet().endswith("### Schritte\n```\n````\nSCHRITT-EINS-B"))
        # SHA ohne Phase mit Schritten → ganzer Plan statt still weniger
        for progress in (["- [x] 3.1 Drei — `{}`".format(self.sha)], ["- [x] 1.1 Eins — `abcdef1`"]):
            self.schreibe("plan.md", plan(progress))
            self.assertIn("SCHRITT-ZWEI", gesendet())

    def test_plan_ohne_gliederung_ganz(self):
        code, _ = self.impl_lauf(self.sha, FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        self.assertIn("== PLAN ==\n# Plan\nSchritt 1.1: Zähler bauen\n", self.protokoll_lesen()["prompt"])

    def test_repo_praefix(self):
        code, _ = self.impl_lauf(".@" + self.sha)
        self.assertEqual(code, 0)

    def test_doppelstrich_trennt_nicht(self):
        # End-Review 2026-12-16 (F4): `||` in der Beobachtung verschob die Felder
        text = "\n".join(["BEFUND | a.js:3 | hoch | if (a || b) ist falsch | && verwenden",
                          "BEFUND|a.js:4|mittel|x||y pruefen|z | w"])
        code, zeilen = self.impl_lauf(self.sha, FAKE_PI_TEXT=text)
        self.assertEqual(code, 0)
        self.assertEqual(zeilen[1:], ["BEFUND | a.js:3 | hoch | if (a || b) ist falsch | && verwenden",
                                      "BEFUND | a.js:4 | mittel | x||y pruefen | z | w"])

    def test_einzelner_strich_in_der_beobachtung(self):
        # Folgelauf 2026-12-16 (F3): Union-Typen und Pipes verschoben die Felder
        erwartet = ["BEFUND | a.py:3 | hoch | Typ `int | None` fehlt | ergaenzen",
                    "BEFUND | a.ts:3 | hoch | string|null fehlt | pruefen",
                    "BEFUND | a.py:4 | niedrig | ein ` allein | weg | damit"]
        code, zeilen = self.impl_lauf(self.sha, FAKE_PI_TEXT="\n".join(
            erwartet + ["BEFUND | a.py:5 | hoch | ohne Fix `x | y`"]))
        self.assertEqual(code, 0)
        self.assertRegex(zeilen[0], r" · 1 unlesbar$")
        self.assertEqual(zeilen[1:], erwartet)

    def test_unbekannte_sha_ohne_pfad(self):
        # Folgelauf 2026-12-16 (F1): der Grund trug den absoluten Repo-Pfad mit Benutzername
        self.assertEqual(self.impl_lauf("deadbee1"),
                         (2, ["CODE 2 git show fehlgeschlagen in " + os.path.basename(self.root)]))

    def test_benutzerordner_in_jedem_grund(self):
        # Folgelauf 2026-12-16 (F1): zentral beim Drucken, nicht je Meldung
        heim = os.path.expanduser("~")
        for form in (heim, heim.replace("\\", "/")):
            self.assertEqual(self.lauf("einstufung", form + "/x"),
                             (2, ["CODE 2 Aufruffehler: unrecognized arguments: ~/x"]))

    def test_submodul_inhalt_bleibt_draussen(self):
        # Folgelauf 2026-12-16 (F2): diff.submodule=diff sendete den Inhalt an Filter und Freigabe vorbei
        teil = os.path.join(self.root, "teil")
        subprocess.run(["git", "init", "-q", teil], check=True)
        self.schreibe("teil/.env", "A=1\n")
        self.commit(teil, "a")
        self.commit(self.root, "submodul")
        self.schreibe("teil/.env", "A=SUBGEHEIM\n")
        self.commit(teil, "b")
        subprocess.run(["git", "-C", self.root, "config", "diff.submodule", "diff"], check=True)
        code, _ = self.impl_lauf(self.commit(self.root, "heben"), FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        prompt = self.protokoll_lesen()["prompt"]
        self.assertIn("+Subproject commit", prompt)
        self.assertNotIn("SUBGEHEIM", prompt)

    def test_umbenennung(self):
        # End-Review 2026-12-16 (F7): Umbenennungen kamen als ganze neue Datei, der alte Name ungeprueft
        self.schreibe("alt/lang.py", "".join("zeile_{} = 1\n".format(i) for i in range(60)))
        self.schreibe("secrets.yaml", "".join("GEHEIMWERT_{}: 1\n".format(i) for i in range(60)))
        self.commit(self.root, "vorher")
        os.makedirs(os.path.join(self.root, "neu"))
        os.replace(os.path.join(self.root, "alt", "lang.py"), os.path.join(self.root, "neu", "lang.py"))
        os.replace(os.path.join(self.root, "secrets.yaml"), os.path.join(self.root, "app.yaml"))
        with open(os.path.join(self.root, "neu", "lang.py"), "a", encoding="utf-8", newline="\n") as f:
            f.write("zeile_neu = 1\n")
        # auch wenn Git Umbenennungen nicht von selbst erkennt
        subprocess.run(["git", "-C", self.root, "config", "diff.renames", "false"], check=True)
        code, _ = self.impl_lauf(self.commit(self.root, "umbenannt"), FAKE_PI_TEXT="KEINE BEFUNDE")
        self.assertEqual(code, 0)
        prompt = self.protokoll_lesen()["prompt"]
        plus = [z for z in prompt.splitlines() if z.startswith("+zeile_")]
        self.assertEqual(plus, ["+zeile_neu = 1"])
        self.assertIn("rename from alt/lang.py", prompt)
        self.assertNotIn("GEHEIMWERT_", prompt)

    def test_sha_ungueltig(self):
        self.assertEqual(self.impl_lauf("nicht;sha"), (2, ["CODE 2 SHA ungueltig: nicht;sha"]))

    def test_ohne_sha(self):
        self.assertEqual(self.impl_lauf(), (2, ["CODE 2 Aufruffehler: mindestens ein --sha noetig"]))


if __name__ == "__main__":
    unittest.main()
