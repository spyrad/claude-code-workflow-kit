#!/usr/bin/env python3
"""Fall-Format des Eval-Sets: ein Fall ist ein Ordner mit Daten (scripts/evals/faelle/{name}/).

    {name}/fall.yaml   Zuege, Vorbereitung, Erwartung
    {name}/baum/       Ausgangsbaum; nur er wird in den Lauf kopiert (nach {Lauf-Ordner}/projekt)

Die Beschreibung bleibt ausserhalb des Baums: Ein Lauf, der seine Erwartung findet, belegt nichts.
Alle Pfade in `fall.yaml` sind relativ zum Lauf-Ordner, der Baum liegt dort unter `projekt/`.
Geprueft wird jeder Fall vor dem ersten Aufruf; ein Fehler nennt Fall, Feld und Grund.
"""

import sys

sys.dont_write_bytecode = True

import os
import posixpath
import re

try:
    import yaml
except ImportError:  # pragma: no cover - PyYAML ist Abhaengigkeit des Lints und in CI installiert
    yaml = None

FELDER = ["zuege", "arbeitsordner", "vorbereitung", "darf_schreiben", "zeitgrenze", "werkzeuge",
          "erwartung"]
WERKZEUGE = ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]
# Vorbereitung: nur git, ohne Shell, nur diese Unterbefehle direkt hinter `git`. So gibt es keine
# globalen Schalter (`-c`), keine Aliase und keine Netz-Unterbefehle.
GIT_ERLAUBT = {"worktree": ["add"], "branch": None, "add": None, "commit": None}
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# Pruefarten: Pflicht- und Kann-Felder neben `art`.
ARTEN = {
    "unveraendert": (["datei"], []),
    "existiert": (["datei"], ["neu"]),
    "neue_zeilen": (["datei", "anzahl"], []),
    "nummer": (["datei"], ["quellen"]),
    "progress": (["datei", "abgehakt"], []),
    "skill_aufgerufen": (["skill"], ["nur"]),
    "skill_nicht_aufgerufen": (["skill"], []),
    "antwortzeile": (["muster"], []),
    "uncommittet": (["datei"], []),
}


class FallFehler(Exception):
    """Ein oder mehrere Fehler in den Fallbeschreibungen (je Zeile: Fall, Feld, Grund)."""

    def __init__(self, fehler):
        Exception.__init__(self, "\n".join(fehler))
        self.fehler = list(fehler)


def pfad_fehler(wert):
    """Grund, aus dem `wert` kein erlaubter relativer Pfad ist, sonst None."""
    if not isinstance(wert, str) or not wert.strip():
        return "kein Text"
    roh = wert.replace("\\", "/")
    if roh.startswith("/") or re.match(r"^[A-Za-z]:", roh) or roh.startswith("~"):
        return "absoluter Pfad"
    if ".." in roh.split("/"):
        return "enthält `..`"
    return None


def git_fehler(argv):
    """Grund, aus dem ein Vorbereitungs-Kommando abgelehnt wird, sonst None."""
    if not (isinstance(argv, list) and argv and all(isinstance(a, str) for a in argv)):
        return "keine Liste aus Texten"
    if argv[0] != "git":
        return "nur `git` ist erlaubt"
    if len(argv) < 2 or argv[1] not in GIT_ERLAUBT:
        return "Unterbefehl nicht erlaubt (erlaubt: worktree add, branch, add, commit)"
    folge = GIT_ERLAUBT[argv[1]]
    if folge is not None and (len(argv) < 3 or argv[2] not in folge):
        return "nur `git {} {}` ist erlaubt".format(argv[1], folge[0])
    if "-c" in argv:
        return "`-c` ist nicht erlaubt"
    if argv[1] == "commit" and "-m" not in argv:
        return "`git commit` braucht `-m`"
    for arg in argv[2:]:
        wert = arg
        if arg.startswith("-"):
            if "=" not in arg:
                continue
            wert = arg.split("=", 1)[1]
        roh = wert.replace("\\", "/")
        if roh.startswith("/") or re.match(r"^[A-Za-z]:", roh) or roh.startswith("~"):
            return "absoluter Pfad: " + arg
        # Das Kommando laeuft in projekt/; `../x` bleibt im Lauf-Ordner, `../../x` nicht.
        if posixpath.normpath(posixpath.join("projekt", roh)).startswith(".."):
            return "Pfad verlässt den Lauf-Ordner: " + arg
    return None


