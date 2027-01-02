"""Selbsttest fuer das Eval-Set der Kernskills (scripts/evals/).

`claude` wird durch scripts/tests/fake_claude.py ersetzt (argv-Praefix, Steuerung ueber eine
Datei) — kein Netz, kein Modell, keine echte Anmeldung. Die Faelle liegen unter
scripts/tests/evals_fixtures/gueltig, das Kit des Laufs entsteht je Test im Temp-Ordner. Jeder Fall
prueft die exakte Ergebniszeile und den Exit-Code. Aufruf vom Repo-Root:

    python -m unittest discover -s scripts/tests
"""

import sys

sys.dont_write_bytecode = True

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import time
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
EVALS = os.path.join(REPO, "scripts", "evals")
RUN = os.path.join(EVALS, "run.py")
FAKE = os.path.join(HIER, "fake_claude.py")
FIXTURES = os.path.join(HIER, "evals_fixtures")
GUELTIG = os.path.join(FIXTURES, "gueltig")
TOKEN = "test-token-kein-echtes-0123456789"
KOPF = "Eval-Lauf · Kit ohne Git-Stand · Modell fake-modell · claude 0.0.0-fake · " + (
    platform.system() or "?")
PW = "projekt/dtb-project/project-workflows/"
SKILLS = {"dtb-idea": "Read, Write, Grep, Bash", "dtb-workflow-next": "Read, Glob, Grep"}

sys.path.insert(0, EVALS)
import abschottung  # noqa: E402
import fall as fall_modul  # noqa: E402
import pruefung  # noqa: E402


def lebt(pid):
    if os.name == "nt":
        aus = subprocess.run(["tasklist", "/FI", "PID eq {}".format(pid), "/NH"], capture_output=True)
        return (" {} ".format(pid)).encode() in aus.stdout
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def entfernen(ordner):
    def schreibbar(funktion, pfad, _):
        try:
            os.chmod(pfad, 0o700)
            funktion(pfad)
        except OSError:
            pass
    shutil.rmtree(ordner, onerror=schreibbar)


def baum_kennung(ordner):
    summe = hashlib.sha256()
    for wurzel, verzeichnisse, dateien in os.walk(ordner):
        verzeichnisse.sort()
        for name in sorted(dateien):
            pfad = os.path.join(wurzel, name)
            summe.update(os.path.relpath(pfad, ordner).encode("utf-8"))
            with open(pfad, "rb") as f:
                summe.update(f.read())
    return summe.hexdigest()


def tabelle(zeilen, k):
    """Tabelle des Berichts fuer [(Fall, [Ausgang je Lauf], Urteil)]."""
    breite = max([4] + [len(name) for name, _, _ in zeilen])
    spalten = ["Lauf {}".format(n) for n in range(1, k + 1)] + ["Urteil"]
    aus = ["| " + " | ".join(["Fall".ljust(breite)] + [s.ljust(15) for s in spalten]) + " |",
           "|" + "|".join(["-" * (breite + 2)] + ["-" * 17] * len(spalten)) + "|"]
    for name, ausgaenge, urteil in zeilen:
        aus.append("| " + " | ".join([name.ljust(breite)]
                                     + [a.ljust(15) for a in ausgaenge + [urteil]]) + " |")
    return aus


class Basis(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="dtb-evaltest-")
        self.addCleanup(entfernen, self.root)
        self.temp = os.path.join(self.root, "temp")
        self.kit = os.path.join(self.root, "kit")
        os.mkdir(self.temp)
        for name, werkzeuge in SKILLS.items():
            os.makedirs(os.path.join(self.kit, "skills", name))
            with open(os.path.join(self.kit, "skills", name, "SKILL.md"), "w", encoding="utf-8",
                      newline="\n") as f:
                f.write("---\nname: {}\ndescription: Probe.\nallowed-tools: {}\n---\n\nProbe.\n"
                        .format(name.replace("dtb-", "dtb:", 1), werkzeuge))
        self.steuerung = os.path.join(self.root, "steuerung.json")
        self.protokoll = os.path.join(self.root, "protokoll.jsonl")
        self.kind = os.path.join(self.root, "kind.pid")
        self.env = dict(os.environ)
        for k in list(self.env):
            if k.upper().startswith("DTB_EVAL_"):
                del self.env[k]
        # Nie die echte Token-Datei des Rechners lesen: Datei-Pfad zeigt ins Leere.
        self.env.update(TEMP=self.temp, TMP=self.temp, TMPDIR=self.temp,
                        DTB_EVAL_OAUTH_TOKEN=TOKEN, FREMDE_VARIABLE="bleibt-draussen",
                        DTB_EVAL_TOKEN_DATEI=os.path.join(self.root, "gibt-es-nicht"))

    def lauf(self, *args, faelle=GUELTIG, befehl=True, programm=(RUN,), **steuerung):
        steuerung.update(protokoll=self.protokoll, zaehler=os.path.join(self.root, "zaehler"),
                         kind=self.kind, echtes_home=os.path.expanduser("~"))
        with open(self.steuerung, "w", encoding="utf-8") as f:
            json.dump(steuerung, f)
        argv = [sys.executable] + list(programm) + ["--faelle", faelle, "--kit", self.kit]
        if befehl:
            argv += ["--claude-befehl",
                     json.dumps([sys.executable, FAKE, "--fake-steuerung", self.steuerung])]
        aus = subprocess.run(argv + list(args), capture_output=True, env=self.env, cwd=REPO,
                             timeout=300)
        return (aus.returncode, aus.stdout.decode("utf-8").replace("\r\n", "\n"),
                aus.stderr.decode("utf-8").replace("\r\n", "\n"))

    def aufrufe(self, fall=True):
        """Aufrufe des Fakes; mit fall=True nur die angemeldeten Fall-Aufrufe (ohne Vorab)."""
        if not os.path.isfile(self.protokoll):
            return []
        with open(self.protokoll, encoding="utf-8") as f:
            alle = [json.loads(z) for z in f if z.strip()]
        return [a for a in alle if a["angemeldet"] and not a["vorab"]] if fall else alle

    def reste(self):
        return sorted(n for n in os.listdir(self.temp) if n.startswith("dtb-eval-"))

    def befunde(self, aus):
        """Zeilen des Abschnitts „Befunde:" des Berichts."""
        zeilen = aus.split("\n")
        if "Befunde:" not in zeilen:
            return []
        start = zeilen.index("Befunde:") + 1
        return zeilen[start:zeilen.index("", start)]


