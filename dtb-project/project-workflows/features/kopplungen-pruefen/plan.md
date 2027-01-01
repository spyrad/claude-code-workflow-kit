# Implementierungsplan: Kopplungen pruefen

**Erstellt:** 2027-01-01
**Feature-Spec:** `features/kopplungen-pruefen/spec.md`
**Geschaetzte Dauer:** ca. 20–30 min Sitzungszeit, ohne Review und Abnahme
**Status:** Reviewed (plan-review 2027-01-01: REVISE → 4 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Register, Gleichheits-Pruefung, Selbsttests | ca. 15 min | Geplant |
| Phase 2 | Hinweise kuerzen, Doku nachziehen | ca. 10 min | Geplant |

---

## Ist-Analyse

> Quelle: `discovery.md` (15 Module, Pfade verifiziert), dazu `dtb-workflow-next` aus dem plan-review + Messung am 2027-01-01.

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `scripts/lint-skills.py` | 322 Zeilen; `lint(root, exceptions)` haelt `pipelines` je Skill, aber nicht die Texte; `read_skill` normalisiert CRLF; `--ohne-ausnahmen` leert `EDGE_EXCEPTIONS`; Bestand 0 FEHLER / 0 WARNUNGEN |
| `scripts/tests/test_lint_skills.py` | 40 Tests, 31 s (je Test ein Prozess-Start); `ExceptionTests` ruft `lint()` direkt auf, das ist das Muster fuer neue Tests |
| `skills/CLAUDE.md` | „Machine check" Zeile 32 ff., Skill-Tabelle Zeile 635 (ohne `idea-triage`), Guard-Vorlage ab „### Worktree-Guard (kanonische Vorlage)", „Kopplungs-Hinweise" Zeile 858 |
| `CLAUDE.md` | Zeile 25: „lints the frontmatter of `skills/dtb-*/SKILL.md`" |
| `skills/dtb-project-health/SKILL.md` | Check 8 (Zeile 208 ff.) zaehlt die Abdeckung des Skripts auf |
| `skills/dtb-idea/SKILL.md` | Referenz des Guards; 1 Anker-Hinweis (Zeile 78); Zeile 117 „Kein Leser per Referenz mehr" ist kein Anker-Hinweis und bleibt |
| `skills/dtb-feature-discover/SKILL.md` | 1 Anker-Hinweis (215); Leser mit 4 Ankern |
| `skills/dtb-feature-plan/SKILL.md` | 4 Anker-Hinweise (50, 126, 185, 401); Leser mit 5 Ankern; `Spec-Freigabe:` steht eingerueckt, nie am Zeilenanfang |
| `skills/dtb-impl-plan/SKILL.md` | 5 Anker-Hinweise (30, 66, 100, 209, 281) |
| `skills/dtb-idea-review/SKILL.md` | 1 Anker-Hinweis (146) |
| `skills/dtb-idea-triage/SKILL.md` | 1 Anker-Hinweis als Ziel (806); 624, 726, 742 sind Leser-Hinweise und bleiben |
| `skills/dtb-lesson/SKILL.md` | 3 Anker-Hinweise (112, 155, 176), je zwei Leser |
| `skills/dtb-open-question/SKILL.md` | 3 Anker-Hinweise (107, 132, 166) |
| `skills/dtb-project-dashboard/SKILL.md` | 2 Anker-Hinweise (30, 248); Guard-Bash-Block unter „### Schritt 1: Worktree-Erkennung" |
| `skills/dtb-worker/SKILL.md` | 4 Anker-Hinweise (73, 189, 274, 470) |
| `skills/dtb-workflow-next/SKILL.md` | 1 Anker-Hinweis (185, beginnt mit „Leser per Verweis:", nachgetragen im plan-review); Referenz des Blocks „In Worktrees" |

---

## Phase 1: Register, Gleichheits-Pruefung, Selbsttests

### Ziel
Der Lint erkennt fehlende Anker und abweichende Bloecke; der heutige Bestand bleibt gruen.

### Schritte

#### Schritt 1.1: Anker-Register
- **Zweck:** Jede Laufzeit-Kopplung mechanisch pruefen
- **Dateien:** `scripts/lint-skills.py`
- **Input:** Die Struktur-Check-Tabellen der 8 Leser (`grep -n "Anker fehlt" skills/dtb-*/SKILL.md` fuehrt zu jeder Stelle)
- **Output:** `ANCHORS` mit 36 Tupeln `(Leser, Ziel, Schaerfe, Anker, Grund)`, Anker im Klartext ohne Backslash und `^`; Schaerfe `zeile` (7 in `idea-triage`, 5 in `workflow-checkpoint` Schritt 0), `text` (nur `Spec-Freigabe:`), sonst `anfang`. Neue Funktion `check_anchors(report, bodies, anchors)` auf einem Woerterbuch Skill → Text, das `lint()` beim Einlesen fuellt (Skills mit Frontmatter-FEHLER: Eintrag `None`, keine Folgemeldung). Signatur: `lint(root, exceptions=EDGE_EXCEPTIONS, anchors=ANCHORS, blocks=BLOCKS)`; `main()` uebergibt bei `--ohne-ausnahmen` dreimal `()`. Nie leere Defaults, sonst prueft ein Aufrufweg still nichts. Regeln:
  - `anker-fehlt` (FEHLER, am Ziel): kein Treffer in der verlangten Schaerfe, oder Ziel-Skill fehlt. Detail: `{Leser} sucht "{Anker}" in {Ziel} ({Schaerfe})`
  - `anker-verwaist` (WARNUNG, am Leser): Leser fehlt, oder sein Text ohne Backslashes enthaelt weder `` `{Anker} `` noch `` `^{Anker} ``. Zitat-Zeilen (`>`) zaehlen nicht
  - `anker-grund` (FEHLER): Grund leer; `anker-schaerfe` (FEHLER): unbekannter Wert
  - `anker-register` (FEHLER, am Leser): Text enthaelt „Anker fehlt", Skill steht in keinem Eintrag als Leser
  - Alle neuen Regeln (auch 1.2) ersetzen ` — ` im Detail an einer gemeinsamen Stelle durch ` - `: Der Docstring verspricht ein Detail ohne diese Zeichenfolge, der Anker `**Ausarbeiten (2) — Dreier-Weiche …` enthaelt sie

#### Schritt 1.2: Gleichheits-Pruefung
- **Zweck:** Wortgleiche Bloecke gegen ihre Referenz halten
- **Dateien:** `scripts/lint-skills.py`
- **Input:** Referenz `dtb-idea` (Guard), `dtb-workflow-next` („In Worktrees")
- **Output:** Register `BLOCKS` und `check_blocks(report, bodies, blocks)`. Ein Block wird ueber eine Anker-Zeile gefunden. Die Suche endet an der naechsten Ueberschrift gleicher oder hoeherer Ebene (beim Bereich „In Worktrees": an der naechsten Ueberschrift); Zeilen in Code-Bloecken zaehlen nicht als Ueberschrift. Kein Treffer bis dahin = `block-fehlt`, nie der naechste fremde Block. Drei Arten:
  - Guard-Bash: erster ```` ```bash ````-Block nach der Anker-Zeile. Traeger: die 11 Voll-Guard-Skills (`## Worktree-Guard`), `dtb-project-dashboard` (`### Schritt 1: Worktree-Erkennung`), `skills/CLAUDE.md` (`### Worktree-Guard (kanonische Vorlage)`)
  - Guard-Meldung: erster Code-Block nach der Anker-Zeile, der ⛔ enthaelt; `dtb:{eigener Name}` wird vor dem Vergleich durch einen Platzhalter ersetzt. Traeger: nur die 11 Skills
  - Bereich „In Worktrees": von `**Worktree-Stand (operative Kopie` bis zum Ende des naechsten Code-Blocks. Traeger: 3 Skills
  - Regeln: `block-fehlt` (FEHLER, am Traeger), `block-abweichung` (FEHLER, am Traeger; Detail nennt Skill, Referenz und erste abweichende Zeile), `block-referenz` (FEHLER, einmal; dann kein Vergleich dieser Art)
  - Traeger mit Eintrag `None` werden uebersprungen; ist die Referenz `None`, entfaellt der Vergleich dieser Art ohne `block-referenz`
  - `skills/CLAUDE.md` liest `lint()` ueber eine eigene Lesefunktion (UTF-8, CRLF normalisiert, ohne Frontmatter-Pflicht), nur wenn `blocks` nicht leer ist, und uebergibt den Text unter dem Schluessel `skills/CLAUDE.md`; so heisst der Traeger auch im Befund. Fehlt die Datei, genau ein `block-fehlt`
  - Traegt ein weiterer Skill einen Guard (`GUARD_RE`, trifft auch `###`), wird er mitverglichen
  - `--ohne-ausnahmen` schaltet beide Register ab (Signatur in 1.1); Docstring und Kommentare nachziehen

#### Schritt 1.3: Selbsttests
- **Zweck:** Belegen, dass jede Regel anschlaegt und nichts Zusaetzliches meldet
- **Dateien:** `scripts/tests/test_lint_skills.py`
- **Input:** Regeln aus 1.1 und 1.2
- **Output:** Neue Tests laufen im selben Prozess (ein Prozess-Start nur im Durchstich-Test), eigene Listen als Parameter, exakte Befundmenge. `ExceptionTests.lint_with` uebergibt `anchors=(), blocks=()`, sonst werden die 7 bestehenden Tests rot:
  - je Regel ein gruener und ein roter Fall; dazu Anker nur im Hinweistext, angehaengtes Wort bei `zeile`, fehlende Referenz ohne Folgefehler, anderer Skill-Name in der Meldung, Guard-Block geloescht bei spaeterem Bash-Block, `skills/CLAUDE.md` vorhanden und fehlend, ganze Befundzeile fuer den Anker mit ` — `
  - ueber echte Dateien und `lint()`, nicht ueber die Einzelfunktionen: CRLF, kaputtes Frontmatter in Ziel, Leser, Traeger und Referenz (Normalisierung und `None` entstehen erst dort)
  - Durchstich-Test: `skills/` samt `skills/CLAUDE.md` in einen Temp-Ordner kopieren, einen Anker und einen Guard-Block aendern, das Skript ohne `--ohne-ausnahmen` als Prozess starten → Exit 1, genau diese Befunde, Detail mit Leser, Ziel und Anker
  - Mutationstest am echten Bestand: je Eintrag in `ANCHORS` den Anker im geladenen Text des Ziels umbenennen → genau die Eintraege mit diesem Ziel und Anker werden FEHLER. Geaendert wird innerhalb des Ankers, nicht durch Anhaengen: bei `zeile`/`anfang` nur die treffende Zeile, bei `text` alle Vorkommen. Grund: `feature-plan` ist Ziel von `## Wichtig - Anweisungen fuer die Ausfuehrung` und nennt denselben Text als Leser; ueberall ersetzt kaeme zusaetzlich `anker-verwaist`
  - Mutationstest am echten Guard: je Traeger ein Zeichen im Block aendern → genau ein FEHLER an diesem Traeger; bei der Referenz `dtb-idea` weichen alle uebrigen ab, dieser Fall wird eigens geprueft
  - Tests am echten Bestand pruefen zuerst den unveraenderten Stand: Meldet er schon Befunde, werden sie mit Begruendung uebersprungen. Der Selbsttest laeuft in der CI vor dem Lint; sonst saehe der Mensch einen Testfehler statt der Lint-Meldung. Der Workflow bleibt unveraendert

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

### Deliverables
- [ ] `scripts/lint-skills.py` mit `ANCHORS` und `BLOCKS`
- [ ] Erweiterter Selbsttest

### Checkpoint-Kriterien

#### Automated
- [ ] Bestand gruen — `python scripts/lint-skills.py` → Exit 0, Schlusszeile `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Selbsttest gruen — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → `OK`
- [ ] Register vollstaendig — `python -c "import importlib.util as u;s=u.spec_from_file_location('l','scripts/lint-skills.py');m=u.module_from_spec(s);s.loader.exec_module(m);print(len(m.ANCHORS),len({a[0] for a in m.ANCHORS}))"` → `36 8`
- [ ] Skill-Texte unberuehrt — `git status --short skills/` → leer

---

## Phase 2: Hinweise kuerzen, Doku nachziehen

### Ziel
Die Hinweise nennen nur noch, was der Lint nicht prueft; die Doku beschreibt die neue Pruefung.

### Schritte

#### Schritt 2.1: Anker-Hinweise kuerzen
- **Zweck:** Doppelte Pflege-Anweisung durch den Verweis auf das Register ersetzen
- **Dateien:** `skills/dtb-feature-discover/SKILL.md`, `skills/dtb-feature-plan/SKILL.md`, `skills/dtb-impl-plan/SKILL.md`, `skills/dtb-idea/SKILL.md`, `skills/dtb-idea-review/SKILL.md`, `skills/dtb-idea-triage/SKILL.md`, `skills/dtb-lesson/SKILL.md`, `skills/dtb-open-question/SKILL.md`, `skills/dtb-project-dashboard/SKILL.md`, `skills/dtb-worker/SKILL.md`, `skills/dtb-workflow-next/SKILL.md`; neu `features/kopplungen-pruefen/probe-hinweise.py`
- **Input:** Die 26 Stellen aus der Ist-Analyse
- **Output:** Je Stelle entfallen nur Grep-Beschreibung und Umbenennungs-Anweisung, letztere nur fuer Anker, die fuer diesen Leser in `ANCHORS` stehen. In `dtb:worker` (274) bleibt der Satz zum dritten Leser (`pane-start`, `#### Hinweg: Vorbedingungen`) samt Umbenennungs-Warnung stehen: Kein Struktur-Check und kein Register kennt diesen Titel. Es bleiben: jeder Leser mit Schritt, abweichendes Verhalten des Lesers (z.B. „Rueckfrage ersetzt der Kontrollpunkt"), die Warnung vor inhaltlichem Umbau. Form: „Anker von `dtb:{leser}` ({Schritt}), geprueft im Register von `scripts/lint-skills.py`. Inhaltlicher Umbau → {Stelle} dort mitziehen." Jede gestrichene Aussage einzeln gegen diese Liste halten. Zeilenenden der Dateien erhalten. Die Probe traegt eine feste Liste der 26 Stellen (Datei und Zeile im Stand `d8ab8ed`), ordnet alt zu neu ueber den Abschnitt zu, in dem der Hinweis steht, und meldet jeden verlorenen Leser. Namen gelten mit und ohne `dtb:` (Abgleich gegen die Skill-Ordner; `project-dashboard` 248 nennt `workflow-checkpoint` ohne Praefix). 0 gefundene Hinweise sind ein Fehlschlag. Sie laeuft einmal vor dem Kuerzen (gruen) und einmal mit absichtlich entferntem Leser (muss rot werden), erst dann zaehlt sie

#### Schritt 2.2: Autoren-Doku
- **Zweck:** Regel und Pruefung im selben Change halten
- **Dateien:** `skills/CLAUDE.md`, `CLAUDE.md`
- **Input:** Regeln aus Phase 1
- **Output:** `skills/CLAUDE.md`: „Machine check" nennt Anker- und Block-Pruefung samt der Pflicht, einen neuen Struktur-Check in `ANCHORS` einzutragen; Guard-Vorlage nennt den Lint als Pruefer der Byte-Gleichheit; „Kopplungs-Hinweise" grenzt ab (Anker und Bloecke prueft der Lint, Inhalt bleibt Handarbeit); `idea-triage` in der Zeile Voll-Guard. `CLAUDE.md`: Satz zum Lint um Kopplungen ergaenzt

#### Schritt 2.3: Check 8 in project-health
- **Zweck:** Die Modell-Sicht prueft nicht doppelt
- **Dateien:** `skills/dtb-project-health/SKILL.md`
- **Input:** Regeln aus Phase 1
- **Output:** Aufzaehlung „deckt ab" um Anker-Register und wortgleiche Bloecke ergaenzt

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

### Deliverables
- [ ] 26 gekuerzte Hinweise in 11 Skills
- [ ] Doku in `skills/CLAUDE.md`, `CLAUDE.md`, `dtb-project-health`

### Checkpoint-Kriterien

#### Automated
- [ ] Lint weiter gruen — `python scripts/lint-skills.py` → Exit 0, `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Kein Leser verloren — `python dtb-project/project-workflows/features/kopplungen-pruefen/probe-hinweise.py` → `26 Hinweise, 0 verlorene Leser`
- [ ] Nur Hinweiszeilen geaendert (fester Stand vor dem Feature; nach dem Phasen-Commit `d8ab8ed..{SHA}` vergleichen) — `D=$(git diff -U0 d8ab8ed -- skills/dtb-*/SKILL.md ':!skills/dtb-project-health' | grep -E '^[-+]' | grep -vE '^(\+\+\+|---)'); [ -n "$D" ] && echo "$D" | grep -cvE '^[-+] *>' || [ -n "$D" ] || echo LEER` → `0` (`LEER` = Fehlschlag)
- [ ] Tabelle ergaenzt — `grep -E '^\| \*\*Voll-Guard\*\*' skills/CLAUDE.md | grep -c 'idea-triage'` → `1`
- [ ] Doku nennt das Register — `grep -c 'ANCHORS' skills/CLAUDE.md` → mindestens `1`

#### Manual
- [ ] Zwei gekuerzte Hinweise (`dtb:lesson` Schritt 3, `dtb:worker` Pane-Ausfuehrung) lesen: Ist noch klar, wer hier mitliest und was beim Umbau mitzuziehen ist?

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Guard in einem neuen, nicht gelisteten Skill | ignorieren, mitvergleichen | mitvergleichen | Annahme, nicht in der Discovery: Sonst bliebe ein neuer Guard ungeprueft; die feste Liste dient nur dazu, einen verlorenen Guard zu bemerken |
| Anker-Form im Register | Suchmuster, Klartext | Klartext plus Schaerfe | Leser schreiben teils Regex, teils Klartext; Klartext ist in beiden auffindbar |
| Erkennung „verwaist" | Text irgendwo, nur in Backticks | nur in Backticks, ohne Zitat-Zeilen | Leser tragen eigene Ueberschriften wie `## Schritt 6`; die wuerden einen verwaisten Eintrag verdecken |
| Erkennung „Leser ohne Eintrag" | je Anker, je Skill | je Skill | Die Tabellenformen der Leser sind verschieden; ein zusaetzlicher Anker in einem schon gelisteten Leser bleibt damit unbemerkt (benannte Grenze) |
| Hinweise „in allen dreien wortgleich" (`workflow-next` 181, `backlog-status` 105, `workflow-resume` 219) | kuerzen, stehen lassen | stehen lassen | Sie nennen auch `DERIVED_STATE_RULES.md` §10 als Quelle, und die prueft der Lint nicht |
| Grenze `Spec-Freigabe:` | beheben, benennen | benennen | Der Text steht dreimal in `feature-plan` (136, 166, 182), ein Treffer genuegt; faellt nur die gemeinte Regel weg, bleibt der Lint gruen, genau wie der Laufzeit-Check |
| Grenze „verwaist" | beheben, benennen | benennen | Nennt ein Leser den Anker zusaetzlich im Fliesstext in Backticks (z.B. `idea-triage` 7f), bleibt die Warnung aus, wenn nur die Pruefstelle entfaellt |
| Neue Tests | Prozess-Start, direkter Aufruf | direkter Aufruf | 40 Prozess-Starts dauern schon 31 s |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Anker-Register — `b980ce7`
- [x] 1.2 Gleichheits-Pruefung — `b980ce7`
- [x] 1.3 Selbsttests — `b980ce7`
- [x] 2.1 Anker-Hinweise kuerzen — `28beed1`
- [x] 2.2 Autoren-Doku — `28beed1`
- [x] 2.3 Check 8 in project-health — `28beed1`

---

## Umsetzung

Umsetzung mit `/dtb:implement kopplungen-pruefen` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/kopplungen-pruefen/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2027-01-01
- Stand: `7a1e230`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 1 manuelle Pruefungen, davon 0 nicht ausfuehrbar
- Akzeptiert, nicht gruen: Skill-Texte unberuehrt, `git status --short skills/` (von Phase 2 und Review-Fix F9 gewollt ueberholt)
