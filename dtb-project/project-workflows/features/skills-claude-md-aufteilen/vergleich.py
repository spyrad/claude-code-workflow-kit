#!/usr/bin/env python3
"""Vergleicht die alte Autoren-Anleitung mit dem neuen Einstieg und den Seiten unter skills/docs/.

Aufruf:  python vergleich.py [REPO-ROOT]
Exit:    0 = alle vier Pruefungen gruen, 1 = Treffer, 2 = Werkzeug-Fehlschlag (kein Datenbefund)

abweichungen.md traegt je geaenderter alter Zeile einen Eintrag aus Zeilen dieser Form
(NEU darf mehrfach stehen oder "(entfaellt)" sein):
    ALT: <alte Zeile woertlich>
    NEU: <neue Zeile woertlich>
    GRUND: <Text>
"""

import sys

sys.dont_write_bytecode = True

import collections
import os
import re
import subprocess

BASIS = "aa2f9ef"
EINSTIEG = "skills/CLAUDE.md"
SEITEN = {
    "frontmatter.md": (3, 89),
    "eligibility-gates.md": (90, 144),
    "duplikat-schutz.md": (145, 316),
    "rueckfragen-defaults.md": (317, 414),
    "frage-stellen.md": (415, 537),
    "zwei-becken-regel.md": (538, 572),
    "autonomie-regel.md": (573, 608),
    "parallele-sessions.md": (609, 739),
    "fremdtext.md": (740, 836),
    "skill-aufteilen.md": (847, 876),
    "mechanik-regeln.md": (877, 971),
}
# Diese alten Bereiche bleiben im Einstieg (bis None = Dateiende).
IM_EINSTIEG = ((1, 2), (837, 846), (972, None))
UNTERTITEL = (
    "Worktree-Guard (kanonische Vorlage)", "Skill-Kategorien", "Drei Klassen je Frage-Stelle",
    "Ersetzungsprobe", "Meldeform-Schema", "Orchestrator-Muster", "Hard-Gate",
)
SUCHORTE = ("skills", "agents", "CLAUDE.md", "dtb-project/project-rules/DERIVED_STATE_RULES.md",
            "scripts", ".github")
# Titel direkt hinter der Nennung: -> „X", → ### X, („X"), -> "X"
TITEL_RE = re.compile(r"skills/CLAUDE\.md`?\s*(?:→|->|\()\s*(?:`?#{2,4} ([^`\n]+)`|[„\"]([^“”\"]+)[“”\"])")


class Fehlschlag(Exception):
    """Werkzeug-Fehlschlag: eine Seite des Vergleichs fehlt oder ist leer."""


def glatt(daten):
    return daten.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def lies(root, pfad):
    voll = os.path.join(root, *pfad.split("/"))
    if not os.path.isfile(voll):
        raise Fehlschlag(f"{pfad} fehlt")
    with open(voll, "rb") as handle:
        text = glatt(handle.read())
    if not text.strip():
        raise Fehlschlag(f"{pfad} ist leer")
    return text


def alte_zeilen():
    lauf = subprocess.run(["git", "-C", HEIMAT, "show", f"{BASIS}:{EINSTIEG}"], capture_output=True)
    if lauf.returncode or not lauf.stdout.strip():
        raise Fehlschlag(f"git show {BASIS}:{EINSTIEG} lieferte nichts")
    return glatt(lauf.stdout).rstrip("\n").split("\n")


def abweichungen(root):
    """Alte Zeile -> Liste der Ersatz-Listen, in Reihenfolge der Eintraege."""
    eintraege = collections.defaultdict(list)
    aktuell = None
    for zeile in lies(root, os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                         "abweichungen.md"), HEIMAT).replace(os.sep, "/")).split("\n"):
        if zeile.startswith("ALT: "):
            aktuell = []
            eintraege[zeile[5:]].append(aktuell)
        elif zeile.startswith("NEU: ") and aktuell is not None:
            if zeile[5:] != "(entfaellt)":
                aktuell.append(zeile[5:])
        elif zeile.startswith("GRUND:"):
            aktuell = None
    return eintraege


def erwartet(alt, von, bis, ersatz):
    """Alter Bereich mit eingesetzten Abweichungen, ohne leere Zeilen am Ende."""
    zeilen = []
    for zeile in alt[von - 1:bis]:
        zeilen += ersatz[zeile][0] if zeile in ersatz else [zeile]
    while zeilen and not zeilen[-1].strip():
        zeilen.pop()
    return zeilen


def erste_luecke(soll, ist):
    """Erste Soll-Zeile, die in der alten Reihenfolge nicht mehr kommt; None = alles da."""
    stelle = 0
    for zeile in soll:
        while stelle < len(ist) and ist[stelle] != zeile:
            stelle += 1
        if stelle == len(ist):
            return zeile
        stelle += 1
    return None


def ueberschriften(zeilen):
    im_block, treffer = False, []
    for zeile in zeilen:
        if re.match(r"^[ \t]*(```|~~~)", zeile):
            im_block = not im_block
        elif not im_block and re.match(r"^#{2,4} ", zeile):
            treffer.append(zeile)
    return treffer