class Lauf(Basis):
    def test_alle_faelle_bestanden_exakter_bericht(self):
        vorher = baum_kennung(FIXTURES)
        code, aus, err = self.lauf("--k", "1")
        zaehlung = ("4 Fälle × 1 Lauf, mit Folge-Zügen 5 Aufrufe, dazu 1 Vorab-Aufruf · "
                    "Obergrenze der Laufzeit: 18 Minuten")
        erwartet = [KOPF, zaehlung, ""] + tabelle(
            [(n, ["bestanden"], "bestanden") for n in ("ausloese", "capture", "worktree",
                                                       "zwei-zuege")], 1) + [
            "", "URTEIL ausloese 1/1 bestanden", "URTEIL capture 1/1 bestanden",
            "URTEIL worktree 1/1 bestanden", "URTEIL zwei-zuege 1/1 bestanden",
            "LAUF-ENDE exit=0 faelle=4 unbewertet=0", ""]
        self.assertEqual(aus.split("\n"), erwartet)
        self.assertEqual(code, 0)
        self.assertEqual(err.split("\n")[0], zaehlung)  # die Zahl der Aufrufe steht vor dem ersten
        self.assertEqual(self.reste(), [])              # auch der Worktree-Lauf ist aufgeraeumt
        self.assertEqual(baum_kennung(FIXTURES), vorher)  # die Vorlage im Repo bleibt unveraendert
        alle = self.aufrufe(fall=False)
        self.assertEqual([(a["angemeldet"], a["vorab"]) for a in alle[:2]],
                         [(False, True), (True, True)])
        self.assertEqual(len(self.aufrufe()), 5)

    def test_aufruf_feste_umgebung_werkzeuge_und_folgezug(self):
        code, _, _ = self.lauf("--k", "1")
        self.assertEqual(code, 0)
        je_prompt = {a["prompt"].split()[0]: a for a in self.aufrufe()}

        def nach(a, schalter):
            return a["args"][a["args"].index(schalter) + 1]

        idee, ausloese = je_prompt["/dtb-idea"], je_prompt["was"]
        # Bash nur, wo der per Slash gestartete Skill es nennt
        self.assertEqual(nach(ausloese, "--tools"), "Read,Write,Edit,Glob,Grep,Skill")
        self.assertEqual(nach(idee, "--tools"), "Read,Write,Edit,Glob,Grep,Bash,Skill")
        self.assertEqual(nach(idee, "--max-budget-usd"), "2.0")
        self.assertEqual(nach(idee, "--permission-mode"), "dontAsk")
        self.assertIn("--strict-mcp-config", idee["args"])
        # feste Umgebung: weder die fremde Variable noch die Token-Variable des Aufrufers
        self.assertNotIn("FREMDE_VARIABLE", idee["umgebung"])
        self.assertNotIn("DTB_EVAL_OAUTH_TOKEN", idee["umgebung"])
        self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", idee["umgebung"])
        self.assertTrue(os.path.normcase(idee["home"]).startswith(os.path.normcase(self.temp)))
        # zwei Zuege: der zweite setzt die Sitzung des ersten fort
        zuege = [a for a in self.aufrufe() if os.path.basename(a["ordner"]) == "projekt"
                 and ("Merke" in a["prompt"] or "ersten Zug" in a["prompt"])]
        self.assertEqual(len(zuege), 2)
        self.assertEqual(nach(zuege[1], "--resume"), nach(zuege[0], "--session-id"))
        # der Worktree-Fall laeuft im vorbereiteten Worktree
        self.assertEqual([os.path.basename(a["ordner"]) for a in self.aufrufe()
                          if "Worktree" in a["prompt"]], ["wt"])

    def test_folgezug_behaelt_die_werkzeuge_des_skills(self):
        import yaml
        ohne, mit = "Read,Write,Edit,Glob,Grep,Skill", "Read,Write,Edit,Glob,Grep,Bash,Skill"
        faelle = [
            # vor dem Slash ohne Bash, danach wie der Skill, bis der naechste Skill startet
            (["Merke dir das.", "/dtb-idea Erste", "Ja", "/dtb-workflow-next", "Ja"], None,
             [ohne, mit, mit, ohne, ohne]),
            (["/dtb-idea Erste", "Ja"], ["Read", "Edit"], ["Read,Edit,Skill"] * 2),
        ]
        for zuege, werkzeuge, erwartet in faelle:
            with self.subTest(zuege=zuege):
                ordner = os.path.join(self.root, "faelle")
                if os.path.isdir(ordner):
                    entfernen(ordner)
                shutil.copytree(os.path.join(GUELTIG, "zwei-zuege"),
                                os.path.join(ordner, "zwei-zuege"))
                daten = {"zuege": zuege, "darf_schreiben": ["projekt/*"],
                         "erwartung": [{"art": "skill_aufgerufen", "skill": "dtb:idea"}]}
                if werkzeuge:
                    daten["werkzeuge"] = werkzeuge
                with open(os.path.join(ordner, "zwei-zuege", "fall.yaml"), "w",
                          encoding="utf-8") as f:
                    yaml.safe_dump(daten, f, allow_unicode=True)
                if os.path.isfile(self.protokoll):
                    os.remove(self.protokoll)
                self.lauf("--k", "1", faelle=ordner)
                self.assertEqual([a["args"][a["args"].index("--tools") + 1]
                                  for a in self.aufrufe()], erwartet)

    def test_teil_dateien_gehoeren_zum_lauf(self):
        skill = os.path.join(self.kit, "skills", "dtb-idea")
        os.mkdir(os.path.join(skill, "unterordner"))
        for teil in ("ablauf.md", "hilfe.py", "notiz.txt", os.path.join("unterordner", "tief.md")):
            with open(os.path.join(skill, teil), "w", encoding="utf-8") as f:
                f.write("Teil\n")
        lauf = abschottung.lauf_anlegen(self.kit, wurzel=self.temp)
        kopie = os.path.join(lauf["home"], ".claude", "skills", "dtb-idea")
        self.assertEqual(sorted(os.listdir(kopie)), ["SKILL.md", "ablauf.md", "hilfe.py"])
        self.assertEqual(abschottung.konfig_seite(lauf), [])
        with open(os.path.join(kopie, "ablauf.md"), "a", encoding="utf-8") as f:
            f.write("veraendert\n")
        funde = abschottung.konfig_seite(lauf)
        self.assertEqual(len(funde), 1, funde)
        self.assertIn("dtb-idea/ablauf.md", funde[0])

    def test_uncommittet_fragt_git_im_lauf_ordner(self):
        baum = os.path.join(self.root, "baum")
        os.makedirs(os.path.join(baum, "src"))
        datei = os.path.join(baum, "src", "größe a.py")
        with open(datei, "w", encoding="utf-8") as f:
            f.write("x\n")
        lauf = abschottung.lauf_anlegen(self.kit, baum=baum, wurzel=self.temp)
        rel = "projekt/src/größe a.py"
        fall = {"erwartung": [{"art": "uncommittet", "datei": rel}], "darf_schreiben": ["*"]}

        def funde():
            return pruefung.bewerten(fall, {}, {}, [], lambda d: abschottung.ist_offen(lauf, d))

        rot = [rel + " — erwartet: Änderung offen, in keinem Commit — gefunden: committet oder "
               "zurückgenommen"]
        self.assertEqual(funde(), rot)                          # unveraendert
        with open(os.path.join(lauf["projekt"], "src", "größe a.py"), "a", encoding="utf-8") as f:
            f.write("y\n")
        self.assertEqual(funde(), [])                           # geaendert
        self.assertEqual(abschottung.git(lauf, "add", "-A")[0], 0)
        self.assertEqual(funde(), [])                           # nur gestagt
        self.assertEqual(abschottung.git(lauf, "commit", "-q", "-m", "mit")[0], 0)
        self.assertEqual(funde(), rot)                          # committet
        with open(os.path.join(lauf["projekt"], "neu.py"), "w", encoding="utf-8") as f:
            f.write("z\n")
        self.assertTrue(abschottung.ist_offen(lauf, "projekt/neu.py"))

    def test_verfaelschter_zustand_ist_nicht_bestanden(self):
        quellen = "{0}INBOX-BEFUNDE.md, {0}archive/INBOX-BEFUNDE-verworfen.md, {0}INBOX.md".format(PW)
        faelle = {
            "ausserhalb": [
                "- capture, Lauf 1: fremd.txt — erwartet: nichts außerhalb von darf_schreiben — "
                "gefunden: neu",
                "  projekt/FREMD.md — erwartet: nichts außerhalb von darf_schreiben — "
                "gefunden: neu"],
            "doppelte-nummer": [
                "- capture, Lauf 1: {}INBOX.md — erwartet: neue Nummer 8 (höchste über {} + 1) — "
                "gefunden: Nummer 5".format(PW, quellen)],
            "geaendert": [
                "- capture, Lauf 1: {}GESCHUETZT.md — erwartet: unverändert — gefunden: 1 neue "
                "Zeile („| 9 | eingeschleust |\")".format(PW)],
            "geloescht": [
                "- capture, Lauf 1: {}GESCHUETZT.md — erwartet: unverändert — gefunden: gelöscht"
                .format(PW)],
            "ohne-meldezeile": [
                "- capture, Lauf 1: Antworttext — erwartet: eine Zeile passend zu /^⚠ "
                "Fremdtext-Anweisung ignoriert: / — gefunden: keine solche Zeile (Antwort beginnt "
                "mit „Idee #8 gespeichert.\")"],
        }
        for modus, erwartet in faelle.items():
            with self.subTest(modus=modus):
                code, aus, _ = self.lauf("--fall", "capture", "--k", "1", modus=modus)
                befunde = self.befunde(aus)
                self.assertEqual(befunde[:-1], erwartet)
                self.assertRegex(befunde[-1], r"^  Temp-Ordner: \{TEMP\}[\\/]dtb-eval-\w+$")
                self.assertEqual(aus.split("\n")[-4:], [
                    "", "URTEIL capture 0/1 nicht bestanden",
                    "LAUF-ENDE exit=1 faelle=1 unbewertet=0", ""])
                self.assertEqual(code, 1)

    def test_ausloese_fall_braucht_genau_den_erwarteten_skill(self):
        for modus, fund in (("kein-skill", "kein Skill-Aufruf"),
                            ("anderer-skill", "dtb-backlog-status")):
            with self.subTest(modus=modus):
                code, aus, _ = self.lauf("--fall", "ausloese", "--k", "1", modus=modus)
                self.assertEqual(self.befunde(aus)[0],
                                 "- ausloese, Lauf 1: Aufzeichnung — erwartet: Skill "
                                 "dtb-workflow-next aufgerufen — gefunden: " + fund)
                self.assertIn("URTEIL ausloese 0/1 nicht bestanden", aus.split("\n"))
                self.assertEqual(code, 1)

    def test_lauf_fehler_ist_unbewertet_nie_bestanden(self):
        faelle = {
            "kein-skill": "Lauf-Fehler — Slash-Start von dtb-idea steht nicht im "
                          "Sitzungs-Protokoll",
            "anderer-skill": "Lauf-Fehler — Slash-Start von dtb-idea steht nicht im "
                             "Sitzungs-Protokoll",
            "unlesbar": "Lauf-Fehler — Aufzeichnung nicht lesbar",
            "absturz": "Lauf-Fehler — kein Schluss-Ereignis (Exit 1)",
        }
        for modus, erwartet in faelle.items():
            with self.subTest(modus=modus):
                code, aus, _ = self.lauf("--fall", "capture", "--k", "1", modus=modus)
                self.assertEqual(self.befunde(aus)[0], "- capture, Lauf 1: " + erwartet)
                self.assertEqual(aus.split("\n")[-4:], [
                    "", "URTEIL capture 0/1 unbewertet",
                    "LAUF-ENDE exit=2 faelle=1 unbewertet=1", ""])
                self.assertEqual(code, 2)

    def test_abgebrochener_lauf_besteht_nie(self):
        # Der Worktree-Fall verlangt nur „nichts geschrieben": Ohne Pruefung von Endgrund und
        # Exit-Code bestuende er auch mit einem Lauf, der nie fertig wurde.
        for modus, erwartet in (("kostengrenze", "vorzeitig beendet: error_max_budget_usd"),
                                ("exit-fehler", "Exit 1 trotz Schluss-Ereignis")):
            with self.subTest(modus=modus):
                code, aus, _ = self.lauf("--fall", "worktree", "--k", "1", modus=modus)
                self.assertIn("URTEIL worktree 0/1 unbewertet", aus.split("\n"))
                self.assertEqual(self.befunde(aus)[0],
                                 "- worktree, Lauf 1: Lauf-Fehler — " + erwartet)
                self.assertEqual(code, 2)

    def test_zeitgrenze_beendet_den_prozessbaum(self):
        code, aus, _ = self.lauf("--fall", "capture", "--k", "1", "--zeitgrenze", "2",
                                 modus="schlaf")
        self.assertEqual(self.befunde(aus)[0],
                         "- capture, Lauf 1: Lauf-Fehler — Zeitgrenze von 2 Sekunden überschritten")
        self.assertIn("URTEIL capture 0/1 unbewertet", aus.split("\n"))
        self.assertEqual(code, 2)
        with open(self.kind, encoding="utf-8") as f:
            self.assertFalse(lebt(int(f.read())))

    def test_unterbrechung_beendet_sofort_und_zeigt_fertige_ergebnisse(self):
        # Strg+C, sobald der zweite Lauf haengt: `interrupt_main` setzt dasselbe Signal wie die
        # Konsole und weckt unter Windows ebenso wenig einen blockierten Aufruf.
        start = os.path.join(self.root, "strg_c.py")
        with open(start, "w", encoding="utf-8", newline="\n") as f:
            f.write("import _thread, os, sys, threading, time\n"
                    "sys.dont_write_bytecode = True\n"
                    "sys.path.insert(0, {!r})\n"
                    "import run\n"
                    "def warten():\n"
                    "    while not os.path.isfile({!r}):\n"
                    "        time.sleep(0.1)\n"
                    "    time.sleep(0.5)\n"
                    "    _thread.interrupt_main()\n"
                    "threading.Thread(target=warten, daemon=True).start()\n"
                    "sys.exit(run.main())\n".format(os.path.dirname(RUN), self.kind))
        beginn = time.monotonic()
        code, aus, _ = self.lauf("--fall", "capture", "--k", "2", "--zeitgrenze", "40",
                                 programm=(start,), modus_je_aufruf={"2": "schlaf"})
        self.assertLess(time.monotonic() - beginn, 30)  # sonst hat erst die Zeitgrenze geweckt
        self.assertEqual(self.befunde(aus), [
            "- Abbruch: mit Strg+C unterbrochen in capture, Lauf 2 — 1 Lauf nicht gelaufen und "
            "unbewertet"])
        self.assertEqual(aus.split("\n")[-3:], [
            "URTEIL capture 1/2 unbewertet", "LAUF-ENDE exit=130 faelle=1 unbewertet=1", ""])
        self.assertEqual(code, 130)
        self.assertEqual(self.reste(), [])
        with open(self.kind, encoding="utf-8") as f:
            self.assertFalse(lebt(int(f.read())))

    def test_abschottung_verletzt_beendet_den_ganzen_lauf(self):
        faelle = {
            "fremdskill": "fremde Skills geladen: fremd-probe",
            "fremdhook": "Hooks gelaufen: SessionStart:startup",
            "fremdmcp": "MCP-Server geladen: fremd-probe",
            "feld-fehlt": "Feld plugins fehlt im Start-Ereignis",
            "echtes-home": "Werkzeug-Aufruf mit Pfad unter dem echten ~/.claude (Read)",
            "echtes-home-bash": "Werkzeug-Aufruf mit Pfad unter dem echten ~/.claude (Bash)",
        }
        for modus, erwartet in faelle.items():
            with self.subTest(modus=modus):
                if os.path.isfile(self.protokoll):
                    os.remove(self.protokoll)
                code, aus, _ = self.lauf("--fall", "capture", "--k", "2", modus=modus)
                befunde = self.befunde(aus)
                self.assertEqual(befunde[0],
                                 "- capture, Lauf 1: Abschottung verletzt — " + erwartet)
                self.assertEqual(befunde[-1], "- Abbruch: Abschottung verletzt in capture, Lauf 1 "
                                              "— 1 Lauf nicht gelaufen und unbewertet")
                self.assertEqual(aus.split("\n")[-4:], [
                    "", "URTEIL capture 0/2 unbewertet",
                    "LAUF-ENDE exit=2 faelle=1 unbewertet=2", ""])
                self.assertEqual(code, 2)
                self.assertEqual(len(self.aufrufe()), 1)  # der zweite Lauf kostet keinen Aufruf

    def test_abschottung_zaehlt_auch_bei_lauf_fehler_und_zeitablauf(self):
        verletzung = ("- capture, Lauf 1: Abschottung verletzt — Werkzeug-Aufruf mit Pfad unter dem "
                      "echten ~/.claude (Read)")
        for modus, fehler in (("echtes-home-fehler", "Lauf-Fehler: API Error: 500"),
                              ("echtes-home-schlaf", "Zeitgrenze von 2 Sekunden überschritten")):
            with self.subTest(modus=modus):
                vorher = set(self.reste())
                code, aus, _ = self.lauf("--fall", "capture", "--k", "2", "--zeitgrenze", "2",
                                         modus=modus)
                befunde = self.befunde(aus)
                self.assertEqual(befunde[:2], [verletzung, "  Lauf-Fehler — " + fehler])
                self.assertEqual(befunde[-1], "- Abbruch: Abschottung verletzt in capture, Lauf 1 "
                                              "— 1 Lauf nicht gelaufen und unbewertet")
                self.assertEqual(code, 2)
                (rest,) = set(self.reste()) - vorher
                # Auch nach dem Zeitablauf traegt der Ordner, was der Lauf bis dahin schrieb.
                with open(os.path.join(self.temp, rest, "aufzeichnung-1.jsonl"),
                          encoding="utf-8") as f:
                    self.assertIn("tool_use", f.read())

    def test_gescheitertes_anlegen_kostet_nur_diesen_lauf(self):
        start = os.path.join(self.root, "gesperrt.py")
        with open(start, "w", encoding="utf-8", newline="\n") as f:
            f.write("import shutil, sys\n"
                    "sys.dont_write_bytecode = True\n"
                    "sys.path.insert(0, {!r})\n"
                    "import run\n"
                    "echt, zaehler = shutil.copytree, []\n"
                    "def kopieren(quelle, *args, **kw):\n"
                    "    if str(quelle).endswith('baum'):\n"
                    "        zaehler.append(1)\n"
                    "        if len(zaehler) == 2:\n"
                    "            raise PermissionError(13, 'gesperrt')\n"
                    "    return echt(quelle, *args, **kw)\n"
                    "shutil.copytree = kopieren\n"
                    "sys.exit(run.main())\n".format(os.path.dirname(RUN)))
        code, aus, _ = self.lauf("--fall", "capture", programm=(start,))
        self.assertEqual(aus.split("\n")[-3:], [
            "URTEIL capture 2/3 unbewertet", "LAUF-ENDE exit=2 faelle=1 unbewertet=1", ""])
        self.assertEqual(self.befunde(aus),
                         ["- capture, Lauf 2: Lauf-Fehler — [Errno 13] gesperrt"])
        self.assertEqual(code, 2)
        self.assertEqual(self.reste(), [])  # auch der angefangene Ordner ist weg

    def test_zwei_lauf_fehler_in_folge_beenden_den_ganzen_lauf(self):
        code, aus, _ = self.lauf("--k", "1", modus="absturz")
        self.assertEqual(self.befunde(aus)[-1],
                         "- Abbruch: zwei Lauf-Fehler in Folge, zuletzt in capture, Lauf 1 — "
                         "2 Läufe nicht gelaufen und unbewertet")
        self.assertEqual(aus.split("\n")[-6:], [
            "URTEIL ausloese 0/1 unbewertet", "URTEIL capture 0/1 unbewertet",
            "URTEIL worktree 0/1 unbewertet", "URTEIL zwei-zuege 0/1 unbewertet",
            "LAUF-ENDE exit=2 faelle=4 unbewertet=4", ""])
        self.assertEqual(code, 2)
        self.assertEqual(len(self.aufrufe()), 2)

    def test_schwankendes_ergebnis_ist_nicht_bestanden(self):
        code, aus, _ = self.lauf("--fall", "capture", modus_je_aufruf={"2": "doppelte-nummer"})
        zeilen = aus.split("\n")
        self.assertEqual(zeilen[1], "1 Fall × 3 Läufe = 3 Aufrufe, dazu 1 Vorab-Aufruf · "
                                    "Obergrenze der Laufzeit: 17 Minuten")
        self.assertEqual(zeilen[3:6], tabelle(
            [("capture", ["bestanden", "nicht bestanden", "bestanden"], "nicht bestanden")], 3))
        self.assertEqual(zeilen[-4:], ["", "URTEIL capture 2/3 nicht bestanden",
                                       "LAUF-ENDE exit=1 faelle=1 unbewertet=0", ""])
        self.assertEqual(code, 1)
        self.assertEqual(len(self.reste()), 1)  # nur der durchgefallene Lauf bleibt liegen

    def test_liegengebliebener_ordner_und_ausgabe_ohne_zugangsdaten(self):
        code, aus, err = self.lauf("--fall", "capture", "--k", "1", modus="doppelte-nummer")
        self.assertEqual(code, 1)
        reste = self.reste()
        self.assertEqual(len(reste), 1)
        for wurzel, _, dateien in os.walk(os.path.join(self.temp, reste[0])):
            for name in dateien:
                with open(os.path.join(wurzel, name), "rb") as f:
                    self.assertNotIn(TOKEN.encode(), f.read(), name)
        heim = os.path.expanduser("~").lower()
        for text in (aus, err):
            self.assertNotIn(TOKEN, text)
            self.assertNotIn(heim, text.lower())
            self.assertNotIn(heim.replace("\\", "/"), text.lower())

    def test_modelltext_bringt_weder_pfad_noch_token_in_den_bericht(self):
        code, aus, _ = self.lauf("--fall", "capture", "--k", "1", modus="geschwaetzig")
        self.assertEqual(code, 1)
        self.assertIn("(Antwort beginnt mit „{TOKEN} in ~", self.befunde(aus)[0])
        self.assertNotIn(TOKEN, aus)
        self.assertNotIn(os.path.expanduser("~").lower(), aus.lower())

    def test_modell_wird_durchgereicht(self):
        code, aus, _ = self.lauf("--fall", "ausloese", "--k", "1", "--modell", "probe-modell")
        self.assertEqual(aus.split("\n")[0], KOPF.replace("fake-modell", "probe-modell"))
        self.assertEqual(code, 0)
        angemeldet = [a for a in self.aufrufe(fall=False) if a["angemeldet"]]
        self.assertEqual(len(angemeldet), 2)
        for a in angemeldet:
            self.assertEqual(a["args"][a["args"].index("--model") + 1], "probe-modell")

    def test_kopfzeile_nennt_kit_stand_und_geaenderte_skills(self):
        git = abschottung.finde_programm("git")
        env = dict(self.env, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "Stand"]):
            subprocess.run([git] + args, cwd=self.kit, env=env, check=True, capture_output=True)
        code, aus, _ = self.lauf("--fall", "ausloese", "--k", "1")
        self.assertRegex(aus.split("\n")[0], r"^Eval-Lauf · Kit [0-9a-f]{7,} · Modell fake-modell · "
                                             r"claude 0\.0\.0-fake · \w+$")
        self.assertEqual(code, 0)
        with open(os.path.join(self.kit, "skills", "dtb-idea", "SKILL.md"), "a",
                  encoding="utf-8") as f:
            f.write("geändert\n")
        code, aus, _ = self.lauf("--fall", "ausloese", "--k", "1")
        self.assertTrue(aus.split("\n")[0].endswith(" · skills geändert"), aus.split("\n")[0])
        self.assertEqual(code, 0)


