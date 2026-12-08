# Implementierungsplan: CLAUDE.md ohne Codebase-Karte

**Erstellt:** 2026-11-28
**Feature-Spec:** `features/claude-md-ohne-codebase-karte/spec.md`
**Geschaetzte Dauer:** 3,5–4,5 h zzgl. Anhalte-Runden mit dem Menschen (Fundort ohne Beleg, Groessen-Prognose ueber 14 336 B) — plan-review 2026-11-28
**Status:** Reviewed (plan-review 2026-11-28: REVISE → 6 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Vorlage und Check 6 (`project-init`, `project-health`) | 1 h | Geplant |
| Phase 2 | Kit-CLAUDE.md verschlanken (Fundort-Probe, Namensliste, Datierungen) | 2,5–3,5 h (davon 2.1 Fundort-Probe 1,5–2,5 h) | Geplant |

---

## Ist-Analyse

> Quelle: `discovery.md` (`## Betroffene Module`), Pfade verifiziert 2026-11-28 nach Fast-Forward auf 23d123d.

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-project-init/SKILL.md` | Config-Template Schritt 3 bleibt unberuehrt (kein Config-Key, plan-review 2026-11-28). CLAUDE.md-Template ab Z. ~242: Kommentar „Pflege-Richtlinien" (Z. 247, „schlank halten (<150 Zeilen)", „im gleichen Commit mitaktualisieren"), Abschnitte `Project Context`, `Repository Structure` (Z. 260), `Development Commands`, `Architecture Overview`, `Important Gotchas`, `Quick Reference`, dann DTB-Block mit Sentinel-Markern |
| `skills/dtb-project-health/SKILL.md` | Check 6 Z. 186–198: Zeilen > 160, Entry Points `{repos[backend].path}/src/main.py` / `{repos[frontend].path}/src/main.tsx`, „Critical Backend/Frontend Files". Report `## CLAUDE.md` Z. 340–343 (drei Zeilen). `consumes` enthaelt bereits `workflow.config.yaml` und `CLAUDE.md`; `allowed-tools` enthaelt `Bash` |
| `CLAUDE.md` | 26 344 Bytes, 130 Zeilen. `### Skill Categories` Z. 57–70 (~13 KB). Datierte Verlaufsangaben in Z. 47 (2×), 59 (3×), 60, 61 (2×), 62, 67, 68, 106 (3×) |
| `README.md` | `## Skills Overview` — bleibt unberuehrt (Spec: kein Verweis) |
| `skills/CLAUDE.md` | Z. 675 verweist auf Root-`CLAUDE.md` (Abschnitt `Personas — not hosted here`), der bleibt |
| `skills/dtb-pipeline-graph/SKILL.md` | Verweisziel des neuen Satzes in `Skill Categories` — keine Aenderung |

---

## Phase 1: Vorlage und Check 6

### Ziel
Neue Zielprojekte bekommen eine Vorlage ohne Codebase-Karte; die Groessengrenze (15 KB) steht an genau einer Stelle — in Check 6 —, die Vorlage verweist darauf.

### Schritte

#### Schritt 1.1: CLAUDE.md-Vorlage umstellen
- **Zweck:** Keine Karte, keine Pflegeregel (Spec „Vorlage", „Pflegeregel streichen").
- **Dateien:** `skills/dtb-project-init/SKILL.md` (Abschnitt `### CLAUDE.md mit Sentinel-Markern`)
- **Input:** Leitfragen aus der Spec
- **Output:** Kommentar: „schlank halten — die Groesse prueft `/dtb:project-health` (Check 6)" (keine Zahl im Kommentar), Leitsatz „nur, was der Agent nicht mit einem Befehl selbst findet", Pflegeregel gestrichen; die drei Sub-CLAUDE.md-Zeilen bleiben. Abschnitte `## Project Context`, `## Haltung / Prioritaeten`, `## Development Commands`, `## Glossar`, `## Gotchas` — je Platzhalter in `[…]` mit Leitfrage und „Nicht hierher: …"-Gegenbeispiel. `Important Gotchas` geht in `## Gotchas` auf. DTB-Block zwischen den Markern byte-gleich.
- **Eigenpruefung (L15):** neuen Vorlagentext gegen die Fehlerklasse lesen — kein Platzhalter darf zu Ordner-, Datei- oder Routen-Listen auffordern. Ergebnis eine Zeile in `## Belege`.

#### Schritt 1.2: Check 6 auf KB-Groesse umstellen
- **Zweck:** Check misst die Kostenart, keine festen Einstiegsdateien mehr (Spec „Check 6").
- **Dateien:** `skills/dtb-project-health/SKILL.md`
- **Input:** Randfaelle aus der Spec
- **Output:** `#### Check 6: CLAUDE.md Compliance` (Ueberschrift bleibt): Groesse der Root-CLAUDE.md in Bytes messen (`wc -c < CLAUDE.md`), in KB (/1024, eine Nachkommastelle) gegen die feste Grenze 15 KB — die einzige Stelle, an der die Zahl steht. Fehlt die Datei → `⚠️ keine Root-CLAUDE.md`. Ueberschreitung nur ⚠️. Gemessen wird die ganze Datei inkl. DTB-Block. Abschnitte „Entry Points" und „Quick Reference — Critical Files" entfallen. Report `## CLAUDE.md`: genau `- ✅/⚠️ Root: {N} KB (Limit: 15)`. Die Pruefphrasen `keine Root-CLAUDE.md` und `DTB-Block` stehen je auf einer Zeile (L147).

#### Schritt 1.3: Probelauf Check 6 und Sweep
- **Zweck:** Neue Regel am echten Gegenstand belegen; keine verwaisten Verweise auf die alten Abschnitte (L3, L47).
- **Dateien:** `plan.md` (`## Belege`)
- **Input:** Repo-Fassung `skills/dtb-project-health/SKILL.md` (L74, nie die installierte Kopie)
- **Output:** Check 6 nach Repo-Fassung von Hand gegen das Kit gefahren — Erwartung `⚠️ Root: 25,7 KB (Limit: 15)` (Phase 2 steht noch aus); Randfall „keine CLAUDE.md" an einem leeren Scratchpad-Ordner. Sweep: `grep -rnE "Repository Structure|Architecture Overview|Critical (Backend|Frontend) Files|im gleichen Commit mitaktualisieren|max_zeilen|>160 Zeilen|<150 Zeilen" skills/ agents/ README.md CLAUDE.md` → 0 Treffer. Gemessen wird die Arbeitskopie (CRLF, heute 26 344 B; Index-Fassung LF 26 214 B) — so misst auch Check 6 im Zielprojekt; die Belege-Zeile nennt die Messgrundlage. Ergebnisse als Zeilen in `## Belege`.

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] Neue CLAUDE.md-Vorlage
- [ ] Neuer Check 6 samt Report-Zeile

### Checkpoint-Kriterien

#### Automated
> Feste Bereiche (L115): **Vorlage** = `sed -n '/^\*\*CLAUDE.md (Template fuer Neuanlage):\*\*/,/^<!-- BEGIN dtb -->$/p' skills/dtb-project-init/SKILL.md` (heute 39 Zeilen); **Check 6** = `sed -n '/^#### Check 6/,/^#### Check 7/p' skills/dtb-project-health/SKILL.md`; **Report** = `sed -n '/^## CLAUDE.md$/,/^## Git$/p' skills/dtb-project-health/SKILL.md`. Jeder Bereich muss nicht leer sein (Positivprobe, L130).

- [ ] Die Zahl der Grenze steht nur in Check 6: im Bereich Check 6 ≥ 1 Treffer fuer `15 KB`; kein Config-Key (`grep -c "claude_md" workflow.config.yaml skills/dtb-project-init/SKILL.md` = 0)
- [ ] Im Bereich Vorlage: 0 Treffer fuer `Repository Structure|Architecture Overview|Quick Reference|mitaktualisieren|KB`; je 1 Treffer fuer `^## Haltung`, `^## Glossar`, `^## Gotchas`; `Nicht hierher:` genau 5 Treffer
- [ ] DTB-Block byte-gleich: `diff <(git show 23d123d:skills/dtb-project-init/SKILL.md | sed -n '/^<!-- BEGIN dtb -->$/,/^<!-- END dtb -->$/p') <(sed -n '/^<!-- BEGIN dtb -->$/,/^<!-- END dtb -->$/p' skills/dtb-project-init/SKILL.md)` → leer, und der Block ist nicht leer (Positivprobe, L130)
- [ ] Im Bereich Check 6: 0 Treffer fuer `main.py|main.tsx|Critical`; im Bereich Report genau eine `- ✅/⚠️`-Zeile, und sie enthaelt `KB`
- [ ] Randfaelle Check 6: im Bereich Check 6 je ≥ 1 Treffer fuer `keine Root-CLAUDE.md` und `DTB-Block`, 0 Treffer fuer `❌`
- [ ] Fall 1–3 unberuehrt: `diff <(git show 23d123d:skills/dtb-project-init/SKILL.md | sed -n '/^\*\*Update-Logik (idempotent):\*\*/,/^\*\*CLAUDE.md (Template fuer Neuanlage):\*\*/p') <(sed -n '/^\*\*Update-Logik (idempotent):\*\*/,/^\*\*CLAUDE.md (Template fuer Neuanlage):\*\*/p' skills/dtb-project-init/SKILL.md)` → leer, und der Bereich ist nicht leer (Positivprobe, L130)
- [ ] Sweep aus 1.3 → 0 Treffer
- [ ] `python scripts/lint-skills.py` Exit 0 und `python -m unittest discover -s scripts/tests` gruen

#### Manual
- [ ] Mensch liest die neue Vorlage und bestaetigt: Leitfragen und Gegenbeispiele sind verstaendlich, nichts fordert zu einer Karte auf
- [ ] Mensch nimmt die echte Report-Zeile aus 1.3 (`⚠️ Root: 25,7 KB (Limit: 15)`) als Zielform ab — Wortlaut, Einheit und Limit-Angabe (L64; plan-review 2026-11-28)

---

## Phase 2: Kit-CLAUDE.md verschlanken

### Ziel
Die Kit-CLAUDE.md ist ≤ 14 KB, `### Skill Categories` ist eine Namensliste, keine datierte Verlaufsangabe mehr — ohne dass eine Aussage verloren geht, die nirgends sonst steht.

### Schritte

#### Schritt 2.0: Abgleich mit `master`
- **Zweck:** #199 aendert dieselben CLAUDE.md-Zeilen; Phase 2 kuerzt den aktuellen Stand, nicht einen veralteten.
- **Dateien:** `plan.md` (`## Belege`)
- **Input:** `git log --oneline HEAD..master`
- **Output:** Liegt `master` vorn → `git rebase master` (nur lokal, nie pushen), Konflikte loesen, die Automated-Kriterien von Phase 1 neu fahren. Danach `git rev-parse HEAD` als **Vorher-Basis** fuer Phase 2 in `## Belege` notieren — sie ersetzt in 2.1–2.4 und in den Kriterien von Phase 2 den festen Commit 23d123d.

#### Schritt 2.1: Fundort-Probe vor dem Kuerzen (L141)
- **Zweck:** Jede gestrichene Aussage hat einen Fundort, sonst entscheidet der Mensch.
- **Dateien:** `plan.md` (`## Belege`)
- **Input:** `### Skill Categories` im Stand der Vorher-Basis aus 2.0
- **Groessen-Trockenlauf zuerst:** Namensliste (Schritt 2.2) als Entwurf im Scratchpad, Datierungen (2.3) gestrichen gedacht, Endgroesse hochrechnen (Erwartung ≈ 14 100 B laut plan-review 2026-11-28). Prognose > 14 336 B → anhalten und den Menschen fragen. Ergebnis eine Zeile in `## Belege`.
- **Output:** Je Kategorie-Eintrag die Klammer-Aussagen in Teilaussagen zerlegen — **eine Teilaussage = ein Glied zwischen Semikolons bzw. ein Klammer-Glied** — und je Teilaussage einen Fundort belegen. **Erlaubte Fundorte:** `skills/dtb-*/SKILL.md` (Frontmatter oder Body), `skills/CLAUDE.md`, `agents/CLAUDE.md`, `dtb-project/project-rules/DERIVED_STATE_RULES.md`, die uebrigen Abschnitte der Kit-CLAUDE.md. **Pruef-Frage (Ersetzungsprobe, L10):** „Traegt der Fundort die Aussage vollstaendig?" — ein Stichwort-Treffer allein reicht nicht. In `## Belege`: eine Zaehlzeile `{N} Teilaussagen, {M} mit Fundort`, eine Stichprobe von 10 Fundorten mit `Datei:Zeile` (L17) und je Aussage OHNE Fundort eine Zeile. **Gibt es Aussagen ohne Fundort → anhalten**, dem Menschen je Aussage vorlegen: Fundort nachtragen (in den Skill) oder bewusst streichen. Nie in die Kit-CLAUDE.md zurueckverschieben (Groessenziel, plan-review 2026-11-28).

#### Schritt 2.2: `Skill Categories` als Namensliste
- **Zweck:** Spec-Eingriff 1.
- **Dateien:** `CLAUDE.md`
- **Input:** Ergebnis 2.1
- **Output:** Unter `### Skill Categories` der Satz „Details je Skill stehen in seiner Frontmatter (`description`, `pipeline`), Übersicht: `/dtb:pipeline-graph`. Neue Skills hier nur mit Namen eintragen — keine Erlaeuterung, kein Datum." (Wiederanwuchs-Sperre, plan-review 2026-11-28; Satz auf einer Zeile, L147) und je Kategorie eine Zeile `- **{Kategorie}**: `name`, `name`, …` — je Kategorie nur ihre Leit-Skills (Hauptnennungen vor bzw. ausserhalb der Klammern), keine Querverweise auf Skills anderer Kategorien, keine Klammer-Erlaeuterungen. Gleiche Kategorien, gleiche Reihenfolge. Die vier heute fehlenden Skills `task`, `meeting-dump`, `generate-rules`, `migrate-change-folders` kommen dazu (Kategorie aus ihrer `description`; ≈ 100 B — im Groessen-Trockenlauf 2.1 mitgerechnet).

> **3x3-Block:** Nach Schritt 2.2 → Zusammenfassung + Feedback einholen

#### Schritt 2.3: Datierte Verlaufsangaben entfernen
- **Zweck:** Spec-Eingriff 2.
- **Dateien:** `CLAUDE.md`
- **Input:** Fundstellen aus der Ist-Analyse (Lifecycle Z. 47, Output Locations Z. 106; die in `Skill Categories` sind mit 2.2 weg)
- **Output:** Nur die Datierung faellt („since 2026-09-08 it also captures …" → „it also captures …"; „versioniert seit 2026-09-07" → „versioniert"), der Satz bleibt grammatisch und inhaltlich gleich.

#### Schritt 2.4: Abschluss-Pruefung
- **Zweck:** Zielgroesse, Selbstanwendung, Verweise.
- **Dateien:** `plan.md` (`## Belege`)
- **Input:** fertige `CLAUDE.md`
- **Output:** `wc -c < CLAUDE.md` ≤ 14 336, gemessen an der Arbeitskopie (CRLF — die strengere Messung; Index-Fassung LF liegt darunter); Check 6 nach Repo-Fassung gegen das Kit → `✅`; `skills/CLAUDE.md` Z. 675 — Zielabschnitt `### Personas — not hosted here` vorhanden; Skill-Namen-Abgleich: jeder vorher in `Skill Categories` genannte Skill steht noch drin. Ergebnisse als Zeilen in `## Belege`.

### Deliverables
- [ ] Fundort-Probe in `## Belege`
- [ ] Verschlankte `CLAUDE.md`

### Checkpoint-Kriterien

#### Automated
- [ ] `wc -c < CLAUDE.md` ≤ 14336
- [ ] `grep -cE "(since|seit) 20[0-9]{2}-" CLAUDE.md` = 0 (ganze Datei ist laut Spec die Wirkstelle)
- [ ] Skill-Namen-Abgleich (Skript im Scratchpad, L91): Backtick-Tokens in `### Skill Categories`, geschnitten mit den Skill-Ordnernamen (`ls skills | grep '^dtb-' | sed 's/^dtb-//'`) — Menge vorher (`git show {Vorher-Basis aus 2.0}:CLAUDE.md`) ⊆ Menge nachher, beide nicht leer (Positivprobe, L130); nachher = alle Skill-Ordner (kein Skill fehlt mehr)
- [ ] `grep -c "^### Personas — not hosted here" CLAUDE.md` = 1
- [ ] Wiederanwuchs-Sperre: `grep -c "nur mit Namen eintragen" CLAUDE.md` = 1
- [ ] `## Belege` enthaelt die Zaehlzeile der Fundort-Probe; jede Aussage ohne Fundort traegt eine Entscheidung des Menschen
- [ ] `python scripts/lint-skills.py` Exit 0 und `python -m unittest discover -s scripts/tests` gruen

#### Manual
- [ ] Mensch liest die neue `CLAUDE.md` und bestaetigt: Orientierung fuer eine Kit-Session reicht, nichts Wichtiges fehlt

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Masseinheit der Grenze | Zeilen, KB | KB | L105; Kit-CLAUDE.md 130 Zeilen, aber 26 KB |
| Config-Key fuer die Grenze | `claude_md.max_kb`, feste Zahl in Check 6 | feste Zahl 15 KB nur in Check 6, Vorlage verweist (plan-review 2026-11-28, ersetzt Discovery 3b) | die alte Doppelgrenze 150/160 entstand durch dieselbe Zahl an zwei Stellen — eine Stelle loest das ohne Key; Bedarf an projekt-eigener Grenze nicht belegt (YAGNI), Ueberschreitung nur ⚠️; Key spaeter nachruestbar |
| Abschnittszahl der Vorlage | vier (`## Glossar / Gotchas`), fuenf (getrennt) | fuenf: `Project Context`, `Haltung / Prioritaeten`, `Development Commands`, `Glossar`, `Gotchas` | Glossar = Nachschlagen, Gotchas = Warnung — zusammen unscharf; Spec-Wortlaut nach dem plan-review 2026-11-28 auf fuenf nachgezogen |
| Hoehe der Grenze | 12, 15 KB | 15 KB | Kit-Ziel ≤ 14 KB besteht knapp; nur ⚠️ |
| Tote-Pfade-Pruefung | A weglassen, B eingeschraenkt mit Ignorier-Markierung | A | Probelauf 17/17 Fehlalarme (Discovery 3c) |
| Ablage der Pruef-Ergebnisse | Session-Log, eigene Datei, `plan.md` | `## Belege` in `plan.md` | L20: Ablageort im Plan benannt; im Worktree kein Session-Log; keine neue Datei-Art im Change-Ordner |
| Phasen-Reihenfolge | Kit-CLAUDE.md zuerst, zuletzt | zuletzt | parallele Aenderungen (#199) landen vorher und gehen in der Kurzfassung auf |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (Automated-Kriterien der Phase gruen); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 CLAUDE.md-Vorlage umstellen — `dbdb926`
- [x] 1.2 Check 6 auf KB-Groesse — `dbdb926`
- [x] 1.3 Probelauf Check 6 und Sweep — `dbdb926`
- [x] 2.0 Abgleich mit master — `936a34a`
- [x] 2.1 Fundort-Probe — `936a34a`
- [x] 2.2 Skill Categories als Namensliste — `936a34a`
- [x] 2.3 Datierte Verlaufsangaben entfernen — `936a34a`
- [x] 2.4 Abschluss-Pruefung — `936a34a`

---

## Belege

> Ablageort fuer die Ergebnisse der Pruef-Schritte 1.1 (Eigenpruefung), 1.3, 2.0, 2.1 und 2.4 — status-neutral.

- **1.1 Eigenpruefung (L15), 2026-11-30:** Vorlage gegen die Fehlerklasse gelesen — kein Platzhalter fordert Ordner-, Datei- oder Routen-Listen; Gotchas und Project Context schliessen sie per „Nicht hierher:" ausdruecklich aus, Development Commands verlangt nur nicht Ableitbares. Vorlagen-Bereich jetzt 35 Zeilen (vorher 39).
- **1.3 Probelauf Check 6, 2026-11-30:** Kit (Arbeitskopie, CRLF, 26 344 B) → `- ⚠️ Root: 25,7 KB (Limit: 15)`; Index-Fassung LF 26 214 B (25,6 KB) — gleiches Ergebnis. Leerer Scratchpad-Ordner → `- ⚠️ keine Root-CLAUDE.md`. Grenze: ✅ bis einschliesslich 15 360 B.
- **1.3 Sweep, 2026-11-30:** 0 Treffer; Positivprobe: dasselbe Muster trifft die Fassung 23d123d von `dtb-project-health` 2×. Zusaetzlich `Check 6|Entry Points|Critical Files` repo-weit: nur die Ueberschrift selbst und der neue Verweis in der Vorlage.
- **Messhinweis Phase 1:** Die Plan-Bereiche (sed mit `$`-Anker) liefern auf der CRLF-Arbeitskopie dieselben Zeilenzahlen wie auf CR-bereinigtem Text (Vorlage 35, DTB-Block 13); die Kriterien liefen auf CR-bereinigtem Text.
- **2.0 Abgleich mit master, 2026-11-30:** master lag 2 Commits vorn (d340491, 395b831 — nur `settings.json`, keine Ueberschneidung). `git rebase master` ohne Konflikt (offene SHA-Rueckschreibung in plan.md per temporaerem WIP-Commit geparkt und danach per `git reset HEAD~1` zurueckgeholt). Phase-1-Commit dadurch `c6c9bd8` → `dbdb926` (in `## Progress` nachgezogen). Phase-1-Kriterien neu gefahren: alle gruen (Bereiche 35/13/4 Zeilen, DTB-Block und Fall 1–3 gleich, Sweep 0), lint 45/0, Tests 37 OK. **Vorher-Basis Phase 2:** `dbdb92638c2498030ba9a6490053179617961cec`.
- **2.1 Groessen-Trockenlauf, 2026-11-30:** Namensliste als Entwurf (11 Kategorien, alle 45 Skill-Ordner; `task` → Bug workflow, `generate-rules` → Project setup, `migrate-change-folders` → Maintenance, `meeting-dump` → Knowledge management) ersetzt 13 147 B durch 1 186 B; Datierungen gestrichen gedacht → Prognose **14 300 B** (Arbeitskopie CRLF) ≤ 14 336 — kein Anhalten, Luft 36 B.
- **2.1 Fundort-Probe, 2026-11-30:** **161 Teilaussagen, 158 mit Fundort** (Zeilen 59/61/62: 49/49 · 60/63–66: 43/43 · 67: 32/33 · 68/69: 34/36). Zerlegung nach Plan-Regel, lange Klammern zusaetzlich an „—"/„and" geteilt, wo sie getrennte Fakten tragen; Zeile 63 und `repo-sync` tragen nur Namen. Probe durch vier lesende Subagenten, Stichprobe selbst nachgelesen.
  - Stichprobe (10, Ersetzungsprobe bestanden): `skills/dtb-workflow-checkpoint/SKILL.md:604` (Aufgaben-Vergleich, ein Abgangsvermerk) · `skills/dtb-feature-plan/SKILL.md:190` (Struktur-Check auf impl-plan-Anker) · `skills/dtb-implement/SKILL.md:248` (naechste Phase ohne Rueckfrage, Schwelle) · `skills/dtb-feature-fast/SKILL.md:162` (Selbst-Eskalation 10/2) · `skills/dtb-idea-triage/SKILL.md:358` (Buendel ohne transitive Huelle) · `skills/dtb-archive/SKILL.md:202` (`## Offene Aufgaben` bleibt fuer den Checkpoint) · `skills/dtb-commit-and-push/SKILL.md:22` (Repo-Grenzen aus `--show-toplevel`) · `skills/dtb-pane-start/SKILL.md:319` (Wartepflicht) · `skills/dtb-lesson/SKILL.md:204` (Nummer zaehlt das Archiv mit) · `skills/dtb-project-dashboard/SKILL.md:153` (Worktrees per Verweis, keine Kopie)
  - Ohne Fundort (1): Z. 68 `lesson` — „replaces the dead `pitfalls.md` concept" (Grep `pitfalls` repo-weit: nur CLAUDE.md:68) → **Entscheidung Mensch 2026-11-30: bewusst streichen** (Herkunft, keine geltende Regel)
  - Teilweise (2): Z. 68 `open-question` — Bezeichnung „Variante-c" fuers Ziel-Routing (Verhalten steht in `skills/dtb-open-question/SKILL.md:61-122`, das Label nirgends); Z. 67 `worker` — dass der entfallene Mechanismus ein **Stop-Hook** war (Wegfall steht in `skills/dtb-worker/SKILL.md:407`, der Name nirgends) → **Entscheidung Mensch 2026-11-30: beide bewusst streichen** (Entwurfs-Label bzw. Verlaufswissen; Verhalten steht im Skill)
- **2.3 Datierungen, 2026-11-30:** 5 Stellen (Lifecycle Punkt 3: 2 · Output Locations `lessons.md`: 3), nur die Datierung gestrichen, Saetze unveraendert; danach `grep -cE "(since|seit) 20[0-9]{2}-" CLAUDE.md` = 0.
- **2.4 Abschluss-Pruefung, 2026-11-30:** `CLAUDE.md` Arbeitskopie (CRLF) **14 301 B** ≤ 14 336 (Prognose 14 300); Check 6 nach Repo-Fassung gegen das Kit → `- ✅ Root: 14,0 KB (Limit: 15)`; `### Personas — not hosted here` 1× vorhanden, Verweis `skills/CLAUDE.md:675` („see root `CLAUDE.md`") greift; Skill-Namen-Abgleich (Skript im Scratchpad, Vorher-Basis `dbdb926`): vorher 41 ⊆ nachher 45 = alle 45 Skill-Ordner, neu `generate-rules`, `meeting-dump`, `migrate-change-folders`, `task`; Wiederanwuchs-Sperre 1×; lint 45/0, Tests 37 OK.

---

## Hand-off-Hinweise

> Fuer den WORKTREE-HANDOFF am Ende (`/dtb:workflow-checkpoint` → „Ende") — status-neutral.

- **An #199 `checkpoint-auto-commit`:** Sein Schritt 3.4 zieht in `### Skill Categories` nur den Skill-Namen nach (Konvention „nur mit Namen eintragen — keine Erlaeuterung, kein Datum"); Lifecycle Punkt 3 ohne Datumsangabe.

---

## Umsetzung

Umsetzung mit `/dtb:implement CLAUDE.md ohne Codebase-Karte` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/claude-md-ohne-codebase-karte/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Lektion-Kandidaten

- „Festlegungen der Discovery zu Schwellen und Messgroessen vor dem Speichern gegen lessons.md pruefen — dtb:feature-discover liest keine Lektionen als Prior, ein Widerspruch (hier L105: KB statt Zeilen) faellt sonst erst im Plan auf" (vorgemerkt 2026-11-28)
