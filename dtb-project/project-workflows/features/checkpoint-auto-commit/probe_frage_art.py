"""Probe: Rueckfrage-Kategorie "Mitnehmen" im Messwerkzeug checkpoint-phasen.py (Schritt 3.5).

Das Messwerkzeug liest immer alle Protokolle unter ~/.claude/projects und kennt keine
Eingabedatei. Diese Probe importiert deshalb nur die Funktion `frage_art` und prueft feste Saetze
- unabhaengig von Protokollen, die nach ~30 Tagen verschwinden (L106). Nicht verteilt (liegt im
Change-Ordner, nicht unter skills/).

Aufruf (aus dem Projekt-Root):
    python -I dtb-project/project-workflows/features/checkpoint-auto-commit/probe_frage_art.py
Exit 0 = alle Zuordnungen stimmen.
"""

import importlib.util
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WERKZEUG = os.path.normpath(os.path.join(
    HIER, "..", "..", "archive", "checkpoint-schneller", "checkpoint-phasen.py"))

FAELLE = [
    ("Mitnehmen-Zeile",
     "5  Fremde Aenderungen in . (2 Dateien: a.py, b.md) — als eigenen Commit "
     "„fix(x): y\" mitnehmen?",
     "Mitnehmen"),
    ("Kontrollpunkt mit Kopf, Duplikat- und Mitnehmen-Zeile",
     "# Kontrollpunkt — 2 Frage(n)\n"
     "1  Aehnliche Lektion steht schon in L12: \"Pfade selbst aufloesen …\" — trotzdem erfassen?\n"
     "2  Fremde Aenderungen in . (1 Datei: a.py) — als eigenen Commit „fix(x): y\" mitnehmen?\n"
     "Antwort je Nummer: ja / nein",
     "Mitnehmen"),
    ("Zuordnungsfrage",
     "ist „Checkpoint schneller\" = INBOX #177?",
     "Aufgaben-Zuordnung"),
    ("Duplikat-Zeile im Kontrollpunkt",
     "# Kontrollpunkt — 1 Frage(n)\n"
     "1  Aehnliche Idee steht schon in #199: \"Checkpoint committet selbst …\" — trotzdem erfassen?",
     "Sammelvorlage/Kontrollpunkt"),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    spec = importlib.util.spec_from_file_location("checkpoint_phasen", WERKZEUG)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    fehler = 0
    for name, satz, erwartet in FAELLE:
        ist = modul.frage_art(satz)
        ok = ist == erwartet
        fehler += not ok
        print(f"{'ok    ' if ok else 'FEHLER'} {name}: erwartet {erwartet}, ist {ist}")
    print(f"GESAMT: {'ok' if not fehler else 'FEHLER'}")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
