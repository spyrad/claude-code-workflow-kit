"""Selbsttest fuer skills/dtb-worker/abschluss.py (uebernehmen, abbauen, stand).

Jeder Fall arbeitet in einem Wegwerf-Repo im Temp-Ordner mit lokalem Bare-Repo - nie ein echtes
Remote. `gh`, `hc` und `herdr-app` sind Attrappen im PATH; setUpModule belegt vorab, dass das
Programm sie findet und nicht die echten, und bricht sonst alles ab (L177). HC_TERMINAL_ID kommt nie
aus der Umgebung: jeder Aufruf setzt sie auf SITZUNG oder den Wert des Falls.

Repo-Vorlage, git-Hilfen und das nachgebaute GitHub stammen aus test_git_pruefung.py. Aufruf:

    python -m unittest discover -s scripts/tests
"""

import sys

sys.dont_write_bytecode = True

import ast
import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import fake_gh
import fake_hc
import test_git_pruefung as tg
from test_git_pruefung import W, WINDOWS, g, schreibe, sha

PROG = HIER.parents[1] / "skills" / "dtb-worker" / "abschluss.py"
SITZUNG = "t1"
M = {}  # das geladene Programm, gefuellt in setUpModule

# Code -> Test, der ihn erreicht; test_jeder_code_hat_einen_fall haelt die Tabelle vollstaendig
FAELLE = {
    0: "Merge.test_erfolg",
    2: "Aufruf.test_aufruffehler",
    11: "Merge.test_merge_laeuft_schon",
    12: "Aufruf.test_haupt_checkout_ohne_zweig",
    30: "Merge.test_nichts_eigenes",
    41: "Merge.test_konflikt_wird_abgebrochen",
    48: "Merge.test_commits_seit_der_abnahme",
    50: "Notiz.test_ungesendet",
    51: "Notiz.test_nicht_pruefbar",
    52: "Notiz.test_ende_block_nicht_eingetroffen",
    53: "Aufruf.test_pruefprogramm_fehlt",
    60: "Abbauen.test_nicht_uebernommen",
    61: "Abbauen.test_offene_aenderungen",
    62: "Tab.test_zustand_haelt_an",
    63: "Abbauen.test_ordner_bleibt_gesperrt",
    64: "Abbauen.test_zweig_nicht_loeschbar",
}

# Jede Zeichenkette im Programm, die mit - beginnt. Bewusst nicht darin: --force, -f, -D,
# --no-verify, --admin.
ERLAUBTE_SCHALTER = {
    "-", "--", "-C", "-d", "-m", "-q", "-z", "--absolute-git-dir", "--abort", "--all", "--bestaetigt",
    "--bestaetigt-ziel", "--block-eingetroffen", "--branch", "--confirmed", "--deploy-on-push",
    "--deleted", "--diff-filter=U", "--diff-filter=d", "--exclude-standard", "--first-parent",
    "--format=%H", "--git-dir", "--id", "--merges", "--name-only",
    "--no-autostash", "--no-ff", "--no-renames", "--ohne-sichtbarkeit", "--others",
    "--parents", "--porcelain", "--root", "--skip-worktree", "--slug", "--stand", "--untracked-files=all",
    "--verify", "--weg", "--work-tree",
}


def setUpModule():
    tg.setUpModule()
    attrappe = W["basis"] / "attrappe"
    fake = HIER / "fake_hc.py"
    for name in ("hc", "herdr-app"):
        if WINDOWS:
            schreibe(attrappe / f"{name}.cmd", f'@"{sys.executable}" -I -B "{fake}" {name} %*\n', crlf=True)
        else:
            schreibe(attrappe / name, f'#!/bin/sh\nexec "{sys.executable}" -I -B "{fake}" {name} "$@"\n')
            (attrappe / name).chmod(0o755)
    M["m"] = tg.lade_programm(PROG)
    grund = M["m"].laden()
    if grund:
        raise RuntimeError(grund)
    with mock.patch.dict(os.environ, W["env"], clear=True):
        for name in ("gh", "hc", "herdr-app"):
            gefunden = M["m"].P.finde_programm(name)
            if gefunden is None or Path(gefunden).parent != attrappe:
                raise RuntimeError(f"Attrappe {name} wird nicht gefunden (statt dessen: {gefunden}) - Abbruch")


