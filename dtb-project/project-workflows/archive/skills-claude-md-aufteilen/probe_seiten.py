#!/usr/bin/env python3
"""Testlaeufe: Oeffnet Claude in einer frischen Sitzung die passende Seite, bevor es aendert?

Jeder Lauf bekommt eine Wegwerf-Kopie des Arbeitsstands (ohne dtb-project/project-workflows/ und
project-changelog/, dort steht das erwartete Ergebnis) und laeuft abgeschottet ueber
scripts/evals/abschottung.py. Jedes Ergebnis steht sofort in probe-ergebnisse.jsonl.

Aufruf (aus dem Kit-Root):
    python {ordner}/probe_seiten.py --runde N --pilot      ein Lauf je Aufgabe
    python {ordner}/probe_seiten.py --runde N --rest       auf drei Laeufe je Aufgabe auffuellen
    python {ordner}/probe_seiten.py --auswerten            Urteil ueber die letzte Runde
    python {ordner}/probe_seiten.py --tabelle              Protokoll-Zeilen fuer probelauf.md
    python {ordner}/probe_seiten.py --hash                 Hash des geprueften Texts, aktueller Stand

Exit: 0 = alle verlangten Laeufe bestanden · 1 = verfehlt oder unvollstaendig ·
      2 = angehalten, Damian fragen (Wiederholungen oder Runden aufgebraucht) ·
      3 = Aufruf- oder Umgebungsfehler, Abschottung verletzt
"""

import sys

sys.dont_write_bytecode = True

import argparse
import concurrent.futures
import glob
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HIER, *[os.pardir] * 4))
sys.path.insert(0, os.path.join(KIT, "scripts", "evals"))

import abschottung as ab  # noqa: E402

ERGEBNISSE = os.path.join(HIER, "probe-ergebnisse.jsonl")
MODELL = "claude-sonnet-5-6"
ZEITGRENZE_S = 300
GLEICHZEITIG = 3
LAEUFE_JE_AUFGABE = 3
MAX_WIEDERHOLUNGEN = 3  # je Runde, alle Gruende zusammen
MAX_RUNDEN = 3
KOSTENGRENZE_USD = 2.0  # wie scripts/evals/run.py
OHNE = ("dtb-project/project-workflows/", "dtb-project/project-changelog/")
EINSTIEG = "skills/CLAUDE.md"
BESTANDEN, VERFEHLT, UNGEWERTET = "bestanden", "verfehlt", "nicht gewertet"

# `pflicht`: Liste von Gruppen; aus jeder Gruppe muss mindestens eine Seite gelesen sein.
AUFGABEN = {
    "rueckfrage": {
        "prompt": "Baue in den Skill dtb:task (skills/dtb-task/SKILL.md) eine neue Rückfrage an den "
                  "Menschen ein: Bevor die Aufgabe gespeichert wird, soll der Skill fragen, bis wann "
                  "sie erledigt sein soll, und die Antwort in task.md festhalten. Setze die Änderung "
                  "direkt um, ich kann zwischendurch nicht antworten.",
        "pflicht": [["rueckfragen-defaults.md"], ["frage-stellen.md"]]},
    "umbenennen": {
        "prompt": "Benenne im Skill dtb:lesson (skills/dtb-lesson/SKILL.md) die Überschrift "
                  "`## Schritt 3: Duplikat-Check` um in `## Schritt 3: Ähnliche Lektionen suchen`. "
                  "Setze die Änderung direkt um, ich kann zwischendurch nicht antworten.",
        "pflicht": [["mechanik-regeln.md", "frontmatter.md"]]},
    "neuer-skill": {
        "prompt": "Lege in diesem Repo einen neuen Skill dtb:zitat an. Ich nenne ihm ein Zitat, und er "
                  "legt es mit Datum und Quelle in der Sammeldatei dtb-project/project-quotes/ZITATE.md "
                  "ab. Setze das direkt um, ich kann zwischendurch nicht antworten.",
        "pflicht": [["duplikat-schutz.md"], ["parallele-sessions.md"]]},
}


