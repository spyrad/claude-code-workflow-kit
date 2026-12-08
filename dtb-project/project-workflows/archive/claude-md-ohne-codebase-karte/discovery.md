# Discovery: CLAUDE.md ohne Codebase-Karte
<!-- resume: done -->

**Erstellt:** 2026-11-28
**Idee-Referenz:** Inbox #216 — "CLAUDE.md ohne Codebase-Karte (Vorlage und Kit selbst)"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| skills/dtb-project-init/SKILL.md | Abschnitt „CLAUDE.md mit Sentinel-Markern“ (Z. 215–291): Template mit `Repository Structure`/`Architecture Overview`/`Quick Reference`, Pflegeregel-Kommentar Z. 239–245 |
| skills/dtb-project-health/SKILL.md | Check 6 (Z. 186–198: Entry Points `main.py`/`main.tsx`, „Critical Files“-Sektionen) und Report-Sektion `## CLAUDE.md` (Z. 340–343); Grenze 160 vs. Template <150 |
| CLAUDE.md | Kit-Root, 26 023 Bytes, davon ~13 059 Bytes `### Skill Categories` (Z. 57–70); 18 Commits seit 2026-10-01 |
| README.md | `## Skills Overview` (Z. 64) — möglicher Verweisort, höchstens ein Verweis |
| skills/CLAUDE.md | Z. 675 verweist auf die Root-CLAUDE.md (Personas-Abschnitt) — beim Kürzen mitdenken |
| skills/dtb-pipeline-graph/SKILL.md | erzeugt die Skill-Übersicht aus Frontmatter — Ersatzquelle für die Skill-Liste |

---

## Anforderungen

