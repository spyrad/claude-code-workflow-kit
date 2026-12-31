# Feature: Kundenexport

**Erstellt:** 2026-12-20
**Ziel:** Die Kundenliste lässt sich als CSV-Datei exportieren.
**Prioritaet:** Hoch
**Status:** Spezifiziert <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert -->

---

## Executive Summary

Der Vertrieb braucht die Kundenliste in Excel. Ein Befehl schreibt sie als CSV-Datei mit
Kopfzeile; Umlaute bleiben erhalten.

---

## Scope / Abgrenzung

### Enthalten
- Export aller Kunden als CSV mit Kopfzeile
- Spalten: Nummer, Name, Ort, Land

### Nicht enthalten
- Kein Import, keine Filter

---

## Success Criteria

- [ ] `python src/export.py` schreibt `kunden.csv` mit einer Zeile je Kunde
- [ ] Umlaute stehen unverändert in der Datei

---

## Offene Punkte

— keine —