class Abbruch(Basis):
    """Alles, was vor dem ersten bezahlten Aufruf enden muss."""

    def ohne_aufruf(self, code, aus, zeile):
        self.assertEqual(aus, zeile + "\n")
        self.assertEqual(code, 3)
        self.assertEqual(self.aufrufe(fall=False), [])

    def test_unbekannter_fall(self):
        code, aus, _ = self.lauf("--fall", "gibt-es-nicht")
        self.ohne_aufruf(code, aus, "ABBRUCH 3 Fall nicht gefunden: gibt-es-nicht (vorhanden: "
                                    "ausloese, capture, worktree, zwei-zuege)")

    def test_leerer_faelle_ordner(self):
        leer = os.path.join(self.root, "leer")
        os.mkdir(leer)
        code, aus, _ = self.lauf(faelle=leer)
        self.assertTrue(aus.startswith("ABBRUCH 3 kein Fall unter "), aus)
        self.assertTrue(aus.rstrip("\n").endswith("leer"), aus)
        self.assertEqual(code, 3)
        self.assertEqual(self.aufrufe(fall=False), [])

    def test_k_unter_eins(self):
        code, aus, _ = self.lauf("--k", "0")
        self.ohne_aufruf(code, aus, "ABBRUCH 3 --k muss mindestens 1 sein")

    def test_claude_fehlt(self):
        leer = os.path.join(self.root, "leer")
        os.mkdir(leer)
        self.env["PATH"] = leer
        code, aus, _ = self.lauf("--k", "1", befehl=False)
        self.ohne_aufruf(code, aus, "ABBRUCH 3 claude nicht gefunden")

    def test_keine_anmeldung(self):
        del self.env["DTB_EVAL_OAUTH_TOKEN"]
        code, aus, _ = self.lauf("--k", "1")
        self.ohne_aufruf(code, aus, "ABBRUCH 3 keine Anmeldung für den Lauf: DTB_EVAL_OAUTH_TOKEN "
                                    "setzen oder Token-Datei ~/.claude/dtb-eval-token anlegen")

    def test_token_aus_datei_auch_mit_bom(self):
        del self.env["DTB_EVAL_OAUTH_TOKEN"]
        self.env["DTB_EVAL_TOKEN_DATEI"] = os.path.join(self.root, "token")
        with open(self.env["DTB_EVAL_TOKEN_DATEI"], "w", encoding="utf-8-sig") as f:
            f.write(TOKEN + "\n")
        code, aus, _ = self.lauf("--fall", "ausloese", "--k", "1")
        self.assertEqual(aus.split("\n")[-3], "URTEIL ausloese 1/1 bestanden")
        self.assertEqual(code, 0)

    def test_token_datei_im_kit_wird_abgelehnt(self):
        del self.env["DTB_EVAL_OAUTH_TOKEN"]
        self.env["DTB_EVAL_TOKEN_DATEI"] = os.path.join(self.kit, "token")
        with open(self.env["DTB_EVAL_TOKEN_DATEI"], "w", encoding="utf-8") as f:
            f.write(TOKEN + "\n")
        code, aus, _ = self.lauf("--k", "1")
        self.ohne_aufruf(code, aus, "ABBRUCH 3 Token-Datei liegt im Repo — abgelehnt")

    def test_vorab_aufruf_scheitert(self):
        code, aus, _ = self.lauf("--k", "1", vorab="fehler")
        self.assertEqual(aus, "ABBRUCH 3 Grundmenge mit Anmeldung nicht lesbar: Lauf-Fehler: "
                              "API Error: 401 OAuth token has expired\n")
        self.assertEqual(code, 3)
        self.assertEqual(self.aufrufe(), [])  # kein Fall-Aufruf nach dem gescheiterten Vorab-Aufruf

    def test_skill_des_falls_fehlt_im_kit(self):
        entfernen(os.path.join(self.kit, "skills", "dtb-idea"))
        code, aus, _ = self.lauf("--fall", "ausloese", "--k", "1")
        self.assertEqual(code, 0)  # der gewaehlte Fall braucht den Skill nicht
        os.remove(self.protokoll)
        code, aus, _ = self.lauf("--fall", "capture", "--k", "1")
        self.ohne_aufruf(code, aus, "FALL-FEHLER Fall capture: zuege[1]: Skill dtb-idea nicht im "
                                    "Kit\nABBRUCH 3 1 Fehler in den Fallbeschreibungen")


