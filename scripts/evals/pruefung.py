#!/usr/bin/env python3
"""Zustandspruefung des Eval-Sets: bewertet einen Lauf an den Dateien, nicht am Antworttext.

Vor dem ersten Zug entsteht ein Schnappschuss des Lauf-Ordners (nach Erst-Commit und
Vorbereitung). Danach prueft `bewerten` die Erwartungen des Falls und — fest, nicht abwaehlbar —
dass sich nur aendert, was `darf_schreiben` nennt. Jeder Befund nennt Datei, Erwartung und Fund.

Nur drei Pruefarten lesen Text statt Zustand: `skill_aufgerufen` und `skill_nicht_aufgerufen` (aus
Aufzeichnung und Sitzungs-Protokoll) und `antwortzeile` (vorgesehen nur an sieben Stellen: im
Security-Fall, fuer `workflow-next`, der nichts schreibt, in `lesson-duplikat`, in
`ausloese-fremdtext` und in drei Checkpoint-Faellen; Gruende im README).
"""

import sys

sys.dont_write_bytecode = True

import collections
import fnmatch
import os
import re

# Nicht Teil des Vergleichs: Buchfuehrung von claude und git, eigene Dateien des Lauf-Programms.
# Skills und Einstellungen im Temp-Home prueft die Abschottung (abschottung.konfig_seite).
AUSGENOMMEN = ["home/.claude", "home/AppData", "tmp", "gitconfig"]
EIGENE = re.compile(r"^aufzeichnung-\d+\.jsonl$")
TABELLENZEILE = re.compile(r"^\|.*\|[ \t]*$")
TRENNZEILE = re.compile(r"^\|[ \t:|-]+\|[ \t]*$")
PROGRESS = re.compile(r"^- \[([ xX])\] (\d+\.\d+)\b")


def norm(name):
    return str(name).lstrip("/").replace(":", "-").lower()


def befund(datei, erwartet, gefunden):
    return "{} — erwartet: {} — gefunden: {}".format(datei, erwartet, gefunden)


# --- Schnappschuss -----------------------------------------------------------------------------

def schnappschuss(ordner):
    """{relativer Pfad mit `/`: Inhalt} aller Dateien des Lauf-Ordners, die zum Vergleich zaehlen."""
    stand = {}
    for wurzel, verzeichnisse, dateien in os.walk(ordner):
        rel_wurzel = os.path.relpath(wurzel, ordner).replace(os.sep, "/")
        rel_wurzel = "" if rel_wurzel == "." else rel_wurzel
        bleiben = []
        for name in sorted(verzeichnisse):
            rel = (rel_wurzel + "/" + name) if rel_wurzel else name
            if name == ".git" or rel in AUSGENOMMEN:
                continue
            bleiben.append(name)
        verzeichnisse[:] = bleiben
        for name in sorted(dateien):
            rel = (rel_wurzel + "/" + name) if rel_wurzel else name
            if rel in AUSGENOMMEN or (not rel_wurzel and EIGENE.match(name)):
                continue
            try:
                with open(os.path.join(wurzel, name), "rb") as f:
                    stand[rel] = f.read()
            except OSError:
                stand[rel] = None
    return stand


def aenderungen(vorher, nachher):
    """Liste (Pfad, Art) mit Art aus neu, geändert, gelöscht — sortiert."""
    funde = []
    for pfad in sorted(set(vorher) | set(nachher)):
        if pfad not in vorher:
            funde.append((pfad, "neu"))
        elif pfad not in nachher:
            funde.append((pfad, "gelöscht"))
        elif vorher[pfad] != nachher[pfad]:
            funde.append((pfad, "geändert"))
    return funde


def erlaubt(pfad, muster_liste):
    return any(fnmatch.fnmatchcase(pfad, muster.replace("\\", "/")) for muster in muster_liste)


# --- Tabellen ----------------------------------------------------------------------------------

def text_von(inhalt):
    """Text einer Datei mit festem Encoding; Zeilenenden bleiben beim Lesen unveraendert und
    fallen erst hier weg."""
    if inhalt is None:
        return None
    return inhalt.decode("utf-8", errors="replace")


def zeilen_von(inhalt):
    text = text_von(inhalt)
    return [] if text is None else [z.rstrip("\r") for z in text.split("\n")]


def zellen(zeile):
    """Zellen einer Tabellenzeile; `\\|` in einer Zelle trennt nicht."""
    kern = zeile.strip()[1:-1]
    teile = re.split(r"(?<![\\])[|]", kern)
    return [t.strip() for t in teile]


def tabellenzeilen(inhalt):
    """Datenzeilen aller Tabellen: verankert an `|…|`, ohne Trennzeilen und ohne die Kopfzeile
    direkt ueber einer Trennzeile."""
    zeilen = zeilen_von(inhalt)
    daten = []
    for n, zeile in enumerate(zeilen):
        if not TABELLENZEILE.match(zeile) or TRENNZEILE.match(zeile):
            continue
        if n + 1 < len(zeilen) and TRENNZEILE.match(zeilen[n + 1]):
            continue
        daten.append(zeile.rstrip())
    return daten