class Basis(unittest.TestCase):
    nummer = 0
    pruefe = tg.Basis.pruefe

    def setUp(self):
        Basis.nummer += 1
        self.ordner = W["basis"] / f"a{Basis.nummer}"
        self.haupt, self.bare = self.ordner / "haupt", self.ordner / "r.git"
        shutil.copytree(W["basis"] / "v", self.haupt)
        shutil.copytree(W["basis"] / "v.git", self.bare)
        g(self.haupt, "remote", "set-url", "origin", self.bare.as_posix())
        self.hc = self.ordner / "hc"
        self.hc.mkdir()
        self.app()

    # --- Aufruf ---

    def prog(self, *args, root=None, sitzung=SITZUNG, path=None, konstanten=None, p_konstanten=None):
        modul = M["m"]
        env = {**W["env"], "HC_ZUSTAND": str(self.hc), "HC_TERMINAL_ID": sitzung}
        if path is not None:
            env["PATH"] = path
        werte = {"TAB_WARTE_S": 0.3, "TAB_TAKT_S": 0.05, "LOESCH_PAUSE_S": 0.05, **(konstanten or {})}
        out, err = (io.TextIOWrapper(io.BytesIO(), encoding="utf-8") for _ in range(2))
        modul.P.GIT[0] = None
        with contextlib.ExitStack() as stapel:
            stapel.enter_context(mock.patch.dict(os.environ, env, clear=True))
            for name, wert in werte.items():
                stapel.enter_context(mock.patch.object(modul, name, wert))
            for name, wert in (p_konstanten or {}).items():
                stapel.enter_context(mock.patch.object(modul.P, name, wert))
            stapel.enter_context(contextlib.redirect_stdout(out))
            stapel.enter_context(contextlib.redirect_stderr(err))
            try:
                code = modul.main([args[0], "--root", str(root or self.haupt), *map(str, args[1:])])
            except SystemExit as e:
                code = e.code
        texte = []
        for strom in (out, err):
            strom.flush()
            texte.append(strom.buffer.getvalue().decode("utf-8"))
        return tg.Ergebnis(code, *texte)

    def uebernehmen(self, *args, slug="x", weg="merge", stand=None, **k):
        stand = stand or sha(self.platz_pfad(slug))
        return self.prog("uebernehmen", "--slug", slug, "--weg", weg, "--stand", stand, *args, **k)

    def abbauen(self, *args, slug="x", **k):
        return self.prog("abbauen", "--slug", slug, *args, **k)

    def stand(self, **k):
        r = self.prog("stand", **k)
        self.pruefe(0, r)
        return r.out.strip().split("abbaubereit: ")[1]

    # --- Arbeitsplaetze ---

    def platz_pfad(self, slug="x", art="pane"):
        return self.ordner / ".dtb-worktrees" / f"{art}-{slug}"

    def commit(self, d, datei="b.txt", text="neu\n"):
        schreibe(d / datei, text)
        g(d, "add", datei)
        g(d, "commit", "-q", "-m", f"aendere {datei}")

    def platz(self, slug="x", art="pane", dateien=("b.txt",)):
        """Arbeitsplatz wie von der Start-Sequenz angelegt, je Datei ein Commit."""
        pfad = self.platz_pfad(slug, art)
        zweig = {"pane": "feature", "worker": "task"}[art] + f"/{slug}"
        g(self.haupt, "worktree", "add", "-q", str(pfad), "-b", zweig)
        for datei in dateien:
            self.commit(pfad, datei)
        return pfad

    def uebernommen(self, slug="x", **k):
        pfad = self.platz(slug, **k)
        self.pruefe(0, self.uebernehmen(slug=slug))
        return pfad

    def verwaltung(self, pfad):
        return Path(g(pfad, "rev-parse", "--absolute-git-dir").stdout.strip())

    def notiz(self, pfad, *ueberschriften, handoff=None):
        ordner = self.verwaltung(pfad)
        schreibe(ordner / "dtb-session-uebergabe.md",
                 "# Session-Uebergabe\n\n" + "".join(f"## {u}\n\nText\n\n" for u in ueberschriften))
        if handoff is not None:
            schreibe(ordner / "dtb-handoff.md", handoff)

    def worktrees(self):
        aus = g(self.haupt, "worktree", "list", "--porcelain").stdout
        return [Path(z[9:]).name for z in aus.splitlines() if z.startswith("worktree ")][1:]

    def zweige(self):
        return g(self.haupt, "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.split()

    def merges(self):
        return g(self.haupt, "rev-list", "--count", "--merges", "main").stdout.strip()

    # --- Herdr-App ---

    def app(self, terminals=(), tabs=None, szenario=""):
        """terminals: Eintraege von `hc ls`; tabs: {Kennung: [Adressen]}, ohne Angabe je Terminal einer."""
        tabs = {f"tb{t['address']}": [t["address"]] for t in terminals} if tabs is None else tabs
        fake_hc.schreiben(self.hc, {
            "szenario": szenario, "terminals": list(terminals),
            "spaces": [{"id": "sp1", "tabs": [{"id": "tbeigen", "terminals": [{"terminal": SITZUNG}]}]},
                       {"id": "sp2", "tabs": [{"id": k, "terminals": [{"terminal": a} for a in v]}
                                              for k, v in tabs.items()]}]})

    def terminal(self, adresse="t5", name="x", state="live", status="done", parent=SITZUNG, cwd=None):
        """Wie von der Start-Sequenz: Ein Terminal x laeuft im Worktree von x, jedes andere im Haupt-Checkout."""
        cwd = cwd or (self.platz_pfad() if name == "x" else self.haupt)
        t = {"address": adresse, "agent": "claude-code", "cwd": str(cwd), "state": state,
             "turn": 1, "where": "probe", "name": name, "status": status, "parent": parent}
        return {k: v for k, v in t.items() if v is not None}

    def adressen(self):
        return [t["address"] for t in fake_hc.lesen(self.hc)["terminals"]]

    def protokoll(self):
        datei = self.hc / "protokoll.jsonl"
        return [json.loads(z) for z in datei.read_text(encoding="utf-8").splitlines()] if datei.exists() else []

    def geschlossen(self):
        return [a[4] for a in self.protokoll() if a[1:3] == ["do", "tab.close"]]


class Statisch(unittest.TestCase):
    def test_jeder_code_hat_einen_fall(self):
        self.assertEqual(set(FAELLE), set(M["m"].CODES))
        for name in FAELLE.values():
            klasse, methode = name.split(".")
            self.assertTrue(callable(getattr(globals()[klasse], methode, None)), name)

    def test_codes_stehen_im_docstring(self):
        for code in M["m"].CODES:
            self.assertRegex(M["m"].__doc__, rf"(?m)^ +{code}  \S")

    def test_nur_erlaubte_schalter(self):
        baum = ast.parse(PROG.read_text(encoding="utf-8"))
        gefunden = {k.value for k in ast.walk(baum)
                    if isinstance(k, ast.Constant) and isinstance(k.value, str) and k.value.startswith("-")}
        self.assertTrue(gefunden)
        self.assertEqual(gefunden - ERLAUBTE_SCHALTER, set())

    def test_klasse_a_wie_kit_sync(self):
        text = (HIER.parents[1] / "skills" / "dtb-kit-sync" / "SKILL.md").read_text(encoding="utf-8")
        for muster in M["m"].KLASSE_A:
            self.assertIn(f"| A | `{muster}` |", text)
        self.assertEqual(text.count("\n| A | `"), len(M["m"].KLASSE_A))

    def test_klasse_a_vergleicht_je_segment(self):
        treffer = ["skills/dtb-x/SKILL.md", "skills/dtb-x/teil.md", "skills/dtb-x/a.py", "agents/a.md", "commands/dtb-a.md",
                   "output-styles/dtb-a.md"]
        andere = ["skills/dtb-x/tief/a.py", "skills/dtb-x/tief/teil.md", "skills/CLAUDE.md", "agents/tief/a.md", "commands/a.md",
                  "x/agents/a.md", "scripts/a.py"]
        self.assertEqual(M["m"].klasse_a(treffer + andere), treffer)


class Aufruf(Basis):
    def test_aufruffehler(self):
        self.platz()
        s = sha(self.platz_pfad())
        for args in (("uebernehmen", "--slug", "x", "--stand", s),                    # --weg fehlt
                     ("uebernehmen", "--slug", "x", "--stand", s, "--weg", "rebase"),
                     ("uebernehmen", "--slug", "x", "--weg", "merge"),                # --stand fehlt
                     ("uebernehmen", "--slug", "x", "--weg", "pr"),
                     ("abbauen", "--slug", "x", "--bestaetigt", "60"),
                     ("abbauen",), ("unbekannt",)):
            with self.subTest(args=args):
                self.pruefe(2, self.prog(*args))
        self.assertEqual(self.merges(), "0")

    def test_unbekannter_slug(self):
        self.pruefe(2, self.uebernehmen(slug="fremd", stand="0" * 40))

    def test_slug_mit_unzulaessigen_zeichen(self):
        self.platz()
        for slug in ("../x", "X", "x y", "-x", "x/../x", ""):
            for befehl in (("abbauen", f"--slug={slug}"),
                           ("uebernehmen", f"--slug={slug}", "--weg", "merge", "--stand", "0" * 40)):
                with self.subTest(slug=slug, befehl=befehl[0]):
                    self.pruefe(2, self.prog(*befehl))

    def test_kein_git_repo(self):
        self.pruefe(2, self.prog("stand", root=self.hc))

    def test_haupt_checkout_ohne_zweig(self):
        self.platz()
        g(self.haupt, "checkout", "-q", "--detach")
        self.pruefe(12, self.uebernehmen())
        self.pruefe(12, self.abbauen())
        self.pruefe(12, self.prog("stand"))

    def test_schreibende_laeufe_nur_im_haupt_checkout(self):
        pfad = self.platz()
        for r in (self.uebernehmen(root=pfad), self.abbauen(root=pfad)):
            self.pruefe(2, r)
            self.assertIn("nur im Haupt-Checkout", r.out)

    def test_arbeitsplatz_ohne_zweig(self):
        g(self.haupt, "worktree", "add", "-q", "--detach", str(self.platz_pfad(art="worker")))
        for r in (self.uebernehmen(stand=sha(self.haupt)), self.abbauen()):
            self.pruefe(2, r)
            self.assertIn("ohne Zweig", r.out)
        self.assertEqual(self.worktrees(), ["worker-x"])
        self.assertEqual(self.stand(), "keiner")

    def test_zwei_arbeitsplaetze_zu_einem_slug(self):
        self.platz()
        self.platz(art="worker")
        self.pruefe(2, self.abbauen())

    def test_pruefprogramm_fehlt(self):
        r = self.ohne_modul(PRUEF_PFAD=str(self.ordner / "fehlt.py"))
        self.pruefe(53, r)
        self.assertIn("nicht gefunden", r.err)

    def test_vertrag_verletzt(self):
        r = self.ohne_modul(VERTRAG=M["m"].VERTRAG + ("gibt_es_nicht",))
        self.pruefe(53, r)
        self.assertIn("gibt_es_nicht", r.err)
        kaputt = self.ordner / "kaputt.py"
        schreibe(kaputt, "def (\n")
        self.pruefe(53, self.ohne_modul(PRUEF_PFAD=str(kaputt)))

    def ohne_modul(self, **konstanten):
        """main() in einem frisch geladenen Programm, das git-pruefung.py erst noch laden muss."""
        frisch = tg.lade_programm(PROG)
        for name, wert in konstanten.items():
            setattr(frisch, name, wert)
        out, err = (io.TextIOWrapper(io.BytesIO(), encoding="utf-8") for _ in range(2))
        with mock.patch.dict(os.environ, W["env"], clear=True), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = frisch.main(["stand", "--root", str(self.haupt)])
        for strom in (out, err):
            strom.flush()
        return tg.Ergebnis(code, *(s.buffer.getvalue().decode("utf-8") for s in (out, err)))

    def test_unerwartete_ausnahme(self):
        def kaputt(*a, **k):
            raise RuntimeError("boese")
        r = self.prog("stand", p_konstanten={"git": kaputt})
        self.pruefe(2, r)
        self.assertIn("RuntimeError: boese", r.err)

    def test_als_programm(self):
        """Der echte Aufruf des Skills: eigener Prozess, -I ohne -B, kein __pycache__."""
        skills = self.ordner / "skills"
        for d in ("dtb-worker/abschluss.py", "dtb-commit-and-push/git-pruefung.py"):
            (skills / d).parent.mkdir(parents=True)
            shutil.copy(HIER.parents[1] / "skills" / d, skills / d)
        r = subprocess.run([sys.executable, "-I", str(skills / "dtb-worker" / "abschluss.py"), "stand",
                            "--root", str(self.haupt)], env=W["env"], capture_output=True)
        self.assertEqual((r.returncode, r.stdout), (0, b"CODE 0 abbaubereit: keiner\n"), r.stderr)
        self.assertEqual(list(skills.rglob("__pycache__")), [])


class Uebernommen(Basis):
    """Die Funktion „uebernommen?" in ihren Lagen."""

    def frage(self, zweig="feature/x"):
        modul = M["m"]
        with mock.patch.dict(os.environ, W["env"], clear=True):
            modul.P.GIT[0] = None
            return modul.uebernommen(modul.Ort(str(self.haupt), True), zweig)

    def test_uebernommen(self):
        self.platz()
        self.assertFalse(self.frage())
        g(self.haupt, "merge", "-q", "--no-ff", "--no-edit", "feature/x")
        self.assertTrue(self.frage())
        self.commit(self.haupt, "spaeter.txt")
        self.assertTrue(self.frage())

    def test_commit_nach_der_uebernahme(self):
        pfad = self.platz()
        g(self.haupt, "merge", "-q", "--no-ff", "--no-edit", "feature/x")
        self.commit(pfad, "c.txt")
        self.assertFalse(self.frage())

    def test_frisch_und_leer(self):
        self.platz(dateien=())
        self.assertFalse(self.frage())

    def test_nachgezogen_ohne_eigene_commits(self):
        pfad = self.platz(dateien=())
        self.commit(self.haupt, "c.txt")
        g(pfad, "merge", "-q", "main")
        self.assertFalse(self.frage())

    def test_frisch_auf_spaeter_hochgeladenem_commit(self):
        """Notiz-Commit auf main, Pane darauf, danach kommt er ueber upload/main als Merge zurueck."""
        self.commit(self.haupt, "notiz.txt")
        self.platz(dateien=())
        notiz = sha(self.haupt)
        g(self.haupt, "reset", "-q", "--hard", "HEAD~1")
        g(self.haupt, "merge", "-q", "--no-ff", "--no-edit", notiz)
        self.assertFalse(self.frage())

    def test_kein_reflog(self):
        self.platz()
        g(self.haupt, "merge", "-q", "--no-ff", "--no-edit", "feature/x")
        (self.haupt / ".git" / "logs" / "refs" / "heads" / "feature" / "x").unlink()
        self.assertFalse(self.frage())

    def test_unbekannter_zweig(self):
        self.assertFalse(self.frage("feature/fehlt"))


class Notiz(Basis):
    def test_ungesendet(self):
        pfad = self.platz()
        for ueberschriften in ((), ("Wechsel 1",), ("Wechsel 1", "Ende-Block erzeugt 2", "Wechsel 3")):
            with self.subTest(ueberschriften=ueberschriften):
                self.notiz(pfad, *ueberschriften)
                r = self.uebernehmen()
                self.pruefe(50, r)
                self.assertIn(".dtb-worktrees/pane-x", r.out)
                self.assertNotIn(self.ordner.name, r.out)
        self.assertEqual(self.merges(), "0")
        self.pruefe(50, self.uebernehmen("--bestaetigt", "51", "--bestaetigt", "52"))
        self.pruefe(0, self.uebernehmen("--bestaetigt", "50"))

    def test_nicht_pruefbar(self):
        pfad = self.platz()
        s = sha(pfad)
        (pfad / ".git").unlink()
        self.pruefe(51, self.uebernehmen(stand=s))
        self.pruefe(0, self.uebernehmen("--bestaetigt", "51", stand=s))

    def test_ende_block_nicht_eingetroffen(self):
        pfad = self.platz()
        self.notiz(pfad, "Wechsel 1", "Ende-Block erzeugt 2")
        self.pruefe(52, self.uebernehmen())
        self.notiz(pfad, "Ende-Block erzeugt 2", handoff="")
        self.pruefe(52, self.uebernehmen())
        self.assertEqual(self.merges(), "0")
        self.pruefe(0, self.uebernehmen("--bestaetigt", "52"))

    def test_ende_block_eingetroffen(self):
        pfad = self.platz()
        self.notiz(pfad, "Ende-Block erzeugt 2", handoff="WORKTREE-HANDOFF (dtb)\n")
        r = self.uebernehmen("--block-eingetroffen")
        self.pruefe(0, r)
        self.assertNotIn("Hand-off-Datei", r.err)

    def test_ende_block_nur_als_datei(self):
        """Das Senden ist gescheitert: Die Session muss die Datei selbst lesen, also nennt Lauf 1 sie."""
        pfad = self.platz()
        self.notiz(pfad, "Ende-Block erzeugt 2", handoff="WORKTREE-HANDOFF (dtb)\n")
        r = self.uebernehmen()
        self.pruefe(0, r)
        zeile, = [z for z in r.err.splitlines() if z.startswith("Hand-off-Datei: ")]
        self.assertTrue(Path(zeile[len("Hand-off-Datei: "):]).samefile(self.verwaltung(pfad) / "dtb-handoff.md"))

    def test_ungesendet_nach_der_uebernahme(self):
        pfad = self.uebernommen()
        self.assertEqual(self.stand(), "x")
        self.notiz(pfad, "Ende-Block erzeugt 1", "Wechsel 2")
        self.assertEqual(self.stand(), "keiner")
        self.pruefe(50, self.abbauen())
        self.assertTrue(pfad.exists())
        self.pruefe(0, self.abbauen("--bestaetigt", "50"))

    def test_abbau_prueft_die_zustellung_nicht(self):
        self.notiz(self.uebernommen(), "Ende-Block erzeugt 1")
        self.assertEqual(self.stand(), "x")
        self.pruefe(0, self.abbauen())


class Merge(Basis):
    def test_erfolg(self):
        self.platz()
        r = self.uebernehmen()
        self.pruefe(0, r)
        self.assertRegex(r.out, r"uebernommen: feature/x in main \([0-9a-f]{7}\) · weiter: /dtb:workflow-checkpoint\n")
        self.assertEqual(self.merges(), "1")
        self.assertTrue((self.haupt / "b.txt").exists())
        self.assertEqual(self.worktrees(), ["pane-x"])

    def test_worker_arbeitsplatz(self):
        pfad = self.platz(art="worker")
        self.pruefe(0, self.uebernehmen(stand=sha(pfad)))
        self.pruefe(0, self.abbauen())
        self.assertEqual(self.zweige(), ["main"])

    def test_zweiter_aufruf_nennt_dieselben_dateien(self):
        self.commit(self.haupt, "agents/vorher.md")
        pfad = self.platz(dateien=("skills/dtb-x/SKILL.md", "agents/a.md", "b.txt"))
        self.commit(self.haupt, "agents/daneben.md")
        g(pfad, "merge", "-q", "--no-edit", "main")
        erwartet = ["Klasse A: agents/a.md", "Klasse A: skills/dtb-x/SKILL.md"]
        for nochmal in (False, True):
            r = self.uebernehmen()
            self.pruefe(0, r)
            self.assertEqual([z for z in r.err.splitlines() if z.startswith("Klasse A")], erwartet)
            self.assertIn("weiter: /dtb:commit-and-push, dann /dtb:kit-sync sync, dann "
                          "/dtb:workflow-checkpoint\n", r.out)
            self.assertEqual("war schon uebernommen" in r.out, nochmal)
        self.assertEqual(g(self.haupt, "rev-list", "--count", "--merges", "--first-parent",
                           "main").stdout.strip(), "1")

    def test_nichts_eigenes(self):
        self.platz(dateien=())
        self.pruefe(30, self.uebernehmen())
        self.assertEqual(self.merges(), "0")

    def test_konflikt_wird_abgebrochen(self):
        self.platz(dateien=("a.txt",))
        self.commit(self.haupt, "a.txt", "anders\n")
        vorher = sha(self.haupt)
        r = self.uebernehmen()
        self.pruefe(41, r)
        self.assertIn("Konflikt: a.txt", r.err)
        self.assertEqual(sha(self.haupt), vorher)
        self.assertEqual(g(self.haupt, "status", "--porcelain").stdout, "")

    def test_uebernommen_wird_genau_der_gepruefte_commit(self):
        """Ein Tag mit dem Namen des Zweigs geht bei git vor - gemergt wird die Kennung, nicht der Name."""
        pfad = self.platz()
        g(self.haupt, "checkout", "-q", "-b", "anders")
        self.commit(self.haupt, "falsch.txt")
        g(self.haupt, "tag", "feature/x")
        g(self.haupt, "checkout", "-q", "main")
        self.pruefe(0, self.uebernehmen())
        self.assertFalse((self.haupt / "falsch.txt").exists())
        self.assertEqual(g(self.haupt, "log", "-1", "--format=%P %s").stdout.split(" ", 1)[1],
                         f"{sha(pfad)} Merge branch 'feature/x'\n")

    def test_hook_lehnt_den_merge_ab(self):
        self.platz()
        hook = self.haupt / ".git" / "hooks" / "commit-msg"
        schreibe(hook, "#!/bin/sh\necho nein >&2\nexit 1\n")
        hook.chmod(0o755)
        vorher = sha(self.haupt)
        r = self.uebernehmen()
        self.pruefe(41, r)
        self.assertIn("CODE 41 Merge abgelehnt, abgebrochen", r.out)
        self.assertIn("nein", r.err)
        self.assertEqual(sha(self.haupt), vorher)
        self.assertEqual(g(self.haupt, "status", "--porcelain").stdout, "")

    def test_offene_aenderung_verhindert_den_merge(self):
        self.platz(dateien=("a.txt",))
        schreibe(self.haupt / "a.txt", "offen\n")
        self.pruefe(41, self.uebernehmen())
        self.assertEqual((self.haupt / "a.txt").read_text(), "offen\n")

    def test_merge_laeuft_schon(self):
        self.platz()
        schreibe(self.haupt / ".git" / "MERGE_HEAD", sha(self.haupt) + "\n")
        self.pruefe(11, self.uebernehmen())

    def test_commits_seit_der_abnahme(self):
        pfad = self.platz()
        abgenommen = sha(pfad)
        self.commit(pfad, "c.txt")
        r = self.uebernehmen(stand=abgenommen)
        self.pruefe(48, r)
        self.assertIn("aendere c.txt", r.err)
        self.assertEqual(self.merges(), "0")


class PerPullRequest(Basis):
    def setUp(self):
        super().setUp()
        g(self.haupt, "remote", "set-url", "origin", tg.GITHUB_URL)
        g(self.haupt, "config", f"url.{self.bare.as_posix()}.insteadOf", tg.GITHUB_URL)
        self.gh = self.ordner / "gh"
        self.gh.mkdir()

    def pr(self, *args, szenario="gruen", neu=True, **k):
        P = M["m"].P
        if neu:
            fake_gh.neuer_zustand(self.gh, self.bare, szenario)

        def gh(*a):
            code, aus, err = fake_gh.antwort(list(a), str(self.gh))
            if code:
                raise P.GhFehler(f"gh Exit {code}", [err.strip()])
            return aus
        ziel = P.anzeige(P.ziel_kennung(self.bare.as_posix()))
        return self.uebernehmen("--bestaetigt", "24", "--bestaetigt-ziel", ziel, *args, weg="pr",
                                p_konstanten={"gh": gh, "TAKT_S": 0.02, "WARTE_S": 30}, **k)

    def test_erfolg_und_zweiter_aufruf(self):
        self.platz(dateien=("agents/a.md",))
        for neu in (True, False):
            r = self.pr(neu=neu)
            self.pruefe(0, r)
            self.assertIn("weiter: /dtb:kit-sync sync, dann /dtb:workflow-checkpoint\n", r.out)
            self.assertIn("Klasse A: agents/a.md", r.err)
            self.assertIn("/pull/1", r.err)
            self.assertEqual(self.merges(), "1")
        self.assertEqual(self.stand(), "x")
        self.pruefe(0, self.abbauen())
        self.assertEqual(self.zweige(), ["main"])

    def test_haupt_checkout_mit_eigenen_commits(self):
        """Der Checkpoint committet Notizen, ohne sie hochzuladen: nachgezogen wird dann per Merge, und
        der Merge-Commit von GitHub liegt nicht auf der Erst-Eltern-Kette des lokalen Zweigs."""
        self.platz(dateien=("agents/a.md",))
        self.commit(self.haupt, "notiz.txt")
        for neu in (True, False):
            r = self.pr(neu=neu)
            self.pruefe(0, r)
            self.assertIn("weiter: /dtb:kit-sync sync, dann /dtb:workflow-checkpoint\n", r.out)
            self.assertEqual([z for z in r.err.splitlines() if z.startswith("Klasse A")],
                             ["Klasse A: agents/a.md"])
        self.assertEqual(self.stand(), "x")
        self.pruefe(0, self.abbauen())
        self.assertEqual(self.zweige(), ["main"])

    def test_uebernommen_aber_nicht_nachgezogen(self):
        """Auf GitHub uebernommen, lokal noch nicht: kein Abbau, der Zweig waere hier nirgends enthalten."""
        self.platz(dateien=("a.txt",))
        schreibe(self.haupt / "a.txt", "offen\n")
        self.pruefe(45, self.pr())
        self.assertEqual(self.stand(), "keiner")
        self.pruefe(60, self.abbauen())

    def test_ohne_klasse_a(self):
        self.platz()
        self.assertIn("weiter: /dtb:workflow-checkpoint\n", self.pr().out)

    def test_stopp_wird_durchgereicht(self):
        self.platz()
        r = self.pr(szenario="rot")
        self.pruefe(40, r)
        self.assertIn("Pruefung rot in Pull Request #1", r.out)
        self.assertIn("rot: lint", r.err)
        self.assertEqual(self.merges(), "0")

    def test_deploy_wird_weitergereicht(self):
        self.platz()
        self.pruefe(25, self.pr("--deploy-on-push"))
        self.pruefe(0, self.pr("--deploy-on-push", "--bestaetigt", "25"))

    def test_aufruffehler_von_pr(self):
        """--bestaetigt-ziel ohne 24 ist ein Aufruffehler von pr; stand kein Commit ebenso."""
        self.platz()
        self.pruefe(2, self.pr(stand="main"))

    def test_eigene_bestaetigung_bleibt_hier(self):
        self.notiz(self.platz(), "Ende-Block erzeugt 1")
        self.pruefe(52, self.pr())
        self.pruefe(0, self.pr("--bestaetigt", "52"))

    def test_bestaetigung_46_geht_weiter(self):
        self.platz()
        self.pruefe(46, self.pr(szenario="ruecknahme"))
        fake_gh.schreiben(self.gh, {**fake_gh.lesen(self.gh), "szenario": "gruen"})
        self.pruefe(46, self.pr(neu=False))
        self.pruefe(0, self.pr("--bestaetigt", "46", neu=False))


class Abbauen(Basis):
    def test_ohne_tab(self):
        pfad = self.uebernommen()
        spitze = sha(pfad)
        r = self.abbauen()
        self.pruefe(0, r)
        self.assertEqual(r.out, "CODE 0 abgebaut: x (Tab keiner, Worktree .dtb-worktrees/pane-x entfernt, "
                                f"Zweig feature/x geloescht, Spitze {spitze[:12]})\n")
        self.assertFalse(pfad.exists())
        self.assertEqual((self.worktrees(), self.zweige()), ([], ["main"]))
        self.assertEqual(self.abbauen().out, "CODE 0 nichts abzubauen: x\n")

    def test_nicht_uebernommen(self):
        pfad = self.platz()
        self.pruefe(60, self.abbauen())
        self.pruefe(0, self.uebernehmen())
        self.commit(pfad, "c.txt")
        self.pruefe(60, self.abbauen())
        self.assertTrue(pfad.exists())
        self.assertEqual(self.protokoll(), [])

    def test_offene_aenderungen(self):
        pfad = self.uebernommen()
        self.app([self.terminal()])
        schreibe(pfad / "offen.txt", "x\n")
        r = self.abbauen()
        self.pruefe(61, r)
        self.assertIn("offen.txt", r.err)
        self.assertTrue((pfad / "offen.txt").exists())
        self.assertEqual(self.geschlossen(), [])

    def test_neue_datei_trotz_git_einstellung(self):
        pfad = self.uebernommen()
        g(self.haupt, "config", "status.showUntrackedFiles", "no")
        schreibe(pfad / "tief" / "neu.txt", "x\n")
        r = self.abbauen()
        self.pruefe(61, r)
        self.assertIn("tief/neu.txt", r.err)
        self.assertTrue((pfad / "tief" / "neu.txt").exists())

    def test_ignorierte_dateien_halten_nicht_auf(self):
        pfad = self.uebernommen(dateien=(".gitignore",))
        schreibe(self.haupt / ".git" / "info" / "exclude", "bau/\n")
        schreibe(pfad / "bau" / "x.o", "x\n")
        self.pruefe(0, self.abbauen())
        self.assertFalse(pfad.exists())

    def test_worktree_schon_weg(self):
        self.uebernommen()
        g(self.haupt, "worktree", "remove", str(self.platz_pfad()))
        r = self.abbauen()
        self.pruefe(0, r)
        self.assertIn("war schon weg", r.out)
        self.assertEqual(self.zweige(), ["main"])

    def test_ordner_von_hand_geloescht(self):
        """Registriert, aber kein Ordner: die Notiz ist nicht pruefbar, das entscheidet der Mensch."""
        shutil.rmtree(self.uebernommen(), onerror=lambda f, p, i: (os.chmod(p, 0o700), f(p)))
        self.pruefe(51, self.abbauen())
        self.pruefe(0, self.abbauen("--bestaetigt", "51"))
        self.assertEqual((self.worktrees(), self.zweige()), ([], ["main"]))

    def test_fremde_arbeitsplaetze_bleiben(self):
        """Auch ein Arbeitsplatz, dessen Ordner gerade fehlt, behaelt seine Registrierung."""
        self.platz("y").rename(self.ordner / "verschoben")
        self.uebernommen()
        self.pruefe(0, self.abbauen())
        self.assertEqual(self.worktrees(), ["pane-y"])

    def rest(self):
        """Ordner ohne Registrierung, wie ihn git nach einer Sperre hinterlaesst: ein Teil der Dateien
        des Zweigs, schreibgeschuetzt."""
        pfad = self.uebernommen(dateien=("tief/rest.txt", "b.txt"))
        g(self.haupt, "worktree", "remove", str(pfad))
        schreibe(pfad / "tief" / "rest.txt", "neu\n")
        os.chmod(pfad / "tief" / "rest.txt", 0o400)
        return pfad

    def test_ordnerrest_wird_entfernt(self):
        pfad = self.rest()
        self.pruefe(0, self.abbauen())
        self.assertFalse(pfad.exists())

    def test_ordnerrest_mit_ignorierten_dateien(self):
        """git hat die .gitignore schon geloescht, die ignorierten Dateien liegen noch."""
        pfad = self.platz(dateien=("b.txt",))
        self.commit(pfad, "tief/.gitignore", "bau/\n")
        self.pruefe(0, self.uebernehmen())
        g(self.haupt, "worktree", "remove", str(pfad))
        schreibe(pfad / "tief" / "bau" / "x.o", "x\n")
        self.pruefe(0, self.abbauen())
        self.assertFalse(pfad.exists())

    def test_ordnerrest_mit_eigener_arbeit_bleibt(self):
        """Der Ordner war beim Entfernen der Registrierung weg (prune) und ist mit Arbeit zurueck."""
        pfad = self.rest()
        for datei, text in (("neu.txt", "Arbeit\n"), ("b.txt", "geaendert\n")):
            with self.subTest(datei=datei):
                schreibe(pfad / datei, text)
                r = self.abbauen()
                self.pruefe(63, r)
                self.assertIn("nicht aus dem Zweig", r.out)
                self.assertEqual(r.err.splitlines()[1:], [datei])
                self.assertEqual((pfad / datei).read_text(), text)
                self.assertIn("feature/x", self.zweige())
                (pfad / datei).unlink()
        self.pruefe(0, self.abbauen())

    def test_arbeitsplatz_eines_nachbar_repos_bleibt(self):
        """.dtb-worktrees/ teilen sich alle Repos eines Ordners."""
        pfad = self.uebernommen()
        g(self.haupt, "worktree", "remove", str(pfad))
        nachbar = self.ordner / "nachbar"
        shutil.copytree(W["basis"] / "v", nachbar)
        g(nachbar, "worktree", "add", "-q", str(pfad), "-b", "feature/x")
        self.commit(pfad, "nachbar.txt")
        self.pruefe(63, self.abbauen())
        self.assertTrue((pfad / "nachbar.txt").exists())
        self.assertEqual(g(pfad, "status", "--porcelain").stdout, "")

    def test_ordnerrest_ohne_zweig_bleibt(self):
        pfad = self.rest()
        g(self.haupt, "branch", "-D", "feature/x")
        self.pruefe(63, self.abbauen())
        self.assertTrue((pfad / "tief" / "rest.txt").exists())

    def test_ordnerrest_eines_nicht_uebernommenen_zweigs_bleibt(self):
        pfad = self.platz()
        g(self.haupt, "worktree", "remove", str(pfad))
        schreibe(pfad / "rest.txt", "x\n")
        self.pruefe(60, self.abbauen())
        self.assertTrue((pfad / "rest.txt").exists())

    def test_ordner_bleibt_gesperrt(self):
        self.rest()
        versuche = []

        def gesperrt(pfad):
            versuche.append(pfad)
            raise PermissionError("gesperrt")
        r = self.abbauen(konstanten={"baum_loeschen": gesperrt})
        self.pruefe(63, r)
        self.assertEqual(len(versuche), 4)
        self.assertIn("feature/x", self.zweige())
        self.pruefe(0, self.abbauen())

    def test_loeschfehler_ausserhalb_des_loeschens(self):
        """rmtree meldet auch os.open und os.scandir an die Fehlerbehandlung (Linux, Ordner ohne
        Leserecht) - wiederholt wird nur ein Loeschen, sonst wuerde aus 63 ein Aufruffehler."""
        pfad = self.rest()
        echt = shutil.rmtree

        def rmtree(p, *a, onerror=None, onexc=None, **k):
            if Path(p) != pfad:  # der Index auf Zeit
                return echt(p, *a, onerror=onerror, **k)
            try:
                raise PermissionError("kein Leserecht")
            except PermissionError as e:
                (onexc or onerror)(os.open, str(p), e if onexc else sys.exc_info())
        with mock.patch.object(shutil, "rmtree", rmtree):
            r = self.abbauen()
        self.pruefe(63, r)
        self.assertIn("kein Leserecht", r.err)
        self.assertTrue(pfad.exists())

    @unittest.skipUnless(WINDOWS, "nur Windows sperrt offene Dateien")
    def test_echte_sperre(self):
        pfad = self.uebernommen()
        with open(pfad / "b.txt"):
            self.pruefe(63, self.abbauen())
            self.assertEqual(self.worktrees(), [])
        self.pruefe(0, self.abbauen())
        self.assertFalse(pfad.exists())

    def test_gesperrter_worktree_bleibt(self):
        """`git worktree lock`: git verweigert, die Registrierung bleibt - kein Loeschen am git vorbei."""
        pfad = self.uebernommen()
        g(self.haupt, "worktree", "lock", str(pfad))
        self.pruefe(63, self.abbauen())
        self.assertTrue((pfad / "b.txt").exists())

    def test_arbeitsplatz_an_anderem_ort_wird_nicht_von_hand_geloescht(self):
        pfad = self.ordner / "woanders" / "pane-x"
        g(self.haupt, "worktree", "add", "-q", str(pfad), "-b", "feature/x")
        self.commit(pfad)
        self.pruefe(0, self.uebernehmen(stand=sha(pfad)))
        echtes_git = M["m"].P.git

        def git(root, *a, **k):  # remove loescht nur die Registrierung, wie bei einer Sperre
            r = echtes_git(root, *a, **k)
            if a[:2] == ("worktree", "remove"):
                schreibe(pfad / "rest.txt", "x\n")
                r.returncode = 255
            return r
        self.pruefe(63, self.abbauen(p_konstanten={"git": git}))
        self.assertTrue((pfad / "rest.txt").exists())

    def test_zweig_nicht_loeschbar(self):
        self.uebernommen()
        schreibe(self.haupt / ".git" / "refs" / "heads" / "feature" / "x.lock", "")
        self.pruefe(64, self.abbauen())
        self.assertEqual(self.worktrees(), [])
        (self.haupt / ".git" / "refs" / "heads" / "feature" / "x.lock").unlink()
        self.pruefe(0, self.abbauen())


class Tab(Basis):
    def setUp(self):
        super().setUp()
        self.pfad = self.uebernommen()

    def haelt_an(self, text="", **k):
        r = self.abbauen(**k)
        self.pruefe(62, r)
        self.assertIn(text, r.out)
        self.assertEqual(self.worktrees(), ["pane-x"])
        self.assertTrue(self.pfad.exists())
        return r

    # --- ohne Halt ---

    def test_kein_hc(self):
        r = self.abbauen(path=W["nur_git"])
        self.pruefe(0, r)
        self.assertIn("Tab keiner", r.out)

    def test_kein_terminal_dieses_namens(self):
        self.app([self.terminal("t7", "y"), self.terminal("t8", None, status=None, parent=None)])
        self.pruefe(0, self.abbauen())
        self.assertEqual((self.geschlossen(), self.adressen()), ([], ["t7", "t8"]))

    def test_nur_beendete_eintraege(self):
        self.app([self.terminal("t5", state="finished", status=None),
                  self.terminal("t6", state="finished", status=None, parent="t9")], tabs={})
        self.pruefe(0, self.abbauen())
        self.assertEqual((self.geschlossen(), self.adressen()), ([], ["t6"]))

    def test_tab_wird_geschlossen(self):
        for status in ("done", "idle"):
            with self.subTest(status=status):
                if not self.pfad.exists():
                    g(self.haupt, "commit", "-q", "--allow-empty", "-m", "weiter")
                    self.pfad = self.uebernommen(dateien=(f"{status}.txt",))
                (self.hc / "protokoll.jsonl").unlink(missing_ok=True)
                self.app([self.terminal("t4", state="finished", status=None),
                          self.terminal("t5", status=status, cwd=self.pfad)],
                         tabs={"tba": ["t3"], "adopt:tb:t5": ["t5"], "tbb": ["t33"]})
                r = self.abbauen()
                self.pruefe(0, r)
                self.assertIn("(Tab zu, ", r.out)
                self.assertEqual((self.geschlossen(), self.adressen()), (["adopt:tb:t5"], []))

    def test_langer_slug(self):
        slug = "a" * 40
        self.uebernommen(slug, dateien=("lang.txt",))
        self.app([self.terminal(name="a" * 32, cwd=self.platz_pfad(slug))])
        self.pruefe(0, self.abbauen(slug=slug))
        self.assertEqual(self.geschlossen(), ["tbt5"])

    # --- Halt ---

    def test_zustand_haelt_an(self):
        for status in ("working", "blocked", "error", "neu", None, ""):
            with self.subTest(status=status):
                self.app([self.terminal(status=status)])
                self.haelt_an(status or "keinen Zustand")
        self.assertEqual(self.geschlossen(), [])

    def test_fremdes_terminal(self):
        self.app([self.terminal(parent="t9")])
        self.haelt_an("kein von dieser Session gestartetes Terminal x")
        self.app([self.terminal(parent=None)])
        self.haelt_an("kein von dieser Session gestartetes Terminal x")
        self.app([self.terminal()])
        self.haelt_an("HC_TERMINAL_ID", sitzung="")
        self.app([self.terminal(parent="")])
        self.haelt_an("HC_TERMINAL_ID", sitzung="")
        self.assertEqual(self.geschlossen(), [])

    def test_terminal_eines_anderen_arbeitsplatzes(self):
        """Zwei Slugs mit denselben ersten 32 Zeichen: Der Tab des ersten ist zu, der des zweiten wartet."""
        eins, zwei = "a" * 32 + "-eins", "a" * 32 + "-zwei"
        self.uebernommen(eins, dateien=("eins.txt",))
        self.platz(zwei, dateien=("zwei.txt",))
        self.app([self.terminal(name="a" * 32, cwd=self.platz_pfad(zwei))])
        r = self.abbauen(slug=eins)
        self.pruefe(62, r)
        self.assertIn("anderen Ordner", r.out)
        ohne = self.terminal(name="a" * 32)
        del ohne["cwd"]
        self.app([ohne])
        self.pruefe(62, self.abbauen(slug=eins))
        self.assertEqual(self.geschlossen(), [])
        self.assertTrue(self.platz_pfad(eins).exists())

    def test_mehrere_laufende_terminals(self):
        self.app([self.terminal("t5"), self.terminal("t6")])
        self.haelt_an("mehrere")

    def test_weiteres_terminal_im_arbeitsordner(self):
        (self.pfad / "tief").mkdir()
        self.app([self.terminal(), self.terminal("t6", "server", status=None, cwd=self.pfad / "tief")])
        self.assertIn("t6", self.haelt_an("weiteres Terminal").err)
        self.app([self.terminal(), self.terminal("t6", "server", state="finished", cwd=self.pfad),
                  self.terminal("far/t6", "server", cwd=self.pfad),
                  self.terminal("t7", "nachbar", cwd=str(self.pfad) + "-2")])
        self.pruefe(0, self.abbauen())

    def test_herdr_app_fehlt(self):
        self.app([self.terminal()])
        echt = M["m"].P.finde_programm
        self.haelt_an("herdr-app fehlt",
                      p_konstanten={"finde_programm": lambda n: None if n == "herdr-app" else echt(n)})

    def test_kein_tab_nur_mit_diesem_terminal(self):
        self.app([self.terminal()], tabs={"tba": ["t5", "t34"]})
        self.haelt_an("weitere Terminals")
        self.app([self.terminal()], tabs={"tba": ["t55"], "far/tbc": ["far/t5"]})
        self.haelt_an("kein Tab")
        self.assertEqual(self.geschlossen(), [])

    def test_unbrauchbare_kennungen(self):
        self.app([self.terminal("--all")])
        self.haelt_an("unbrauchbare Kennung")
        for kennung in ("-x", ""):
            self.app([self.terminal()], tabs={kennung: ["t5"]})
            self.haelt_an("unbrauchbare Kennung")
        self.assertEqual(self.geschlossen(), [])

    def test_werkzeug_antwortet_nicht_richtig(self):
        for szenario, text in (("muell", "nicht lesbar"), ("fehler", "hc: Exit 1"),
                               ("zu_scheitert", "herdr-app: Exit 1"),
                               ("laeuft_weiter", "laeuft nach dem Schliessen weiter")):
            with self.subTest(szenario=szenario):
                self.app([self.terminal()], szenario=szenario)
                self.haelt_an(text)

    def test_zeitlimit(self):
        self.app([self.terminal()], szenario="haengt")
        self.haelt_an("keine Antwort", konstanten={"WERKZEUG_S": 0.5})

    def test_zweiter_aufruf_nach_dem_schliessen(self):
        """Tab zu, Worktree noch da: der naechste Aufruf macht dort weiter."""
        self.app([self.terminal()])
        g(self.haupt, "worktree", "lock", str(self.pfad))
        self.pruefe(63, self.abbauen())
        g(self.haupt, "worktree", "unlock", str(self.pfad))
        self.pruefe(0, self.abbauen())
        self.assertEqual(self.geschlossen(), ["tbt5"])


class Stand(Basis):
    def test_kein_arbeitsplatz(self):
        self.assertEqual(self.stand(), "keiner")

    def test_nur_uebernommene(self):
        self.uebernommen("fertig")
        self.uebernommen("auch-fertig", dateien=("c.txt",))
        self.platz("leer", dateien=())
        self.platz("offen", dateien=("d.txt",))
        nachgezogen = self.platz("nachgezogen", dateien=())
        self.commit(self.haupt, "e.txt")
        g(nachgezogen, "merge", "-q", "main")
        g(self.haupt, "worktree", "add", "-q", str(self.ordner / "sonst"), "-b", "sonst")
        self.assertEqual(sorted(self.stand().split(", ")), ["auch-fertig", "fertig"])

    def test_aus_einem_verlinkten_worktree(self):
        pfad = self.uebernommen("eins")
        self.uebernommen("zwei", dateien=("c.txt",))
        self.assertEqual(self.stand(root=pfad), "zwei")

    def test_liest_nur(self):
        self.uebernommen()
        vorher = (g(self.haupt, "for-each-ref").stdout, self.worktrees())
        self.stand()
        self.assertEqual((g(self.haupt, "for-each-ref").stdout, self.worktrees()), vorher)
        self.assertEqual(self.protokoll(), [])


if __name__ == "__main__":
    unittest.main()
