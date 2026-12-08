# Feature: CLAUDE.md ohne Codebase-Karte

**Erstellt:** 2026-11-28
**Ziel:** Die CLAUDE.md-Vorlage für Zielprojekte und die CLAUDE.md des Kits enthalten nur noch, was der Agent nicht mit einem Befehl selbst findet.
**Prioritaet:** Mittel
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

`dtb:project-init` schreibt Zielprojekten eine Codebase-Karte vor (Ordner-Baum, Architektur-Überblick, kritische Dateien) samt der Pflicht, sie bei jeder architekturrelevanten Änderung im selben Commit nachzuziehen; `dtb:project-health` Check 6 prüft feste Einstiegsdateien, die es in den meisten Projekten nicht gibt. Die Kit-CLAUDE.md selbst hat 26 KB, davon ~13 KB `### Skill Categories`, die dieselben Angaben wie die Skill-Frontmatter und -Bodies wiederholen und deshalb ständig mitgeändert werden (18 Commits seit 2026-10-01). Der Change stellt die Vorlage auf Haltung, Glossar und Gotchas um, misst die Grenze an der Kostenart (KB) und verschlankt die Kit-CLAUDE.md auf ≤ 14 KB — keine veraltende Karte in Zielprojekten, rund 3 000 Tokens weniger je Kit-Session.

---

## Scope / Abgrenzung