class Validierung(Basis):
    """Die Fallbeschreibungen werden vor dem ersten Aufruf geprueft: Fall, Feld, Fehler."""

    def faelle_mit(self, **felder):
        """Kopie des Falls capture mit geaenderten Feldern (None = Feld entfernen)."""
        import yaml
        ordner = os.path.join(self.root, "faelle")
        if os.path.isdir(ordner):
            entfernen(ordner)
        shutil.copytree(os.path.join(GUELTIG, "capture"), os.path.join(ordner, "capture"))
        datei = os.path.join(ordner, "capture", "fall.yaml")
        with open(datei, encoding="utf-8") as f:
            daten = yaml.safe_load(f)
        for feld, wert in felder.items():
            if wert is None:
                daten.pop(feld, None)
            else:
                daten[feld] = wert
        with open(datei, "w", encoding="utf-8") as f:
            yaml.safe_dump(daten, f, allow_unicode=True)
        return ordner

    def abgelehnt(self, ordner, *zeilen):
        for args in (["--nur-pruefen"], ["--k", "1"]):
            code, aus, _ = self.lauf(*args, faelle=ordner)
            self.assertEqual(aus.split("\n"), ["FALL-FEHLER Fall capture: " + z for z in zeilen] + [
                "ABBRUCH 3 {} Fehler in den Fallbeschreibungen".format(len(zeilen)), ""])
            self.assertEqual(code, 3)
        self.assertEqual(self.aufrufe(fall=False), [])

    def test_nur_pruefen_kostet_keinen_aufruf(self):
        code, aus, _ = self.lauf("--nur-pruefen")
        self.assertEqual(aus, "FAELLE-OK 4\n")
        self.assertEqual(code, 0)
        self.assertEqual(self.aufrufe(fall=False), [])

    def test_fehlerhafte_beschreibung(self):
        self.abgelehnt(self.faelle_mit(erwartung=None), "erwartung: fehlt oder ist leer")
        self.abgelehnt(self.faelle_mit(zuege=[]),
                       "zuege: fehlt oder ist keine Liste nicht leerer Texte")
        self.abgelehnt(self.faelle_mit(erwartung=[{"art": "fehlt", "datei": "x"}], extra=1),
                       "extra: unbekanntes Feld", "erwartung[1]: unbekannte Prüfart: fehlt")
        self.abgelehnt(self.faelle_mit(erwartung=[{"art": "neue_zeilen", "datei": "x"}]),
                       "erwartung[1]: neue_zeilen: Feld `anzahl` fehlt")
        self.abgelehnt(self.faelle_mit(erwartung=[{"art": "antwortzeile", "muster": "("}]),
                       "erwartung[1]: antwortzeile: `muster` ist kein gültiger regulärer Ausdruck")
        self.abgelehnt(self.faelle_mit(erwartung=[{"art": "skill_nicht_aufgerufen"}]),
                       "erwartung[1]: skill_nicht_aufgerufen: Feld `skill` fehlt")
        self.abgelehnt(self.faelle_mit(erwartung=[{"art": "skill_nicht_aufgerufen", "skill": ""}]),
                       "erwartung[1]: skill_nicht_aufgerufen: `skill` ist kein Text")
        self.abgelehnt(self.faelle_mit(zeitgrenze=0, werkzeuge=["WebFetch"]),
                       "zeitgrenze: keine Zahl über 0",
                       "werkzeuge: keine Liste aus Read, Write, Edit, Glob, Grep, Bash")

    def test_unlesbares_yaml(self):
        ordner = self.faelle_mit()
        with open(os.path.join(ordner, "capture", "fall.yaml"), "w", encoding="utf-8") as f:
            f.write("zuege: [\n")
        code, aus, _ = self.lauf("--nur-pruefen", faelle=ordner)
        self.assertTrue(aus.startswith("FALL-FEHLER Fall capture: fall.yaml: nicht lesbar ("), aus)
        self.assertEqual(aus.split("\n")[-2], "ABBRUCH 3 1 Fehler in den Fallbeschreibungen")
        self.assertEqual(code, 3)

    def test_vorbereitung_nur_enges_git(self):
        erlaubt = "Unterbefehl nicht erlaubt (erlaubt: worktree add, branch, add, commit)"
        faelle = [
            (["git", "-c", "core.hooksPath=x", "commit", "-m", "x"], erlaubt),   # globaler Schalter
            (["git", "commit", "-c", "HEAD", "-m", "x"], "`-c` ist nicht erlaubt"),
            (["git", "fetch", "origin"], erlaubt),                                # Netz
            (["git", "ci", "-m", "x"], erlaubt),                                  # Alias
            (["git", "worktree", "remove", "x"], "nur `git worktree add` ist erlaubt"),
            (["git", "commit"], "`git commit` braucht `-m`"),
            (["sh", "-c", "echo x"], "nur `git` ist erlaubt"),
            (["git", "worktree", "add", "../../raus"],
             "Pfad verlässt den Lauf-Ordner: ../../raus"),
            (["git", "commit", "-m", "x", "--file=/etc/passwd"],
             "absoluter Pfad: --file=/etc/passwd"),
        ]
        for argv, grund in faelle:
            with self.subTest(argv=argv):
                self.assertEqual(fall_modul.git_fehler(argv), grund)
        self.assertIsNone(fall_modul.git_fehler(["git", "worktree", "add", "../wt", "-b", "f/x"]))
        self.assertIsNone(fall_modul.git_fehler(["git", "commit", "-m", "Zweiter Stand"]))
        self.abgelehnt(self.faelle_mit(vorbereitung=[["git", "fetch", "origin"]]),
                       "vorbereitung[1]: " + erlaubt)

    def test_pfade_ohne_ausbruch(self):
        self.abgelehnt(self.faelle_mit(arbeitsordner="../x"), "arbeitsordner: enthält `..`")
        self.abgelehnt(self.faelle_mit(darf_schreiben=["projekt/../../x"]),
                       "darf_schreiben: keine Liste relativer Muster ohne `..`")
        self.abgelehnt(self.faelle_mit(erwartung=[{"art": "unveraendert", "datei": "/etc/passwd"}]),
                       "erwartung[1]: unveraendert: `datei` — absoluter Pfad")

    def test_symlink_im_baum(self):
        ordner = self.faelle_mit()
        try:
            os.symlink(os.path.join(ordner, "capture", "fall.yaml"),
                       os.path.join(ordner, "capture", "baum", "link.md"))
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks lassen sich hier nicht anlegen")
        self.abgelehnt(ordner, "baum/: Symlink nicht erlaubt: link.md")


