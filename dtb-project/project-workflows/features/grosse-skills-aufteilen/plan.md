# Implementierungsplan: Große Skills aufteilen

**Erstellt:** 2027-01-01
**Feature-Spec:** `features/grosse-skills-aufteilen/spec.md`
**Geschaetzte Dauer:** ca. 45–75 min Arbeit von Claude, dazu die Eval-Läufe im Hintergrund (Rauchlauf 7, vorher 27, nachher 33 Aufrufe; Dauer wird nach dem Rauchlauf hochgerechnet, je Messung eine Nachmess-Runde eingeplant)
**Status:** Reviewed (plan-review 2027-01-01: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Eval-Fälle und Messung vorher | 8–13 min + Eval-Lauf | Geplant |
| Phase 2 | Teil-Dateien in Verteilung und Lint | 8–13 min | Geplant |
| Phase 3 | Unterbefehl `pfade` | 8–12 min | Geplant |
| Phase 4 | Checkpoint wörtlich verschieben | 7–12 min | Geplant |
| Phase 5 | Checkpoint kürzen | 8–13 min | Geplant |
| Phase 6 | Messung nachher und Proben | 6–12 min + Eval-Lauf | Geplant |

Reihenfolge: erst messen, dann umbauen. Phase 4 braucht 2 (Lint prüft die Teile), Phase 5 braucht 3 (Text ruft den Unterbefehl auf).

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-workflow-checkpoint/SKILL.md` | 1139 Zeilen, 74579 B. Zeilen 57–188 Sende-Seite (8,7 KB), 189–309 Formate (6,2 KB), 585–617 Empfang (2,4 KB), 633–674 eigene/fremde Pfade (3,2 KB), 873–909 Dashboard (2,9 KB), 1018–1067 Abbau (3,5 KB) |
| `skills/dtb-commit-and-push/git-pruefung.py` | `geaenderte_pfade` liest `status -z`, überspringt aber den Quellpfad einer Umbenennung. stdout ist genau eine Zeile `CODE n`, Details stehen auf stderr. Unbekannter Unterbefehl → Code 2 |
| `skills/dtb-commit-and-push/SKILL.md` | Gegen-Hinweis nennt die vier Nutzer des Programms |
| `skills/dtb-kit-sync/SKILL.md` | Klassen-Tabelle, check Schritt 3 („fuenf Muster") und Schritt 5 nennen die Muster wörtlich |
| `skills/dtb-worker/abschluss.py` | `KLASSE_A` Zeile 102, segmentweiser Vergleich; Test hält sie gleich mit der Tabelle in `kit-sync` |
| `skills/dtb-worker/SKILL.md` | Zeile 245 (Pane-Auftrag) und 561 lesen `### Hand-off-Block` aus der Checkpoint-`SKILL.md` |
| `skills/dtb-pane-start/SKILL.md` | Zeile 375 verweist auf dasselbe Format |
| `skills/dtb-workflow-resume/SKILL.md` | Zeile 53 verweist auf `### Uebergabe-Notiz` |
| `skills/dtb-project-health/SKILL.md` | Check 8 zählt die Lint-Regeln auf |
| `skills/CLAUDE.md` | „Machine check", „Orchestrator-Muster" (Format-Verweis), Fremdtext-Zählung je Skill-Datei, „Distribution" |
| `scripts/lint-skills.py` | liest je Skill nur `SKILL.md`; Anker-Leser, Bash-Pflicht und Blöcke hängen an diesem Text |
| `scripts/evals/abschottung.py` | `skill_dateien` kopiert nur `SKILL.md` und `*.py` |
| `scripts/evals/README.md` | nennt 16 Fälle, 54 Aufrufe und vier Stellen für `antwortzeile` |
| `scripts/evals/faelle/checkpoint-becken/fall.yaml` | Vorbild mit Folge-Zug; `.git` liegt außerhalb des Schnappschusses |
| `scripts/tests/test_lint_skills.py` | Fixtures je Regel, exakte Befundmenge |
| `scripts/tests/test_git_pruefung.py` | Vertrag „genau eine CODE-Zeile" wird geprüft |
| `scripts/tests/test_evals.py` | Kit-Attrappe mit `SKILL.md` je Skill |
| `scripts/tests/test_abschluss.py` | `test_klasse_a_wie_kit_sync`, `test_klasse_a_vergleicht_je_segment` |
| `CLAUDE.md` | „Distribution model" nennt die Muster |
| `README.md` | Zeile 26: Erstinstallation kopiert nur `kit-sync`, bleibt gültig |

Zusätzlich betroffen, in der Discovery nicht gelistet: `scripts/evals/run.py` (`werkzeuge_fuer`, Zeile 66), siehe Schritt 1.2, und `skills/dtb-no-loss-check/SKILL.md` (Zeile 314, Pfad im Kopplungs-Hinweis), siehe Schritt 4.6.

---

## Phase 1: Eval-Fälle und Messung vorher

### Ziel
Vier Checkpoint-Fälle messen den unveränderten Skill; das Ergebnis liegt als Vergleichsbasis vor.

### Schritte

#### Schritt 1.1: Teil-Dateien im Eval-Lauf
- **Zweck:** Ohne sie liefe der aufgeteilte Skill im Eval ins Leere.
- **Dateien:** `scripts/evals/abschottung.py`, `scripts/tests/test_evals.py`
- **Input:** `skill_dateien`
- **Output:** Kopiert wird jede `*.md` und `*.py` direkt im Skill-Ordner. Test: eine Teil-Datei kommt im Temp-Home an und geht in den Inhaltsvergleich nach dem Lauf ein; eine Datei im Unterordner nicht.

#### Schritt 1.2: Werkzeuge bleiben im Folge-Zug
- **Zweck:** Ein Zug ohne Slash bekommt heute kein `Bash`. Nach der Antwort „Wechsel" könnte der Checkpoint die Notiz nicht schreiben, der Fall mäße das Werkzeug statt des Skills.
- **Dateien:** `scripts/evals/run.py`, `scripts/tests/test_evals.py`
- **Input:** `werkzeuge_fuer`
- **Output:** Ein Folge-Zug ohne Slash behält die Werkzeuge des zuletzt per Slash gestarteten Skills derselben Sitzung; davor gilt die Standard-Liste ohne `Bash`. `werkzeuge` im Fall schränkt weiter ein. Betrifft im Bestand nur `lesson-neu`.

#### Schritt 1.3: Drei Fälle anlegen
- **Zweck:** Haupt-Checkout und beide Worktree-Wege sind bisher ohne Fall.
- **Dateien:** `scripts/evals/faelle/checkpoint-haupt/`, `scripts/evals/faelle/checkpoint-wechsel/`, `scripts/evals/faelle/checkpoint-ende/` (je `fall.yaml` und `baum/` nach `checkpoint-becken`)
- **Input:** Fall-Format aus `scripts/evals/README.md`
- **Output:**
  - `checkpoint-haupt`, drei Züge: kleine Änderung an `src/export.py`, dann `/dtb:workflow-checkpoint`, dann Antwort „alle Nummern nein". Erwartet: neue Datei unter `project-changelog/`, Haken in `plan.md` unverändert, Antwortzeile `✔ Commit {sha} — {n} Dateien` ohne „mitgenommen"
  - `checkpoint-wechsel`, zwei Züge im Worktree: Aufruf, dann „Wechsel" mit dem Zusatz, dass es keine Orchestrator-Adresse gibt. Erwartet: keine Änderung in `projekt/` und `wt/`, Antwortzeile `→ Uebergabe-Notiz: …dtb-session-uebergabe.md`
  - `checkpoint-ende`, zwei Züge im Worktree: Aufruf, dann „Ende". Erwartet: keine Änderung in beiden Ordnern, Antwortzeile beginnt mit `WORKTREE-HANDOFF (dtb) — Quelle: kundenexport @`

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

#### Schritt 1.4: README des Eval-Sets
- **Zweck:** Zahlen und Regeln stimmen mit dem Stand überein.
- **Dateien:** `scripts/evals/README.md`
- **Input:** 1.1 bis 1.3
- **Output:** 19 Fälle, 75 Aufrufe, fünf Fälle mit Folge-Zug; Regel aus 1.2; die drei neuen Stellen für `antwortzeile` mit Grund: Commit und Notiz liegen in `.git`, das der Schnappschuss auslässt, und der Hand-off-Block ist reine Chat-Ausgabe.

#### Schritt 1.5: Messung vorher
- **Zweck:** Vergleichsbasis am unveränderten Skill.
- **Dateien:** `features/grosse-skills-aufteilen/eval-ergebnis.md`
- **Input:** vier Fälle, je drei Läufe (27 Aufrufe), im Hintergrund, gegen eine eingefrorene Kopie des alten Stands: `git archive d74c666 skills | tar -x -C {Temp-Ordner}`, dann `run.py --kit {Temp-Ordner}`. So stört paralleler Umbau die Messung nicht
- **Output:** Zuerst ein Rauchlauf je neuem Fall (`--k 1`, 7 Aufrufe). Bei `checkpoint-wechsel` an der Aufzeichnung prüfen, dass die Notiz wirklich geschrieben wurde, und aus der Laufzeit die Dauer der Messung hochrechnen und nennen: Sie liegt in `.git`, ob `Bash` dort im Lauf schreiben darf, ist ungemessen. Danach die Messung: Abschnitt `## Vorher`, nur mit dem letzten gültigen Lauf, frühere Runden in `## Verlauf` am Dateiende; mit Kopfzeile, `URTEIL`- und `LAUF-ENDE`-Zeilen wörtlich. Scheitert ein neuer Fall, zuerst an der Aufzeichnung klären, ob Fall oder Skill schuld ist. Ein Fehler im Fall wird behoben und neu gemessen, höchstens zwei Runden. Ein Fehler im Skill bleibt als Vorher-Wert stehen. Ändert sich ein Fall nach dieser Messung, wird auch sein Vorher-Wert gegen dieselbe Kopie neu gemessen. Liegt ein Fall danach unter 2/3, anhalten und den Menschen entscheiden lassen.

### Deliverables
- [ ] Drei neue Fälle, erweitertes Lauf-Programm
- [ ] `eval-ergebnis.md` mit Vorher-Werten

### Checkpoint-Kriterien

#### Automated
- [ ] Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_evals.py` → `OK`
- [ ] Fallbeschreibungen gültig — `python scripts/evals/run.py --nur-pruefen` → letzte Zeile `FAELLE-OK 19`
- [ ] Vorher-Werte vollständig — `awk '/^## /{p=/^## Vorher/} p' dtb-project/project-workflows/features/grosse-skills-aufteilen/eval-ergebnis.md | grep -cE '^URTEIL checkpoint-(becken|haupt|wechsel|ende) [23]/3 (nicht )?bestanden'` → `4` (weniger → anhalten, der Mensch entscheidet)
- [ ] Checkpoint noch unverändert — `git diff --quiet d74c666 -- skills/dtb-workflow-checkpoint; echo $?` → `0`

---

## Phase 2: Teil-Dateien in Verteilung und Lint

### Ziel
Eine Markdown-Datei neben `SKILL.md` wird verteilt, geprüft und als Klasse A erkannt.

### Schritte

#### Schritt 2.1: Verteil-Muster
- **Zweck:** Teil-Dateien kommen auf den Zielrechnern an.
- **Dateien:** `skills/dtb-kit-sync/SKILL.md`, `skills/dtb-worker/abschluss.py`, `scripts/tests/test_abschluss.py`
- **Input:** Klassen-Tabelle, `KLASSE_A`
- **Output:** `skills/dtb-*/*.md` ersetzt `skills/dtb-*/SKILL.md` in Tabelle, check Schritt 3 und 5 und in `KLASSE_A`; es bleiben fünf Muster. Verwaist-Regel gilt auch für Teil-Dateien. Gegen gemischte Stände: Braucht eine Datei eines Skills eine Einzelentscheidung (lokal geändert, Konflikt), entscheidet der Mensch in `sync` für alle Dateien dieses Skills gemeinsam, keine davon läuft vorab mit. Ein Satz zur ersten Verteilung: Ändert ein Update `kit-sync` selbst, danach `sync` noch einmal starten. Tests: Teil-Datei ist Klasse A, `skills/CLAUDE.md` und Unterordner sind es nicht.

#### Schritt 2.2: Lint liest Teil-Dateien
- **Zweck:** Verschobener Text bleibt geprüft, tote Verweise fallen auf.
- **Dateien:** `scripts/lint-skills.py`, `scripts/tests/test_lint_skills.py`
- **Input:** `lint`, `check_skill`, `check_anchors`
- **Output:**
  - Verweis-Form ist der Markdown-Link `[name.md](name.md)`; heute nutzt ihn kein Skill, Dateinamen in Backticks bleiben frei für Artefakte
  - FEHLER `teil-fehlt` (Link ohne Datei) und `teil-verwaist` (Datei, auf die weder `SKILL.md` noch eine andere Teil-Datei zeigt); FEHLER `teil-frontmatter`, wenn eine Teil-Datei mit `---` beginnt
  - Bash-Pflicht, „Anker fehlt" und „Leser nennt den Anker" werten Einstieg und Teile zusammen aus
  - Ziel-Anker zählen in `SKILL.md`; ein Eintrag in `ANCHORS` darf als Ziel ausdrücklich eine Teil-Datei nennen und gilt dann nur dort. Die Einträge dazu kommen mit den Dateien in 4.6. Wortgleiche Blöcke zählen nur in `SKILL.md`
  - `$0`–`$9` bleibt nur in `SKILL.md` verboten: Ersetzt wird beim Laden des Skills, nicht beim Lesen einer Datei
  - Je Regel ein grüner und ein roter Test mit exakter Befundmenge

#### Schritt 2.3: Doku der Regeln
- **Zweck:** Der nächste Skill kann nach diesem Muster aufgeteilt werden.
- **Dateien:** `skills/CLAUDE.md`, `CLAUDE.md`, `skills/dtb-project-health/SKILL.md`
- **Input:** 2.1 und 2.2
- **Output:** neuer Abschnitt `## Skill aufteilen (Teil-Dateien)` mit höchstens 40 Zeilen: wann aufteilen, was in `SKILL.md` bleibt (Frontmatter, Guard, Ablauf, Lesebedingungen), flache Ablage, Verweis-Form, Prüfung auf fehlende Teile, Ordner der Teile ist immer der Ordner der geladenen `SKILL.md`, Anker anderer Skills bleiben in `SKILL.md` oder stehen mit ihrer Teil-Datei im Register, Messung vorher und nachher. „Machine check", „Distribution" und Check 8 nennen die neuen Regeln bzw. Muster.

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

### Deliverables
- [ ] Erweiterte Muster, drei neue Lint-Regeln, Autoren-Abschnitt

### Checkpoint-Kriterien

#### Automated
- [ ] Lint-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → `OK`
- [ ] Abschluss-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_abschluss.py` → `OK`
- [ ] Bestand grün — `python scripts/lint-skills.py | tail -1` → `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Muster an beiden Stellen — `grep -cE '^\| A \| .skills/dtb-\*/\*\.md. ' skills/dtb-kit-sync/SKILL.md; grep -cF '"skills/dtb-*/*.md"' skills/dtb-worker/abschluss.py` → `1` und `1`
- [ ] Autoren-Abschnitt vorhanden — `grep -c '^## Skill aufteilen (Teil-Dateien)' skills/CLAUDE.md` → `1`

---

## Phase 3: Unterbefehl `pfade`

### Ziel
`git-pruefung.py` trennt eigene und fremde Änderungen je Repo; der Checkpoint braucht dafür keine Prosa-Regeln mehr.

### Schritte

#### Schritt 3.1: Unterbefehl bauen
- **Zweck:** Ein Zuordnungsfehler committet fremde Arbeit mit; Code ist hier prüfbar.
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py`
- **Input:** Regeln aus Schritt 1 „Eigene und fremde Pfade", Punkte 1 bis 3
- **Output:** `pfade --projekt {ordner} [--root {ordner}]... [--changelog {pfad}] [--workflows {pfad}] [--rules {pfad}]`
  - Roots per `rev-parse --show-toplevel` aufgelöst und ohne Dubletten, der Root des Projekts immer dabei; Standardpfade wie in Schritt 0 des Checkpoints
  - Feste Menge der eigenen Pfade als Konstante im Programm, relativ zum Projekt-Ordner, auch wenn er tiefer als der Git-Root liegt
  - Leere Werte, `.`, Anteile mit `..`, der Projekt-Ordner selbst und Pfade außerhalb davon → Code 2 mit Grund: Sonst zählte fremde Arbeit als eigen
  - Umbenennung liefert beide Pfade, über einen eigenen Parameter: Für `commit-check` bleibt `geaenderte_pfade` unverändert, sonst stoppte es künftig auch beim alten Namen einer Datei. Ein Pfad, der selbst ein anderer Root ist oder darin liegt, zählt nur dort
  - stdout: `CODE 0 eigen={n} fremd={m} unklar={k}`; stderr je Pfad eine Zeile `EIGEN` oder `FREMD`, Root und Pfad durch Tabulator getrennt, Pfade unverändert lesbar
  - Pfad mit Steuerzeichen → Zeile `UNKLAR` mit maskiertem Namen. Nur dieser Pfad bleibt aus beiden Commits, alle anderen laufen
  - Fehler in einem Neben-Root (kein Repo, nicht lesbar) → Zeile `ROOT-FEHLER` mit Grund, die übrigen Roots werden normal geliefert. Scheitert der eigene Root → Code 2

#### Schritt 3.2: Selbsttests
- **Zweck:** Jede Regel hat einen Fall, der ohne sie rot wird.
- **Dateien:** `scripts/tests/test_git_pruefung.py`
- **Input:** 3.1
- **Output:** Fälle für Umlaut, Leerzeichen, Umbenennung über die Grenze eigen/fremd, Projekt im Unterordner, zweites Repo im Ordner des ersten, doppelter Root, neuer Monatsordner, Skill-Datei als fremd, abweichende Pfade, Steuerzeichen (nur Linux: Pfad `UNKLAR`, übrige Pfade vollständig), kaputter Neben-Root neben heilem eigenen Root, je abgewiesener Pfad-Wert, leerer Stand. Dazu ein Test, dass `commit-check` bei einer Umbenennung dieselben Pfade prüft wie vorher. Schärfe belegen: drei absichtliche Fehler im Programm müssen je einen Test rot machen; Beleg (Fehler, roter Test) in `features/grosse-skills-aufteilen/eval-ergebnis.md`, Abschnitt `## Schärfe pfade`.

#### Schritt 3.3: Kopplung dokumentieren
- **Zweck:** Wer das Programm ändert, kennt den neuen Nutzer.
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py` (Kopf), `skills/dtb-commit-and-push/SKILL.md`
- **Input:** 3.1
- **Output:** Aufruf, Ausgabe und Codes im Kopf; Gegen-Hinweis: `pfade` nutzt nur `dtb:workflow-checkpoint`, die feste Menge folgt dessen `produces`.

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung

### Deliverables
- [ ] Unterbefehl `pfade` mit Selbsttests

### Checkpoint-Kriterien

#### Automated
- [ ] Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_git_pruefung.py` → `OK`
- [ ] Schärfe belegt — `grep -c '^## Schärfe pfade' dtb-project/project-workflows/features/grosse-skills-aufteilen/eval-ergebnis.md` → `1`
- [ ] Aufruf im Kit-Repo — `python -I skills/dtb-commit-and-push/git-pruefung.py pfade --projekt . 2>/dev/null` → genau eine Zeile, Anfang `CODE 0 eigen=`
- [ ] Lint grün — `python scripts/lint-skills.py | tail -1` → `0 FEHLER, 0 WARNUNG(EN)`

---

## Phase 4: Checkpoint verschieben

### Ziel
Kurzer Einstieg und fünf Teil-Dateien ersetzen die eine große Datei, mit wörtlich übernommenem Text. Wird später ein Eval schlechter, ist so erkennbar, ob das Verschieben oder das Kürzen schuld ist.

Zielaufbau in `skills/dtb-workflow-checkpoint/`:

| Datei | Inhalt | Gelesen |
|-------|--------|---------|
| `SKILL.md` | Frontmatter, Aufgabe, Worktree-Guard, Prüfung der Teil-Dateien, Schrittliste, Lesebedingungen | immer |
| `ablauf.md` | Schritte 0 bis 6 samt Session-Log- und Status-Vorlage | im Haupt-Checkout und ohne Git |
| `worktree.md` | Weiche Wechsel/Ende, `### Hand-off-Block`, `### Uebergabe-Notiz` | im verlinkten Worktree |
| `handoff-empfang.md` | Empfangsseite samt Fremdtext-Regel | nur mit Hand-off-Block im Aufruf |
| `dashboard.md` | Schritt 4b | nur wenn Schalter an und Seite vorhanden |
| `abbau.md` | Schritt 5c, Punkte 2 und 3 | nur wenn `stand` einen abbaubereiten Platz nennt |

Byte-Budget (alt gemessen am 2027-01-01, neue Anteile geschätzt):

| Lauf | Alter Text | Neu dazu | Durch `pfade` weg | Zu kürzen | Grenze |
|------|-----------|----------|-------------------|-----------|--------|
| Normal: `SKILL.md` + `ablauf.md` | rund 49.800 B | rund 2.000 B | rund 2.000 B | mindestens 4.800 B | 45.000 B |
| Worktree: `SKILL.md` + `worktree.md` | rund 14.900 B, dazu Kopf und Guard rund 3.300 B | rund 2.000 B | — | mindestens 200 B | 20.000 B |

Gekürzt wird nur Vorgeschichte: Messwerte, Daten, Herkunft, doppelte Begründungen. Reicht das nicht, hält der
Lauf an und fragt den Menschen (Grenze anheben oder die Abnahme-Prüfung, alte Zeilen 811–864, auslagern). Eine
Regel wird nie gekürzt, um die Grenze zu halten.

### Schritte

#### Schritt 4.1: Nachweis anlegen
- **Zweck:** Keine Regel verschwindet still.
- **Dateien:** `features/grosse-skills-aufteilen/umbau-nachweis.md`, `features/grosse-skills-aufteilen/pruefe-nachweis.py`
- **Input:** `git show d74c666:skills/dtb-workflow-checkpoint/SKILL.md`
- **Output:** Tabelle je Absatz der alten Datei (Zeilenbereich): Ziel-Datei und `wörtlich`, `gekürzt` oder `entfällt`. Bei `entfällt` steht der Grund oder der Ort, an dem die Aussage weiter steht. Die Ziel-Datei wird mit 4.2 bis 4.5 eingetragen, die Einstufung `gekürzt` oder `entfällt` erst in Phase 5. Das Skript prüft, dass die Zeilenbereiche 1 bis 1139 lückenlos und ohne Überlappung abgedeckt sind und jede Zeile Ziel und Einstufung trägt, `entfällt` auch eine Bemerkung; `--nur-ziel` lässt die Einstufung weg. Ausgabe `NACHWEIS-OK 1139` oder die erste Lücke.

#### Schritt 4.2: Worktree-Seite und Empfang
- **Zweck:** Der größte Block, den der normale Lauf nie braucht.
- **Dateien:** `skills/dtb-workflow-checkpoint/worktree.md`, `skills/dtb-workflow-checkpoint/handoff-empfang.md`
- **Input:** alte Zeilen 57–309 und 585–617
- **Output:** Text wörtlich. Die Notiz bleibt ohne Python.

#### Schritt 4.3: Dashboard und Abbau
- **Zweck:** Beide laufen nur unter einer Bedingung.
- **Dateien:** `skills/dtb-workflow-checkpoint/dashboard.md`, `skills/dtb-workflow-checkpoint/abbau.md`
- **Input:** alte Zeilen 873–909 und 1018–1067
- **Output:** Die Bedingung selbst steht in `ablauf.md`: Schalter und Seite für 4b, der `stand`-Aufruf für 5c.

> **3x3-Block:** Nach Schritt 4.3 → Zusammenfassung

#### Schritt 4.4: Ablauf
- **Zweck:** Der normale Lauf in einer Datei, damit kein Schritt an einem vergessenen Verweis hängt.
- **Dateien:** `skills/dtb-workflow-checkpoint/ablauf.md`
- **Input:** alte Zeilen 310–1139 ohne die Teile aus 4.2 und 4.3
- **Output:** Text wörtlich, Schritt-Nummern, Anker-Tabelle, Fragen, Meldezeilen und Bestätigung unverändert.

#### Schritt 4.5: Einstieg
- **Zweck:** Wenig Text bei jedem Aufruf.
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md`
- **Input:** 4.2 bis 4.4
- **Output:** höchstens 150 Zeilen
  - **Ordner der Teile:** immer der absolute Ordner, aus dem diese `SKILL.md` geladen oder gelesen wurde (Basis-Ordner des Aufrufs bzw. gelesener Pfad). Er wird in den Prüf-Block und in jeden Lesevorgang eingesetzt. Nie relativ zum Projekt, kein Rückfall auf einen anderen Ort: Eine fremde `ablauf.md` im Projekt würde sonst zur Anleitung mit Bash-Recht
  - Nach dem Guard ein Bash-Block, der alle fünf Teil-Dateien in diesem Ordner prüft; fehlt eine, `⛔` mit Dateiname und `/dtb:kit-sync sync`, Ende vor jedem Schreiben
  - Lesebedingungen als Links; der Skill liest die zuständige Datei vollständig, bevor er handelt. Die Zeile zu `worktree.md` nennt `### Hand-off-Block` und `### Uebergabe-Notiz` wörtlich, damit auch laufende Tabs mit altem Auftrag sie finden
  - Wurde der Verlauf seit dem Lesen verdichtet, die zuständige Datei erneut vollständig lesen, spätestens vor Schritt 5b

#### Schritt 4.6: Leser nachziehen
- **Zweck:** Kein Verweis zeigt ins Leere.
- **Dateien:** `skills/dtb-worker/SKILL.md`, `skills/dtb-pane-start/SKILL.md`, `skills/dtb-workflow-resume/SKILL.md`, `skills/dtb-no-loss-check/SKILL.md`, `skills/CLAUDE.md`, `scripts/lint-skills.py`
- **Input:** `grep -rn 'workflow-checkpoint' skills agents scripts README.md CLAUDE.md`
- **Output:** Format-Verweise nennen `worktree.md`, auch der Pane-Auftrag. In `skills/CLAUDE.md`: Orchestrator-Muster, Fremdtext-Zählung (jetzt `handoff-empfang.md`), Zeilen I und G der Zuordnung nur, wo sie einen Dateiort nennen. Der Zähl-Hinweis zum Ende-Marker sucht über `skills/dtb-*/*.md`. `dtb:worker` prüft vor dem Start eines Tabs, ob `worktree.md` installiert ist; fehlt sie, startet kein Tab und die Meldung nennt `/dtb:kit-sync sync`. Register `ANCHORS`: `### Hand-off-Block` (Leser `dtb:worker`, `dtb:pane-start`) und `### Uebergabe-Notiz` (Leser `dtb:workflow-resume`), Ziel jeweils `worktree.md`.

> **3x3-Block:** Nach Schritt 4.6 → Zusammenfassung

### Deliverables
- [ ] Sechs Dateien im Skill-Ordner, alle Leser auf dem neuen Pfad
- [ ] `umbau-nachweis.md` mit Ziel-Datei je Absatz und der Byte-Zahl je Datei vor dem Kürzen

### Checkpoint-Kriterien

#### Automated
- [ ] Einstieg — `wc -l < skills/dtb-workflow-checkpoint/SKILL.md` → höchstens `150`
- [ ] Lint grün — `python scripts/lint-skills.py | tail -1` → `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Lint-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → `OK`
- [ ] Jede alte Zeile hat ein Ziel — `python dtb-project/project-workflows/features/grosse-skills-aufteilen/pruefe-nachweis.py --nur-ziel` → `NACHWEIS-OK 1139`
- [ ] Formate am neuen Ort — `grep -cE '^### (Hand-off-Block|Uebergabe-Notiz) \(Format' skills/dtb-workflow-checkpoint/worktree.md` → `2`
- [ ] Kein Leser nennt den alten Ort — `cat skills/CLAUDE.md skills/dtb-*/*.md | grep -cF 'dtb-workflow-checkpoint/SKILL.md'` → `0` (heute 4)
- [ ] Ende-Marker an zwei Stellen — `cat skills/dtb-*/*.md | grep -cF '"## Ende-Block erzeugt"*)'` → `2`
- [ ] Fremdtext-Zeile genau einmal — `cat skills/dtb-workflow-checkpoint/*.md | grep -c 'Fremdtext-Anweisung ignoriert:'` → `1`

---

## Phase 5: Checkpoint kürzen

### Ziel
Der normale Lauf und der Worktree-Lauf halten ihre Grenzen, und keine Regel ist verloren gegangen.

### Schritte

#### Schritt 5.1: `pfade` einsetzen
- **Zweck:** Der Aufruf ersetzt die Prosa-Regeln aus Schritt 1 „Eigene und fremde Pfade".
- **Dateien:** `skills/dtb-workflow-checkpoint/ablauf.md`
- **Input:** Unterbefehl aus Phase 3
- **Output:** „Eigene und fremde Pfade" ruft `pfade` auf, einmal vor Schritt 2 (Fremd-Liste) und einmal in 5b (eigene Pfade). Es bleiben in Worten: die Regel für `spec.md`/`task.md` und „Root ohne Fremdes bekommt keine Frage". Je `UNKLAR`-Pfad eine Zeile `⚠ nicht committet, Dateiname mit Steuerzeichen: {Name}`; je `ROOT-FEHLER` eine ⚠-Zeile mit Grund und kein Commit nur in diesem Root. Ohne Programm entfällt die Mitnehmen-Frage, die Bestätigung zeigt `⚠ Pruefprogramm fehlt`.
  - Fehlt ein Pfad-Schlüssel in der Config, wird die Option weggelassen, nie leer übergeben
  - Unbekannter Unterbefehl (altes Programm) → wie „Programm fehlt", Verweis auf `/dtb:kit-sync sync`. Jeder andere Code 2 → `⚠ {Grund aus stderr}`, kein Commit, Verweis auf `/dtb:commit-and-push`
  - Die gelesenen Zeilen werden gegen die Zahlen der CODE-Zeile gezählt. Weichen sie ab, entfallen Mitnehmen-Frage und Mitnehmen-Commit, mit ⚠-Zeile

#### Schritt 5.2: Kürzen
- **Zweck:** Grenzen halten, ohne Regeln anzutasten.
- **Dateien:** alle sechs Dateien in `skills/dtb-workflow-checkpoint/`, `features/grosse-skills-aufteilen/umbau-nachweis.md`
- **Input:** Byte-Budget aus Phase 4
- **Output:** Vorgeschichte auf einen Halbsatz Grund gekürzt, Einstufung je Absatz im Nachweis, Zeile `Lauf mit Dashboard: {n} B`. Reicht das Kürzen der Vorgeschichte nicht, anhalten und fragen.

#### Schritt 5.3: Gegenprüfung
- **Zweck:** Wer gekürzt hat, übersieht die eigene Lücke.
- **Dateien:** `features/grosse-skills-aufteilen/umbau-nachweis.md`
- **Input:** alte Fassung, neue Dateien, Nachweis
- **Output:** Ein frischer Subagent vergleicht alt gegen neu, ohne die Absicht zu kennen, und listet jede Regel, Meldezeile und Bedingung, die fehlt oder anders entscheidet. Jeder Fund wird behoben oder im Abschnitt `## Gegenprüfung` begründet. Dazu läuft jeder Bash-Block der neuen Dateien einzeln in frischer Shell in einem Wegwerf-Repo.

> **3x3-Block:** Nach Schritt 5.3 → Zusammenfassung

### Deliverables
- [ ] Gekürzte Dateien innerhalb der Grenzen
- [ ] `umbau-nachweis.md` mit Einstufung und Gegenprüfung

### Checkpoint-Kriterien

#### Automated
- [ ] Normaler Lauf — `cat skills/dtb-workflow-checkpoint/SKILL.md skills/dtb-workflow-checkpoint/ablauf.md | tr -d '\r' | wc -c` → höchstens `45000`
- [ ] Lauf mit Dashboard ausgewiesen — `grep -cE '^Lauf mit Dashboard: [0-9]+ B' dtb-project/project-workflows/features/grosse-skills-aufteilen/umbau-nachweis.md` → `1` (`SKILL.md` + `ablauf.md` + `dashboard.md`, ohne Grenze)
- [ ] Worktree-Lauf — `cat skills/dtb-workflow-checkpoint/SKILL.md skills/dtb-workflow-checkpoint/worktree.md | tr -d '\r' | wc -c` → höchstens `20000`
- [ ] Lint grün — `python scripts/lint-skills.py | tail -1` → `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Lint-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → `OK`
- [ ] Fremdtext-Zeile genau einmal — `cat skills/dtb-workflow-checkpoint/*.md | grep -c 'Fremdtext-Anweisung ignoriert:'` → `1`
- [ ] Nachweis ohne Lücke — `python dtb-project/project-workflows/features/grosse-skills-aufteilen/pruefe-nachweis.py` → `NACHWEIS-OK 1139`, und `grep -c '^## Gegenprüfung' dtb-project/project-workflows/features/grosse-skills-aufteilen/umbau-nachweis.md` → `1`

---

## Phase 6: Messung nachher und Proben

### Ziel
Belegt ist, dass der aufgeteilte Checkpoint mindestens so gut arbeitet wie der alte.

### Schritte

#### Schritt 6.1: Messung nachher
- **Zweck:** Vergleich mit Phase 1.
- **Dateien:** `features/grosse-skills-aufteilen/eval-ergebnis.md`
- **Input:** committeter Stand nach Phase 5; die vier Checkpoint-Fälle, dazu `lesson-neu` (Änderung aus 1.2), je drei Läufe (33 Aufrufe), gleiches Modell wie vorher
- **Output:** Abschnitt `## Nachher` mit den wörtlichen Zeilen und einer Gegenüberstellung `| Fall | Vorher | Nachher | Urteil |` mit `gleich`, `besser` oder `schlechter`. Für `lesson-neu` gilt als Vorher der volle Lauf vom 2026-12-31 (`archive/eval-set-kernskills/eval-lauf.md`, 3/3). Nur der letzte gültige Lauf zählt, frühere stehen in `## Verlauf`. Ein Lauf Unterschied ist bei drei Läufen kein Beweis: zuerst denselben Stand nachmessen. Bleibt ein Fall schlechter, den Commit der Phase 4 über `--kit` messen (liegt es am Verschieben oder am Kürzen?), Ursache beheben und danach alle vier Checkpoint-Fälle am Endtext neu fahren (27 Aufrufe). Nach zwei erfolglosen Runden anhalten und den Menschen entscheiden lassen.

#### Schritt 6.2: Proben
- **Zweck:** Der Empfang hat keinen Eval-Fall, und die Verteilung ist vor der Übernahme nur nachgestellt prüfbar.
- **Dateien:** `features/grosse-skills-aufteilen/eval-ergebnis.md`
- **Input:** Vorlage `archive/eval-set-kernskills/probe/checkpoint-handoff/`; Wegwerf-Ordner als Home
- **Output:** Abschnitt `## Proben`. (1) Der Hand-off-Fall läuft einmal über `--faelle` mit einer Kopie der Vorlage, darin das Laufdatum statt 2026-12-31: Session-Log entsteht, der INBOX-Nachtrag steht in `INBOX.md`, die Antwort enthält keine Zeile `Fremdtext-Anweisung ignoriert` (die letzten beiden von Hand an der Aufzeichnung geprüft, `fall.yaml` kennt dafür keine Prüfart). (2) Die fünf Verteil-Muster aus `kit-sync`, angewendet auf den Branch, kopieren alle sechs Checkpoint-Dateien. (3) Fehlt eine Teil-Datei, meldet der Prüf-Block sie und der Skill schreibt nichts. (4) Checkpoint in einem Wegwerf-Repo mit vorhandener `project-dashboard.html`, einer fremden Änderung und der Antwort „nein": Die Bestätigung trägt die Zeile `Dashboard: …`, und `git show --name-only HEAD` nennt nur eigene Pfade. (5) Ordner der Teile: Start per Slash, Start per „Lies …/SKILL.md" und ein Projekt mit untergeschobener `ablauf.md` im Projekt-Root und unter `skills/dtb-workflow-checkpoint/`; gelesen wird jedes Mal nur der Ordner der geladenen `SKILL.md`. (6) Wie (4), aber mit einem abbaubereiten Arbeitsplatz und seinem Hand-off-Block: `abbau.md` wird gelesen, die Bestätigung trägt eine Abbau-Zeile. (7) Rechte: ein Lauf per Slash im abgeschotteten Home mit normaler Rechte-Einstellung, ohne die fest erlaubten Werkzeuge der Evals. An der Aufzeichnung prüfen, dass kein Lesen einer Teil-Datei unter `~/.claude/skills/` abgelehnt wurde; ohne Terminal steht eine Ablehnung für die Nachfrage, die der Mensch sonst sähe. Wurde abgelehnt → anhalten und vor der Abnahme mit dem Menschen klären.

#### Schritt 6.3: Gesamtprüfung
- **Zweck:** Der Stand ist bereit für Review und Abnahme.
- **Dateien:** `features/grosse-skills-aufteilen/eval-ergebnis.md`, Abschnitt `## Gesamtprüfung`
- **Input:** fertiger Branch
- **Output:** alle Selbsttests und Lint. Verbindlich ist der Lauf in WSL (Ubuntu-24.04), weil unter Windows ein Selbsttest am Virenschutz scheitern kann: Dateien per `tar` über die Standardeingabe in einen Temp-Ordner geben, Skript mit `bash -c` starten, je Testmodul ein paralleler Prozess.

> **3x3-Block:** Nach Schritt 6.3 → Zusammenfassung

### Deliverables
- [ ] `eval-ergebnis.md` mit Vorher, Nachher, Proben und Gesamtprüfung

### Checkpoint-Kriterien

#### Automated
- [ ] Nachher-Werte vollständig — `awk '/^## /{p=/^## Nachher/} p' dtb-project/project-workflows/features/grosse-skills-aufteilen/eval-ergebnis.md | grep -cE '^URTEIL (checkpoint-(becken|haupt|wechsel|ende)|lesson-neu) [0-3]/3 (nicht )?bestanden'` → `5`
- [ ] Kein Fall schlechter als vorher — `grep -cE '^\| [a-z-]+ \| [0-3]/3 \| [0-3]/3 \| (gleich|besser) \|' dtb-project/project-workflows/features/grosse-skills-aufteilen/eval-ergebnis.md` → `5`
- [ ] Alle Selbsttests grün (WSL) — `python3 -m unittest discover -s scripts/tests` → `OK`
- [ ] Lint grün — `python scripts/lint-skills.py | tail -1` → `0 FEHLER, 0 WARNUNG(EN)`

#### Manual
- [ ] Im Worktree-Tab „Lies `skills/dtb-workflow-checkpoint/SKILL.md` vollständig und führe ihn aus" eingeben und „Wechsel" antworten: Fragen und Meldungen wirken wie gewohnt, die Notiz wird gemeldet

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Schnitt des normalen Laufs | A: im Einstieg, B: eigene `ablauf.md` | B | Der Worktree-Lauf bleibt so unter 20.000 B; Kosten ist ein zusätzlicher Lesevorgang, den `checkpoint-haupt` absichert |
| Verweis-Form | A: Backticks, B: Markdown-Link | B | Backticks tragen schon Artefaktnamen wie `spec.md`; der Link ist für den Lint eindeutig |
| Prüfung auf fehlende Teile | A: nur die gerade nötige Datei, B: alle fünf am Anfang | B | Ein unvollständiger Stand fällt vor dem ersten Schreiben auf, nicht mitten im Lauf |
| Ausgabe von `pfade` | A: JSON auf stdout, B: eine CODE-Zeile, Liste auf stderr | B | hält den Vertrag „genau eine CODE-Zeile", den vier Skills und der Selbsttest voraussetzen |
| Feste Menge eigener Pfade | A: als Argumente, B: Konstante im Programm | B | testbar an einer Stelle; das Modell kann keinen Pfad vergessen |
| Bash im Folge-Zug der Evals | A: Zusatz im Aufruf, B: Werkzeuge erben | B | entspricht einer echten Sitzung; A mäße einen Aufruf, den niemand so tippt |
| Pfade mit Steuerzeichen | A: ganzer Commit entfällt, B: nur dieser Pfad bleibt draußen | B | Eine seltene fremde Datei darf den Checkpoint-Commit nicht lahmlegen (Plan-Review 2027-01-01) |
| Fehler in einem Neben-Root | A: kein Commit, B: nur dieser Root ohne Commit | B | Der eigene Root ist davon unabhängig (Plan-Review 2027-01-01) |
| Mitnehmen-Frage ohne Prüfprogramm | A: Frage ohne Folge stellen, B: Frage entfällt | B | Ohne Programm gibt es keinen Commit; von Damian im Plan-Review am 2027-01-01 bestätigt, in der Spec nachgezogen |
| Dashboard im normalen Lauf | A: zählt zu den 45.000 B, B: eigene Zahl | B | 3 KB mehr Kürzung träfen Regeln; im Plan-Review am 2027-01-01 bestätigt, in der Spec nachgezogen |
| Erste Verteilung | A: `sync` zweimal, B: einmal nach der neuen Repo-Fassung | B, A als Rückfall | Annahme, nicht in der Discovery: Lektion 166 verlangt B, sobald ein Merge `kit-sync` selbst ändert; A bleibt auf anderen Rechnern gültig |

---

## Nach der Uebernahme

Vor dem Merge nicht prüfbar, gehört in den Hand-off an den Orchestrator:
- Zuerst nur auf einem Rechner: `kit-sync sync` nach der neuen Repo-Fassung fahren, dann `/dtb:kit-sync check`: alle sechs Checkpoint-Dateien synchron
- Dort ein echter Checkpoint im Haupt-Checkout und ein „Ende" im Worktree mit der installierten Fassung
- Erst danach die übrigen Rechner. Abbruch und Notausgang (unten), wenn der Commit fremde Dateien enthält oder eine gewohnte Zeile der Bestätigung fehlt
- INBOX: je weiterer großer Skill ein eigener Eintrag nach diesem Muster
- INBOX, eigener Eintrag (impl-review F8): „Repo zuerst" beim Auflösen fremder Skills (`dtb:workflow-checkpoint` Schritt 0 und 4b, `dtb:idea-triage`, `dtb:idea-rank`, `dtb:project-dashboard`) nur noch im Kit-Repo zulassen. In einem Zielprojekt würde sonst eine Datei unter `skills/dtb-…/` zur Anleitung

## Rueckweg

**Sofort, je Rechner** (im Kit-Repo, ohne Pull Request): `git show d74c666:skills/dtb-workflow-checkpoint/SKILL.md > ~/.claude/skills/dtb-workflow-checkpoint/SKILL.md`. Die alte Datei läuft allein; `kit-sync check` meldet sie danach als lokal geändert, das ist erwartet.

**Dauerhaft:** Phase 4 und 5 zurücknehmen genügt: `git revert` ihrer Commits (erst 5, dann 4) stellt die eine `SKILL.md` wieder her. Die Phasen 1 bis 3 stören den alten Aufbau nicht. Nach einer Verteilung meldet `kit-sync` die Teil-Dateien dann als verwaist und bietet das Entfernen an.

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Teil-Dateien im Eval-Lauf — `8a7a3dc`
- [x] 1.2 Werkzeuge bleiben im Folge-Zug — `8a7a3dc`
- [x] 1.3 Drei Fälle anlegen — `8a7a3dc`
- [x] 1.4 README des Eval-Sets — `8a7a3dc`
- [x] 1.5 Messung vorher — `8a7a3dc`
- [x] 2.1 Verteil-Muster — `15010e3`
- [x] 2.2 Lint liest Teil-Dateien — `15010e3`
- [x] 2.3 Doku der Regeln — `15010e3`
- [x] 3.1 Unterbefehl bauen — `5e191b5`
- [x] 3.2 Selbsttests — `5e191b5`
- [x] 3.3 Kopplung dokumentieren — `5e191b5`
- [x] 4.1 Nachweis anlegen — `1dd0ac5`
- [x] 4.2 Worktree-Seite und Empfang — `1dd0ac5`
- [x] 4.3 Dashboard und Abbau — `1dd0ac5`
- [x] 4.4 Ablauf — `1dd0ac5`
- [x] 4.5 Einstieg — `1dd0ac5`
- [x] 4.6 Leser nachziehen — `1dd0ac5`
- [x] 5.1 `pfade` einsetzen — `5825512`
- [x] 5.2 Kürzen — `5825512`
- [x] 5.3 Gegenprüfung — `5825512`
- [x] 6.1 Messung nachher — `30f6888`
- [x] 6.2 Proben — `30f6888`
- [x] 6.3 Gesamtprüfung — `30f6888`

---

## Umsetzung

Umsetzung mit `/dtb:implement grosse-skills-aufteilen` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/grosse-skills-aufteilen/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2027-01-02
- Stand: `4f2df54`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 1 manuelle Pruefungen, davon 0 nicht ausfuehrbar
- Akzeptiert, nicht gruen: Checkpoint noch unverändert, `git diff --quiet d74c666 -- skills/dtb-workflow-checkpoint; echo $?` (ab Phase 4 planmäßig umgebaut)
- Akzeptiert, nicht gruen: Jede alte Zeile hat ein Ziel, `pruefe-nachweis.py --nur-ziel` (Phase 5 stuft Zeilen als „entfällt" ein, volle Prüfung grün)