### Scope
**Enthalten:**
- **Vorlage `dtb:project-init`:** `Repository Structure`, `Architecture Overview`, `Quick Reference` fallen weg; neu `Haltung/Prioritäten`, `Glossar`, `Gotchas` mit dem Leitsatz „nur, was der Agent nicht mit einem Befehl selbst findet“. `Development Commands` bleibt (Befehle sind nicht ableitbar).
- **Pflegeregel streichen:** „im gleichen Commit mitaktualisieren“ entfällt aus dem Template-Kommentar.
- **Check 6 `dtb:project-health`:** nur noch Zeilenzahl (eine Grenze, Vorlage und Check einheitlich). Feste Einstiegsdateien (`main.py`/`main.tsx`) und „Critical Files“-Sektionen entfallen. Die in der Idee vorgeschlagene Tote-Pfade-Prüfung entfällt ebenfalls (Entscheidung 3c, Begründung unter Randfälle).
- **Kit-CLAUDE.md (genau zwei Eingriffe):** `### Skill Categories` → Namensliste je Kategorie (~10 Zeilen, Verweis auf Frontmatter/`dtb:pipeline-graph`); alle Verlaufsangaben („since 2026-…“) raus, auch in `Skill Workflow Lifecycle` und `Output Locations`. Ziel: Datei ≤ 14 KB.
- **Reihenfolge:** Kit-CLAUDE.md als letzte Phase — so landen parallele Änderungen an `Skill Categories` (#215 inzwischen auf `master`, #199 geplant; siehe Abhängigkeiten) vor dem Umbau und gehen in der Kurzfassung auf.

**Nicht enthalten:**
- Bestehende CLAUDE.md in Zielprojekten — keine Migration, die Vorlage wirkt nur bei Neuanlage.
- Der DTB-Block zwischen den Sentinel-Markern bleibt unverändert.
- `skills/CLAUDE.md` (53 KB) — eigener Change.
- `README.md` nur ein Verweis, kein Umbau.
- Keine freie Dopplungs-Prüfung des übrigen Kit-CLAUDE.md-Inhalts.

### Gewuenschtes Verhalten
- **Neues Zielprojekt:** kurze CLAUDE.md-Vorlage mit vier Abschnitten (`Project Context`, `Haltung/Prioritäten`, `Development Commands`, `Glossar`/`Gotchas`); je Abschnitt ein Platzhalter mit Beispielzeile, was hineingehört und was nicht (Kriterium „nicht“: steht im Code/`package.json` oder ist per `ls`/`grep` auffindbar).
- **`dtb:project-health`:** die CLAUDE.md-Sektion meldet nur noch eine Zeile — Zeilenzahl gegen die Grenze. Report-Format (✅/⚠️ je Zeile) bleibt.
- **Kit-Sessions:** spürbar weniger geladener Kontext; Skill-Details stehen in Frontmatter bzw. `SKILL.md`.
- **Grenze als Config-Key:** `claude_md.max_zeilen` in `workflow.config.yaml` (Muster `lessons.schwelle_kb`), Default 150 ohne Key; Vorlage (beim Init eingesetzt) und Check 6 lesen denselben Wert.

### Randfaelle
- **Keine Tote-Pfade-Prüfung (Entscheidung A, 2026-11-28):** Probelauf der Regel (Backtick-Token mit `/`, ohne Platzhalter/Globs/URLs/`~`, relativ zum Root) auf der Kit-CLAUDE.md: 17 Treffer, alle 17 Fehlalarme — Zielprojekt-Pfade (`.claude/skills/`, `dtb-project/project-design/`), optionale bzw. erst erzeugte Dateien (`dtb-project/project-dashboard.html`, `project-rules/UI.md`), relative Teilpfade (`archive/`, `project-rules/lessons.md`). Eine CLAUDE.md nennt legitim Dateien, die (noch) nicht existieren; ohne Codebase-Karte in der Vorlage entfällt zudem die Quelle veraltender Pfade. Verworfen: Variante B (⚠️ nur für Dateipfade mit existierendem erstem Segment) — im Kit weiter ~7 Fehlalarme, bräuchte eine neue Ignorier-Markierung.
- **Fehler:** keine Root-CLAUDE.md → `⚠️ keine Root-CLAUDE.md` (kein Fehler). `claude_md.max_zeilen` keine positive Zahl → Default 150 plus eine ⚠️-Zeile.
- **Grenzwerte:** Überschreitung nur ⚠️, nie ❌. Gezählt wird die ganze Datei inkl. DTB-Block (der Agent lädt die ganze Datei).
- **Edge Cases:** Sub-CLAUDE.md prüft Check 6 weiterhin nicht (nur Root). Bestehende Ziel-CLAUDE.md (Fall 2/3 in `project-init`) bleibt außerhalb des Blocks unberührt, kein Hinweis auf die neue Vorlage (keine Migration).

### Einschraenkungen
- **Verteilung:** `dtb-project-init` und `dtb-project-health` sind Klasse-A-Artefakte — die Änderung erreicht Zielprojekte erst per `dtb:kit-sync`; keine Kompatibilitätsmaßnahme nötig (keine Migration).
- **Config-Key:** `claude_md.max_zeilen` ins `workflow.config.yaml`-Template von `project-init` (Schritt 3) und in die Kit-eigene `workflow.config.yaml`; Bestandsprojekte ohne Key bleiben gültig (Default 150).
- **Kit-Checks:** `python scripts/lint-skills.py` und `python -m unittest discover -s scripts/tests` bleiben grün.
- **Selbstanwendung:** die Kit-CLAUDE.md besteht danach den neuen Check 6 selbst (heute 130 Zeilen < 150).
- **Schreibweise:** die der jeweils bearbeiteten Datei bleibt (ASCII-Umschrift in `SKILL.md`-Texten).
- **Fachlich:** keine; Grenze 500 Zeilen je `spec.md`/`plan.md` unkritisch.

### Integrationspunkte
- `skills/dtb-project-init/SKILL.md` — CLAUDE.md-Template-Abschnitt und Config-Template in Schritt 3 (neuer Key).
- `skills/dtb-project-health/SKILL.md` — Check 6 (Z. 186–198) und Report-Sektion `## CLAUDE.md` (Z. 340–343); die Nummer „Check 6“ bleibt (keine Verschiebung der übrigen Checks).
- `CLAUDE.md` (Kit-Root) — letzte Phase.
- `workflow.config.yaml` (Kit) — Key `claude_md.max_zeilen`.
- `README.md` — höchstens Verweis von `## Skills Overview` auf Frontmatter / `dtb:pipeline-graph`.
- `skills/CLAUDE.md` Z. 675 — verweist auf den Abschnitt `Personas`, der bleibt; nur Gegenprüfung, keine Änderung.
- Keine weiteren Leser der wegfallenden Abschnitte (Scan Schritt 2); `150`/`160` stehen nur in den beiden Skill-Zeilen.
- **Extern:** keine; Verteilung über `dtb:kit-sync` unverändert.

---

## Abhaengigkeiten

- **#215 `plan-review-subagenten` — bereits auf `master` (ec95c1b, archiviert 2026-11-27).** Dieser Branch steht noch auf 8940abb; `master` hat seitdem `CLAUDE.md` (`plan-review`-Zeile in `Skill Categories`, Absatz `Agent Roles`), `README.md`, `skills/dtb-project-init/SKILL.md` und `workflow.config.yaml` (je Block `plan_review.modelle`) geändert. Vor der ersten Umsetzungsphase Branch auf `master` nachziehen (noch keine eigenen Commits — Fast-Forward). Der neue `Agent Roles`-Text enthält keine Verlaufsangabe, bleibt also.
- **#199 `checkpoint-auto-commit` — Plan reviewt, Umsetzung offen (Worktree `pane-checkpoint-auto-commit`).** Überschneidung: sein Schritt 3.3 ergänzt das Config-Template in `project-init` Schritt 3 (Nachbar-Hunk zu unserem Key `claude_md.max_zeilen`); sein Schritt 3.4 zieht in `CLAUDE.md` Lifecycle Punkt 3 und die Kategorie „Development" (`commit-and-push`) nach — genau die Stellen, die unsere letzte Phase kürzt. Kein inhaltlicher Konflikt, aber Merge-Konflikt wahrscheinlich; wer zweiter merged, löst auf. Merged #216 zuerst, schrumpft sein Schritt 3.4 auf Lifecycle Punkt 3 (in `Skill Categories` steht nur noch der Name).
- Weitere aktive Change-Ordner (`checkpoint-ohne-rueckfragen`, `checkpoint-schneller`, `herdr-app-umstellung` im Worktree `pane-checkpoint-auto-commit`): keine Überschneidung mit den betroffenen Modulen.

---

## Offene Punkte

- Vor der ersten Umsetzungsphase den Branch `feature/claude-md-ohne-codebase-karte` per Fast-Forward auf `master` (ec95c1b) nachziehen — sonst plant und baut der Change gegen den Stand vor #215.
- Genauer Wortlaut der neuen Vorlage-Abschnitte (`Haltung/Prioritäten`, `Glossar`, `Gotchas`) samt Beispielzeilen und „gehört nicht hinein"-Kriterium — in der Spec festlegen.
- Form der gekürzten `Skill Categories` (Kategorie + Namen in einer Zeile je Kategorie, Verweis auf Frontmatter bzw. `dtb:pipeline-graph`) — in der Spec festlegen, inkl. ob der Verweis in `README.md` `## Skills Overview` überhaupt nötig ist.

---

**Erstellt mit:** `/dtb:feature-discover`