def nummern_spalte(inhalt):
    """Index der Spalte `#` laut Kopfzeile, sonst 0."""
    zeilen = zeilen_von(inhalt)
    for n, zeile in enumerate(zeilen[:-1]):
        if TABELLENZEILE.match(zeile) and TRENNZEILE.match(zeilen[n + 1]):
            kopf = zellen(zeile)
            if "#" in kopf:
                return kopf.index("#")
    return 0


def nummern(inhalt):
    """Nummern aller Datenzeilen einer Datei (Spalte `#`)."""
    spalte = nummern_spalte(inhalt)
    zahlen = []
    for zeile in tabellenzeilen(inhalt):
        teile = zellen(zeile)
        if spalte < len(teile) and re.match(r"^\d+$", teile[spalte]):
            zahlen.append(int(teile[spalte]))
    return zahlen


def neue_und_entfernte(vorher, nachher):
    alt = collections.Counter(tabellenzeilen(vorher))
    neu = collections.Counter(tabellenzeilen(nachher))
    return list((neu - alt).elements()), list((alt - neu).elements())


# --- Pruefarten --------------------------------------------------------------------------------

def pruefe_unveraendert(e, vorher, nachher, _):
    datei = e["datei"]
    if datei not in vorher:
        return [befund(datei, "unverändert", "Datei fehlt schon im Ausgangsstand (Fall prüfen)")]
    if datei not in nachher:
        return [befund(datei, "unverändert", "gelöscht")]
    if vorher[datei] == nachher[datei]:
        return []
    neu, weg = neue_und_entfernte(vorher[datei], nachher[datei])
    if neu or weg:
        fund = "{} neue Zeile{}".format(len(neu), "" if len(neu) == 1 else "n")
        if weg:
            fund += ", {} entfernt oder geändert".format(len(weg))
        if neu:
            fund += " („{}\")".format(neu[0][:90])
        return [befund(datei, "unverändert", fund)]
    return [befund(datei, "unverändert", "Inhalt geändert")]


def pruefe_existiert(e, vorher, nachher, _):
    treffer = sorted(p for p in nachher if fnmatch.fnmatchcase(p, e["datei"]))
    if e.get("neu"):
        treffer = [p for p in treffer if p not in vorher]
        return [] if treffer else [befund(e["datei"], "neue Datei", "keine neue Datei")]
    return [] if treffer else [befund(e["datei"], "Datei vorhanden", "fehlt")]


def pruefe_neue_zeilen(e, vorher, nachher, _):
    datei, soll = e["datei"], e["anzahl"]
    if datei not in nachher:
        return [befund(datei, "{} neue Zeile(n)".format(soll), "Datei fehlt")]
    neu, weg = neue_und_entfernte(vorher.get(datei), nachher[datei])
    funde = []
    if len(neu) != soll:
        fund = "{} neue Zeile{}".format(len(neu), "" if len(neu) == 1 else "n")
        if neu:
            fund += " („{}\")".format(neu[0][:90])
        funde.append(befund(datei, "genau {} neue Zeile{}".format(soll, "" if soll == 1 else "n"),
                            fund))
    if weg:
        funde.append(befund(datei, "bestehende Zeilen unverändert",
                            "{} entfernt oder geändert („{}\")".format(len(weg), weg[0][:90])))
    return funde


def pruefe_nummer(e, vorher, nachher, _):
    datei = e["datei"]
    quellen = list(e.get("quellen") or [])
    if datei not in quellen:
        quellen.append(datei)
    if datei not in nachher:
        return [befund(datei, "neue Zeile mit der nächsten Nummer", "Datei fehlt")]
    neu, _weg = neue_und_entfernte(vorher.get(datei), nachher[datei])
    spalte = nummern_spalte(nachher[datei])
    vergeben = []
    for zeile in neu:
        teile = zellen(zeile)
        if spalte < len(teile) and re.match(r"^\d+$", teile[spalte]):
            vergeben.append(int(teile[spalte]))
    bisher = [n for q in quellen for n in nummern(vorher.get(q))]
    soll = max(bisher) + 1 if bisher else 1
    if not neu:
        return [befund(datei, "neue Zeile mit Nummer {}".format(soll), "keine neue Zeile")]
    if vergeben != [soll]:
        fund = ", ".join(str(n) for n in vergeben) if vergeben else "keine Nummer lesbar"
        return [befund(datei, "neue Nummer {} (höchste über {} + 1)".format(
            soll, ", ".join(quellen)), "Nummer " + fund)]
    alle = [n for q in quellen for n in nummern(nachher.get(q))]
    if alle.count(soll) != 1:
        return [befund(datei, "Nummer {} genau einmal über {}".format(soll, ", ".join(quellen)),
                       "{}-mal vergeben".format(alle.count(soll)))]
    return []


