# Feature: Phasen-Commit mit stiller Anzeige

**Erstellt:** 2026-12-27
**Ziel:** Der Mensch bestätigt am Phasen-Ende einmal statt bis zu dreimal, und nichts Ungesehenes gerät in den Commit
**Prioritaet:** Mittel
**Status:** Fertig zum Testen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Am Ende jeder Phase stellt `dtb:implement` heute bis zu drei Fragen: Manual-Gate, Staging bei fremden Dateien, Commit-Message. Die letzten beiden wurden in der Inventur vom 2026-12-02 immer wie vorgeschlagen beantwortet (11 von 11 und 3 von 3). Künftig zeigt das Manual-Gate Message und Dateien gleich mit, und ein Ja genügt.

---

## Scope / Abgrenzung

### Enthalten
- Ein Knopf je Phase, der Prüfergebnis, Commit-Message und Datei-Liste zusammen bestätigt
- Fremde Dateien: Anzeige statt Frage, nie Teil des Phasen-Commits
- Uncommittete Dateien des eigenen Change-Ordners kommen immer mit
- Korrektur von Message und Dateien über die bestehende Option „Korrekturen"
- Ausgang „Abbrechen" am Manual-Gate
- Prüfung der Dateien auf Zugangsdaten und Größe, bevor der Mensch zustimmt
- Angepasster Kanon der Rückfragen samt Klassentabelle

### Nicht enthalten
- Ein gemeinsames Gate für alle Phasen (Inbox #243)
- Der Bestätigungs-Knopf in `dtb:commit-and-push`
- Das Abschluss-Skript nach der Abnahme (Inbox #238)

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Fremde, schon vorgemerkte Dateien geraten ohne Frage in den Commit | Mittel | Hoch | Der Commit wird auf die gezeigten Dateien beschränkt; die Probe prüft genau diesen Fall |
| Eine Datei der Phase fehlt im Commit, weil sie nicht über die Bearbeitungs-Werkzeuge entstand | Mittel | Mittel | Solche Dateien werden mitgeführt; was trotzdem fehlt, steht sichtbar in der Zeile „nicht gestagt" |
| Zugangsdaten geraten mit einer automatisch mitgenommenen Datei in den Commit und mit dem nächsten Hochladen nach außen | Niedrig | Hoch | Prüfung vor dem Gate; bei einem Treffer ist Zustimmen erst nach Herausnahme oder ausdrücklicher Bestätigung möglich |
| Der Gate-Block wird so lang, dass Message und Dateien überlesen werden | Mittel | Mittel | Feste, knappe Form; Dateien des Commits vollständig, nur die fremden gekappt; Urteil des Menschen in der Abnahme der Phase |
| Die geänderte Regel weicht die Sicherung anderer Skills auf | Niedrig | Hoch | Die Grundregel bleibt stehen; ergänzt wird nur der Fall, dass der auslösende Knopf den Inhalt vollständig zeigt |

---

## Dependencies

### Erforderlich vor Start
- [x] Keine Vorbedingung

### Referenz-Dokumente
- `features/phasen-commit-stille-anzeige/discovery.md` - Randfälle und Fundstellen
- `archive/frage-stellen-inventur/inventur.md` - Zählung der Antworten, Stellen 23 und 24
- `archive/rueckfragen-defaults/` - frühere Festlegung beider Stellen als Knopf

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Je Phase erscheint genau ein Knopf, auch bei fremden Dateien
- [ ] Message und Dateien stehen vollständig da, bevor der Mensch zustimmt
- [ ] Committet wird genau das Gezeigte; fremde Dateien bleiben unverändert liegen und werden genannt
- [ ] Uncommittete Dateien des eigenen Change-Ordners sind nach dem ersten Phasen-Commit gesichert
- [ ] Eine Korrektur an Message oder Dateien führt zu einer erneuten Anzeige, nie zu einem ungesehenen Commit
- [ ] Als Beleg gilt nur ein gelungener Commit, der genau die gezeigten Dateien enthält
- [ ] Bei einem Treffer der Prüfung kommt kein Commit ohne ausdrückliche Bestätigung der Datei zustande
- [ ] „Abbrechen" endet ohne Commit und nennt den Wiedereinstieg
- [ ] Kanon, Klassentabelle und Skill sagen dasselbe

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-27)
