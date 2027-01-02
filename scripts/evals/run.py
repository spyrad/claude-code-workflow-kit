#!/usr/bin/env python3
"""Lauf-Programm des Eval-Sets fuer die Kernskills.

Aufruf (aus dem Kit-Root):
    python scripts/evals/run.py [--fall NAME] [--k N] [--kit PFAD] [--modell NAME]
                                [--zeitgrenze SEKUNDEN] [--faelle ORDNER] [--nur-pruefen]

Jeder Fall laeuft k-mal in einer abgeschotteten `claude -p`-Sitzung (abschottung.py) und wird am
Zustand der Dateien bewertet (pruefung.py). Drei Ausgaenge je Lauf: bestanden, nicht bestanden,
unbewertet (Lauf-Fehler oder Abschottung verletzt — kein Datenbefund). Urteil je Fall: pass^k.

Exit: 0 = alle Faelle bestanden · 1 = mindestens ein Fall nicht bestanden ·
      2 = mindestens ein Lauf unbewertet · 3 = Aufruf- oder Fall-Fehler, claude fehlt
Ausgabe: Der Bericht steht auf stdout (Kopfzeile, Tabelle, Befunde, je Fall `URTEIL …`, zuletzt
`LAUF-ENDE …`), der Fortschritt auf stderr. Die Laeufe kosten Nutzung: manuell vor einem Release,
nie in der CI.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import os
import platform

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

import abschottung as ab  # noqa: E402
import fall as fa  # noqa: E402
import pruefung as pr  # noqa: E402

BESTANDEN, DURCHGEFALLEN, UNBEWERTET = "bestanden", "nicht bestanden", "unbewertet"
# Obergrenze je Aufruf (Schalter --max-budget-usd von claude): ein entgleister Lauf endet als
# Lauf-Fehler, statt unbegrenzt Nutzung zu verbrauchen.
KOSTENGRENZE_USD = 2.0
VORAB_S = ab.UNTER_ZEITGRENZE_S * 4


def melde(text):
    sys.stderr.write(text + "\n")
    sys.stderr.flush()


def parser_bauen():
    p = argparse.ArgumentParser(description="Eval-Set der Kernskills: Fälle laufen lassen.")
    p.add_argument("--fall", help="nur diesen Fall laufen lassen")
    p.add_argument("--k", type=int, default=3, help="Läufe je Fall (Default 3)")
    p.add_argument("--kit", default=ab.KIT, help="Kit-Stand, dessen skills/ geprüft werden")
    p.add_argument("--modell", help="Modell für claude (Default: Standard der CLI)")
    p.add_argument("--zeitgrenze", type=int, default=ab.ZEITGRENZE_S,
                   help="Sekunden je Zug (Default {})".format(ab.ZEITGRENZE_S))
    p.add_argument("--faelle", default=os.path.join(HIER, "faelle"), help="Ordner der Fälle")
    p.add_argument("--nur-pruefen", action="store_true",
                   help="nur die Fallbeschreibungen prüfen, kein Aufruf")
    p.add_argument("--kostengrenze", type=float, default=KOSTENGRENZE_USD,
                   help="Obergrenze je Aufruf in USD (Default {})".format(KOSTENGRENZE_USD))
    p.add_argument("--claude-befehl", help=argparse.SUPPRESS)  # JSON-Array, fuer den Selbsttest
    return p


# --- Ein Lauf ----------------------------------------------------------------------------------

def werkzeuge_fuer(kit, fall, nummer):
    """Werkzeug-Liste des Zugs `nummer` (ab 1): die des zuletzt per Slash gestarteten Skills der
    Sitzung (nur so kommt Bash in einen Lauf), davor die Standard-Liste. Ein Folge-Zug ohne Slash
    ist die Antwort auf eine Frage des Skills und behaelt dessen Werkzeuge. `werkzeuge` im Fall
    schraenkt weiter ein."""
    gestartet = [s for s in map(fa.slash_skill, fall["zuege"][:nummer]) if s]
    skill = gestartet[-1] if gestartet else None
    liste = ab.werkzeuge_des_skills(kit, skill) if skill else list(ab.WERKZEUGE)
    if fall["werkzeuge"] is not None:
        liste = [w for w in liste if ab.werkzeug_name(w) in fall["werkzeuge"]]
    return liste


def vorbereiten(lauf, fall):
    for argv in fall["vorbereitung"]:
        code, aus = ab.git(lauf, *argv[1:])
        if code != 0:
            return "Vorbereitung gescheitert ({}): {}".format(
                " ".join(argv[:3]), aus.strip()[:160])
    return None


def ein_lauf(befehl, kit, fall, grundmenge, token, args):
    """Ein Lauf eines Falls. Liefert {ausgang, befunde, ordner, verletzt}."""
    lauf = None
    ergebnis = {"ausgang": UNBEWERTET, "befunde": [], "ordner": None, "verletzt": False}
    try:
        lauf = ab.lauf_anlegen(kit, baum=fall["baum"])
        ergebnis["ordner"] = lauf["ordner"]
        grund = vorbereiten(lauf, fall)
        arbeitsordner = os.path.join(lauf["ordner"], *fall["arbeitsordner"].split("/"))
        if not grund and not os.path.isdir(arbeitsordner):
            grund = "Arbeitsordner fehlt nach der Vorbereitung: " + fall["arbeitsordner"]
        if grund:
            ergebnis["befunde"] = ["Lauf-Fehler — " + grund]
            return ergebnis
        vorher = pr.schnappschuss(lauf["ordner"])
        zuege, sitzung = [], None
        for nummer, prompt in enumerate(fall["zuege"], 1):
            aufz = ab.zug(befehl, lauf, prompt.rstrip("\n") + "\n", sitzung=sitzung,
                          folgezug=sitzung is not None, token=token, modell=args.modell,
                          zeitgrenze=fall["zeitgrenze"] or args.zeitgrenze,
                          werkzeuge=werkzeuge_fuer(kit, fall, nummer),
                          kostengrenze=args.kostengrenze, arbeitsordner=arbeitsordner)
            zuege.append(aufz)
            sitzung = aufz["sitzung"]
            marke = "Zug {}: ".format(nummer) if len(fall["zuege"]) > 1 else ""
            fehler = ab.lauf_fehler(aufz)
            if aufz.get("zeitablauf"):
                fehler = ["Zeitgrenze von {} Sekunden überschritten".format(
                    fall["zeitgrenze"] or args.zeitgrenze)]
            elif not fehler and (aufz.get("unlesbar") or aufz.get("init") is None):
                fehler = ["Aufzeichnung nicht lesbar"]
            # Die Abschottung zaehlt auch bei einem Lauf-Fehler, sobald das Start-Ereignis lesbar ist:
            # Eine Verletzung beendet den ganzen Lauf, ein einzelner Lauf-Fehler nicht.
            lesbar = aufz.get("init") is not None and not aufz.get("unlesbar")
            verletzt = ab.pruefe_abschottung(aufz, lauf, grundmenge) if lesbar else []
            if verletzt:
                ergebnis["verletzt"] = True
                ergebnis["befunde"] = ["Abschottung verletzt — " + marke + "; ".join(verletzt)]
            if fehler:
                ergebnis["befunde"].append("Lauf-Fehler — " + marke + fehler[0])
            if ergebnis["befunde"]:
                return ergebnis
            skill = fa.slash_skill(prompt)
            if skill and not ab.per_slash_gestartet(aufz, skill):
                ergebnis["befunde"] = ["Lauf-Fehler — " + marke + "Slash-Start von " + skill
                                       + " steht nicht im Sitzungs-Protokoll"]
                return ergebnis
        befunde = pr.bewerten(fall, vorher, pr.schnappschuss(lauf["ordner"]), zuege,
                              lambda datei: ab.ist_offen(lauf, datei))
        ergebnis["ausgang"] = DURCHGEFALLEN if befunde else BESTANDEN
        ergebnis["befunde"] = befunde
        return ergebnis
    except (ab.Abbruch, OSError) as fehler:
        # Auch eine gesperrte Datei kostet nur diesen Lauf, nie die schon bezahlten Ergebnisse.
        ergebnis["ausgang"] = UNBEWERTET
        ergebnis["befunde"] = ["Lauf-Fehler — " + str(fehler)]
        return ergebnis
    except KeyboardInterrupt:
        if lauf:
            ab.lauf_entfernen(lauf)  # der unterbrochene Lauf zaehlt nicht, sein Ordner bleibt nicht
        raise
    finally:
        if ergebnis["ausgang"] == BESTANDEN:
            ab.lauf_entfernen(lauf)
            ergebnis["ordner"] = None


# --- Bericht -----------------------------------------------------------------------------------

def urteil(laeufe):
    ausgaenge = [l["ausgang"] for l in laeufe]
    if DURCHGEFALLEN in ausgaenge:
        return DURCHGEFALLEN
    return UNBEWERTET if UNBEWERTET in ausgaenge else BESTANDEN


def exit_code(ergebnisse):
    laeufe = [l for _, ls in ergebnisse for l in ls]
    if any(l["ausgang"] == UNBEWERTET for l in laeufe):
        return 2
    return 1 if any(l["ausgang"] == DURCHGEFALLEN for l in laeufe) else 0


def aufruf_zeile(faelle, k, zeitgrenze):
    aufrufe = sum(k * len(f["zuege"]) for f in faelle)
    sekunden = sum(k * len(f["zuege"]) * (f["zeitgrenze"] or zeitgrenze) for f in faelle)
    minuten = -(-(sekunden + VORAB_S) // 60)
    fall_wort = "Fall" if len(faelle) == 1 else "Fälle"
    lauf_wort = "Lauf" if k == 1 else "Läufe"
    if aufrufe == len(faelle) * k:
        menge = "{} {} × {} {} = {} Aufruf{}".format(len(faelle), fall_wort, k, lauf_wort, aufrufe,
                                                    "" if aufrufe == 1 else "e")
    else:
        menge = "{} {} × {} {}, mit Folge-Zügen {} Aufrufe".format(len(faelle), fall_wort, k,
                                                                  lauf_wort, aufrufe)
    return "{}, dazu 1 Vorab-Aufruf · Obergrenze der Laufzeit: {} Minuten".format(menge, minuten)


def bericht(kopf, zaehlung, ergebnisse, k, hinweise, code):
    zeilen = [kopf, zaehlung, ""]
    breite_fall = max([len("Fall")] + [len(f["name"]) for f, _ in ergebnisse])
    breite = len(DURCHGEFALLEN)
    spalten = ["Lauf {}".format(n) for n in range(1, k + 1)] + ["Urteil"]
    zeilen.append("| " + " | ".join(["Fall".ljust(breite_fall)] + [s.ljust(breite) for s in spalten])
                  + " |")
    zeilen.append("|" + "|".join(["-" * (breite_fall + 2)] + ["-" * (breite + 2)] * len(spalten))
                  + "|")
    for fall, laeufe in ergebnisse:
        werte = [l["ausgang"] for l in laeufe] + [urteil(laeufe)]
        zeilen.append("| " + " | ".join([fall["name"].ljust(breite_fall)]
                                        + [w.ljust(breite) for w in werte]) + " |")
    befunde = []
    for fall, laeufe in ergebnisse:
        for nummer, lauf in enumerate(laeufe, 1):
            if not lauf["befunde"]:
                continue
            erste, *weitere = lauf["befunde"]
            befunde.append("- {}, Lauf {}: {}".format(fall["name"], nummer, erste))
            befunde += ["  " + w for w in weitere]
            if lauf["ordner"]:
                befunde.append("  Temp-Ordner: " + ab.ohne_benutzerpfad(lauf["ordner"]))
    if befunde or hinweise:
        zeilen += ["", "Befunde:"] + befunde + ["- " + h for h in hinweise]
    zeilen.append("")
    for fall, laeufe in ergebnisse:
        zeilen.append("URTEIL {} {}/{} {}".format(
            fall["name"], sum(1 for l in laeufe if l["ausgang"] == BESTANDEN), k, urteil(laeufe)))
    unbewertet = sum(1 for _, ls in ergebnisse for l in ls if l["ausgang"] == UNBEWERTET)
    zeilen.append("LAUF-ENDE exit={} faelle={} unbewertet={}".format(code, len(ergebnisse),
                                                                    unbewertet))
    return "\n".join(zeilen)


# --- Der ganze Lauf ----------------------------------------------------------------------------

def nicht_gelaufen(grund):
    return {"ausgang": UNBEWERTET, "befunde": [], "ordner": None, "verletzt": False,
            "nicht_gelaufen": grund}


def main(argv=None):
    args = parser_bauen().parse_args(argv)
    try:
        if args.k < 1:
            raise ab.Abbruch(3, "--k muss mindestens 1 sein")
        if args.zeitgrenze < 1:
            raise ab.Abbruch(3, "--zeitgrenze muss mindestens 1 sein")
        kit = os.path.abspath(args.kit)
        try:
            faelle = fa.lade_faelle(os.path.abspath(args.faelle))
        except fa.FallFehler as e:
            for zeile in e.fehler:
                print("FALL-FEHLER " + zeile)
            raise ab.Abbruch(3, "{} Fehler in den Fallbeschreibungen".format(len(e.fehler)))
        if args.fall:
            gewaehlt = [f for f in faelle if f["name"] == args.fall]
            if not gewaehlt:
                raise ab.Abbruch(3, "Fall nicht gefunden: {} (vorhanden: {})".format(
                    args.fall, ", ".join(f["name"] for f in faelle) or "keiner"))
        else:
            gewaehlt = faelle
        if not faelle:
            raise ab.Abbruch(3, "kein Fall unter " + os.path.abspath(args.faelle))
        if args.nur_pruefen:
            print("FAELLE-OK {}".format(len(faelle)))
            return 0

        befehl = ab.claude_befehl(args.claude_befehl)
        for fall in gewaehlt:  # Slash-Skills muessen im Kit liegen — sonst kein einziger Aufruf
            for nummer, prompt in enumerate(fall["zuege"], 1):
                skill = fa.slash_skill(prompt)
                if skill and not os.path.isfile(os.path.join(kit, "skills", skill, "SKILL.md")):
                    print("FALL-FEHLER Fall {}: zuege[{}]: Skill {} nicht im Kit".format(
                        fall["name"], nummer, skill))
                    raise ab.Abbruch(3, "1 Fehler in den Fallbeschreibungen")
        token = ab.token_lesen(kit)
        if not token:
            raise ab.Abbruch(3, "keine Anmeldung für den Lauf: {} setzen oder Token-Datei "
                             "~/.claude/dtb-eval-token anlegen".format(ab.TOKEN_VARIABLE))
        zaehlung = aufruf_zeile(gewaehlt, args.k, args.zeitgrenze)
        melde(zaehlung)

        # Vorab-Aufruf: Anmeldung und Abschottung, dazu die Vergleichsbasis der eingebauten Skills.
        melde("Vorab-Aufruf …")
        ohne, _, _ = ab.grundmenge_lesen(befehl, kit)
        grundmenge, version, modell = ab.grundmenge_lesen(befehl, kit, token=token,
                                                         modell=args.modell)
        fehlt = sorted(set(ohne) - set(grundmenge))
        if fehlt:
            raise ab.Abbruch(3, "Vorab-Aufruf: eingebaute Skills fehlen mit Anmeldung: "
                             + ", ".join(fehlt))
        stand = ab.kit_commit(kit)
        kopf = "Eval-Lauf · Kit {} · Modell {} · claude {} · {}".format(
            "ohne Git-Stand" if stand == "?" else stand, modell, version,
            platform.system() or "?")
        if ab.skills_geaendert(kit):
            kopf += " · skills geändert"
        melde(kopf)
    except (ab.Abbruch, OSError) as abbruch:
        print("ABBRUCH 3 " + ab.bereinigt(abbruch))
        return 3
    except KeyboardInterrupt:
        print("ABBRUCH 130 unterbrochen")
        return 130

    ergebnisse = [(fall, []) for fall in gewaehlt]
    hinweise, abbruch_grund, fehler_in_folge, unterbrochen = [], None, 0, False
    for fall, laeufe in ergebnisse:
        for nummer in range(1, args.k + 1):
            if abbruch_grund:
                laeufe.append(nicht_gelaufen(abbruch_grund))
                continue
            try:
                lauf = ein_lauf(befehl, kit, fall, grundmenge, token, args)
            except KeyboardInterrupt:
                unterbrochen = True
                abbruch_grund = "mit Strg+C unterbrochen in {}, Lauf {}".format(fall["name"],
                                                                               nummer)
                laeufe.append(nicht_gelaufen(abbruch_grund))
                continue
            laeufe.append(lauf)
            melde("{} Lauf {}/{}: {}".format(fall["name"], nummer, args.k, lauf["ausgang"]))
            if lauf["verletzt"]:
                abbruch_grund = "Abschottung verletzt in {}, Lauf {}".format(fall["name"], nummer)
            elif lauf["ausgang"] == UNBEWERTET:
                fehler_in_folge += 1
                if fehler_in_folge >= 2:
                    abbruch_grund = "zwei Lauf-Fehler in Folge, zuletzt in {}, Lauf {}".format(
                        fall["name"], nummer)
            else:
                fehler_in_folge = 0
    if abbruch_grund:
        rest = sum(1 for _, ls in ergebnisse for l in ls if l.get("nicht_gelaufen"))
        hinweise.append("Abbruch: {} — {} {} nicht gelaufen und unbewertet".format(
            abbruch_grund, rest, "Lauf" if rest == 1 else "Läufe"))
    code = 130 if unterbrochen else exit_code(ergebnisse)
    # Befunde zitieren Modelltext, und der Bericht landet im versionierten Session-Log: Pfade und
    # Token fallen hier, an der einen Stelle vor der Ausgabe.
    print(ab.bereinigt(bericht(kopf, zaehlung, ergebnisse, args.k, hinweise, code), token))
    return code


if __name__ == "__main__":
    sys.exit(main())