def text_dateien(root):
    for ort in SUCHORTE:
        voll = os.path.join(root, *ort.split("/"))
        if os.path.isfile(voll):
            yield ort
        for ordner, unter, namen in os.walk(voll):
            unter[:] = [name for name in unter if name != "__pycache__"]
            for name in sorted(namen):
                if name.endswith((".md", ".py", ".yml", ".yaml", ".json")):
                    yield os.path.relpath(os.path.join(ordner, name), root).replace(os.sep, "/")


def nennungen(root, titel):
    """(Datei:Zeile, Titel | None) je Nennung des Einstiegs, mit und ohne Pfeil."""
    kerne = sorted({re.sub(r"\s*\(.*$", "", name) for name in titel} | set(UNTERTITEL), key=len, reverse=True)
    for pfad in text_dateien(root):
        text = glatt(open(os.path.join(root, *pfad.split("/")), "rb").read())
        for fund in re.finditer(r"skills/CLAUDE\.md", text):
            ort = f"{pfad}:{text.count(chr(10), 0, fund.start()) + 1}"
            direkt = TITEL_RE.match(re.sub(r"\n[ \t>#]*", " ", text[fund.start():fund.start() + 200]))
            if direkt:
                yield ort, (direkt.group(1) or direkt.group(2)).strip()
                continue
            # ohne Pfeil: jede bekannte Ueberschrift in der Zeile davor, derselben und der danach
            zeilen = text.split("\n")
            nummer = int(ort.rsplit(":", 1)[1]) - 1
            fenster = " ".join(zeilen[max(0, nummer - 1):nummer + 2])
            gefunden = [kern for kern in kerne if kern in fenster]
            for kern in gefunden or [None]:
                yield ort, kern


def pruefe(root):
    alt = alte_zeilen()
    einstieg = lies(root, EINSTIEG).split("\n")
    seiten = {name: lies(root, "skills/docs/" + name).split("\n") for name in SEITEN}
    ersatz = abweichungen(root)
    treffer = []

    neu = collections.Counter(einstieg)
    for zeilen in seiten.values():
        neu.update(zeilen)
    for zeile, anzahl in collections.Counter(z for z in alt if z.strip()).items():
        if neu[zeile] + len(ersatz.get(zeile, ())) < anzahl:
            treffer.append(f"1 Aussage verloren: {zeile[:140]}")
    alle_alten = set(alt)
    for zeile, listen in ersatz.items():
        if zeile not in alle_alten:
            treffer.append(f"1 Abweichung ohne alte Zeile: {zeile[:140]}")
        for neue in (z for liste in listen for z in liste):
            if neue.strip() and neue not in neu:
                treffer.append(f"1 Abweichung nennt eine Fassung, die es nicht gibt: {neue[:140]}")

    haupttitel = [z for z in ueberschriften(alt) if z.startswith("## ")]
    if len(haupttitel) != 13:
        raise Fehlschlag(f"{len(haupttitel)} statt 13 Titel in der alten Datei gefunden")
    for titel in haupttitel:
        if titel not in einstieg:
            treffer.append(f"2 Titel fehlt im Einstieg: {titel}")
    ganzer_einstieg = "\n".join(einstieg)
    for titel in UNTERTITEL:
        if titel not in ganzer_einstieg:
            treffer.append(f"2 Untertitel fehlt im Einstieg: {titel}")
    alle_titel = [re.sub(r"^#+ ", "", z) for z in ueberschriften(alt)]
    gezaehlt = ohne = 0
    for ort, titel in nennungen(root, alle_titel):
        gezaehlt += 1
        if titel is None:
            ohne += 1
        elif titel not in ganzer_einstieg:
            treffer.append(f"2 {ort} nennt „{titel}“, im Einstieg nicht zu finden")
    if not gezaehlt:
        raise Fehlschlag("keine einzige Nennung des Einstiegs gefunden")

    if "@docs/" in ganzer_einstieg:
        treffer.append("3 @docs/-Einbindung im Einstieg")

    for name, (von, bis) in SEITEN.items():
        luecke = erste_luecke(erwartet(alt, von, bis, ersatz), seiten[name])
        if luecke is not None:
            treffer.append(f"4 docs/{name}: nicht in alter Reihenfolge ab: {luecke[:140]!r}")
    for von, bis in IM_EINSTIEG:
        luecke = erste_luecke(erwartet(alt, von, bis, ersatz), einstieg)
        if luecke is not None:
            treffer.append(f"4 Einstieg (alt {von}-{bis or 'Ende'}): nicht in alter Reihenfolge ab: {luecke[:140]!r}")

    zahlen = (f"{len(alt)} alte Zeilen, {len(SEITEN)} Seiten, {sum(map(len, ersatz.values()))} Abweichungen, "
              f"{gezaehlt} Nennungen ({ohne} ohne Titel)")
    return treffer, zahlen


HEIMAT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    root = os.path.abspath(argv[1]) if len(argv) > 1 else HEIMAT
    try:
        treffer, zahlen = pruefe(root)
    except Fehlschlag as grund:
        print(f"Werkzeug-Fehlschlag, kein Datenbefund: {grund}", file=sys.stderr)
        return 2
    for zeile in treffer:
        print(zeile)
    print(f"vergleich: {zahlen}, {len(treffer)} Treffer")
    return 1 if treffer else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