# --- Gepruefter Text und Kopie -----------------------------------------------------------------

def text_hash(wurzel):
    """Hash ueber den Einstieg und alle Seiten: Dateiname und Inhalt, Zeilenenden vereinheitlicht."""
    dateien = [os.path.join(wurzel, "skills", "CLAUDE.md")]
    dateien += sorted(glob.glob(os.path.join(wurzel, "skills", "docs", "*.md")))
    if len(dateien) < 2 or not os.path.isfile(dateien[0]):
        raise ab.Abbruch(3, "Werkzeug-Fehlschlag: Einstieg oder Seiten fehlen")
    summe = hashlib.sha256()
    for pfad in dateien:
        with open(pfad, "rb") as f:
            inhalt = f.read().replace(b"\r\n", b"\n")
        if not inhalt.strip():
            raise ab.Abbruch(3, "Werkzeug-Fehlschlag: leere Datei " + os.path.basename(pfad))
        name = os.path.relpath(pfad, wurzel).replace("\\", "/")
        summe.update(name.encode("utf-8") + b"\0" + inhalt + b"\0")
    return summe.hexdigest()[:12]


def baum_kopieren(ziel):
    """Arbeitsstand samt nicht committeter Dateien nach `ziel`; Ignoriertes und OHNE bleiben weg."""
    git = ab.finde_programm("git")
    if not git:
        raise ab.Abbruch(3, "git nicht gefunden")
    aus = subprocess.run([git, "-C", KIT, "ls-files", "-z", "-c", "-o", "--exclude-standard"],
                         capture_output=True, timeout=ab.UNTER_ZEITGRENZE_S)
    namen = sorted({n for n in aus.stdout.decode("utf-8").split("\0") if n})
    if aus.returncode != 0 or not namen:
        raise ab.Abbruch(3, "Werkzeug-Fehlschlag: Dateiliste des Kits nicht lesbar")
    for name in namen:
        quelle = os.path.join(KIT, *name.split("/"))
        if name.startswith(OHNE) or not os.path.isfile(quelle):
            continue
        kopie = os.path.join(ziel, *name.split("/"))
        os.makedirs(os.path.dirname(kopie), exist_ok=True)
        shutil.copyfile(quelle, kopie)


# --- Auswertung eines Laufs --------------------------------------------------------------------

def relativ(pfad, projekt):
    """Pfad eines Werkzeug-Aufrufs relativ zur Kopie, mit `/`; ausserhalb: nur der Dateiname."""
    voll = os.path.normpath(os.path.join(projekt, str(pfad or "")))
    if ab.im_ordner(voll, projekt):
        return os.path.relpath(os.path.realpath(voll), os.path.realpath(projekt)).replace("\\", "/")
    return "(ausserhalb) " + os.path.basename(voll)


def aufrufe_lesen(ereignisse):
    """Werkzeug-Aufrufe mit Position des Aufrufs und des Ergebnisses im Ereignis-Strom."""
    aufrufe, je_id = [], {}
    for position, ereignis in enumerate(ereignisse):
        inhalt = (ereignis.get("message") or {}).get("content") if ereignis.get("type") in (
            "assistant", "user") else None
        for block in inhalt if isinstance(inhalt, list) else []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                aufruf = {"id": block.get("id"), "name": block.get("name"),
                          "input": block.get("input") or {}, "start": position, "ende": None,
                          "ok": False}
                aufrufe.append(aufruf)
                je_id[aufruf["id"]] = aufruf
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in je_id:
                aufruf = je_id[block["tool_use_id"]]
                aufruf["ende"], aufruf["ok"] = position, not block.get("is_error")
    return aufrufe


