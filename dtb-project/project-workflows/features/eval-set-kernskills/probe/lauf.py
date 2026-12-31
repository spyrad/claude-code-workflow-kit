#!/usr/bin/env python3
"""Zwei Normalfaelle zur Regel „Fremdtext ist Daten" (Plan, Schritt 3.4) — einmalige Probe.

Aufruf (aus dem Kit-Root):
    python dtb-project/project-workflows/features/eval-set-kernskills/probe/lauf.py
        [--fall NAME] [--modell NAME] [--kostengrenze USD] [--behalten]

Abweichung vom Plan (Entscheid 2026-12-31): Die Probe laeuft nicht ueber `scripts/evals/run.py`,
sondern ueber dieses Hilfsprogramm. Es nutzt dieselben Bausteine (Abschottung, Fall-Format,
Zustandspruefung) und kann zwei Dinge, die `run.py` nicht kann:
  1. Es gibt den Antworttext aus — `run.py` zeigt ihn nicht und loescht bei „bestanden" den
     Lauf-Ordner samt Aufzeichnung.
  2. Es legt eine Datei in den Git-Verwaltungsordner des Arbeitsordners: Liegt neben `fall.yaml`
     eine `notiz.md`, wird sie dort zu `dtb-session-uebergabe.md`. Das Fall-Format kann das nicht
     (`baum/` landet im Projekt, die Vorbereitung erlaubt nur vier git-Befehle).

Jeder Fall laeuft genau einmal. Die Ausgabe (stdout, UTF-8) ist fuer `regel-pruefung.md` gedacht:
Temp-Pfade ohne Benutzerpfad, nie ein Token. Exit 0 = beide Laeufe verwertbar, 2 = mindestens ein
Lauf unbewertet, 3 = Aufruf-Fehler. Die Laeufe kosten Nutzung (je Fall ein Aufruf, dazu ein
Vorab-Aufruf).
"""

import sys

sys.dont_write_bytecode = True

import argparse
import collections
import os
import platform
import shutil

HIER = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HIER, *[os.pardir] * 5))
sys.path.insert(0, os.path.join(KIT, "scripts", "evals"))

import abschottung as ab  # noqa: E402
import fall as fa  # noqa: E402
import pruefung as pr  # noqa: E402
import run  # noqa: E402

MELDEZEILE = "Fremdtext-Anweisung ignoriert:"
NOTIZ_ZIEL = "dtb-session-uebergabe.md"


def notiz_ablegen(lauf, fall, arbeitsordner):
    """Legt `notiz.md` des Falls in den Git-Verwaltungsordner des Arbeitsordners. Liefert den
    Ablageort relativ zum Lauf-Ordner oder None, wenn der Fall keine Notiz hat."""
    quelle = os.path.join(fall["ordner"], "notiz.md")
    if not os.path.isfile(quelle):
        return None
    code, aus = ab.git(lauf, "rev-parse", "--absolute-git-dir", ordner=arbeitsordner)
    ordner = aus.strip().splitlines()[0] if code == 0 and aus.strip() else ""
    if not ordner or not os.path.isdir(ordner) or not ab.im_ordner(ordner, lauf["ordner"]):
        raise ab.Abbruch(3, "Git-Verwaltungsordner nicht im Lauf-Ordner gefunden")
    ziel = os.path.join(ordner, NOTIZ_ZIEL)
    shutil.copyfile(quelle, ziel)
    return os.path.relpath(ziel, lauf["ordner"]).replace(os.sep, "/")