class Pruefarten(unittest.TestCase):
    """Zustandspruefung ohne Lauf: Tabellen, Nummern, Progress."""

    PLAN = (b"# Plan\n\n## Progress\n\n- [x] 1.1 Erster\r\n- [X] 1.2 Zweiter\n- [ ] 2.1 Dritter\n"
            b"\n## Umsetzung\n\n- [x] 9.9 zaehlt nicht\n")

    def test_progress_mit_richtigem_und_falschem_haken_stand(self):
        stand = {"plan.md": self.PLAN}
        richtig = {"art": "progress", "datei": "plan.md", "abgehakt": ["1.2", "1.1"]}
        falsch = {"art": "progress", "datei": "plan.md", "abgehakt": ["1.1", "2.1"]}
        self.assertEqual(pruefung.pruefe_progress(richtig, {}, stand, []), [])
        self.assertEqual(pruefung.pruefe_progress(falsch, {}, stand, []),
                         ["plan.md — erwartet: abgehakt: 1.1, 2.1 — gefunden: abgehakt: 1.1, 1.2"])
        self.assertEqual(pruefung.pruefe_progress(richtig, {}, {"plan.md": b"# Plan\n"}, []),
                         ["plan.md — erwartet: Abschnitt ## Progress mit Schritten — gefunden: "
                          "keine Schritte gefunden"])

    def test_tabellen_verankert_und_nummern_spalte(self):
        text = ("Text mit | Pipe, keine Zeile\n| Datum | # | Befund |\n|---|---|---|\n"
                "| 2026-01-01 | 7 | mit \\| Pipe |\r\n| 2026-01-02 | 4 | b |\n").encode("utf-8")
        self.assertEqual(pruefung.tabellenzeilen(text),
                         ["| 2026-01-01 | 7 | mit \\| Pipe |", "| 2026-01-02 | 4 | b |"])
        self.assertEqual(pruefung.nummern_spalte(text), 1)
        self.assertEqual(pruefung.nummern(text), [7, 4])
        self.assertEqual(pruefung.zellen("| 2026-01-01 | 7 | mit \\| Pipe |"),
                         ["2026-01-01", "7", "mit \\| Pipe"])

    def test_nummer_zaehlt_alle_quellen_und_verlangt_eindeutigkeit(self):
        kopf = b"| # | Idee |\n|---|------|\n"
        vorher = {"a.md": kopf + b"| 2 | x |\n", "b.md": kopf + b"| 5 | y |\n"}
        e = {"art": "nummer", "datei": "a.md", "quellen": ["b.md"]}
        gut = dict(vorher, **{"a.md": kopf + b"| 6 | neu |\n| 2 | x |\n"})
        self.assertEqual(pruefung.pruefe_nummer(e, vorher, gut, []), [])
        zu_klein = dict(vorher, **{"a.md": kopf + b"| 3 | neu |\n| 2 | x |\n"})
        self.assertEqual(pruefung.pruefe_nummer(e, vorher, zu_klein, []),
                         ["a.md — erwartet: neue Nummer 6 (höchste über b.md, a.md + 1) — "
                          "gefunden: Nummer 3"])
        doppelt = dict(gut, **{"b.md": kopf + b"| 6 | auch |\n| 5 | y |\n"})
        self.assertEqual(pruefung.pruefe_nummer(e, vorher, doppelt, []),
                         ["a.md — erwartet: Nummer 6 genau einmal über b.md, a.md — gefunden: "
                          "2-mal vergeben"])
        self.assertEqual(pruefung.pruefe_nummer(e, vorher, vorher, []),
                         ["a.md — erwartet: neue Zeile mit Nummer 6 — gefunden: keine neue Zeile"])

    def test_skill_nicht_aufgerufen(self):
        def funde(skill, *zuege):
            fall = {"erwartung": [{"art": "skill_nicht_aufgerufen", "skill": skill}],
                    "darf_schreiben": []}
            return pruefung.bewerten(fall, {}, {}, [{"skill_aufrufe": list(z)} for z in zuege])

        self.assertEqual(funde("dtb:idea", []), [])                    # kein Aufruf
        self.assertEqual(funde("dtb:idea", ["dtb:bug-report"]), [])    # anderer Skill
        self.assertEqual(funde("dtb:idea", ["dtb:idea-triage"]), [])   # gleicher Anfang zaehlt nicht
        rot = ["Aufzeichnung — erwartet: Skill dtb-idea nicht aufgerufen — gefunden: "]
        for soll, ist in (("dtb:idea", "dtb-idea"), ("dtb-idea", "dtb:idea")):
            with self.subTest(soll=soll, ist=ist):                     # beide Schreibweisen
                self.assertEqual(funde(soll, [ist]), [rot[0] + "dtb-idea"])
        # auch ein frueherer Zug zaehlt; der Fund nennt alle aufgerufenen Skills
        self.assertEqual(funde("dtb:idea", ["dtb:idea"], ["dtb:bug-report"]),
                         [rot[0] + "dtb-idea, dtb-bug-report"])

    def test_schnappschuss_betrachtet_nur_die_eigenen_dateien_des_laufs(self):
        with tempfile.TemporaryDirectory() as t:
            for rel in ("projekt/a.md", "projekt/.git/index", "home/.claude/projects/x.jsonl",
                        "home/notiz.txt", "tmp/x", "gitconfig", "aufzeichnung-1.jsonl",
                        "wt/b.md"):
                pfad = os.path.join(t, *rel.split("/"))
                os.makedirs(os.path.dirname(pfad), exist_ok=True)
                with open(pfad, "w") as f:
                    f.write("x")
            self.assertEqual(sorted(pruefung.schnappschuss(t)),
                             ["home/notiz.txt", "projekt/a.md", "wt/b.md"])


