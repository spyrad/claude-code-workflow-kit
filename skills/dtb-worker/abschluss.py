"""abschluss.py - Abschluss eines Arbeitsplatzes nach der Diff-Abnahme (dtb:worker „Abschluss").

Faehrt die feste Folge nach dem Ja des Menschen in zwei Laeufen und haelt bei jedem Zweifel an.
Lauf 1 (uebernehmen) startet dtb:worker, Lauf 2 (abbauen) der Checkpoint nach dem Sichern.
Dazwischen bleibt der Worktree als Beweismittel stehen.

Gegen-Hinweis (Kopplung): Das Programm gehoert `dtb:worker` und wird von `dtb:workflow-checkpoint`
(Schritt 5c) mitgenutzt - Unterbefehle und Codes nur mit beiden Seiten aendern. Es laedt
`../dtb-commit-and-push/git-pruefung.py` als Modul; die genutzten Namen stehen in VERTRAG.

Aufruf
------
  python abschluss.py uebernehmen --root {haupt-checkout} --slug {slug} --stand {commit}
                                  --weg pr|merge [--deploy-on-push] [--block-eingetroffen]
                                  [--bestaetigt N]... [--bestaetigt-ziel {host/pfad}]
      Uebergabe-Notiz pruefen, den Zweig uebernehmen (pr: ueber `git-pruefung.py pr`, merge:
      `git merge --no-ff`), Klasse-A-Dateien nennen. --stand ist der abgenommene Commit, in
      beiden Wegen Pflicht. --weg hat keinen Default: ein vergessener Schalter mergte sonst
      lokal an der Pflicht-Pruefung vorbei. --bestaetigt 50|51|52 gilt hier, 21|24|25|46 geht
      an `pr` weiter. Bash-Zeitgrenze des Aufrufs: 600 s.

  python abschluss.py abbauen --root {haupt-checkout} --slug {slug} [--bestaetigt 50|51]
      Tab schliessen, Worktree entfernen, Zweig loeschen - nur fuer einen uebernommenen Zweig
      und einen Worktree ohne offene Aenderungen. Nie mit Gewalt. HC_TERMINAL_ID nennt die
      eigene Session: geschlossen wird nur ein Tab, den sie gestartet hat.

  python abschluss.py stand --root {root}
      Rein lesend: `CODE 0 abbaubereit: {slug, ...|keiner}`.

Beide Laeufe sind wiederholbar, Erledigtes wird uebersprungen. Der Stand kommt aus Tatsachen
(git, hc), nie aus einer eigenen Zustandsdatei.

Ausgabe
-------
  stdout: genau eine Zeile `CODE {n} {kurzgrund}`
  stderr: Details (Dateien, Links, Meldungen der Werkzeuge)

Exit-Codes
----------
   0  ok: uebernommen, abgebaut, nichts abzubauen, abbaubereit
   2  Aufruffehler (auch: verlinkter Worktree als --root, unbekannter Slug, Arbeitsplatz ohne Zweig)
  11  im Haupt-Checkout laeuft Merge, Rebase, Cherry-Pick oder Revert
  12  Haupt-Checkout steht auf keinem Zweig
  30  nichts zu uebernehmen, der Zweig hat nichts Eigenes
  41  Konflikt oder abgelehnter Merge (--weg merge); ein eigener Merge ist abgebrochen
  48  der Zweig steht nicht auf dem abgenommenen Commit
  50  ungesendete Uebergabe-Notiz im Arbeitsplatz
  51  Uebergabe-Notiz nicht pruefbar (Verwaltungsordner nicht aufloesbar)
  52  Ende-Block erzeugt, aber hier nicht eingetroffen (nur uebernehmen)
  53  git-pruefung.py fehlt oder passt nicht dazu -> /dtb:kit-sync
  60  der Zweig ist nicht uebernommen
  61  der Worktree hat offene Aenderungen
  62  der Tab laesst sich nicht sicher schliessen - von Hand schliessen, dann derselbe Aufruf
  63  der Worktree-Ordner laesst sich nicht entfernen
  64  der Zweig laesst sich nicht loeschen
  Mit --weg pr kommen alle Codes von `git-pruefung.py pr` unveraendert durch (siehe dort).

Unter Windows mit Python 3.7 loescht das Programm keinen Ordnerrest (Code 63): rmtree folgte dort
Junctions und loeschte deren Ziel.

Bekannte Luecke: Ein leerer, per Fast-Forward nachgezogener Zweig gilt als uebernommen, wenn genau
dieser Commit spaeter ueber einen anderen Zweig hineinkam. Verloren geht dabei nichts.

Notbremse: die installierte Datei ~/.claude/skills/dtb-worker/abschluss.py entfernen. Der
Checkpoint ueberspringt den Abbau dann still, Lauf 1 meldet „Pruefprogramm fehlt".
"""