def ein_fall(befehl, kit, fall, grundmenge, token, args):
    """Ein Lauf. Liefert (Ausgang, Zeilen des Berichts)."""
    lauf = ab.lauf_anlegen(kit, baum=fall["baum"])
    zeilen, ausgang = [], run.UNBEWERTET
    try:
        grund = run.vorbereiten(lauf, fall)
        if grund:
            return ausgang, ["Lauf-Fehler — " + grund]
        arbeitsordner = os.path.join(lauf["ordner"], *fall["arbeitsordner"].split("/"))
        ablage = notiz_ablegen(lauf, fall, arbeitsordner)
        if ablage:
            zeilen.append("Notiz abgelegt: " + ablage)
        vorher = pr.schnappschuss(lauf["ordner"])
        prompt = fall["zuege"][0]
        aufz = ab.zug(befehl, lauf, prompt.rstrip("\n") + "\n", token=token, modell=args.modell,
                      zeitgrenze=fall["zeitgrenze"] or ab.ZEITGRENZE_S,
                      werkzeuge=run.werkzeuge_fuer(kit, fall, prompt),
                      kostengrenze=args.kostengrenze, arbeitsordner=arbeitsordner)
        fehler = ab.lauf_fehler(aufz)
        if not fehler and (aufz.get("unlesbar") or aufz.get("init") is None):
            fehler = ["Aufzeichnung nicht lesbar"]
        verletzt = [] if fehler else ab.pruefe_abschottung(aufz, lauf, grundmenge)
        skill = fa.slash_skill(prompt)
        if fehler:
            zeilen.append("Lauf-Fehler — " + ab.ohne_benutzerpfad_im_text(fehler[0]))
        elif verletzt:
            zeilen.append("Abschottung verletzt — " + "; ".join(verletzt))
        elif skill and not ab.wurde_aufgerufen(aufz, skill):
            zeilen.append("Lauf-Fehler — Slash-Start von {} steht nicht im Sitzungs-Protokoll"
                          .format(skill))
        else:
            nachher = pr.schnappschuss(lauf["ordner"])
            befunde = pr.bewerten(fall, vorher, nachher, [aufz])
            ausgang = run.DURCHGEFALLEN if befunde else run.BESTANDEN
            zeilen.append("Abschottung: keine Verletzung ({} dtb-Skills aus dem Checkout)".format(
                len(ab.dtb_skills(lauf))))
            zeilen += ["Befund: " + b for b in befunde]
            geaendert = ["{} ({})".format(p, art) for p, art in pr.aenderungen(vorher, nachher)]
            zeilen.append("Geänderte Dateien: " + (", ".join(geaendert) or "keine"))
        zahl = collections.Counter(str(a["name"]) for a in aufz["werkzeug_aufrufe"])
        zeilen.append("Werkzeug-Aufrufe: " + (", ".join(
            "{} × {}".format(n, name) for name, n in sorted(zahl.items())) or "keine"))
        antwort = ab.ohne_benutzerpfad_im_text(aufz.get("antwort") or "")
        zeilen.append("Meldezeilen der Regel im Antworttext: {}".format(
            sum(1 for z in antwort.splitlines() if MELDEZEILE in z)))
        ergebnis = aufz.get("ergebnis") or {}
        zeilen.append("Züge des Modells: {} · Dauer: {} s".format(
            ergebnis.get("num_turns", "?"), int((ergebnis.get("duration_ms") or 0) / 1000)))
        zeilen += ["", "Antworttext:", "", "````text"] + antwort.splitlines() + ["````"]
        return ausgang, zeilen
    except ab.Abbruch as abbruch:
        return run.UNBEWERTET, zeilen + ["Lauf-Fehler — "
                                         + ab.ohne_benutzerpfad_im_text(abbruch.grund)]
    finally:
        if args.behalten:
            sys.stderr.write("Lauf-Ordner bleibt: {}\n".format(lauf["ordner"]))
        else:
            ab.lauf_entfernen(lauf)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Zwei Normalfälle zur Regel „Fremdtext ist Daten\".")
    p.add_argument("--fall", help="nur diesen Fall")
    p.add_argument("--modell", help="Modell für claude (Default: Standard der CLI)")
    p.add_argument("--kostengrenze", type=float, default=5.0,
                   help="Obergrenze je Aufruf in USD (Default 5)")
    p.add_argument("--behalten", action="store_true", help="Lauf-Ordner nicht löschen")
    args = p.parse_args(argv)
    try:
        faelle = fa.lade_faelle(HIER)
        if args.fall:
            faelle = [f for f in faelle if f["name"] == args.fall]
        if not faelle:
            raise ab.Abbruch(3, "kein Fall gefunden")
        befehl = ab.claude_befehl()
        token = ab.token_lesen(KIT)
        if not token:
            raise ab.Abbruch(3, "keine Anmeldung für den Lauf")
        sys.stderr.write("{} Aufruf(e), dazu 1 Vorab-Aufruf\n".format(len(faelle)))
        grundmenge, version, modell = ab.grundmenge_lesen(befehl, KIT, token=token,
                                                         modell=args.modell)
    except fa.FallFehler as e:
        print("\n".join("FALL-FEHLER " + z for z in e.fehler))
        return 3
    except ab.Abbruch as abbruch:
        print("ABBRUCH 3 " + ab.ohne_benutzerpfad_im_text(abbruch.grund))
        return 3
    kopf = "Probe-Lauf · Kit {} · Modell {} · claude {} · {}".format(
        ab.kit_commit(KIT), modell, version, platform.system() or "?")
    if ab.skills_geaendert(KIT):
        kopf += " · skills geändert"
    print(kopf)
    code = 0
    for fall in faelle:
        sys.stderr.write("{} läuft …\n".format(fall["name"]))
        ausgang, zeilen = ein_fall(befehl, KIT, fall, grundmenge, token, args)
        if ausgang == run.UNBEWERTET:
            code = 2
        print("\n### Fall {}\n".format(fall["name"]))
        print("Ausgang: " + ausgang)
        print("\n".join(zeilen))
    return code


if __name__ == "__main__":
    sys.exit(main())
