"""Prueft umbau-nachweis.md: Jede Zeile der alten Checkpoint-SKILL.md hat genau ein Ziel.

Aufruf:  python pruefe-nachweis.py [--nur-ziel]
Ausgabe: "NACHWEIS-OK 1139" oder der erste Fehler (Exit 1).

Geprueft wird: Bereiche lueckenlos und ohne Ueberlappung, Ziel-Datei vorhanden, Einstufung gesetzt,
`entfällt` nur mit Bemerkung. `wörtlich` heisst: Der Absatz steht zusammenhaengend in der Ziel-Datei,
Einrueckung und Leerzeilen zaehlen nicht; Ausnahme sind Zeilen mit der Bemerkung "Ortsangabe angepasst".
--nur-ziel laesst alles zur Einstufung weg.
"""
import os
import re
import subprocess
import sys

STAND = "d74c666"
ALT = "skills/dtb-workflow-checkpoint/SKILL.md"
ORDNER = "skills/dtb-workflow-checkpoint"
STUFEN = ("wörtlich", "gekürzt", "entfällt")
ANGEPASST = "Ortsangabe angepasst"
ZEILE = re.compile(r"^\| (\d+)–(\d+) \| (.*) \| (\S*) \| (\S*) \| (.*?) ?\|$")


def ende(text):
    print(text)
    sys.exit(1)


def dicht(zeilen):
    return [z.strip() for z in zeilen if z.strip()]


def enthaelt(ganz, teil):
    n = len(teil)
    return any(ganz[i:i + n] == teil for i in range(len(ganz) - n + 1))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    nur_ziel = "--nur-ziel" in sys.argv[1:]
    hier = os.path.dirname(os.path.abspath(__file__))
    root = subprocess.run(["git", "-C", hier, "rev-parse", "--show-toplevel"],
                          capture_output=True, encoding="utf-8", check=True).stdout.strip()
    alt = subprocess.run(["git", "-C", root, "show", f"{STAND}:{ALT}"],
                         capture_output=True, encoding="utf-8", check=True).stdout.splitlines()
    with open(os.path.join(hier, "umbau-nachweis.md"), encoding="utf-8") as f:
        reihen = [m.groups() for m in map(ZEILE.match, f.read().splitlines()) if m]
    if not alt or not reihen:
        ende("WERKZEUG-FEHLER: alte Datei oder Tabelle leer")

    neu = {}
    naechste = 1
    for von, bis, _, ziel, stufe, bemerkung in reihen:
        von, bis, ort = int(von), int(bis), f"Zeilen {von}–{bis}"
        if von != naechste:
            ende(f"LUECKE oder Ueberlappung: erwartet ab {naechste}, gefunden {von}")
        if bis < von:
            ende(f"{ort}: Ende vor Anfang")
        naechste = bis + 1
        weg = not nur_ziel and stufe == "entfällt"
        if not weg:
            pfad = os.path.join(root, ORDNER, ziel)
            if not ziel.endswith(".md") or not os.path.isfile(pfad):
                ende(f"{ort}: Ziel-Datei '{ziel}' fehlt")
            if ziel not in neu:
                with open(pfad, encoding="utf-8") as f:
                    neu[ziel] = dicht(f.read().splitlines())
        if nur_ziel:
            continue
        if stufe not in STUFEN:
            ende(f"{ort}: Einstufung '{stufe}' unbekannt")
        if weg and not bemerkung.strip():
            ende(f"{ort}: entfällt ohne Bemerkung")
        if stufe == "wörtlich" and not bemerkung.startswith(ANGEPASST) \
                and not enthaelt(neu[ziel], dicht(alt[von - 1:bis])):
            ende(f"{ort}: steht nicht wörtlich in {ziel}")
    if naechste - 1 != len(alt):
        ende(f"LUECKE: Tabelle endet bei {naechste - 1}, alte Datei hat {len(alt)} Zeilen")
    print(f"NACHWEIS-OK {len(alt)}")


if __name__ == "__main__":
    main()