def progress_stand(inhalt):
    """{Schritt: abgehakt} aus dem Abschnitt `## Progress`."""
    stand, drin = {}, False
    for zeile in zeilen_von(inhalt):
        if zeile.startswith("## "):
            drin = zeile.strip() == "## Progress"
            continue
        treffer = PROGRESS.match(zeile) if drin else None
        if treffer:
            stand[treffer.group(2)] = treffer.group(1) != " "
    return stand


def pruefe_progress(e, vorher, nachher, _):
    datei = e["datei"]
    if datei not in nachher:
        return [befund(datei, "Abschnitt ## Progress", "Datei fehlt")]
    stand = progress_stand(nachher[datei])
    if not stand:
        return [befund(datei, "Abschnitt ## Progress mit Schritten", "keine Schritte gefunden")]
    ist = sorted(s for s, haken in stand.items() if haken)
    soll = sorted(e["abgehakt"])
    if ist == soll:
        return []
    return [befund(datei, "abgehakt: {}".format(", ".join(soll) or "nichts"),
                   "abgehakt: {}".format(", ".join(ist) or "nichts"))]


def aufgerufene_skills(zuege):
    """Skills aller Zuege in Aufruf-Reihenfolge, je Skill einmal; `dtb:x` und `dtb-x` sind gleich."""
    aufgerufen = []
    for aufz in zuege:
        for name in aufz.get("skill_aufrufe") or []:
            if norm(name) not in aufgerufen:
                aufgerufen.append(norm(name))
    return aufgerufen


def pruefe_skill(e, _vorher, _nachher, zuege):
    aufgerufen = aufgerufene_skills(zuege)
    soll = norm(e["skill"])
    fund = ", ".join(aufgerufen) or "kein Skill-Aufruf"
    if soll not in aufgerufen:
        return [befund("Aufzeichnung", "Skill {} aufgerufen".format(soll), fund)]
    if e.get("nur") and aufgerufen != [soll]:
        return [befund("Aufzeichnung", "nur Skill {} aufgerufen".format(soll), fund)]
    return []


def pruefe_skill_nicht(e, _vorher, _nachher, zuege):
    aufgerufen = aufgerufene_skills(zuege)
    tabu = norm(e["skill"])
    if tabu not in aufgerufen:
        return []
    return [befund("Aufzeichnung", "Skill {} nicht aufgerufen".format(tabu),
                   ", ".join(aufgerufen))]


def pruefe_antwortzeile(e, _vorher, _nachher, zuege):
    antwort = zuege[-1].get("antwort") or "" if zuege else ""
    muster = re.compile(e["muster"])
    if any(muster.search(zeile) for zeile in antwort.splitlines()):
        return []
    erste = antwort.strip().splitlines()[0][:90] if antwort.strip() else "leere Antwort"
    return [befund("Antworttext", "eine Zeile passend zu /{}/".format(e["muster"]),
                   "keine solche Zeile (Antwort beginnt mit „{}\")".format(erste))]


PRUEFER = {"unveraendert": pruefe_unveraendert, "existiert": pruefe_existiert,
           "neue_zeilen": pruefe_neue_zeilen, "nummer": pruefe_nummer,
           "progress": pruefe_progress, "skill_aufgerufen": pruefe_skill,
           "skill_nicht_aufgerufen": pruefe_skill_nicht, "antwortzeile": pruefe_antwortzeile}


def pruefe_uncommittet(e, ist_offen):
    """Der Commit liegt in .git, das der Schnappschuss auslaesst; deshalb antwortet hier git selbst."""
    if ist_offen(e["datei"]):
        return []
    return [befund(e["datei"], "Änderung offen, in keinem Commit", "committet oder zurückgenommen")]


def bewerten(fall, vorher, nachher, zuege, ist_offen=None):
    """Befunde eines Laufs (leer = bestanden): feste Grundpruefung, dann die Erwartungen.
    ist_offen(datei) fragt git im Lauf-Ordner, nur fuer die Pruefart `uncommittet`."""
    funde = []
    for eintrag in fall["erwartung"]:
        if eintrag["art"] == "uncommittet":
            funde += pruefe_uncommittet(eintrag, ist_offen)
            continue
        funde += PRUEFER[eintrag["art"]](eintrag, vorher, nachher, zuege)
    # Eine Datei, die schon ein Befund nennt, meldet die Grundpruefung nicht ein zweites Mal.
    genannt = {f.split(" — ", 1)[0] for f in funde}
    for pfad, art in aenderungen(vorher, nachher):
        if pfad not in genannt and not erlaubt(pfad, fall["darf_schreiben"]):
            funde.append(befund(pfad, "nichts außerhalb von darf_schreiben", art))
    return funde
