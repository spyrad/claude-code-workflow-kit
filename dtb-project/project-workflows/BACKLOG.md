# Feature Backlog

**Letzte Aktualisierung:** 2026-12-10 (#199 checkpoint-auto-commit fertig zum Testen)

> Die **Status-Spalte ist eine abgeleitete Anzeige** (Quelle: Artefakte + `## Progress`-Checkboxen,
> Regeln: `project-rules/DERIVED_STATE_RULES.md`). Sie wird von `dtb:workflow-checkpoint`
> synchronisiert — nicht manuell pflegen. Manuell gepflegt werden nur **Prio** und **Ziel**.

---

## Aktive Features

| # | Feature | Status | Prio | Datei | Ziel |
|---|---------|--------|------|-------|------|
| 239 | Frage-Stellen-Inventur | Abgenommen | Mittel | features/frage-stellen-inventur/spec.md | Jede Frage-Stelle der Workflow-Kette trägt im Kanon eine Klasse — wer antwortet heute, wer künftig, unter welcher Bedingung |
| 199 | Checkpoint Auto-Commit | Fertig zum Testen | Mittel | features/checkpoint-auto-commit/spec.md | Der Checkpoint sichert seine eigenen Schreibergebnisse selbst per Commit und pusht nur dort, wo ein Repo das ausdrücklich erlaubt. |

---

## Aufgaben

| # | Aufgabe | Status | Prio | Datei | Beschreibung |
|---|---------|--------|------|-------|--------------|

---

## Ideen / Backlog

| # | Feature | Status | Prio | Datei | Beschreibung |
|---|---------|--------|------|-------|--------------|

---

## Abgeschlossen

| # | Feature | Abgeschlossen | Datei |
|---|---------|---------------|-------|

---

## Status-Legende (abgeleitet aus Artefakten)

| Status | Abgeleitet aus |
|--------|----------------|
| Idee | Nur INBOX-/BACKLOG-Eintrag, keine Artefakte |
| In Discovery | discovery.md existiert, kein spec.md |
| Spezifiziert | spec.md existiert, kein plan.md |
| Geplant | plan.md existiert, 0 Progress-Checkboxen |
| In Arbeit | `## Progress` teilweise abgehakt (X/Y) |
| Fertig zum Testen | Alle Schritte abgehakt |
| Abgenommen | Explizit gesetzt (getestet und freigegeben) |
| Abgeschlossen | Explizit via `/dtb:archive` |
| Pausiert | Explizit gesetzt, ueberschreibt Ableitung |

## Prio-Legende

| Prio | Bedeutung |
|------|-----------|
| Kritisch | Blocker, sofort umsetzen |
| Hoch | Naechster Sprint |
| Mittel | Backlog, bei Kapazitaet |
| Niedrig | Nice-to-have |
