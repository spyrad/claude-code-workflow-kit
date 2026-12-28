# Feature Backlog

**Letzte Aktualisierung:** 2026-12-28 (#180 abgenommen)

> Die **Status-Spalte ist eine abgeleitete Anzeige** (Quelle: Artefakte + `## Progress`-Checkboxen,
> Regeln: `project-rules/DERIVED_STATE_RULES.md`). Sie wird von `dtb:workflow-checkpoint`
> synchronisiert — nicht manuell pflegen. Manuell gepflegt werden nur **Prio** und **Ziel**.

---

## Aktive Features

| # | Feature | Status | Prio | Datei | Ziel |
|---|---------|--------|------|-------|------|
| 180 | Weniger Rückfragen in impl-review | Abgenommen | Mittel | features/impl-review-weniger-rueckfragen/spec.md | Der Mensch beantwortet nach einem Review höchstens drei Fragen je Lauf statt gut fünf, ohne dass ein schwerer Fund untergeht |
| 243 | Manual-Gate am Ende | Fertig zum Testen | Mittel | features/manual-gate-am-ende/spec.md | Der Mensch nimmt ein Feature einmal am Ende ab, nach dem Review, statt nach jeder Phase |
| 244 | Spec-Freigabe am Ende der Discovery | Fertig zum Testen | Mittel | features/spec-freigabe/spec.md | Ein ausdrückliches Ja zum „Was“ am Ende der Discovery, danach entstehen Spec und Plan ohne weiteren Befehl |
| 242 | Phasen-Commit mit stiller Anzeige | Fertig zum Testen | Mittel | features/phasen-commit-stille-anzeige/spec.md | Der Mensch bestätigt am Phasen-Ende einmal statt bis zu dreimal, und nichts Ungesehenes gerät in den Commit |
| — | Bug: Skill-Argument-Ersetzung | Behoben | Mittel | features/skill-argument-ersetzung/bug.md | Skill-Befehle mit `$0` bis `$9` gehen kaputt, sobald der Skill mit Argumenten aufgerufen wird |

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