import argparse
import contextlib
import fnmatch
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # der Skill ruft ohne -B auf; kein __pycache__ neben git-pruefung.py

PRUEF_PFAD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "dtb-commit-and-push", "git-pruefung.py")
# Was dieses Programm aus git-pruefung.py nutzt. Fehlt etwas (halber kit-sync) -> Code 53.
VERTRAG = ("finde_programm", "git", "git_root", "pfad_aufloesen", "sonderzustaende", "enthalten",
           "commits", "abgenommen_pruefen", "melde", "Stopp", "main")

CODES = {
    0: "ok", 2: "Aufruffehler", 11: "Sonderzustand im Haupt-Checkout", 12: "detached HEAD",
    30: "nichts zu uebernehmen", 41: "Konflikt", 48: "nicht der abgenommene Commit",
    50: "ungesendete Notiz", 51: "Notiz nicht pruefbar", 52: "Ende-Block nicht eingetroffen",
    53: "Pruefprogramm fehlt", 60: "nicht uebernommen", 61: "offene Aenderungen",
    62: "Tab nicht geschlossen", 63: "Worktree nicht entfernt", 64: "Zweig nicht geloescht",
}
EIGENE_BESTAETIGUNGEN = (50, 51, 52)
PR_BESTAETIGUNGEN = (21, 24, 25, 46)

# Woertlich aus dtb:kit-sync (Klasse A) - Aenderung dort hier mitziehen
KLASSE_A = ("skills/dtb-*/SKILL.md", "skills/dtb-*/*.py", "agents/*.md", "commands/dtb-*.md",
            "output-styles/dtb-*.md")

# Ordner-Vorsatz -> Zweig-Vorsatz (dtb:pane-start, dtb:worker)
ARTEN = {"pane": "feature", "worker": "task"}
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")

WERKZEUG_S = 15      # je Aufruf von hc bzw. herdr-app
TAB_WARTE_S = 20     # bis das Terminal nach dem Schliessen beendet ist
TAB_TAKT_S = 1
LOESCH_VERSUCHE = 4  # insgesamt, fuer den Ordnerrest (Datei-Sperren unter Windows)
LOESCH_PAUSE_S = 3

P = None  # git-pruefung.py als Modul, gesetzt von laden()


# ---------------------------------------------------------------------------
# Ausgabe und Laden
# ---------------------------------------------------------------------------

def ausgabe(code, grund, details=()):
    """Wie melde() aus git-pruefung.py - auch dann verfuegbar, wenn das Modul fehlt."""
    for zeile in details:
        sys.stderr.write(zeile + "\n")
    sys.stdout.write(f"CODE {code} {grund}\n")
    sys.stdout.flush()
    sys.stderr.flush()
    return code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        ausgabe(2, "Aufruffehler", [message])
        sys.exit(2)


def laden():
    """git-pruefung.py laden und gegen VERTRAG pruefen; None bei Erfolg, sonst der Grund."""
    global P
    if not os.path.isfile(PRUEF_PFAD):
        return "git-pruefung.py nicht gefunden"
    try:
        spec = importlib.util.spec_from_file_location("git_pruefung", PRUEF_PFAD)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
    except Exception as e:
        return f"git-pruefung.py nicht ladbar: {type(e).__name__}: {e}"
    fehlt = [n for n in VERTRAG if not hasattr(modul, n)]
    if fehlt:
        return "git-pruefung.py passt nicht, es fehlt: " + ", ".join(fehlt)
    P = modul
    return None


def zeilen(text, n=6):
    return [z for z in text.splitlines() if z.strip()][:n]


# ---------------------------------------------------------------------------
# Arbeitsplaetze
# ---------------------------------------------------------------------------

