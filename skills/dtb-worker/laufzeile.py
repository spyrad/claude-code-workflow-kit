"""laufzeile.py - Herkunft eines Laufs in einer Zeile (dtb:worker, dtb:pane-start, dtb:workflow-checkpoint).

Haelt beim Start eines Arbeitsplatzes Basis-Commit, Kit-Stand, Rechner, Traeger und Startzeit fest und
gibt am Ende die fertige Zeile aus, ergaenzt um das Modell. Kein Wert kommt aus dem Gedaechtnis des
Modells. Die Zeile ist Bericht, kein Nachweis: Die Startdaten liegen dort, wo ein Worker schreiben darf.

Gegen-Hinweis (Kopplung): Das Programm gehoert `dtb:worker`; geholt wird die Zeile mit dem Block in
`dtb-workflow-checkpoint/worktree.md` (`### Lauf-Zeile`). AUFTRAG steht woertlich im Auftrags-Template
des Subagenten in `dtb-worker/SKILL.md`. FORMAT lesen `handoff-empfang.md` und der Eval-Fall `checkpoint-ende`;
beides sichert `scripts/tests/test_laufzeile.py`.

Aufruf
------
  python laufzeile.py start --worktree {W}
      Schreibt dtb-lauf.json in den Git-Verwaltungsordner des Worktrees, ersetzt eine fruehere.
      `LAUF-OK {datei}` (Exit 0) oder `LAUF-FEHLT {grund}` (Exit 1). Nie eine Startbedingung.

  python laufzeile.py zeile --worktree {W}
      Genau eine Zeile auf stdout, immer Exit 0:
      `Lauf: Basis {sha} · Kit {commit}/{hash} · Host {name} · Modell {id} · Träger {t} · Start {zeit}`
      oder `Lauf: nicht erfasst ({grund})`.

Einzelne nicht lesbare Werte heissen `unbekannt`, den Grund nennt stderr. Gruende stammen aus einer festen
Liste ohne Pfade und Namen, denn die Zeile landet im Session-Log. Das Modell steht im Sitzungsprotokoll
von Claude Code; dessen Format ist nicht zugesichert.

Nur Standardbibliothek, ab Python 3.7.
"""

import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile

DATEI = "dtb-lauf.json"
SKILL = "skills/dtb-worker/SKILL.md"
AUFTRAG = "Auftrag Worker {slug}:"
FORMAT = "Lauf: Basis {basis} · Kit {kit} · Host {host} · Modell {modell} · Träger {traeger} · Start {start}"
UNBEKANNT = "unbekannt"
GIT_ZEIT_S = 10
MAX_ZEICHEN = 60
# Feld -> erlaubte Form; `unbekannt` gilt nur, wo ein Einzelwert ausfallen darf
FORMEN = {
    "basis": r"[0-9a-f]{4,40}|unbekannt",
    "kit": r"[0-9a-f]{4,40}/[0-9a-f]{7}( \(abweichend\))?|unbekannt",
    "host": r".+",
    "traeger": r"subagent|pane|interaktiv",
    "start": r"\d{4}-\d\d-\d\d \d\d:\d\d",
}


class Fehlt(Exception):
    """Der Grund fuer den Menschen: fester Text, nie mit Pfad, Name oder fremder Meldung."""


def hinweis(feld, grund):
    print("Hinweis: {} unbekannt ({})".format(feld, grund), file=sys.stderr)


def oder_unbekannt(feld, wert, grund):
    if not wert:
        hinweis(feld, grund)
    return wert or UNBEKANNT


def sauber(wert):
    """Eine Zeile ohne Steuerzeichen und ohne das Trennzeichen, gekuerzt."""
    text = "".join(z if z.isprintable() and z != "·" else " " for z in str(wert))
    return " ".join(text.split())[:MAX_ZEICHEN].strip()


def finde_programm(name):
    """Absoluter Pfad aus PATH, wie in rechte.py: nie das aktuelle Verzeichnis, unter Windows mit PATHEXT."""
    endungen = [""]
    if os.name == "nt":
        endungen = [e for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if e]
    for ordner in os.environ.get("PATH", "").split(os.pathsep):
        ordner = ordner.strip().strip('"')
        if not ordner or not os.path.isabs(ordner):
            continue
        for endung in endungen:
            pfad = os.path.join(ordner, name + endung)
            if os.path.isfile(pfad) and (os.name == "nt" or os.access(pfad, os.X_OK)):
                return pfad
    return None


