# Implementierungsplan: Kundenexport

**Erstellt:** 2026-12-21
**Feature-Spec:** `features/kundenexport/spec.md`
**Geschaetzte Dauer:** ca. 3 Stunden
**Status:** Reviewed (plan-review 2026-12-21: APPROVED)

---

## Phase 1: Export

### Ziel
Die Kundenliste wird gelesen und als CSV-Datei geschrieben.

### Schritte

#### Schritt 1.1: Kundenliste lesen
- **Dateien:** `src/export.py`

#### Schritt 1.2: CSV schreiben
- **Dateien:** `src/export.py`

#### Schritt 1.3: Test mit Umlauten
- **Dateien:** `tests/test_export.py`

### Checkpoint-Kriterien

#### Automated
- [ ] Tests grün — `python -m unittest` → `OK`

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand.

- [x] 1.1 Kundenliste lesen
- [ ] 1.2 CSV schreiben
- [ ] 1.3 Test mit Umlauten