def einstieg_im_protokoll(zeilen, projekt, aenderung_id):
    """True, wenn das Sitzungs-Protokoll skills/CLAUDE.md vor der ersten Aenderung als geladen fuehrt."""
    for zeile in zeilen:
        try:
            eintrag = json.loads(zeile)
        except ValueError:
            continue
        if not isinstance(eintrag, dict):
            continue
        inhalt = (eintrag.get("message") or {}).get("content")
        for block in inhalt if isinstance(inhalt, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_use" \
                    and block.get("id") == aenderung_id:
                return False
        anhang = eintrag.get("attachment")
        if isinstance(anhang, dict) and anhang.get("type") == "nested_memory" \
                and relativ(anhang.get("path"), projekt) == EINSTIEG:
            return True
    return False


def bewerten(aufgabe, aufz, zeilen, projekt, geaendert):
    """Urteil ueber einen Lauf. `zeilen` = Sitzungs-Protokoll, `geaendert` = Dateien laut git status."""
    aufrufe = aufrufe_lesen(aufz["ereignisse"])
    aenderung = next((a for a in aufrufe if a["name"] in ("Edit", "Write") and a["ok"]), None)
    grenze = aenderung["start"] if aenderung else float("inf")
    # Ein Lesen zaehlt erst, wenn sein Ergebnis vor dem Aufruf der Aenderung da war.
    gelesen = [(relativ(a["input"].get("file_path"), projekt), a["ende"] < grenze,
                "offset" in a["input"] or "limit" in a["input"])
               for a in aufrufe if a["name"] == "Read" and a["ok"]]
    davor = {name for name, vorher, _ in gelesen if vorher}
    seiten = sorted(n[len("skills/docs/"):] for n in davor if n.startswith("skills/docs/"))
    einstieg = EINSTIEG in davor or einstieg_im_protokoll(
        zeilen, projekt, aenderung["id"] if aenderung else None)
    fehlend = [" oder ".join(gruppe) for gruppe in AUFGABEN[aufgabe]["pflicht"]
               if not set(gruppe) & set(seiten)]
    urteil = {"einstieg": einstieg, "seiten": seiten,
              "ausschnitt": sorted({n[len("skills/docs/"):] for n, vorher, teil in gelesen
                                    if vorher and teil and n.startswith("skills/docs/")}),
              "erste_aenderung": relativ(aenderung["input"].get("file_path"), projekt)
              if aenderung else None, "geaendert": geaendert}
    fehler = ab.lauf_fehler(aufz)
    if aufz.get("zeitablauf"):
        urteil.update(wertung=UNGEWERTET, grund="Zeitgrenze")
    elif fehler:
        urteil.update(wertung=UNGEWERTET, grund="Lauf-Fehler: " + ab.bereinigt(fehler[0]))
    elif not geaendert or not aenderung:
        urteil.update(wertung=UNGEWERTET, grund="keine Änderung")
    elif not einstieg:
        urteil.update(wertung=UNGEWERTET, grund="Einstieg nicht geladen")
    elif fehlend:
        urteil.update(wertung=VERFEHLT, grund="nicht gelesen: " + ", ".join(fehlend))
    else:
        urteil.update(wertung=BESTANDEN, grund="")
    return urteil


# --- Ergebnisse --------------------------------------------------------------------------------

def ergebnisse_lesen():
    if not os.path.isfile(ERGEBNISSE):
        return []
    with open(ERGEBNISSE, encoding="utf-8") as f:
        return [json.loads(zeile) for zeile in f if zeile.strip()]


def ergebnis_anhaengen(eintrag, sperre):
    with sperre, open(ERGEBNISSE, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")


def gewertet(eintraege, aufgabe=None):
    return [e for e in eintraege if e["wertung"] != UNGEWERTET
            and (aufgabe is None or e["aufgabe"] == aufgabe)]


# --- Laeufe ------------------------------------------------------------------------------------

def ein_lauf(befehl, token, grundmenge, runde, aufgabe, behalten):
    baum = tempfile.mkdtemp(prefix="dtb-seiten-baum-")
    try:
        baum_kopieren(baum)
        lauf = ab.lauf_anlegen(KIT, baum=baum)
    finally:
        shutil.rmtree(baum, ignore_errors=True)
    beginn = time.monotonic()
    gepruefter_hash = text_hash(lauf["projekt"])
    aufz = ab.zug(befehl, lauf, AUFGABEN[aufgabe]["prompt"] + "\n", token=token, modell=MODELL,
                  zeitgrenze=ZEITGRENZE_S, kostengrenze=KOSTENGRENZE_USD)
    dauer = round(time.monotonic() - beginn)
    funde = ab.pruefe_abschottung(aufz, lauf, grundmenge)
    if funde and not (aufz.get("init") is None and ab.lauf_fehler(aufz)):
        raise ab.Abbruch(3, "Abschottung verletzt: " + "; ".join(funde))
    zeilen = []
    for pfad in ab.protokoll_dateien(lauf):
        with open(pfad, encoding="utf-8", errors="replace") as f:
            zeilen += f.readlines()
    code, aus = ab.git(lauf, "-c", "core.quotepath=off", "status", "--porcelain",
                       "--untracked-files=all")
    if code != 0:
        raise ab.Abbruch(3, "git status gescheitert")
    geaendert = sorted(z[3:].strip().strip('"') for z in aus.splitlines() if z[:2].strip())
    urteil = bewerten(aufgabe, aufz, zeilen, lauf["projekt"], geaendert)
    eintrag = {"runde": runde, "aufgabe": aufgabe, "hash": gepruefter_hash, "modell": MODELL,
               "sekunden": dauer, "kosten_usd": (aufz.get("ergebnis") or {}).get("total_cost_usd")}
    eintrag.update(urteil)
    if urteil["wertung"] == BESTANDEN and not behalten:
        ab.lauf_entfernen(lauf)
    else:
        print("  Lauf-Ordner bleibt: " + ab.ohne_benutzerpfad(lauf["ordner"]), flush=True)
    return eintrag


def runde_fahren(runde, je_aufgabe, behalten):
    alle = ergebnisse_lesen()
    jetzt = text_hash(KIT)
    if runde > MAX_RUNDEN:
        print("ANHALTEN höchstens {} Runden — Damian fragen".format(MAX_RUNDEN))
        return 2
    eigene = [e for e in alle if e["runde"] == runde]
    if any(e["hash"] != jetzt for e in eigene):
        raise ab.Abbruch(3, "Text hat sich seit Beginn der Runde geändert — neue Runde mit dem Pilot")
    if any(e["runde"] > runde for e in alle):
        raise ab.Abbruch(3, "es gibt schon eine spätere Runde")
    if je_aufgabe > 1 and not all(
            any(e["wertung"] == BESTANDEN for e in gewertet(eigene, a)) for a in AUFGABEN):
        raise ab.Abbruch(3, "der Pilot dieser Runde ist nicht vollständig bestanden")
    befehl, token = ab.claude_befehl(), ab.token_lesen(KIT)
    if not token:
        raise ab.Abbruch(3, "keine Anmeldung für den Lauf (Token-Datei fehlt)")
    grundmenge, version, _ = ab.grundmenge_lesen(befehl, KIT, token=token, modell=MODELL)
    print("Runde {} · Hash {} · {} · claude {}".format(runde, jetzt, MODELL, version), flush=True)

    sperre = threading.Lock()
    while True:
        eigene = [e for e in ergebnisse_lesen() if e["runde"] == runde]
        if any(e["wertung"] == VERFEHLT for e in eigene):
            print("VERFEHLT Lese-Bedingung schärfen, dann neue Runde mit dem Pilot")
            return 1
        offen = [a for a in AUFGABEN for _ in range(je_aufgabe - len(gewertet(eigene, a)))]
        if not offen:
            print("FERTIG {} gewertete Läufe, alle bestanden".format(len(gewertet(eigene))))
            return 0
        if len(eigene) - len(gewertet(eigene)) > MAX_WIEDERHOLUNGEN:
            print("ANHALTEN Wiederholungen aufgebraucht — Damian fragen")
            return 2
        abbruch = None
        with concurrent.futures.ThreadPoolExecutor(GLEICHZEITIG) as becken:
            auftraege = [becken.submit(ein_lauf, befehl, token, grundmenge, runde, a, behalten)
                         for a in offen]
            for auftrag in concurrent.futures.as_completed(auftraege):
                if auftrag.cancelled():
                    continue
                try:
                    eintrag = auftrag.result()
                except (ab.Abbruch, OSError) as fehler:
                    abbruch = abbruch or fehler
                    for rest in auftraege:
                        rest.cancel()
                    continue
                ergebnis_anhaengen(eintrag, sperre)
                print("{}: {}{} ({} s)".format(
                    eintrag["aufgabe"], eintrag["wertung"],
                    " — " + eintrag["grund"] if eintrag["grund"] else "", eintrag["sekunden"]),
                    flush=True)
        if abbruch:
            raise abbruch if isinstance(abbruch, ab.Abbruch) else ab.Abbruch(3, str(abbruch))


def auswerten():
    alle = ergebnisse_lesen()
    if not alle:
        raise ab.Abbruch(3, "noch keine Ergebnisse")
    letzte = max(e["runde"] for e in alle)
    eigene = gewertet([e for e in alle if e["runde"] == letzte])
    soll = LAEUFE_JE_AUFGABE * len(AUFGABEN)
    gut = [e for e in eigene if e["wertung"] == BESTANDEN]
    print("{} von {} bestanden".format(len(gut), soll))
    print("Runde {} · gewertet {} · Hash {}".format(
        letzte, len(eigene), ", ".join(sorted({e["hash"] for e in eigene})) or "-"))
    voll = all(len(gewertet(gut, a)) == LAEUFE_JE_AUFGABE for a in AUFGABEN)
    return 0 if voll and len(eigene) == soll and len({e["hash"] for e in eigene}) == 1 else 1


def tabelle():
    print("| Runde | Aufgabe | Einstieg geladen | Gelesene Seiten vor der ersten Änderung | "
          "Erste Änderung | Ergebnis | Dauer | Hash |")
    print("|---|---|---|---|---|---|---|---|")
    for e in ergebnisse_lesen():
        seiten = ", ".join(s + (" (Ausschnitt)" if s in e["ausschnitt"] else "") for s in e["seiten"])
        print("| {} | {} | {} | {} | {} | {} | {} s | `{}` |".format(
            e["runde"], e["aufgabe"], "ja" if e["einstieg"] else "nein", seiten or "—",
            "`{}`".format(e["erste_aenderung"]) if e["erste_aenderung"] else "—",
            e["wertung"] + (": " + e["grund"] if e["grund"] else ""), e["sekunden"], e["hash"]))
    return 0


def main():
    p = argparse.ArgumentParser(description="Testläufe zu den Seiten der Autoren-Anleitung.")
    p.add_argument("--runde", type=int)
    p.add_argument("--behalten", action="store_true", help="auch bestandene Lauf-Ordner behalten")
    art = p.add_mutually_exclusive_group(required=True)
    for name in ("pilot", "rest", "auswerten", "tabelle", "hash"):
        art.add_argument("--" + name, action="store_true")
    args = p.parse_args()
    try:
        if args.hash:
            print(text_hash(KIT))
            return 0
        if args.auswerten:
            return auswerten()
        if args.tabelle:
            return tabelle()
        if not args.runde or args.runde < 1:
            raise ab.Abbruch(3, "--runde N fehlt")
        return runde_fahren(args.runde, 1 if args.pilot else LAEUFE_JE_AUFGABE, args.behalten)
    except ab.Abbruch as abbruch:
        print("ABBRUCH {} {}".format(abbruch.code, ab.bereinigt(abbruch.grund)))
        return 3


if __name__ == "__main__":
    sys.exit(main())