def git(worktree, *args):
    """Ausgabe von git oder None bei Exit != 0. In eine Datei statt in eine Pipe: Nach der Zeitgrenze
    hielte ein Enkelprozess die Pipe offen, und das Programm hinge trotzdem."""
    programm = finde_programm("git")
    if programm is None:
        raise Fehlt("Git nicht gefunden")
    with tempfile.TemporaryFile() as ausgabe:
        try:
            lauf = subprocess.Popen([programm, "-C", worktree, *args], stdin=subprocess.DEVNULL,
                                    stdout=ausgabe, stderr=subprocess.DEVNULL)
        except OSError:
            raise Fehlt("Git nicht startbar")
        try:
            code = lauf.wait(timeout=GIT_ZEIT_S)
        except subprocess.TimeoutExpired:
            lauf.kill()
            lauf.wait()
            raise Fehlt("Git antwortet nicht")
        ausgabe.seek(0)
        return ausgabe.read().decode("utf-8", "replace").strip() if code == 0 else None


def gleich(a, b):
    """Wie in rechte.py und abschluss.py."""
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def arbeitsplatz(worktree):
    """(Verwaltungsordner, Ordnername) eines verlinkten Worktrees."""
    angaben = git(worktree, "rev-parse", "--absolute-git-dir", "--show-toplevel", "--git-common-dir")
    zeilen = (angaben or "").splitlines()
    if len(zeilen) != 3:
        raise Fehlt("kein Git-Worktree")
    verwaltung, oben, gemeinsam = zeilen
    # --git-common-dir ist relativ zum Ordner, in dem git lief
    gemeinsam = os.path.join(worktree, gemeinsam)
    if gleich(verwaltung, gemeinsam):
        raise Fehlt("Haupt-Checkout statt Arbeitsplatz")
    return verwaltung, os.path.basename(oben)


def traeger(worktree, ordner):
    """Dieselbe Zuordnung wie die Stand-Pruefung; der Subagent arbeitet ohne Zweig."""
    if ordner.startswith("pane-"):
        return "interaktiv"
    if ordner.startswith("worker-"):
        return "pane" if git(worktree, "symbolic-ref", "-q", "HEAD") else "subagent"
    raise Fehlt("kein Arbeitsplatz des Kits")


def kit_stand():
    """Lock und Kopie liegen immer unter ~/.claude, wie bei dtb:kit-sync."""
    basis = os.path.join(os.path.expanduser("~"), ".claude")
    try:
        with open(os.path.join(basis, "dtb-lock.json"), encoding="utf-8") as datei:
            lock = json.load(datei)
        commit, soll = lock["sourceCommit"], lock["artifacts"][SKILL]["hash"]
        if not re.fullmatch(r"[0-9a-f]{4,40}", commit) or not isinstance(soll, str):
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError):
        hinweis("Kit", "Lock fehlt oder ist unlesbar")
        return UNBEKANNT
    try:
        with open(os.path.join(basis, *SKILL.split("/")), "rb") as datei:
            inhalt = datei.read().replace(b"\r", b"")
    except OSError:
        hinweis("Kit", "installierter Skill fehlt")
        return UNBEKANNT
    # wie kithash in dtb:kit-sync: Git-Kennung des Inhalts ohne CR
    ist = hashlib.sha1(b"blob %d\0" % len(inhalt) + inhalt).hexdigest()
    return "{}/{}{}".format(commit, ist[:7], "" if ist == soll else " (abweichend)")


