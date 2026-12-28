# Feature: Manual-Gate am Ende

**Erstellt:** 2026-12-28
**Ziel:** Der Mensch nimmt ein Feature einmal am Ende ab, nach dem Review, statt nach jeder Phase
**Prioritaet:** Mittel
**Status:** Fertig zum Testen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

`dtb:implement` hält heute nach jeder Phase an und wartet auf ein „passt". In der Inventur vom 2026-12-02 lautete die Antwort 12 von 12 Mal „passt". Künftig laufen die Phasen durch, solange die Automated-Kriterien grün sind, jede mit eigenem lokalen Commit. Alle manuellen Prüfungen sammeln sich in einem Gate am Ende, nach `dtb:impl-review`. Das Urteil bleibt beim Menschen, nur der Zeitpunkt ändert sich.

---

## Scope / Abgrenzung

### Enthalten
- **Durchlauf:** grüne Phasen werden ohne Rückfrage committet; je Phase erscheint eine Anzeige mit Prüfergebnis, Commit, fremden Dateien und Zahl der vorgemerkten Prüfungen
- **Halt-Fälle:** rotes Kriterium, Abweichung vom Plan, Treffer oder Ausfall der Commit-Prüfung, nur rekonstruiertes Datei-Set, Plan ohne geteilte Kriterien, kein einziges grünes Automated-Kriterium in der Phase, Session-Schwelle
- **Vorgezogene Prüfung:** Ein Plan kann ein Manual-Kriterium kennzeichnen, auf dem eine spätere Phase aufbaut. Der Lauf hält vor dieser Phase
- **Sammel-Gate:** alle Manual-Kriterien und alle nicht ausführbaren Kriterien, fortlaufend nummeriert, je Phase mit Commit; Antworten `passt`, `Korrekturen`, `Später`
- **Abnahme-Beleg:** `passt` schreibt den Beleg in `## Abnahme` in `plan.md` und sichert ihn mit einem kleinen Abschluss-Commit. Der Checkpoint übernimmt ihn ohne zweite Frage
- **Review-Nachweis:** `dtb:impl-review` hinterlässt auch ohne Befunde eine kurze `review.md`
- **Folgeschritte:** `dtb:workflow-next`, `dtb:pane-start`, `dtb:workflow-checkpoint` und `dtb:impl-review` nennen dieselbe Reihenfolge: Review, Sammel-Gate, Checkpoint
- **Halt nach je drei Schritten** innerhalb einer Phase wird zur reinen Anzeige
- Regelwerk, Plan-Vorlage und Beschreibungen ziehen nach

### Nicht enthalten
- Kette vom Plan-Review bis vor den Merge (Inbox #182)
- Skript für Merge, Push und Archiv (Inbox #238)
- Weniger Rückfragen in `dtb:impl-review` (Inbox #180)
- Ja zur Spec am Ende der Discovery (Inbox #244)
- Schalter für das alte Verhalten
- Pushen: alle Commits bleiben lokal

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Ungewollter Inhalt landet in einem Commit, den vorher niemand sah | Mittel | Mittel | Nur lokal; Commit-Prüfung vor jedem Commit; Dateizahl und fremde Dateien in der Anzeige; Halt bei unsicherem Datei-Set |
| Ein Fehler aus Phase 1 fällt erst am Ende auf, spätere Phasen bauen darauf | Mittel | Hoch | Kennzeichnung im Plan hält vor der abhängigen Phase; Automated-Kriterien laufen am Gate alle noch einmal |
| Das Gate wird nach dem Review vergessen | Mittel | Mittel | Alle Folgeschritt-Anzeigen nennen das offene Gate; im Worktree kein „Ende"-Vorschlag, solange es offen ist |
| Lange Prüfliste wird durchgewinkt | Niedrig | Mittel | Gliederung je Phase mit Nummern; bisherige Pläne haben meist 1 bis 8 Manual-Kriterien |
| Überschneidung mit #244 im Regelwerk | Hoch | Niedrig | Nur betroffene Zeilen ändern; wer als Zweiter gemergt wird, gleicht ab und zählt die Summen neu |

---

## Dependencies

### Erforderlich vor Start
- [x] Zustand „nicht ausführbar" in `dtb:implement` (#232, archiviert)
- [x] Ein Knopf am Phasen-Ende (#242, auf `master`)

### Referenz-Dokumente
- `features/manual-gate-am-ende/discovery.md` - Entscheidungen des Menschen vom 2026-12-27
- `features/phasen-commit-stille-anzeige/` - Grundlage und Muster für die Probe
- `dtb-project/project-rules/DERIVED_STATE_RULES.md` - Statusableitung, §1.2 und §2

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein Plan mit mehreren grünen Phasen läuft bis zur Session-Schwelle ohne eine einzige Rückfrage
- [ ] Jede Phase hat einen eigenen Commit, dessen Dateien die Anzeige nennt
- [ ] In jedem genannten Halt-Fall hält der Lauf an, bevor etwas committet wird oder die nächste Phase beginnt
- [ ] Das Sammel-Gate zeigt jedes Manual-Kriterium und jedes nicht ausführbare Kriterium genau einmal
- [ ] Eine Korrektur am Gate führt zu einem eigenen Commit und stellt das Gate erneut
- [ ] „Später" ändert nichts; ein erneuter Aufruf öffnet das Gate wieder
- [ ] Nach `passt` setzt der Checkpoint „Abgenommen" ohne weitere Frage und zeigt es an
- [ ] Ohne `passt` wird nichts als abgenommen gemeldet
- [ ] Alle Folgeschritt-Anzeigen nennen in jeder Lage denselben nächsten Schritt
- [ ] Bestehende Pläne ohne die neue Kennzeichnung laufen weiter

---

## Offene Punkte

- Was gilt, wenn nach der Abnahme noch Code des Features geändert wird, etwa durch einen zweiten Review-Lauf? Der Beleg in `## Abnahme` gälte dann einem älteren Stand. Zu klären im Plan-Review

---

**Erstellt mit:** `/dtb:feature-plan`