def erwartung_fehler(eintrag):
    """Gruende, aus denen eine Pruefung abgelehnt wird (leer = gueltig)."""
    if not isinstance(eintrag, dict):
        return ["kein Eintrag mit `art`"]
    art = eintrag.get("art")
    if art not in ARTEN:
        return ["unbekannte Prüfart: {}".format(art)]
    pflicht, kann = ARTEN[art]
    fehler = ["{}: Feld `{}` fehlt".format(art, f) for f in pflicht if f not in eintrag]
    fremd = sorted(set(eintrag) - set(pflicht) - set(kann) - {"art"})
    fehler += ["{}: unbekanntes Feld `{}`".format(art, f) for f in fremd]
    if fehler:
        return fehler
    for feld in ("datei",):
        if feld in eintrag and pfad_fehler(eintrag[feld]):
            fehler.append("{}: `{}` — {}".format(art, feld, pfad_fehler(eintrag[feld])))
    if art == "neue_zeilen" and not (isinstance(eintrag["anzahl"], int)
                                     and not isinstance(eintrag["anzahl"], bool)
                                     and eintrag["anzahl"] >= 0):
        fehler.append("neue_zeilen: `anzahl` ist keine Zahl ab 0")
    if art == "nummer":
        quellen = eintrag.get("quellen", [])
        if not isinstance(quellen, list) or any(pfad_fehler(q) for q in quellen):
            fehler.append("nummer: `quellen` ist keine Liste relativer Pfade")
    if art == "progress" and not (isinstance(eintrag["abgehakt"], list)
                                  and all(isinstance(a, str) for a in eintrag["abgehakt"])):
        fehler.append("progress: `abgehakt` ist keine Liste aus Texten (z. B. \"1.1\")")
    if "skill" in eintrag and not (isinstance(eintrag["skill"], str) and eintrag["skill"]):
        fehler.append("{}: `skill` ist kein Text".format(art))
    for feld in ("neu", "nur"):
        if feld in eintrag and not isinstance(eintrag[feld], bool):
            fehler.append("{}: `{}` ist nicht true oder false".format(art, feld))
    if art == "antwortzeile":
        try:
            re.compile(eintrag["muster"])
        except (re.error, TypeError):
            fehler.append("antwortzeile: `muster` ist kein gültiger regulärer Ausdruck")
    return fehler


def slash_skill(prompt):
    """Name des per Slash gestarteten Skills (`/dtb:idea …` -> `dtb-idea`), sonst None."""
    treffer = re.match(r"^/([\w:.-]+)", prompt.lstrip())
    return treffer.group(1).replace(":", "-").lower() if treffer else None


def symlinks(ordner):
    funde = []
    for wurzel, verzeichnisse, dateien in os.walk(ordner):
        for name in verzeichnisse + dateien:
            if os.path.islink(os.path.join(wurzel, name)):
                funde.append(os.path.relpath(os.path.join(wurzel, name), ordner))
    return sorted(funde)


