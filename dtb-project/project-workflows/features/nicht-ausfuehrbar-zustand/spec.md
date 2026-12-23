# Feature: Dritter Zustand „nicht ausführbar" für Automated-Kriterien

**Erstellt:** 2026-12-23
**Ziel:** Ein Häkchen heißt „geprüft", nie „konnte nicht prüfen".
**Prioritaet:** Mittel
**Status:** Fertig zum Testen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Das Verifikations-Gate von `implement` kennt heute nur grün, rot und ausstehend. Ein Kriterium, das gar nicht laufen kann, gilt nicht als verletzt und kann still durchrutschen. Künftig wird es als „nicht ausführbar" mit Grund gemeldet, zählt nie als grün und geht an den Menschen.

---

## Scope / Abgrenzung

### Enthalten
- Eigener Zustand „nicht ausführbar" mit klarer Abgrenzung zu rot und ausstehend
- Übergabe solcher Kriterien an die manuelle Prüfung im bestehenden Gate, ohne zusätzliche Rückfrage
- Dauerhafter Beleg: welches Kriterium, welcher Grund, vom Menschen bestätigt
- Neue Pläne nennen je Automated-Kriterium das Prüfkommando; ohne Kommando ist es ein Manual-Kriterium

### Nicht enthalten
- Evals für Modellverhalten (Inbox #231)
- Bündelung des Manual-Gates am Feature-Ende (Inbox #243)
- Nachrüstung bestehender Pläne; sie bleiben ohne Prüfkommando gültig
- Erneute Anzeige bei der Abnahme: `workflow-checkpoint` listet dort nur die Manual-Kriterien des Plans. Bewusst akzeptierte Grenze, die Lücke wurde am Phasen-Ende bestätigt und steht im Commit

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Der neue Zustand wird zur Ausrede für rote Kriterien | Mittel | Hoch | Nur Umgebungsgründe zählen, ein Absturz durch eigenen Code ist rot; Aufruf-Fehler zuerst beheben; im Zweifel gilt rot |
| Der Mensch bestätigt die Lücke, ohne sie zu bemerken | Mittel | Mittel | ⚠-Markierung mit Grund; Kopfzeile des Gates behauptet dann nicht mehr „alles grün" |
| Regel und Laufzeit-Text driften auseinander | Niedrig | Mittel | Beide Stellen im selben Schrittblock ändern und per Suche prüfen |

---

## Dependencies

### Erforderlich vor Start
- [x] Keine

### Referenz-Dokumente
- `features/nicht-ausfuehrbar-zustand/discovery.md` - Module, Randfälle, Einschränkungen
- `skills/CLAUDE.md` - Regel „Werkzeug-Fehlschlag ist kein Datenbefund", hier auf das Phasen-Gate übertragen

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein nicht ausführbares Kriterium erscheint am Phasen-Ende mit Grund unter den manuellen Prüfungen und nie unter den grünen
- [ ] Ein rotes Kriterium wird weiterhin als rot behandelt und blockiert
- [ ] Nach dem Phasen-Commit ist nachlesbar, welche Kriterien nicht ausgeführt werden konnten (ohne Commit-Diff: Zeile im Chat für den nächsten Checkpoint)
- [ ] Ein neu erzeugter Plan nennt je Automated-Kriterium das Prüfkommando

---

## Offene Punkte

— keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestätigt 2026-12-23)
