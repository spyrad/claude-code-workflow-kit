# Implementierungsplan: Beispiel-Feature

**Erstellt:** 2026-12-29
**Feature-Spec:** `features/beispiel-feature/spec.md`
**Geschaetzte Dauer:** ca. 3 Stunden
**Status:** Reviewed (plan-review 2026-12-29: APPROVED)

---

## Phase 1: Export

### Ziel
Die Kundenliste wird gelesen und als CSV-Datei geschrieben.

### Schritte

#### Schritt 1.1: Kundenliste lesen
- **Dateien:** `src/export.py`

#### Schritt 1.2: CSV schreiben
- **Dateien:** `src/export.py`

### Checkpoint-Kriterien

#### Automated
- [ ] Export läuft — `python src/export.py` → Exit 0

---

## Phase 2: Spalten und Test

### Ziel
Die Spalte „Land" ist im Export, ein Test sichert die Umlaute.

### Schritte

#### Schritt 2.1: Spalte Land
- **Dateien:** `src/export.py`

#### Schritt 2.2: Test mit Umlauten
- **Dateien:** `tests/test_export.py`

### Checkpoint-Kriterien

#### Automated
- [ ] Tests grün — `python -m unittest` → `OK`

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand.

- [x] 1.1 Kundenliste lesen
- [x] 1.2 CSV schreiben
- [ ] 2.1 Spalte Land
- [ ] 2.2 Test mit Umlauten
