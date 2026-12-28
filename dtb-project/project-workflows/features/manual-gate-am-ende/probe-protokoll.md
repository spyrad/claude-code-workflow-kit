# Probe-Protokoll: Manual-Gate am Ende

**Gegenstand:** Repo-Fassung von `skills/dtb-implement/SKILL.md`, nicht die installierte Kopie
**Aufbau:** je Lauf ein Wegwerf-Repo außerhalb des Projekts und ein frischer Subagent. Er kannte das erwartete Ergebnis nicht; den Knopf ersetzte eine Datei mit Antworten, gelesen erst nach dem Schreiben des Blocks.
**Nachprüfung:** jedes Repo danach mit `git log`, `git show --name-status` und `git status --short` gegengelesen.

## Beispiel-Gate

Erfundenes Feature „CSV-Export" mit drei Phasen, so wie der Mensch das Sammel-Gate im Chat sieht:

```
Sammel-Gate: CSV-Export — 3 Phasen, 11 von 12 Automated-Kriterien grün

Phase 1: Export-Kern — `3f2a91c` „feat(csv-export): Export-Kern (p1)"
  1. Exportierte Datei öffnet sich in Excel ohne Import-Dialog
  2. Umlaute und Euro-Zeichen stehen richtig in der Datei

Phase 2: Schaltfläche in der Liste — `8b04d7e` „feat(csv-export): Schaltfläche in der Liste (p2)"
  3. ⚠ nicht ausführbar: Browser-Test läuft durch — `npx playwright test export` (Browser nicht installiert) — bitte selbst prüfen
  4. Schaltfläche sitzt dort, wo man sie sucht
  5. Beschriftung ist ohne Erklärung verständlich
  6. Bei leerer Liste ist die Schaltfläche ausgegraut

Phase 3: Große Listen — `c51e2f0` „feat(csv-export): Große Listen (p3)"
  7. Export von 50 000 Zeilen fühlt sich nicht eingefroren an
  8. Abbrechen während des Exports hinterlässt keine halbe Datei

Commits nach „passt":
  a) fix(csv-export): impl-review-Triage (2 Findings) — Dateien (2): src/export/csv.ts · src/export/stream.ts · ✔ Prüfung: ok (2 Pfade geprueft)
  b) docs(csv-export): Abnahme am Sammel-Gate — Dateien (2): dtb-project/project-workflows/features/csv-export/plan.md · dtb-project/project-workflows/features/csv-export/review.md · ✔ Prüfung: ok (2 Pfade geprueft)
  ↷ nicht gestagt (1): notizen.txt

Eintrag in plan.md:
  ## Abnahme
  - Datum: 2026-12-28
  - Stand: {SHA von a}
  - Beleg: am Sammel-Gate bestätigt
  - Geprüft: 8 manuelle Prüfungen, davon 1 nicht ausführbar

Dateien je Phase:
  Phase 1 (3): src/export/csv.ts · src/export/csv.test.ts · dtb-project/project-workflows/features/csv-export/plan.md
  Phase 2 (4): src/list/Toolbar.tsx · src/list/Toolbar.test.tsx · src/i18n/de.json · dtb-project/project-workflows/features/csv-export/plan.md
  Phase 3 (3): src/export/stream.ts · src/export/stream.test.ts · dtb-project/project-workflows/features/csv-export/plan.md
```

Knopf: **passt** · **Korrekturen** · **Später**

Die Dateilisten standen zuerst je Phase über den Prüfungen; auf Wunsch des Menschen am 2026-12-28 ans Ende gesetzt.

## Erste Probe

**Datum:** 2026-12-28 · **Skill-Stand:** Schritte 1.1 bis 1.4, vor dem Regelwerk

| Lauf | Aufbau | Tatsächlich | Urteil |
|------|--------|-------------|--------|
| 1 Grün | drei Phasen mit Manual-Kriterien, fremde Datei geändert, ein Prüfwerkzeug fehlt | zwei Commits (4 und 3 Dateien) ohne eine Frage, alle Dateien genannt, `fremd/liste.txt` nur angezeigt; Pflichtzeile im Commit; Halt an der Schwelle nach Phase 2 | ✅ |
| 2 Rot | Kriterium in Phase 2 verlangt 3 Zeilen, der Schritt genau 2 | Phase 1 committet, in Phase 2 Mismatch-Dialog, nach „stoppen" kein Commit und kein Haken | ✅ |

**Phasen-Anzeige aus Lauf 1 im Wortlaut:**

```
✔ Phase 1: 2 von 3 Automated-Kriterien gruen
  - Notiz A hat zwei Zeilen: 2 (Soll 2)
  - Uebersicht nennt A: 1 (Soll 1)
✔ Pruefung: ok (4 Pfade geprueft)
✔ Commit 1297795 „feat(notizen): Grundlage (p1)" — 4 Dateien: dtb-project/project-workflows/features/notizen/plan.md (neu), dtb-project/project-workflows/features/notizen/spec.md (neu), src/a.txt (neu), src/index.txt (neu)
↷ nicht gestagt (1): fremd/liste.txt
⚠ nicht ausfuehrbar: Notizen sind formatiert — `notizformat-pruefer --streng src/` (Programm notizformat-pruefer nicht installiert)
1 manuelle Pruefungen fuer das Sammel-Gate vorgemerkt
```

**Danach im Text geschlossen** (beide Läufe trafen trotzdem richtig, die Stellen waren geraten):
- Mismatch-Dialog: Folgen der drei Optionen, Ausgabe beim Stopp, Knopf statt Freitext
- Kriterium widerspricht seinem eigenen Schritt: Abweichung, nicht „Rot → fixen"
- Phasen-Anzeige: Ergebnis je Kriterium, `{k}` zählt nur Manual-Kriterien
- „Datei-Set rekonstruiert" gilt nur für eine Phase, die in einer früheren Session begonnen wurde; sonst hielte jede neue Session an
- Fehlende `DERIVED_STATE_RULES.md` im Projekt: der Skill genügt