def start(worktree):
    verwaltung, ordner = arbeitsplatz(worktree)
    ziel = os.path.join(verwaltung, DATEI)
    try:
        # zuerst weg: Scheitert dieser Lauf ab hier, bleiben keine Daten des vorigen stehen. Bekannte Luecke:
        # Antwortet git schon in arbeitsplatz() nicht, ist der Ordner unbekannt, und die alte Datei bleibt
        if os.path.lexists(ziel):
            os.remove(ziel)
        daten = {
            "basis": oder_unbekannt("Basis", git(worktree, "rev-parse", "--short", "HEAD"), "kein Commit lesbar"),
            "kit": kit_stand(),
            "host": oder_unbekannt("Host", sauber(socket.gethostname()), "Rechnername leer"),
            "traeger": traeger(worktree, ordner),
            "start": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        with open(ziel, "w", encoding="utf-8", newline="\n") as datei:
            json.dump(daten, datei, indent=2, ensure_ascii=False)
            datei.write("\n")
    except OSError:
        raise Fehlt("Startdaten nicht schreibbar")
    return ziel


def startdaten(verwaltung):
    try:
        with open(os.path.join(verwaltung, DATEI), encoding="utf-8") as datei:
            daten = json.load(datei)
    except FileNotFoundError:
        raise Fehlt("keine Startdaten")
    except (OSError, ValueError):
        raise Fehlt("Startdaten unlesbar")
    if not isinstance(daten, dict):
        raise Fehlt("Startdaten unlesbar")
    werte = {}
    for feld, form in FORMEN.items():
        werte[feld] = sauber(daten.get(feld, ""))
        if not re.fullmatch(form, werte[feld]):
            raise Fehlt("Startdaten unlesbar")
    return werte


def eintraege(pfad):
    """Lesbare Zeilen eines Sitzungsprotokolls; defekte fallen weg."""
    with open(pfad, "rb") as datei:
        for zeile in datei:
            try:
                eintrag = json.loads(zeile.decode("utf-8", "replace"))
            except ValueError:
                continue
            if isinstance(eintrag, dict) and isinstance(eintrag.get("message"), dict):
                yield eintrag


def auftrag_passt(pfad, kopf):
    """Nur der erste Eintrag des Auftraggebers zaehlt: Andere Agenten koennen den Kopf zitieren."""
    for eintrag in eintraege(pfad):
        if eintrag.get("type") == "user":
            inhalt = eintrag["message"].get("content")
            if isinstance(inhalt, list):
                inhalt = "\n".join(str(t.get("text", "")) for t in inhalt if isinstance(t, dict))
            return any(z.strip() == kopf for z in str(inhalt).splitlines())
    return False


def protokoll(slug):
    """Protokoll der laufenden Session; mit Slug das des Subagenten, der diesen Auftrag bekam."""
    sitzung = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if not re.fullmatch(r"[0-9A-Za-z-]+", sitzung):
        raise Fehlt("keine Session-Kennung")
    basis = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    muster = os.path.join(glob.escape(basis), "projects", "*", sitzung)
    if slug is None:
        treffer = glob.glob(muster + ".jsonl")
    else:
        kopf = AUFTRAG.format(slug=slug)
        treffer = [p for p in glob.glob(os.path.join(muster, "subagents", "*.jsonl")) if auftrag_passt(p, kopf)]
    if not treffer:
        raise Fehlt("Protokoll nicht gefunden")
    return max(treffer, key=os.path.getmtime)


def modell(slug):
    """Modelle der Antworten in der Reihenfolge ihres Auftretens."""
    try:
        namen = []
        for eintrag in eintraege(protokoll(slug)):
            name = eintrag["message"].get("model")
            if eintrag.get("type") != "assistant" or not isinstance(name, str) or name == "<synthetic>":
                continue
            name = sauber(name)
            if name and name not in namen:
                namen.append(name)
        if not namen:
            raise Fehlt("kein Modell im Protokoll")
        return ", ".join(namen)
    except Fehlt as grund:
        hinweis("Modell", grund)
    except Exception:  # fremdes Format: lieber kein Modell als keine Zeile
        hinweis("Modell", "Protokoll unlesbar")
    return UNBEKANNT


def zeile(worktree):
    verwaltung, ordner = arbeitsplatz(worktree)
    w = startdaten(verwaltung)
    for feld in ("basis", "kit", "host"):
        if w[feld] == UNBEKANNT:
            hinweis(feld.capitalize(), "beim Start nicht lesbar")
    slug = ordner[len("worker-"):] if w["traeger"] == "subagent" else None
    return FORMAT.format(modell=modell(slug), **w)


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        if hasattr(strom, "reconfigure"):
            strom.reconfigure(encoding="utf-8", newline="\n")
    parser = argparse.ArgumentParser(prog="laufzeile.py")
    parser.add_argument("befehl", choices=("start", "zeile"))
    parser.add_argument("--worktree", required=True)
    args = parser.parse_args(argv)
    try:
        ergebnis = start(args.worktree) if args.befehl == "start" else zeile(args.worktree)
    except Fehlt as fehlt:
        grund = str(fehlt)
    except Exception:  # Anzeige, nie ein Grund, einen Worker aufzuhalten
        grund = "unerwarteter Fehler"
    else:
        print("LAUF-OK " + ergebnis if args.befehl == "start" else ergebnis)
        return 0
    if args.befehl == "start":
        print("LAUF-FEHLT " + grund)
        return 1
    print("Lauf: nicht erfasst ({})".format(grund))
    return 0


if __name__ == "__main__":
    sys.exit(main())
