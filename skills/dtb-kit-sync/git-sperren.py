#!/usr/bin/env python3
"""git-sperren.py - meldet fehlende Git-Sperren fuer dtb:kit-sync check (Schritt 6).

Vergleicht die Git-Regeln der Kit-Fassung von settings.json mit den Settings des
Arbeitsprojekts und des Benutzers. Rein lesend - das Programm schreibt nie.

Aufruf
------
  python git-sperren.py --soll {kit}/settings.json --projekt {ordner} --home {ordner}
      Soll: alle Git-Regeln aus `deny` und `ask` der Kit-Datei.
      Ist:  dieselben Listen aus {projekt}/.claude/settings.json und {home}/.claude/settings.json
            zusammen. Eine fehlende Datei zaehlt als leer. settings.local.json bleibt
            ungelesen (der Seed sperrt das Lesen dieser Datei).

Vergleich
---------
  Soll-`deny` zaehlt nur in `deny`; Soll-`ask` zaehlt in `ask` oder strenger in `deny`;
  `allow` zaehlt nie. `:*` am Ende einer Regel gilt als ` *`. Sonst Textgleichheit: eine
  anders geschriebene, gleich wirkende Regel erscheint als fehlend (ein Hinweis zu viel).

Ausgabe (stdout, ein Feld je Zeile)
-----------------------------------
  GIT-SPERREN=VOLLSTAENDIG                          Exit 0
  GIT-SPERREN=FEHLEN, fehlend={n}, gesamt={m},      Exit 0 (ein Befund, kein Fehler)
    danach je fehlender Regel deny={regel} bzw. ask={regel}, je Liste sortiert
  WERKZEUG-FEHLSCHLAG: {grund}                      Exit 1 (kein Datenbefund)

Kopplungs-Hinweis: Aufruf und Ausgabe stehen in skills/dtb-kit-sync/SKILL.md, check Schritt 6
und Report-Format - nur mit beiden Seiten aendern.
"""
import argparse
import json
import os
import re
import sys

GIT_REGEL = re.compile(r"^(Bash|PowerShell)\(git[ :]")


class Fehlschlag(Exception):
    pass


def lies_regeln(pfad, pflicht):
    """Git-Regeln je Liste als {"deny": set, "ask": set}."""
    leer = {"deny": set(), "ask": set()}
    try:
        with open(pfad, encoding="utf-8-sig") as datei:
            daten = json.load(datei)
    except FileNotFoundError:
        if pflicht:
            raise Fehlschlag("Kit-Seite fehlt ({})".format(pfad))
        return leer
    except OSError as fehler:
        raise Fehlschlag("nicht lesbar ({}: {})".format(pfad, type(fehler).__name__))
    except ValueError:  # JSONDecodeError und UnicodeDecodeError
        raise Fehlschlag("ungueltiges JSON ({})".format(pfad))
    rechte = daten.get("permissions", {}) if isinstance(daten, dict) else None
    if not isinstance(rechte, dict):
        raise Fehlschlag("unerwarteter Aufbau ({})".format(pfad))
    for liste in leer:
        regeln = rechte.get(liste, [])
        if not isinstance(regeln, list):
            raise Fehlschlag("unerwarteter Aufbau ({}, {})".format(pfad, liste))
        leer[liste] = {normal(r) for r in regeln if isinstance(r, str) and GIT_REGEL.match(r)}
    return leer


def normal(regel):
    return regel[:-3] + " *)" if regel.endswith(":*)") else regel


def pruefe(soll_pfad, projekt, home):
    soll = lies_regeln(soll_pfad, pflicht=True)
    gesamt = len(soll["deny"]) + len(soll["ask"])
    if not gesamt:
        raise Fehlschlag("Kit-Seite ohne Git-Regeln ({})".format(soll_pfad))
    deny, ask = set(), set()
    for ordner in (projekt, home):
        ist = lies_regeln(os.path.join(ordner, ".claude", "settings.json"), pflicht=False)
        deny |= ist["deny"]
        ask |= ist["ask"]
    fehlend = ["deny=" + r for r in sorted(soll["deny"] - deny)]
    fehlend += ["ask=" + r for r in sorted(soll["ask"] - ask - deny)]
    if not fehlend:
        return ["GIT-SPERREN=VOLLSTAENDIG"]
    return ["GIT-SPERREN=FEHLEN", "fehlend={}".format(len(fehlend)), "gesamt={}".format(gesamt)] + fehlend


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    parser = argparse.ArgumentParser(description="Fehlende Git-Sperren melden (rein lesend).")
    parser.add_argument("--soll", required=True)
    parser.add_argument("--projekt", required=True)
    parser.add_argument("--home", required=True)
    args = parser.parse_args()
    try:
        zeilen = pruefe(args.soll, args.projekt, args.home)
    except Fehlschlag as fehler:
        print("WERKZEUG-FEHLSCHLAG: {}".format(fehler))
        return 1
    print("\n".join(zeilen))
    return 0


if __name__ == "__main__":
    sys.exit(main())