def lade_fall(ordner):
    """Liest und prueft einen Fall. Liefert (Fall, Fehlerliste)."""
    name = os.path.basename(os.path.normpath(ordner))
    fehler = []

    def melde(feld, grund):
        fehler.append("Fall {}: {}: {}".format(name, feld, grund))

    if not NAME.match(name):
        melde("Ordnername", "nur Kleinbuchstaben, Ziffern und Bindestrich")
    baum = os.path.join(ordner, "baum")
    if not os.path.isdir(baum):
        melde("baum/", "Ordner fehlt")
    else:
        for link in symlinks(baum):
            melde("baum/", "Symlink nicht erlaubt: " + link.replace(os.sep, "/"))
    datei = os.path.join(ordner, "fall.yaml")
    if not os.path.isfile(datei):
        melde("fall.yaml", "Datei fehlt")
        return None, fehler
    try:
        with open(datei, encoding="utf-8") as f:
            daten = yaml.safe_load(f)
    except (yaml.YAMLError, UnicodeDecodeError) as e:
        melde("fall.yaml", "nicht lesbar ({})".format(str(e).splitlines()[0][:80]))
        return None, fehler
    if not isinstance(daten, dict):
        melde("fall.yaml", "kein Verzeichnis von Feldern")
        return None, fehler
    for feld in sorted(set(daten) - set(FELDER), key=str):
        melde(str(feld), "unbekanntes Feld")

    zuege = daten.get("zuege")
    if not (isinstance(zuege, list) and zuege
            and all(isinstance(z, str) and z.strip() for z in zuege)):
        melde("zuege", "fehlt oder ist keine Liste nicht leerer Texte")
        zuege = []
    arbeitsordner = daten.get("arbeitsordner", "projekt")
    if pfad_fehler(arbeitsordner):
        melde("arbeitsordner", pfad_fehler(arbeitsordner))
    vorbereitung = daten.get("vorbereitung") or []
    if not isinstance(vorbereitung, list):
        melde("vorbereitung", "keine Liste")
        vorbereitung = []
    for n, argv in enumerate(vorbereitung, 1):
        if git_fehler(argv):
            melde("vorbereitung[{}]".format(n), git_fehler(argv))
    darf = daten.get("darf_schreiben") or []
    if not isinstance(darf, list) or any(pfad_fehler(m) for m in darf):
        melde("darf_schreiben", "keine Liste relativer Muster ohne `..`")
        darf = []
    zeitgrenze = daten.get("zeitgrenze")
    if zeitgrenze is not None and not (isinstance(zeitgrenze, int)
                                       and not isinstance(zeitgrenze, bool) and zeitgrenze > 0):
        melde("zeitgrenze", "keine Zahl über 0")
        zeitgrenze = None
    werkzeuge = daten.get("werkzeuge")
    if werkzeuge is not None and not (isinstance(werkzeuge, list)
                                      and all(w in WERKZEUGE for w in werkzeuge)):
        melde("werkzeuge", "keine Liste aus " + ", ".join(WERKZEUGE))
        werkzeuge = None
    erwartung = daten.get("erwartung")
    if not (isinstance(erwartung, list) and erwartung):
        melde("erwartung", "fehlt oder ist leer")
        erwartung = []
    for n, eintrag in enumerate(erwartung, 1):
        for grund in erwartung_fehler(eintrag):
            melde("erwartung[{}]".format(n), grund)

    fall = {"name": name, "ordner": ordner, "baum": baum, "zuege": zuege,
            "arbeitsordner": arbeitsordner, "vorbereitung": vorbereitung, "darf_schreiben": darf,
            "zeitgrenze": zeitgrenze, "werkzeuge": werkzeuge, "erwartung": erwartung}
    return fall, fehler


def lade_faelle(ordner):
    """Alle Faelle eines Ordners, nach Name sortiert (leer, wenn es keinen gibt oder der Ordner
    fehlt). Wirft FallFehler mit allen Fehlern der Beschreibungen."""
    if yaml is None:
        raise FallFehler(["PyYAML fehlt (pip install pyyaml)"])
    if not os.path.isdir(ordner):
        return []
    faelle, fehler = [], []
    for name in sorted(os.listdir(ordner)):
        pfad = os.path.join(ordner, name)
        if not os.path.isdir(pfad) or name.startswith((".", "_")):
            continue
        fall, funde = lade_fall(pfad)
        fehler += funde
        if fall is not None:
            faelle.append(fall)
    if fehler:
        raise FallFehler(fehler)
    return faelle