### Enthalten
- **Vorlage in `dtb:project-init`:** Die Abschnitte `Repository Structure`, `Architecture Overview` und `Quick Reference` entfallen. Die Vorlage hat fünf Abschnitte: `Project Context`, `Haltung/Prioritäten`, `Development Commands`, `Glossar`, `Gotchas`. Leitsatz: „nur, was der Agent nicht mit einem Befehl selbst findet". Jeder Abschnitt trägt eine Leitfrage und das Gegenbeispiel, was nicht hineingehört (steht im Code oder ist per Verzeichnis-Listing/Suche auffindbar — z.B. Ordner-Baum, Liste der Routes). Leitfragen: „Was soll der Agent im Zweifel bevorzugen?" (Haltung), „Fachbegriffe, die im Code anders heißen" (Glossar), „Was ist schon einmal schiefgegangen und im Code nicht sichtbar?" (Gotchas). Der genaue Wortlaut entsteht im Plan.
- **Pflegeregel streichen:** „im gleichen Commit mitaktualisieren" entfällt aus dem Vorlagen-Kommentar.
- **Größengrenze in KB:** fest 15 KB, die Zahl steht nur in Check 6; der Vorlagen-Kommentar („schlank halten") verweist auf Check 6 statt eine eigene Zahl zu nennen. Kein Config-Key. Ersetzt die bisherigen, voneinander abweichenden Zeilengrenzen (Vorlage < 150, Check 6 > 160).
- **Check 6 in `dtb:project-health`:** prüft nur noch die Größe der Root-CLAUDE.md in KB gegen die Grenze. Die Prüfung fester Einstiegsdateien und der „Critical Files"-Sektionen entfällt. Die Report-Sektion `## CLAUDE.md` hat eine Zeile.
- **Kit-CLAUDE.md, genau zwei Eingriffe:**
  1. `### Skill Categories` wird zur Namensliste: eine Zeile je Kategorie mit den Skill-Namen, darüber ein Satz „Details je Skill stehen in seiner Frontmatter (`description`, `pipeline`), Übersicht: `/dtb:pipeline-graph`. Neue Skills hier nur mit Namen eintragen — keine Erläuterung, kein Datum." Die vier bisher fehlenden Skills (`task`, `meeting-dump`, `generate-rules`, `migrate-change-folders`) kommen dazu.
  2. Alle datierten Verlaufsangaben („since 2026-…", „seit 2026-…") entfallen — in `Skill Workflow Lifecycle`, `Skill Categories` und `Output Locations`; die Aussage selbst bleibt, nur die Datierung geht (der Zeitpunkt steht in der Git-Historie).
  Ziel: Datei ≤ 14 KB.
- **Reihenfolge:** Die Kit-CLAUDE.md wird als letzte Phase umgebaut.

### Nicht enthalten
- Bestehende CLAUDE.md in Zielprojekten — keine Migration, kein Hinweis; die Vorlage wirkt nur bei Neuanlage.
- Der DTB-Block zwischen den Sentinel-Markern bleibt unverändert.
- `skills/CLAUDE.md` (53 KB) — eigener Change.
- `README.md` — kein Verweis, kein Umbau (`## Skills Overview` ist eine eigenständige Tabelle).
- Keine freie Dopplungs-Prüfung des übrigen Kit-CLAUDE.md-Inhalts; undatierte Verlaufssätze außerhalb von `Skill Categories` (z.B. „Replaces the former flat …") bleiben.
- Keine Prüfung toter Pfade in Check 6 (siehe Entscheidungen).
- Sub-CLAUDE.md prüft Check 6 weiterhin nicht.

### Entscheidungen
- **Grenze in KB statt Zeilen (2026-11-28, ersetzt `claude_md.max_zeilen: 150` aus der Discovery 3b):** Lektion L105 — Größen-Schwellen an der Kostenart messen (Bytes/KB für geladene Priors), nie an einer Ersatzgröße wie Zeilen. Beleg am Gegenstand: Die Kit-CLAUDE.md hat 130 Zeilen (unter jeder Zeilengrenze), aber 26 KB.
- **Keine Tote-Pfade-Prüfung (Discovery 3c, Variante A):** Probelauf der Regel auf der Kit-CLAUDE.md ergab 17 Treffer, alle Fehlalarme (Zielprojekt-Pfade, optionale bzw. erst erzeugte Dateien, relative Teilpfade). Ohne Codebase-Karte entfällt zudem die Quelle veraltender Pfade.
- **Kein Config-Key (plan-review 2026-11-28, ersetzt den Key aus der Discovery 3b):** Eine feste Zahl an einer Stelle reicht; ein abweichender Wert je Projekt ist bisher nicht verlangt (YAGNI). Ein Key ist später nachrüstbar.
- **Kein README-Verweis:** `## Skills Overview` trägt die Skill-Übersicht bereits selbst.

---

## Gewünschtes Verhalten

- **Neues Zielprojekt:** bekommt eine kurze Vorlage mit fünf Abschnitten; jeder Platzhalter sagt, was hineingehört und was nicht.
- **`dtb:project-health`:** meldet in `## CLAUDE.md` genau eine Zeile `✅/⚠️ Root: {N} KB (Limit: 15)`; Report-Format (✅/⚠️ je Zeile) bleibt; die Nummer „Check 6" bleibt.
- **Kit-Sessions:** spürbar weniger geladener Kontext; wer Details zu einem Skill braucht, liest dessen Frontmatter oder `SKILL.md`.

### Randfälle
- Keine Root-CLAUDE.md → `⚠️ keine Root-CLAUDE.md` (kein Fehler).
- Überschreitung → nur ⚠️, nie ❌. Gemessen wird die ganze Datei inkl. DTB-Block (der Agent lädt die ganze Datei).
- Bestehende Ziel-CLAUDE.md (Fall 2/3 in `project-init`) bleibt außerhalb des Blocks unberührt.

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Beim Kürzen von `Skill Categories` gehen Aussagen verloren, die nirgends sonst stehen (Lektion L141) | Mittel | Hoch | Vor dem Kürzen je gestrichener Aussage den Fundort belegen — in einem Skill, in `skills/CLAUDE.md`, `agents/CLAUDE.md`, `DERIVED_STATE_RULES.md` oder einem anderen Abschnitt der Kit-CLAUDE.md; ohne Fundort anhalten und den Menschen fragen |
| Merge-Konflikt mit #199 `checkpoint-auto-commit` (ändert `CLAUDE.md` Lifecycle Punkt 3, Kategorie „Development" und das Config-Template in `project-init`) | Hoch | Niedrig | Kein inhaltlicher Konflikt; wer zweiter merged, löst auf. Merged #216 zuerst, schrumpft der Nachzug von #199 in `Skill Categories` auf den Namen |
| Neue Vorlage enthält selbst wieder Karten-Inhalt (Fehlerklasse des Features, Lektion L15) | Niedrig | Mittel | Eigener Prüfschritt: neuer Vorlagentext gegen das Kriterium „per Befehl auffindbar" gelesen |
| Default 15 KB ist für Zielprojekte zu großzügig oder zu streng | Mittel | Niedrig | Nur ⚠️; ein Config-Key ist bei Bedarf nachrüstbar |
| Weitere Leser der wegfallenden Abschnitte übersehen | Niedrig | Mittel | Repo-weiter Sweep nach den alten Abschnittsnamen und Grenzwerten (Lektion L3) |

---

## Dependencies

### Erforderlich vor Start
- [x] Branch per Fast-Forward auf `master` mit #215 (`plan-review-subagenten`) — erledigt 2026-11-28 (23d123d)

### Referenz-Dokumente
- `features/claude-md-ohne-codebase-karte/discovery.md` — Discovery inkl. Probelauf Tote-Pfade-Regel
- `skills/dtb-project-init/SKILL.md` — Vorlage und Config-Template
- `skills/dtb-project-health/SKILL.md` — Check 6 und Report
- `CLAUDE.md` — Kit-CLAUDE.md
- `dtb-project/project-rules/lessons.md` — L3, L15, L105, L141

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Die Vorlage in `dtb:project-init` enthält keinen der Abschnitte `Repository Structure`, `Architecture Overview`, `Quick Reference` und keine Pflegeregel „im gleichen Commit"; sie enthält die fünf Abschnitte mit Leitfrage und Gegenbeispiel
- [ ] Die Zahl 15 KB steht nur in Check 6, die Vorlage verweist auf Check 6; kein Config-Key `claude_md.*`
- [ ] Check 6 prüft nur die KB-Größe gegen 15 KB und deckt die drei Randfälle ab; keine Prüfung von Einstiegsdateien oder „Critical Files" mehr
- [ ] Die Kit-CLAUDE.md ist ≤ 14 KB und besteht den neuen Check 6
- [ ] `### Skill Categories` ist eine Namensliste mit Verweis-Satz und Satz gegen erneutes Anwachsen; keine datierte Verlaufsangabe mehr in der Kit-CLAUDE.md
- [ ] Für jede in `Skill Categories` gestrichene Aussage ist ein Fundort belegt oder vom Menschen entschieden
- [ ] `python scripts/lint-skills.py` und `python -m unittest discover -s scripts/tests` bleiben grün

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-plan`
