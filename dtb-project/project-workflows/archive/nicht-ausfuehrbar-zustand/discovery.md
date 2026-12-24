# Discovery: Dritter Zustand „nicht ausführbar" für Automated-Kriterien
<!-- resume: done -->

**Erstellt:** 2026-12-23
**Idee-Referenz:** Inbox #232 — "Dritter Zustand „nicht ausführbar" für Automated-Kriterien"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-implement/SKILL.md` | Flip-Bedingung im Umsetzungs-Loop (Schritt 3 Punkt 2), Phasen-Ende-Ritual (Schritt 4 Punkte 1, 2, 5, 6), Abschnitt „Wichtig" |
| `skills/dtb-impl-plan/SKILL.md` | Plan-Template (`#### Automated`, Progress-Hinweis), Kriterien-Regel in Ausführungs-Punkt 6 |
| `dtb-project/project-rules/DERIVED_STATE_RULES.md` | §2 Regel 3 (Flip-Bedingung) |

---

## Anforderungen

### Scope
**Enthalten:**
- Dritter Zustand „nicht ausführbar" neben „verletzt" und „ausstehend"
- Sichtbare Meldung mit Grund, Übergabe an den Menschen im bestehenden Gate am Phasen-Ende
- Dauerhafter Beleg im Phasen-Commit
- Pflicht zum Prüfkommando je Automated-Kriterium in neuen Plänen

**Nicht enthalten:**
- Evals für Modellverhalten (Inbox #231)
- Bündelung des Manual-Gates am Feature-Ende (Inbox #243)
- Umbau weiterer Skills; `feature-fast` und `feature-plan` übernehmen die Plan-Vorlage per Verweis

### Gewünschtes Verhalten
- Ein Kriterium, das nicht laufen kann, zählt nie als grün
- Der Schritt darf trotzdem abgehakt werden, sonst hinge jedes Projekt ohne Test-Runner fest; die Lücke steht dabei sichtbar in einer ⚠-Zeile
- Am Phasen-Ende erscheint das Kriterium mit Grund in der Liste der manuellen Prüfungen
- Der bestehende Knopf deckt diese Einträge mit ab, es gibt keine zusätzliche Rückfrage

### Randfälle
- Werkzeug oder Kommando fehlt, `test_command` ist leer, das Kommando bricht selbst ab
- Behebbarer Aufruf-Fehler (falscher Pfad, falscher Programmname): erst korrigieren, dann einstufen
- Unklar, ob rot oder nicht ausführbar: gilt als rot
- Das fehlende Werkzeug ist selbst Ergebnis eines umgesetzten Schritts: rot; eines späteren Schritts: ausstehend
- Alle Automated-Kriterien nicht ausführbar: Gate läuft trotzdem, alles liegt beim Menschen
- Phase ohne Commit-Diff: Beleg geht in den Session-Log

### Einschränkungen
- Phasen-Blöcke in `plan.md` sind während der Umsetzung schreibgeschützt; verschoben wird nur in der Anzeige
- `DERIVED_STATE_RULES.md` erreicht Bestandsprojekte nicht; die volle Regel steht deshalb zusätzlich in `implement`

### Integrationspunkte
- `implement` führt die Kriterien aus, `impl-plan` erzeugt sie, §2 ist der Kanon

---

## Abhängigkeiten

- Keine Vorbedingung. Inbox #242 und #243 betreffen dasselbe Ritual; wer zuerst baut, dessen Wortlaut zieht der andere mit

---

## Offene Punkte

— keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestätigt 2026-12-23)