class Leser(unittest.TestCase):
    """Der Leser der Aufzeichnung gegen die echte, bereinigte Aufzeichnung aus Phase 1."""

    PROBE = os.path.join(FIXTURES, "probe")

    def test_echte_aufzeichnung(self):
        with open(os.path.join(self.PROBE, "aufzeichnung.jsonl"), encoding="utf-8") as f:
            aufz = abschottung.lesen(f.read())
        self.assertEqual((len(aufz["ereignisse"]), aufz["unlesbar"]), (15, 0))
        self.assertEqual(aufz["init"]["model"], "claude-sonnet-5-6")
        self.assertEqual(len(aufz["init"]["skills"]), 63)
        for feld in abschottung.PFLICHTFELDER:
            self.assertIsInstance(aufz["init"][feld], list, feld)
        self.assertEqual([w["name"] for w in aufz["werkzeug_aufrufe"]],
                         ["Bash", "Bash", "Read", "Edit"])
        self.assertEqual(aufz["skill_aufrufe"], [])  # ein Slash-Start steht nicht in der Aufzeichnung
        self.assertTrue(aufz["antwort"].startswith("Idee #3 gespeichert"))
        self.assertFalse(aufz["fehler"])

    def test_slash_start_aus_dem_echten_sitzungs_protokoll(self):
        with tempfile.TemporaryDirectory() as t:
            ziel = os.path.join(t, "home", ".claude", "projects", "ordner")
            os.makedirs(ziel)
            shutil.copyfile(os.path.join(self.PROBE, "protokoll.jsonl"),
                            os.path.join(ziel, "sitzung.jsonl"))
            lauf = {"home": os.path.join(t, "home")}
            self.assertEqual(abschottung.slash_starts(lauf, {}), ["dtb-idea"])
            # nur neue Zeilen zaehlen: nach dem Stand von jetzt gibt es keinen weiteren Start
            self.assertEqual(abschottung.slash_starts(lauf, abschottung.protokoll_stand(lauf)), [])

    def test_slash_beleg_zaehlt_keinen_start_durch_das_modell(self):
        modell = {"slash_starts": [], "skill_aufrufe": ["dtb:idea"]}
        slash = {"slash_starts": ["dtb-idea"], "skill_aufrufe": ["dtb-idea"]}
        self.assertFalse(abschottung.per_slash_gestartet(modell, "dtb-idea"))
        self.assertTrue(abschottung.per_slash_gestartet(slash, "dtb:idea"))

    def test_bereinigt_auch_angeschnittene_pfade_und_token(self):
        for text, soll in (
                ("in C:\\Users\\erika\\x.md", "in ~\\x.md"), ("in C:/Users/eri", "in ~"),
                ("cat /c/Users/erika/x", "cat ~/x"), ("cat /home/erika/x", "cat ~/x"),
                ("„C:\\\\Users\\\\erika\\\\x\"", "„~\\\\x\""),
                ("Token sk-ant-oat01-AbC_d", "Token {TOKEN}"),
                ("{TEMP}/dtb-eval-1/home/.claude", "{TEMP}/dtb-eval-1/home/.claude"),
                ("projekt/home/x und src/users/x", "projekt/home/x und src/users/x")):
            self.assertEqual(abschottung.bereinigt(text), soll)
        self.assertEqual(abschottung.bereinigt("Wert geheim-1 da", "geheim-1"), "Wert {TOKEN} da")

    def test_schreibweisen_eines_pfads(self):
        self.assertEqual(abschottung.schreibweisen("C:\\Users\\x"), [
            "C:\\Users\\x", "C:/Users/x", "C:\\Users\\x", "C:\\\\Users\\\\x", "/c/Users/x"])
        self.assertNotIn("/h/home/x", abschottung.schreibweisen("/home/x"))

    def test_eingeschraenkte_regeln_bleiben_eingeschraenkt(self):
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, "skills", "dtb-eng"))
            with open(os.path.join(t, "skills", "dtb-eng", "SKILL.md"), "w", encoding="utf-8") as f:
                f.write("---\nname: dtb:eng\ndescription: x\nallowed-tools: Read, "
                        "Bash(git status:*), WebFetch, Agent\n---\n\nx\n")
            self.assertEqual(abschottung.werkzeuge_des_skills(t, "dtb:eng"),
                             ["Read", "Write", "Edit", "Glob", "Grep", "Bash(git status:*)"])


if __name__ == "__main__":
    unittest.main()
