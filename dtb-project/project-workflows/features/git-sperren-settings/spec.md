# Feature: Git-Sperren im Settings-Seed

**Erstellt:** 2026-12-23
**Ziel:** Claude Code setzt die unverhandelbaren Git-Regeln des Kits selbst durch, nicht nur der Skill-Text.
**Prioritaet:** Hoch
**Status:** Fertig zum Testen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Force-Push, `--no-verify` und `--amend` sind heute nur in Skill-Texten verboten. Sessions, die diese
Skills nie lesen, kennen das Verbot nicht. Der Settings-Seed bekommt deshalb Sperren für diese Befehle
und für `reset --hard` sowie eine Rückfrage für jeden direkten `git push`; Bestandsprojekte ohne die
Sperren bekommen einen Hinweis.

---

## Scope / Abgrenzung

### Enthalten
- Sperren für Force-Push, `--no-verify`, `--amend` und `reset --hard`
- Rückfrage bei jedem direkten `git push`
- Wirkung in Bash und PowerShell, mit und ohne `git -C {pfad}`
- Hinweis in `kit-sync check`, wenn die Sperren im Arbeitsprojekt fehlen
- Ein Satz zur Sperre in `commit-and-push` und `implement`; die Verbote dort bleiben stehen

### Nicht enthalten
- Prüfung des vollen Befehlstexts per Hook (#45)
- Rechte der Worker (#230)
- Automatisches Ändern bestehender Settings, im Projekt oder im Benutzerordner
- Vollständiger Vergleich der Settings-Datei zwischen Kit und Projekt

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Ein Muster greift nicht wie erwartet, die Sperre wirkt nur auf dem Papier | Mittel | Hoch | Praxisprobe im Wegwerf-Repo vor dem Abschluss von Phase 1 |
| Die Rückfrage hält den automatischen Checkpoint-Push an | Niedrig | Hoch | Laut Doku nicht der Fall; die Praxisprobe prüft es |
| Commit wird blockiert, weil seine Nachricht einen gesperrten Schalter erwähnt | Mittel | Niedrig | Hingenommen; Ausweg `git commit -F <datei>` steht im Skill-Text |
| Die Sperre wird für lückenlos gehalten | Mittel | Mittel | Verbote in den Skills bleiben; die Doku im Kit nennt die Lücken |
| Der Hinweis wird als Drift gelesen oder überschreibt etwas | Niedrig | Mittel | Reiner Hinweis, zählt nicht in die Drift-Zahlen, schreibt nichts |

---

## Dependencies

### Erforderlich vor Start
- [x] Umfang und Annahmen per Sammelvorlage bestätigt (2026-12-23)

### Referenz-Dokumente
- `features/git-sperren-settings/discovery.md` - Module, Randfälle, Doku-Quellen
- `skills/dtb-kit-sync/SKILL.md` - bestehender Seed-Hinweis als Vorbild
- `skills/dtb-commit-and-push/SKILL.md` - heutige Sicherheitsregeln

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein Force-Push wird in Bash und in PowerShell blockiert, auch mit `git -C {pfad}`
- [ ] `--no-verify`, `--amend` und `reset --hard` werden ebenso blockiert
- [ ] Ein direkter `git push` fragt nach, auch im Auto-Modus
- [ ] Ein Push über das Prüfprogramm läuft ohne zusätzliche Rückfrage
- [ ] Ein gewöhnlicher Commit läuft unverändert
- [ ] `kit-sync check` meldet fehlende Git-Sperren mit dem Weg zur Abhilfe und ändert keine Datei

---

## Offene Punkte

- Greifen Bash-Regeln für das PowerShell-Werkzeug nicht, sodass beide Reihen nötig sind? (Praxisprobe)
- Trifft ein Muster mit `*` in der Mitte auch den Befehl ohne Zwischentext? (Praxisprobe)

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-23)