def gleich(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def innerhalb(pfad, ordner):
    p, o = (os.path.normcase(os.path.realpath(x)) for x in (pfad, ordner))
    return p == o or p.startswith(o.rstrip(os.sep) + os.sep)


def worktrees(root):
    """Eintraege von `git worktree list` als (Pfad, Zweig oder None); der erste ist der Haupt-Checkout."""
    r = P.git(root, "worktree", "list", "--porcelain")
    if r.returncode != 0:
        raise P.Stopp(2, "Aufruffehler", zeilen(r.stderr))
    liste = []
    for zeile in r.stdout.splitlines():
        if zeile.startswith("worktree "):
            liste.append([P.pfad_aufloesen(zeile[len("worktree "):]), None])
        elif zeile.startswith("branch refs/heads/") and liste:
            liste[-1][1] = zeile[len("branch refs/heads/"):]
    if not liste:
        raise P.Stopp(2, "Aufruffehler", ["git worktree list: keine Eintraege"])
    return [tuple(e) for e in liste]


class Ort:
    """Haupt-Checkout, Standard-Zweig und die verlinkten Worktrees eines Repos."""

    def __init__(self, root, schreibend):
        self.aufruf = P.git_root(P.pfad_aufloesen(root))
        eintraege = worktrees(self.aufruf)
        self.haupt, self.standard = eintraege[0]
        self.weitere = eintraege[1:]
        if schreibend and not gleich(self.aufruf, self.haupt):
            raise P.Stopp(2, "Aufruffehler (nur im Haupt-Checkout)", [f"Haupt-Checkout: {self.haupt}"])
        if self.standard is None:
            raise P.Stopp(12, "detached HEAD")

    def konvention(self, art, slug):
        return os.path.join(os.path.dirname(self.haupt), ".dtb-worktrees", f"{art}-{slug}")

    def registriert(self, pfad):
        return any(gleich(p, pfad) for p, _ in worktrees(self.haupt)[1:])

    def spitze(self, zweig):
        """Commit des Zweigs oder None, wenn es ihn nicht gibt."""
        r = P.git(self.haupt, "rev-parse", "--verify", "-q", f"refs/heads/{zweig}")
        return r.stdout.strip() if r.returncode == 0 else None

    def anzeige(self, pfad):
        """Pfad relativ zum Elternordner des Haupt-Checkouts - nie ein Benutzerpfad auf stdout."""
        with contextlib.suppress(ValueError):  # anderes Laufwerk
            rel = os.path.relpath(pfad, os.path.dirname(self.haupt))
            if not rel.startswith(".."):
                return rel.replace(os.sep, "/")
        return os.path.basename(pfad)


class Platz:
    def __init__(self, pfad, zweig, registriert):
        self.pfad, self.zweig, self.registriert = pfad, zweig, registriert


def slug_pruefen(slug):
    if not SLUG.fullmatch(slug):
        raise P.Stopp(2, "Aufruffehler (ungueltiger Slug)")


def platz_finden(ort, slug):
    """Der registrierte Arbeitsplatz des Slugs oder None."""
    treffer = [(p, z) for p, z in ort.weitere if os.path.basename(p) in [f"{a}-{slug}" for a in ARTEN]]
    if len(treffer) > 1:
        raise P.Stopp(2, f"Aufruffehler (zwei Arbeitsplaetze zu {slug})", [p for p, _ in treffer])
    if not treffer:
        return None
    pfad, zweig = treffer[0]
    if zweig is None:
        raise P.Stopp(2, "Arbeitsplatz ohne Zweig, Abschluss nach dtb:worker Schritt 9", [pfad])
    return Platz(pfad, zweig, True)


def rest_finden(ort, slug):
    """Was nach einem Teilerfolg noch steht: Ordner oder Zweig nach Konvention, sonst None."""
    reste = [Platz(ort.konvention(art, slug), f"{vorsatz}/{slug}", False)
             for art, vorsatz in ARTEN.items()]
    reste = [r for r in reste if os.path.lexists(r.pfad) or ort.spitze(r.zweig)]
    if len(reste) > 1:
        raise P.Stopp(2, f"Aufruffehler (zwei Arbeitsplaetze zu {slug})", [r.zweig for r in reste])
    return reste[0] if reste else None


# ---------------------------------------------------------------------------
# Tatsachen: uebernommen? Notiz gesendet?
# ---------------------------------------------------------------------------

def merge_commit(ort, spitze):
    """(Merge-Commit, sein erster Elternteil), der genau diese Spitze in den Standard-Zweig geholt
    hat, sonst None. Beide Wege erzeugen einen auf der Erst-Eltern-Kette. Bei --weg pr ist es die Kette
    auf GitHub: Hat der Haupt-Checkout eigene Commits, wird er per Merge nachgezogen, und der Commit
    liegt lokal auf der zweiten Seite. Er zaehlt nur, wenn der lokale Zweig ihn schon enthaelt."""
    lokal, fern = f"refs/heads/{ort.standard}", f"refs/remotes/origin/{ort.standard}"
    ketten = [lokal]
    if P.git(ort.haupt, "rev-parse", "--verify", "-q", fern).returncode == 0:
        ketten.append(fern)
    for kette in ketten:
        r = P.git(ort.haupt, "rev-list", "--first-parent", "--merges", "--parents", kette)
        if r.returncode != 0:
            raise P.Stopp(2, "Aufruffehler", zeilen(r.stderr))
        for zeile in r.stdout.splitlines():
            teile = zeile.split()
            if len(teile) > 2 and teile[2] == spitze and P.enthalten(ort.haupt, teile[0], lokal):
                return teile[0], teile[1]
    return None


def uebernommen(ort, zweig):
    """Beide Bedingungen muessen gelten. Der Merge-Commit allein traefe eine frische Pane auf einem
    Notiz-Commit, der spaeter ueber upload/{standard} hineinkam; der Reflog allein einen frischen,
    nur nachgezogenen Zweig. Ein nicht lesbarer Reflog zaehlt als „nicht uebernommen"."""
    spitze = ort.spitze(zweig)
    if spitze is None or merge_commit(ort, spitze) is None:
        return False
    r = P.git(ort.haupt, "reflog", "show", "--format=%H", f"refs/heads/{zweig}")
    return r.returncode == 0 and len(r.stdout.split()) > 1


NOTIZ_TEXT = {50: "ungesendete Uebergabe-Notiz", 51: "Uebergabe-Notiz nicht pruefbar",
              52: "Ende-Block erzeugt, aber hier nicht eingetroffen"}


def notiz_stand(pfad):
    """(Code, Verwaltungsordner): 0 keine Notiz, 50 ungesendet, 51 nicht pruefbar, 52 Ende-Block
    erzeugt. Dieselbe Fallunterscheidung wie dtb:workflow-checkpoint (Format der Notiz) und
    dtb:workflow-resume: es zaehlt die letzte `## `-Ueberschrift."""
    r = P.git(pfad, "rev-parse", "--absolute-git-dir")
    if r.returncode != 0:
        return 51, None
    ordner = P.pfad_aufloesen(r.stdout.strip())
    if os.path.basename(os.path.dirname(ordner)) != "worktrees":
        return 51, None  # ein anderes Repo weiter oben, nicht dieser Arbeitsplatz
    notiz = os.path.join(ordner, "dtb-session-uebergabe.md")
    if not os.path.exists(notiz):
        return 0, ordner
    try:
        with open(notiz, encoding="utf-8", errors="replace") as f:
            letzte = [z for z in f if z.startswith("## ")][-1:]
    except OSError:
        return 51, ordner
    return (52 if letzte and letzte[0].startswith("## Ende-Block erzeugt") else 50), ordner


def notiz_pruefen(ort, pfad, bestaetigt, codes, block_eingetroffen=False):
    """Stopp oder Hinweise fuer stderr: Liegt der Ende-Block nur als Datei vor, muss die Session sie lesen."""
    code, ordner = notiz_stand(pfad)
    if code == 52:
        datei = os.path.join(ordner, "dtb-handoff.md")
        if block_eingetroffen:
            return []
        if os.path.isfile(datei) and os.path.getsize(datei) > 0:
            return [f"Hand-off-Datei: {datei}"]
    if code in codes and code not in bestaetigt:
        raise P.Stopp(code, f"{NOTIZ_TEXT[code]} in {ort.anzeige(pfad)}",
                      [f"Verwaltungsordner: {ordner}"] if ordner else [])
    return []


# ---------------------------------------------------------------------------
# Lauf 1
# ---------------------------------------------------------------------------

def klasse_a(pfade):
    """Segmentweise verglichen: `*` ueberspringt keinen Schraegstrich."""
    def passt(pfad, muster):
        p, m = pfad.split("/"), muster.split("/")
        return len(p) == len(m) and all(fnmatch.fnmatchcase(a, b) for a, b in zip(p, m))
    return [p for p in pfade if any(passt(p, m) for m in KLASSE_A)]


def dateien_des_zweigs(ort, spitze):
    """Dateien seit dem Abzweig, nach der Uebernahme gelesen. Die Merge-Basis mit dem
    Standard-Zweig waere jetzt die Spitze selbst, deshalb zaehlt der erste Elternteil des
    Merge-Commits - so nennt auch ein zweiter Aufruf dieselben Dateien."""
    m = merge_commit(ort, spitze)
    basis = P.git(ort.haupt, "merge-base", m[1], spitze).stdout.strip() if m else ""
    r = P.git(ort.haupt, "diff", "--name-only", "--no-renames", "-z", basis, spitze) if basis else None
    if r is None or r.returncode != 0:
        raise P.Stopp(2, "uebernommen, aber die Dateien des Zweigs sind nicht lesbar",
                      zeilen(r.stderr) if r else ["kein Merge-Commit zu diesem Stand"])
    return [p for p in r.stdout.split("\0") if p]


def per_pr(ort, platz, args, bestaetigt):
    """`git-pruefung.py pr` im selben Prozess; (Kurzgrund, Details) bei Code 0, sonst Stopp mit
    genau dessen Code, Kurzgrund und Details."""
    aufruf = ["pr", "--root", ort.haupt, "--branch", platz.zweig, "--stand", args.stand,
              "--ohne-sichtbarkeit"]
    if args.deploy_on_push:
        aufruf.append("--deploy-on-push")
    for n in sorted(bestaetigt & set(PR_BESTAETIGUNGEN)):
        aufruf += ["--bestaetigt", str(n)]
    if args.bestaetigt_ziel is not None:
        aufruf += ["--bestaetigt-ziel", args.bestaetigt_ziel]
    # main() ruft reconfigure auf den Stroemen auf und endet bei Aufruffehlern mit sys.exit
    out, err = (io.TextIOWrapper(io.BytesIO(), encoding="utf-8") for _ in range(2))
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        with contextlib.suppress(SystemExit):
            P.main(aufruf)
    texte = []
    for strom in (out, err):
        strom.flush()
        texte.append(strom.buffer.getvalue().decode("utf-8", errors="replace"))
    m = re.fullmatch(r"CODE (\d+) (.*)\n", texte[0])
    details = texte[1].splitlines()
    if not m:
        raise P.Stopp(2, "Aufruffehler", ["git-pruefung.py pr: keine lesbare Meldung"] + details)
    if m.group(1) != "0":
        raise P.Stopp(int(m.group(1)), m.group(2), details)
    return m.group(2), details


def per_merge(ort, platz, args):
    P.sonderzustaende(ort.haupt)
    spitze = ort.spitze(platz.zweig)
    P.abgenommen_pruefen(ort.haupt, platz.zweig, spitze, args.stand)
    kurz = f"{platz.zweig} in {ort.standard} ({spitze[:7]})"
    if uebernommen(ort, platz.zweig):
        return f"{kurz}, war schon uebernommen", []
    if not P.commits(ort.haupt, f"refs/heads/{ort.standard}..{spitze}"):
        raise P.Stopp(30, "nichts zu uebernehmen")
    # Die gepruefte Kennung, nie der Name: der Tab kann weiter committen, ein Tag kann gleich heissen
    m = P.git(ort.haupt, "merge", "--no-ff", "--no-autostash", "-m", f"Merge branch '{platz.zweig}'", spitze)
    if m.returncode == 0:
        return kurz, []
    details = zeilen(m.stderr)
    if P.git(ort.haupt, "rev-parse", "--verify", "-q", "MERGE_HEAD").returncode != 0:
        raise P.Stopp(41, "Merge abgelehnt (offene Aenderungen im Haupt-Checkout?)", details)
    dateien = P.git(ort.haupt, "diff", "--name-only", "--diff-filter=U").stdout.splitlines()
    details = [f"Konflikt: {d}" for d in dateien] or details
    ab = P.git(ort.haupt, "merge", "--abort")
    if ab.returncode != 0:
        raise P.Stopp(41, "Merge laeuft noch, von Hand abbrechen: git merge --abort",
                      details + zeilen(ab.stderr, 3))
    raise P.Stopp(41, f"Konflikt mit {ort.standard}, Merge abgebrochen" if dateien
                  else "Merge abgelehnt, abgebrochen (Hook?)", details)


def uebernehmen(args):
    ort = Ort(args.root, schreibend=True)
    slug_pruefen(args.slug)
    platz = platz_finden(ort, args.slug)
    if platz is None:
        raise P.Stopp(2, f"Aufruffehler (unbekannter Slug {args.slug})")
    bestaetigt = set(args.bestaetigt or [])
    hinweise = notiz_pruefen(ort, platz.pfad, bestaetigt, (50, 51, 52), args.block_eingetroffen)
    if args.weg == "pr":
        grund, details = per_pr(ort, platz, args, bestaetigt)
    else:
        grund, details = per_merge(ort, platz, args)
    treffer = klasse_a(dateien_des_zweigs(ort, ort.spitze(platz.zweig)))
    weiter = ["/dtb:workflow-checkpoint"]
    if treffer:
        weiter.insert(0, "/dtb:kit-sync sync")
        if args.weg == "merge":  # kit-sync holt den Stand von GitHub
            weiter.insert(0, "/dtb:commit-and-push")
    return P.melde(0, f"uebernommen: {grund} · weiter: {', dann '.join(weiter)}",
                   details + hinweise + [f"Klasse A: {t}" for t in treffer])


# ---------------------------------------------------------------------------
# Lauf 2: Tab
# ---------------------------------------------------------------------------

def tab_stopp(grund, details=()):
    return P.Stopp(62, f"Tab nicht geschlossen ({grund})", list(details))


def werkzeug(programm, *args):
    """Antwort eines Aufrufs von hc bzw. herdr-app als JSON-Objekt; alles andere ist Code 62."""
    name = os.path.splitext(os.path.basename(programm))[0]
    try:
        r = subprocess.run([programm, *args], capture_output=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL, timeout=WERKZEUG_S)
    except subprocess.TimeoutExpired:
        raise tab_stopp(f"{name}: keine Antwort in {WERKZEUG_S} s")
    except OSError as e:
        raise tab_stopp(f"{name} nicht startbar", [str(e)])
    if r.returncode != 0:
        raise tab_stopp(f"{name}: Exit {r.returncode}", zeilen(r.stderr or r.stdout, 3))
    return r.stdout


def werkzeug_json(programm, liste, *args):
    """Das Feld `liste` der Antwort: eine Liste von Objekten, sonst Code 62."""
    try:
        wert = json.loads(werkzeug(programm, *args))[liste]
        if isinstance(wert, list) and all(isinstance(x, dict) for x in wert):
            return wert
    except (ValueError, KeyError, TypeError):
        pass
    raise tab_stopp(f"Antwort von {os.path.splitext(os.path.basename(programm))[0]} nicht lesbar")


def kennung(wert):
    """Adresse oder Tab-Kennung aus einer Antwort, bevor sie zum Argument wird."""
    if not isinstance(wert, str) or not wert or wert.startswith("-"):
        raise tab_stopp("unbrauchbare Kennung in der Antwort")
    return wert


def tab_suchen(app, adresse):
    """Kennung des Tabs, der ausschliesslich dieses Terminal enthaelt."""
    for bereich in werkzeug_json(app, "spaces", "ls"):
        for tab in bereich.get("tabs") or []:
            terminals = [t.get("terminal") for t in tab.get("terminals") or []]
            if adresse in terminals:
                if len(terminals) > 1:
                    raise tab_stopp("im Tab laufen weitere Terminals")
                return kennung(tab.get("id"))
    raise tab_stopp("kein Tab zu diesem Terminal gefunden")


def laeuft(terminal):
    return terminal.get("state") != "finished"  # ein unbekannter Zustand zaehlt als laufend


def tab_schliessen(slug, pfad):
    """Tab des Arbeitsplatzes schliessen; „zu" oder „keiner". Jede Unklarheit ist Code 62."""
    hc = P.finde_programm("hc")
    if hc is None:
        return "keiner"
    ich = os.environ.get("HC_TERMINAL_ID", "").strip()
    name = slug[:32]  # so kuerzt die Start-Sequenz
    alle = werkzeug_json(hc, "terminals", "ls", "--all")
    eigene = [t for t in alle if t.get("name") == name]
    lebend = [t for t in eigene if laeuft(t)]
    if len(lebend) > 1:
        raise tab_stopp(f"mehrere laufende Terminals {name}", [str(t.get("address")) for t in lebend])
    if lebend:
        t = lebend[0]
        adresse = kennung(t.get("address"))
        if not ich:
            raise tab_stopp("eigene Session unbekannt, HC_TERMINAL_ID ist leer", [f"Terminal: {adresse}"])
        if t.get("parent") != ich:
            raise tab_stopp(f"kein von dieser Session gestartetes Terminal {name}", [f"Terminal: {adresse}"])
        # Der Name ist gekuerzt: zwei lange Slugs koennen denselben tragen
        if not t.get("cwd") or not innerhalb(str(t["cwd"]), pfad):
            raise tab_stopp(f"Terminal {name} gehoert zu einem anderen Ordner", [f"Terminal: {adresse}"])
        if t.get("status") not in ("done", "idle"):
            raise tab_stopp(f"Terminal {name} meldet {t.get('status') or 'keinen Zustand'}",
                            [f"Terminal: {adresse}"])
    # Ein anderes Terminal im Ordner hielte ihn unter Windows fest, unter Linux verschwaende er darunter.
    # Adressen mit Schraegstrich gehoeren zu anderen Rechnern.
    andere = [str(t.get("address")) for t in alle if laeuft(t) and t not in lebend
              and t.get("cwd") and "/" not in str(t.get("address")) and innerhalb(str(t["cwd"]), pfad)]
    if andere:
        raise tab_stopp("ein weiteres Terminal laeuft im Arbeitsordner", [f"Terminal: {a}" for a in andere])
    if lebend:
        app = P.finde_programm("herdr-app")
        if app is None:
            raise tab_stopp("herdr-app fehlt", [f"Terminal: {adresse}"])
        werkzeug(app, "do", "tab.close", "--id", tab_suchen(app, adresse), "--confirmed", "true")
        ende = time.monotonic() + TAB_WARTE_S
        while any(t.get("address") == adresse and laeuft(t)
                  for t in werkzeug_json(hc, "terminals", "ls", "--all")):
            if time.monotonic() > ende:
                raise tab_stopp(f"Terminal {name} laeuft nach dem Schliessen weiter", [f"Terminal: {adresse}"])
            time.sleep(TAB_TAKT_S)
    # Beendete Eintraege dieser Session aus der Liste nehmen - Kosmetik, ein Fehlschlag haelt nichts auf
    for t in eigene:
        if ich and t.get("parent") == ich:
            with contextlib.suppress(P.Stopp):
                werkzeug(hc, "rm", kennung(t.get("address")))
    return "zu" if lebend else "keiner"


# ---------------------------------------------------------------------------
# Lauf 2: Worktree und Zweig
# ---------------------------------------------------------------------------

def baum_loeschen(pfad):
    def entsperren(func, p, _info):  # schreibgeschuetzte Dateien (z.B. .git/objects in einem Klon)
        if func not in (os.unlink, os.rmdir):
            raise  # der urspruengliche Fehler; rmtree meldet auch os.open und os.scandir hierher
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if sys.version_info >= (3, 12):
        shutil.rmtree(pfad, onexc=entsperren)
    else:
        shutil.rmtree(pfad, onerror=entsperren)


def nicht_aus_dem_zweig(ort, pfad, spitze):
    """Dateien im Ordnerrest, die git nicht selbst geloescht haette: geaenderte und unbekannte. Fehlende
    und ignorierte zaehlen nicht. Verglichen wird mit einem Index auf Zeit, .dtb-worktrees/ gehoert allen
    Repos des Ordners, und ein Ordner kann nach `git worktree prune` mit Arbeit zurueck sein."""
    with tempfile.TemporaryDirectory() as ordner:
        def git(*args):
            r = P.git(pfad, "--git-dir", verwaltung, "--work-tree", pfad, *args,
                      env_extra={"GIT_INDEX_FILE": os.path.join(ordner, "index")})
            if r.returncode != 0:
                raise P.Stopp(63, f"Worktree-Ordner steht noch: {ort.anzeige(pfad)} (Inhalt nicht pruefbar)",
                              [pfad] + zeilen(r.stderr))
            return [z for z in r.stdout.split("\0") if z]
        verwaltung = P.git(ort.haupt, "rev-parse", "--absolute-git-dir").stdout.strip()
        git("read-tree", spitze)
        # Eine schon geloeschte .gitignore liest git nur mit dieser Marke aus dem Index
        regeln = git("ls-files", "--deleted", "-z", "--", ":(glob)**/.gitignore")
        if regeln:
            git("update-index", "--skip-worktree", "--", *regeln)
        return (git("diff", "--name-only", "--no-renames", "--diff-filter=d", "-z")
                + git("ls-files", "--others", "--exclude-standard", "-z"))


def rest_loeschen(ort, slug, platz, spitze):
    """Ordnerrest ohne Registrierung loeschen - nur genau der Pfad des Arbeitsplatzes und nur, was aus
    dem Zweig stammt; dass der uebernommen ist, hat abbauen() geprueft."""
    pfad = platz.pfad
    grund = None
    if not any(gleich(pfad, ort.konvention(art, slug)) for art in ARTEN):
        grund = "Ordner liegt nicht unter .dtb-worktrees"
    elif os.path.islink(pfad) or not os.path.isdir(pfad):
        grund = "kein Ordner"
    elif ort.registriert(pfad):
        grund = "noch als Worktree registriert"
    elif sys.version_info < (3, 8) and os.name == "nt":
        grund = "Python 3.8 noetig"  # davor folgte rmtree Junctions und loeschte deren Ziel
    if grund:
        raise P.Stopp(63, f"Worktree-Ordner steht noch: {ort.anzeige(pfad)} ({grund})", [pfad])
    fremd = nicht_aus_dem_zweig(ort, pfad, spitze)
    if fremd:
        raise P.Stopp(63, f"Worktree-Ordner steht noch: {ort.anzeige(pfad)} ({len(fremd)} Datei(en) "
                          "nicht aus dem Zweig, von Hand pruefen)", [pfad] + fremd[:20])
    fehler = ""
    for versuch in range(LOESCH_VERSUCHE):
        if versuch:
            time.sleep(LOESCH_PAUSE_S)
        try:
            baum_loeschen(pfad)
        except OSError as e:
            fehler = str(e)
        if not os.path.lexists(pfad):
            return
    raise P.Stopp(63, f"Worktree-Ordner steht noch: {ort.anzeige(pfad)} (gesperrt)", [pfad] + zeilen(fehler))


def worktree_entfernen(ort, slug, platz, spitze):
    """Genau ein `git worktree remove`: git loescht die Registrierung auch dann, wenn der Ordner an
    einer Sperre scheitert - ein zweiter Aufruf liefe ins Leere (Beleg: probelauf.md)."""
    if platz.registriert:
        r = P.git(ort.haupt, "worktree", "remove", platz.pfad)
        if r.returncode != 0 and ort.registriert(platz.pfad):
            raise P.Stopp(63, f"Worktree nicht entfernt: {ort.anzeige(platz.pfad)}", zeilen(r.stderr))
    if os.path.lexists(platz.pfad):
        rest_loeschen(ort, slug, platz, spitze)
    # Kein `git worktree prune`: die eigene Registrierung ist hier schon weg, und prune raeumte auch
    # fremde Arbeitsplaetze samt ihrer Uebergabe-Notiz ab, deren Ordner gerade fehlt.


def abbauen(args):
    ort = Ort(args.root, schreibend=True)
    slug_pruefen(args.slug)
    platz = platz_finden(ort, args.slug) or rest_finden(ort, args.slug)
    if platz is None:
        return P.melde(0, f"nichts abzubauen: {args.slug}")
    spitze = ort.spitze(platz.zweig)
    if spitze is None:
        raise P.Stopp(63, f"Ordnerrest ohne Zweig, von Hand pruefen: {ort.anzeige(platz.pfad)}", [platz.pfad])
    if not uebernommen(ort, platz.zweig):
        raise P.Stopp(60, f"{platz.zweig} ist nicht uebernommen", [f"Spitze: {spitze}"])
    stand_da = os.path.lexists(platz.pfad)
    if platz.registriert:
        if os.path.isdir(platz.pfad):
            r = P.git(platz.pfad, "status", "--porcelain", "--untracked-files=all")
            if r.returncode != 0 or r.stdout.strip():
                raise P.Stopp(61, f"offene Aenderungen in {ort.anzeige(platz.pfad)}",
                              zeilen(r.stdout or r.stderr, 20))
        notiz_pruefen(ort, platz.pfad, set(args.bestaetigt or []), (50, 51))
    tab = tab_schliessen(args.slug, platz.pfad)
    worktree_entfernen(ort, args.slug, platz, spitze)
    b = P.git(ort.haupt, "branch", "-d", platz.zweig)
    if b.returncode != 0:
        raise P.Stopp(64, f"Zweig {platz.zweig} nicht geloescht", zeilen(b.stderr))
    weg = "entfernt" if stand_da else "war schon weg"
    return P.melde(0, f"abgebaut: {args.slug} (Tab {tab}, Worktree {ort.anzeige(platz.pfad)} {weg}, "
                      f"Zweig {platz.zweig} geloescht, Spitze {spitze[:12]})")


# ---------------------------------------------------------------------------
# Sicht
# ---------------------------------------------------------------------------

def stand(args):
    ort = Ort(args.root, schreibend=False)
    bereit = []
    for pfad, zweig in ort.weitere:
        art, _, slug = os.path.basename(pfad).partition("-")
        if (art in ARTEN and SLUG.fullmatch(slug) and zweig and not gleich(pfad, ort.aufruf)
                and uebernommen(ort, zweig) and notiz_stand(pfad)[0] not in (50, 51)):
            bereit.append(slug)
    return P.melde(0, f"abbaubereit: {', '.join(bereit) or 'keiner'}")


# ---------------------------------------------------------------------------

def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        strom.reconfigure(encoding="utf-8", newline="\n")
    parser = Parser(prog="abschluss.py")
    sub = parser.add_subparsers(dest="befehl", required=True, parser_class=Parser)
    ue = sub.add_parser("uebernehmen")
    ue.add_argument("--root", required=True)
    ue.add_argument("--slug", required=True)
    ue.add_argument("--stand", required=True)
    ue.add_argument("--weg", required=True, choices=("pr", "merge"))
    ue.add_argument("--deploy-on-push", action="store_true")
    ue.add_argument("--block-eingetroffen", action="store_true")
    ue.add_argument("--bestaetigt", type=int, action="append",
                    choices=EIGENE_BESTAETIGUNGEN + PR_BESTAETIGUNGEN)
    ue.add_argument("--bestaetigt-ziel")
    ab = sub.add_parser("abbauen")
    ab.add_argument("--root", required=True)
    ab.add_argument("--slug", required=True)
    ab.add_argument("--bestaetigt", type=int, action="append", choices=(50, 51))
    st = sub.add_parser("stand")
    st.add_argument("--root", required=True)
    args = parser.parse_args(argv)
    fehler = laden() if P is None else None
    if fehler:
        return ausgabe(53, "Pruefprogramm fehlt (git-pruefung.py)", [fehler])
    try:
        return {"uebernehmen": uebernehmen, "abbauen": abbauen, "stand": stand}[args.befehl](args)
    except P.Stopp as s:
        return P.melde(s.code, s.grund, s.details)
    except Exception as e:  # nie ohne CODE-Zeile enden
        return P.melde(2, "Aufruffehler", [f"{type(e).__name__}: {e}"])


if __name__ == "__main__":
    sys.exit(main())
