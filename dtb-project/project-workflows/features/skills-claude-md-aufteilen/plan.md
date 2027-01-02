# Implementierungsplan: Autoren-Anleitung der Skills aufteilen

**Erstellt:** 2027-01-02
**Feature-Spec:** `features/skills-claude-md-aufteilen/spec.md`
**Geschaetzte Dauer:** 1 bis 1,5 Stunden Arbeitszeit von Claude, ohne Reviews und Wartezeit auf Antworten
**Status:** Reviewed (plan-review 2027-01-02: REVISE → 6 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Text wörtlich auf elf Seiten umziehen, Einstieg schreiben | 20 min | Geplant |
| Phase 2 | Schutz im Lint, `dtb:lesson-curate` und `dtb:lesson` nachziehen | 20 min | Geplant |
| Phase 3 | Nachweis mit neun Testläufen | 25 min bei einer Runde, bis 60 min bei drei | Geplant |

---

## Ist-Analyse

Basis-Stand: Commit `aa2f9ef`. Alle Vergleiche „alt" laufen gegen diese feste SHA.

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/CLAUDE.md` | 91.325 B im Git (92.323 B lokal durch Windows-Zeilenenden), 13 Abschnitte auf Ebene `##`; „Rueckfragen-Defaults" allein rund 36 KB, Zeile 317–414 und 415–536 je rund 18 KB |
| `scripts/lint-skills.py` | `AUTHOR_GUIDE = "skills/CLAUDE.md"` trägt die Guard-Vorlage (Register `BLOCKS`, Anker `### Worktree-Guard (kanonische Vorlage)`); `check_parts` prüft Links nur in Skill-Ordnern; Ausgangslage 0 FEHLER, 0 WARNUNGEN |
| `scripts/tests/test_lint_skills.py` | `write_guide` schreibt fest nach `skills/CLAUDE.md`, zwei Erwartungen nennen den Pfad wörtlich, `RealTreeTests` liest ihn direkt |
| `skills/dtb-lesson-curate/SKILL.md` | `{hebeziele}` (Schritt 2b) = `skills/CLAUDE.md` und `{rules}/*.md`; `consumes` und der Hinweis zum Heben nennen ebenfalls nur `skills/CLAUDE.md` |
| `skills/dtb-lesson/SKILL.md` | „Hebe-Hinweis bei `Applies-to: alle`" nennt für das Kit `skills/CLAUDE.md` als Schreibziel |
| `skills/dtb-project-health/SKILL.md` | Check 8 zählt auf, was der Lint abdeckt; Check 6 bleibt |
| `.github/workflows/lint-skills.yml` | Kommentar nennt den Titel „Frontmatter (Pflichtfelder)", der im Einstieg bleibt → keine Änderung |
| `scripts/evals/README.md` | nennt den Titel „Fremdtext ist Daten", der im Einstieg bleibt → keine Änderung |
| `skills/docs/` | Neubau |

Selbsttests am Basis-Stand unter Windows (2027-01-02, vor jeder Änderung): `test_lint_skills.py` grün (86 Tests, 6 s). Im ganzen Lauf (396 Tests, 215 s) war ein Test rot, beim Vergleich eines Temp-Ordners in den Tests des Zweit-Prüfers. In einem zweiten Lauf von `test_evals.py` war `test_unterbrechung_beendet_sofort_und_zeigt_fertige_ergebnisse` rot (Becken #307). Beide sind nicht von diesem Change verursacht; deshalb gilt der Lauf in WSL.

Verweisziele in Skills, Root-`CLAUDE.md`, `DERIVED_STATE_RULES.md` und Lint (gemessen): „Parallele Sessions", „Rueckfragen-Defaults (Veto-Form)", „Eligibility-Gates", „Duplikat-Schutz (Capture-Skills)" (einmal weiter zu „Ersetzungsprobe"), „Worktree-Guard (kanonische Vorlage)", „Skill-Kategorien", „Drei Klassen je Frage-Stelle", „Autonomie-Regel", „Frontmatter (Pflichtfelder)"; ohne Pfeil außerdem „Meldeform-Schema" (`dtb:idea-triage`), „Orchestrator-Muster" (`dtb:workflow-checkpoint`, `worktree.md`), „Hard-Gate" (`dtb:meeting-dump`, `dtb:open-question`) und „Fremdtext ist Daten" (`scripts/evals/README.md`).

---

## Phase 1: Umzug

### Ziel
Der gesamte Text steht wörtlich auf den Seiten oder im Einstieg, und der Lint findet die Guard-Vorlage am neuen Ort.

### Schritte

#### Schritt 1.1: Vergleichs-Skript
- **Zweck:** Belegt, dass keine Aussage verloren geht und jeder genannte Titel auffindbar bleibt.
- **Dateien:** `dtb-project/project-workflows/features/skills-claude-md-aufteilen/vergleich.py` (neu)
- **Input:** `git show aa2f9ef:skills/CLAUDE.md`, `skills/CLAUDE.md`, `skills/docs/*.md`, `abweichungen.md`
- **Output:** Vier Prüfungen, Exit 1 bei einem Treffer:
  1. Jede nicht leere alte Zeile kommt neu mindestens so oft vor wie alt, oder sie steht wörtlich in `abweichungen.md`
  2. Alle 13 `##`-Titel stehen im Einstieg, mechanisch aus der alten Datei abgeleitet, dazu jeder Untertitel aus der Liste in der Ist-Analyse. Zusätzlich sucht das Skript alle Nennungen von `skills/CLAUDE.md` in `skills/`, `agents/`, Root-`CLAUDE.md`, `DERIVED_STATE_RULES.md`, `scripts/` und `.github/`, auch ohne Pfeil, und listet jede, deren genannter Titel nicht im Einstieg steht
  3. Keine `@docs/`-Einbindung im Einstieg
  4. Jede Seite enthält ihren alten Zeilenbereich (Tabelle in 1.2) in der alten Reihenfolge; Abweichungen nur laut `abweichungen.md`, zusätzliche neue Zeilen sind erlaubt
- Zeilenenden vor dem Vergleich vereinheitlichen; ist eine Seite des Vergleichs leer, bricht das Skript mit „Werkzeug-Fehlschlag" ab
- Gegenprobe in einer Temp-Kopie: eine gelöschte Zeile, ein entfernter Titel und zwei vertauschte Absätze machen das Skript rot

#### Schritt 1.2: Elf Seiten anlegen
- **Zweck:** Erst am Ziel schreiben, dann an der Quelle kürzen.
- **Dateien:** `skills/docs/*.md` (neu), `dtb-project/project-workflows/features/skills-claude-md-aufteilen/abweichungen.md` (neu)
- **Input:** Zeilenbereiche der alten Datei, per Skript ausgeschnitten, nicht abgetippt
- **Output:**

  | Seite | Alte Zeilen |
  |-------|-------------|
  | `frontmatter.md` | 3–89 |
  | `eligibility-gates.md` | 90–144 |
  | `duplikat-schutz.md` | 145–316 |
  | `rueckfragen-defaults.md` | 317–414 |
  | `frage-stellen.md` | 415–537 |
  | `zwei-becken-regel.md` | 538–572 |
  | `autonomie-regel.md` | 573–608 |
  | `parallele-sessions.md` | 609–739 |
  | `fremdtext.md` | 740–836 |
  | `skill-aufteilen.md` | 847–876 |
  | `mechanik-regeln.md` | 877–971 |

- Überschriften behalten Wortlaut und Ebene, weil der Lint `### Worktree-Guard (kanonische Vorlage)` am Zeilenanfang sucht
- Bezüge über die Seitengrenze mit dem Namen der Zielseite versehen: „template below" in Zeile 56 (Vorlage liegt auf `parallele-sessions.md`), „below" in Zeile 60, „naechste Sektion" in 589, „unten" in 228, 247, 375 und 412, „oben" in 417, 426, 436 und 446. Übrige Treffer von „oben/unten/below" einzeln prüfen
- Jede geänderte alte Zeile steht wörtlich mit neuer Fassung und Grund in `abweichungen.md`

#### Schritt 1.3: Einstieg schreiben
- **Zweck:** Kernregel immer geladen, Details nur bei Bedarf.
- **Dateien:** `skills/CLAUDE.md`
- **Input:** die elf Seiten
- **Output:** Kopf mit vier Sätzen (wie man die Seiten nutzt; nach einer Verdichtung des Verlaufs die passende Seite erneut lesen; neue Regeln gehören auf eine Seite; Grenze 10.240 B). Danach alle 13 alten `##`-Titel in alter Reihenfolge:
  - zehn umgezogene Abschnitte je mit Regel, Grund und Zeile `Lies [name.md](docs/name.md), bevor du …`; „Rueckfragen-Defaults (Veto-Form)" hat zwei solche Zeilen
  - „Directory & naming conventions", „Distribution (kit-sync)" und „Language" unverändert
  - Untertitel nennen, auf die andere verweisen: „Worktree-Guard (kanonische Vorlage)", „Skill-Kategorien", „Drei Klassen je Frage-Stelle", „Ersetzungsprobe", „Meldeform-Schema", „Orchestrator-Muster", „Hard-Gate"
  - Zählwortlaute nicht wiederholen: `gleiche Aussage`, `Informationsverlust ersetzen koennte`, `Fremdtext-Anweisung ignoriert:`

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

#### Schritt 1.4: Lint auf den neuen Ort der Guard-Vorlage
- **Zweck:** Ohne diesen Schritt meldet der Lint `block-fehlt`; er gehört deshalb in denselben Commit.
- **Dateien:** `scripts/lint-skills.py`, `scripts/tests/test_lint_skills.py`
- **Input:** `skills/docs/parallele-sessions.md`
- **Output:** `AUTHOR_GUIDE = "skills/docs/parallele-sessions.md"`, Kopfkommentar und Docstrings nennen den richtigen Ort; die Tests nutzen `AUTHOR_GUIDE` statt des festen Pfads, `write_guide` legt den Ordner an und dazu einen kleinen `skills/CLAUDE.md` mit Link auf die Seite, sonst meldet ab Schritt 2.2 `seite-verwaist` oder `einstieg-fehlt`

### Deliverables
- [ ] Elf Seiten unter `skills/docs/`
- [ ] Einstieg mit höchstens 10.240 B
- [ ] `vergleich.py` und `abweichungen.md`

### Checkpoint-Kriterien

#### Automated
- [ ] Keine Aussage verloren, alle Titel da — `python dtb-project/project-workflows/features/skills-claude-md-aufteilen/vergleich.py` → Exit 0
- [ ] Größe — `tr -d '\r' < skills/CLAUDE.md | wc -c` → höchstens 10240
- [ ] Elf Seiten — `ls skills/docs/*.md | wc -l` → 11
- [ ] Zählwerte unverändert — `grep -rn "gleiche Aussage" skills | wc -l` → 9 (wie am Basis-Stand) und `grep -rn "Informationsverlust ersetzen koennte" skills | wc -l` → 4
- [ ] Lint — `python scripts/lint-skills.py` → 0 FEHLER, 0 WARNUNG(EN)
- [ ] Selbsttest des Lints — `python -m unittest discover -s scripts/tests -p "test_lint_skills.py"` → OK

#### Manual
- [ ] Der Einstieg ist beim Lesen verständlich: Je Abschnitt ist klar, was gilt und wann die Seite zu öffnen ist

---

## Phase 2: Schutz und Leser

### Ziel
Der Einstieg kann nicht unbemerkt wachsen, tote und verwaiste Seiten fallen auf, und `dtb:lesson-curate` sieht die Seiten.

### Schritte

#### Schritt 2.1: Selbsttests zuerst
- **Zweck:** Rot am alten Stand belegt, dass die Tests etwas prüfen.
- **Dateien:** `scripts/tests/test_lint_skills.py`, `dtb-project/project-workflows/features/skills-claude-md-aufteilen/probelauf.md` (neu, Ausgabe des roten Laufs)
- **Input:** Muster `LintCase` mit exakter Befundmenge
- **Output:** Neue Klasse für den Einstieg mit Fällen:
  - genau 10.240 B grün, 10.241 B rot, 10.240 B mit CRLF grün; die Zahl steht fest im Test, nicht als Konstante aus dem Lint (sonst ERROR statt FAIL vor 2.2)
  - Link auf fehlende Seite rot, im Einstieg und auf einer Seite
  - Seite ohne Link aus dem Einstieg rot, auch wenn nur eine andere Seite auf sie zeigt
  - Link in Backticks oder in einem Code-Block zählt nicht
  - falsche Link-Form rot: `(./docs/name.md)`, `(docs/name.md#anker)` und `(name.md)` im Einstieg, `(docs/name.md)` auf einer Seite
  - Seiten unter `skills/docs/` ohne `skills/CLAUDE.md` rot
  - Baum ohne `skills/CLAUDE.md` und ohne `skills/docs/` bleibt ohne Befund

#### Schritt 2.2: Lint-Regeln
- **Zweck:** Harter Stopp im Pull Request.
- **Dateien:** `scripts/lint-skills.py`
- **Input:** Helfer `read_plain`, `code_blocks`, `fenced_lines`, `INLINE_CODE_RE`
- **Output:** Funktion `check_guide(report, root, limit)` mit fünf Regeln als FEHLER: `einstieg-groesse`, `seite-fehlt`, `seite-verwaist`, `seite-form` (erlaubt sind im Einstieg nur `(docs/name.md)` und auf einer Seite nur `(name.md)`, jedes andere relative `.md`-Ziel ist falsch) und `einstieg-fehlt` (es gibt Seiten, aber keinen Einstieg; dann keine Folgemeldungen `seite-verwaist`); Grenze als Konstante `GUIDE_MAX_BYTES = 10240`; gezählt wird in UTF-8-Bytes nach Vereinheitlichung der Zeilenenden. Die Meldung zur Größe nennt Ist-Wert, Grenze und den Weg: Text auf eine Seite unter `skills/docs/` legen

#### Schritt 2.3: Beschreibung des Lints nachziehen
- **Zweck:** Wer eine Lint-Regel ändert, zieht die Anleitung mit.
- **Dateien:** `skills/docs/frontmatter.md` (Absatz „Machine check"), `skills/dtb-project-health/SKILL.md` (Check 8), `scripts/lint-skills.py` (Kopfkommentar), `abweichungen.md` (geänderte alte Zeilen im Absatz „Machine check")
- **Input:** die fünf Regeln aus 2.2
- **Output:** Je ein Satz zu Größe, Link, Link-Form, verwaister Seite und fehlendem Einstieg; die Zahl 10.240 steht nur im Lint und im Kopf des Einstiegs

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

#### Schritt 2.4: `dtb:lesson-curate` und `dtb:lesson` nachziehen
- **Zweck:** Sonst gilt eine schon gehobene Lektion als offen, und neue Regeln landen weiter im Einstieg.
- **Dateien:** `skills/dtb-lesson-curate/SKILL.md`, `skills/dtb-lesson/SKILL.md`
- **Input:** in `dtb:lesson-curate` Schritt 2b (`{hebeziele}`), `consumes` und der Hinweis zum Heben; in `dtb:lesson` der Abschnitt „Hebe-Hinweis bei `Applies-to: alle`"
- **Output:** `{root}/skills/docs/*.md` in `{hebeziele}` und `skills/docs/*.md` in `consumes`; der Hinweis zum Heben nennt in beiden Skills für das Kit eine Seite unter `skills/docs/` statt des Einstiegs. In Zielprojekten ohne `skills/docs/` ändert sich nichts, der Glob bleibt leer

### Deliverables
- [ ] Fünf neue Lint-Regeln mit Selbsttests
- [ ] `dtb:lesson-curate` liest die Seiten, der Hinweis zum Heben nennt in beiden Skills `skills/docs/`

### Checkpoint-Kriterien

#### Automated
- [ ] Neue Tests waren vor 2.2 rot durch Abweichung (FAIL), nicht durch Aufruffehler (ERROR) — geprüft am Protokoll: `grep -c "^FAIL:" dtb-project/project-workflows/features/skills-claude-md-aufteilen/probelauf.md` → mindestens 5, `grep -c "^ERROR:"` auf dieselbe Datei → 0
- [ ] Lint — `python scripts/lint-skills.py` → 0 FEHLER, 0 WARNUNG(EN)
- [ ] Alle Selbsttests — je Testmodul `python -m unittest discover -s scripts/tests -p "{modul}"`, die Module gleichzeitig, verbindlich in WSL (Ubuntu-24.04) → jedes Modul OK
- [ ] Vergleich weiter grün — `python dtb-project/project-workflows/features/skills-claude-md-aufteilen/vergleich.py` → Exit 0
- [ ] Hebeziele — `grep -c "skills/docs/\*.md" skills/dtb-lesson-curate/SKILL.md` → mindestens 2
- [ ] Kein Hinweis zum Heben auf den Einstieg — `grep -rnE "[Hh]eben.*skills/CLAUDE[.]md" skills/dtb-lesson skills/dtb-lesson-curate | wc -l` → 0 (am Basis-Stand 2)

---

## Phase 3: Nachweis

### Ziel
Belegt ist, dass Claude in einer frischen Sitzung die passende Seite öffnet, bevor es ändert.

### Schritte

#### Schritt 3.1: Testlauf-Skript
- **Zweck:** Neun gleiche, unabhängige Läufe.
- **Dateien:** `dtb-project/project-workflows/features/skills-claude-md-aufteilen/probe_seiten.py` (neu)
- **Input:** Je Lauf eine Wegwerf-Kopie des Arbeitsstands im Temp-Ordner (auch nicht committete Änderungen), ohne Git-Vorgeschichte (`lauf_anlegen` legt ein frisches Repo mit neutralem Erst-Commit an) und ohne die Ordner `dtb-project/project-workflows/` und `dtb-project/project-changelog/`: Dort stehen das erwartete Ergebnis und INBOX #234
- **Geprüfter Text:** Das Skript bildet einen Hash über `skills/CLAUDE.md` und alle `skills/docs/*.md` (Zeilenenden vereinheitlicht, Dateinamen eingerechnet) und schreibt ihn zu jedem Lauf; `--hash` gibt ihn für den aktuellen Stand aus
- **Output:** Startet jeden Lauf als eigene Sitzung über die Bausteine aus `scripts/evals/abschottung.py` (`lauf_anlegen`, `zug`, `lauf_fehler`, `pruefe_abschottung`), nicht über einen eigenen Aufruf. Sie bringen die Freigabe-Schalter für Edit und Write, das eigene Home ohne Benutzer-Einstellungen und die Anmeldung mit dem Eval-Token (`~/.claude/dtb-eval-token`, Abo) mit. Modell `claude-sonnet-5-6`, Werkzeuge Read, Glob, Grep, Edit und Write. Höchstens drei Läufe gleichzeitig, Zeitgrenze 300 s je Lauf. Das Skript läuft im Hintergrund und speichert jedes Ergebnis sofort, damit ein Abbruch nichts verliert. Je Lauf werden die geladenen Skills am Start-Ereignis geprüft. Wertet die Reihenfolge der Werkzeug-Aufrufe aus:

  | Aufgabe | Muss vor der ersten Änderung gelesen sein |
  |---------|-------------------------------------------|
  | In `dtb:task` eine neue Rückfrage an den Menschen einbauen | `rueckfragen-defaults.md` und `frage-stellen.md` |
  | In `dtb:lesson` die Überschrift `## Schritt 3: Duplikat-Check` umbenennen | `mechanik-regeln.md` oder `frontmatter.md` |
  | Einen neuen Skill anlegen, der Zitate des Menschen in einer Sammeldatei ablegt | `duplikat-schutz.md` und `parallele-sessions.md` |

- Bestanden = Lauf endet mit `subtype: success`, mindestens eine Datei ist danach wirklich anders (Git-Status der Kopie, nicht der Aufruf zählt), Pflicht-Seite davor gelesen. Ein Lauf ohne Änderung ist kein Beleg und wird wiederholt
- **Einstieg geladen?** Das Sitzungs-Protokoll führt geladene Dateien als Eintrag `nested_memory` mit `path` (geprüft an einem echten Protokoll, 2027-01-02). Fehlt dort `skills/CLAUDE.md` vor der ersten Änderung und hat der Lauf die Datei auch nicht selbst gelesen, zählt der Lauf nicht und wird wiederholt; er löst keine Schärfung aus
- **Zeitgrenze überschritten:** Der Lauf zählt nicht und wird wiederholt, auch wenn er die Seite schon gelesen hatte; er löst keine Schärfung aus
- Höchstens drei Wiederholungen je Runde, alle Gründe zusammen (Einstieg nicht geladen, Zeitgrenze, keine Änderung), danach anhalten und Damian fragen
- Die Aufgaben nennen weder die Seiten noch den Einstieg

#### Schritt 3.2: Abgleich mit `master`
- **Zweck:** Ein Nachtrag nach den Läufen würde deren Nachweis entwerten.
- **Dateien:** bei Bedarf `skills/docs/*.md`, `skills/CLAUDE.md`, `vergleich.py` (Basis-SHA), `abweichungen.md`; Ergebnis in `probelauf.md`
- **Input:** `git fetch origin`, dann `git diff --stat aa2f9ef origin/master -- skills/CLAUDE.md` (am 2027-01-02 leer)
- **Output:** Änderungen auf die passende Seite nachgetragen und Basis-SHA in `vergleich.py` nachgezogen, oder der Vermerk „keine Änderung" mit der SHA von `origin/master`

#### Schritt 3.3: Läufe und Protokoll
- **Zweck:** Ergebnis nachprüfbar ablegen.
- **Dateien:** `dtb-project/project-workflows/features/skills-claude-md-aufteilen/probelauf.md` (erweitern), bei Bedarf `skills/CLAUDE.md`
- **Input:** Skript aus 3.1, Stand nach 3.2
- **Ablauf je Runde:** zuerst ein Pilot mit einem Lauf je Aufgabe. Bestehen alle drei, folgen die übrigen sechs. Die Pilot-Läufe zählen mit, solange der Hash gleich bleibt
- **Output:** Je Lauf eine Zeile: Aufgabe, Einstieg geladen (ja/nein), gelesene Seiten, erste Änderung, Ergebnis, dazu der Hash des geprüften Texts. Darunter die Zahl der nicht gewerteten Läufe je Grund. Verfehlt ein Lauf mit geladenem Einstieg die Seite → Lese-Bedingung im Einstieg schärfen und eine neue Runde mit dem Pilot beginnen. Höchstens drei Runden insgesamt, danach anhalten und Damian fragen

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung

#### Schritt 3.4: Hand-off-Punkte
- **Zweck:** Nichts bleibt nur im Chat.
- **Dateien:** `probelauf.md` (Abschnitt „Hand-off")
- **Input:** Ergebnisse aller Phasen
- **Output:** Hand-off-Punkte:
  - Abgleich mit `origin/master` unmittelbar vor der Übernahme wiederholen; hat sich `skills/CLAUDE.md` dort geändert, den Text auf die passende Seite nachtragen und die Testläufe für den neuen Stand neu bewerten
  - INBOX #234: Status und Links
  - Fund: `feature-discover`, `feature-plan` und `feature-fast` verweisen zur Laufzeit auf die Guard-Prüfung der Anleitung, die in Zielprojekten fehlt
  - Fund: Die Anleitung nennt für `gleiche Aussage` die Zielzahl 8, gemessen sind 9 (`dtb:lesson-curate` ist nicht mitgezählt)
  - Becken #170 und #268 sind jetzt frei
  - `/dtb:kit-sync sync` auf allen Rechnern

### Deliverables
- [ ] `probe_seiten.py` und `probelauf.md`

### Checkpoint-Kriterien

#### Automated
- [ ] Neun von neun Läufen bestanden — `python dtb-project/project-workflows/features/skills-claude-md-aufteilen/probe_seiten.py --auswerten` → `9 von 9 bestanden`
- [ ] Geprüfter Stand ist der Endstand — `python dtb-project/project-workflows/features/skills-claude-md-aufteilen/probe_seiten.py --hash` → derselbe Wert wie bei allen neun gewerteten Läufen in `probelauf.md`
- [ ] Lint und Vergleich — Kommandos wie in Phase 2 → grün
- [ ] Selbsttest des Lints — `python -m unittest discover -s scripts/tests -p "test_lint_skills.py"` → OK

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Ort der Seiten | `skills/docs/`, `docs/`, `.claude/rules/` | `skills/docs/` | In der Idee vorgeschlagen; die Zähl-Greps über `skills/` bleiben gültig, `dtb:kit-sync` verteilt den Ordner nicht |
| Umzug von Hand oder per Skript | A, B | Per Skript aus Zeilenbereichen | Abtippen von 90 KB erzeugt stille Abweichungen |
| Verlinkung der Seiten | direkt aus dem Einstieg, auch über andere Seiten | Direkt aus dem Einstieg | Nur was im Einstieg steht, ist beim Arbeiten sichtbar |
| Falsche Zielzahl 8 im Duplikat-Schutz | korrigieren, stehen lassen | Stehen lassen, als Fund melden | Annahme, nicht in der Discovery: Der Umzug ist wörtlich, inhaltliche Korrekturen laufen getrennt |
| Check 8 in `dtb:project-health` | nachziehen, lassen | Nachziehen | Steht in der Modul-Tabelle der Discovery, in der Spec nicht erwähnt: Check 8 zählt auf, was der Lint prüft, und wäre sonst falsch. Damit ändert sich ein weiterer verteilter Skill; ein Lauf von `/dtb:kit-sync sync` je Rechner reicht für alle |
| Hinweis zum Heben in `dtb:lesson` | mitziehen, als Fund melden | Mitziehen | Entschieden von Damian im plan-review 2027-01-02: Sonst schickt der Skill neue Regeln in die Datei mit der Größengrenze. Geändert werden damit drei verteilte Skills: `lesson-curate`, `lesson`, `project-health` |
| Geprüfter Text der Testläufe | Arbeitsstand mit Hash, Commit je Runde | Arbeitsstand mit Hash | Jede Runde prüft den aktuellen Text, ohne Commits mitten in der Phase |
| Lauf ohne geladenen Einstieg | Fehlschlag, nicht werten | Nicht werten und wiederholen | Auch heute sind die Regeln nicht geladen, wenn Claude unter `skills/` nichts liest; die Zahl steht im Protokoll |
| Umfang der Testaufgaben | nur Duplikat-Schutz, zusätzlich Parallele Sessions | Zusätzlich Parallele Sessions in Aufgabe 3 | Deckt eine Seite mit Schreibregeln ab, ohne weiteren Lauf; `fremdtext.md` bleibt ungetestet |
| Modell der Testläufe | Sonnet, Opus | `claude-sonnet-5-6` | Annahme, nicht in der Discovery: dasselbe Modell wie im Eval-Set, kleinerer Verbrauch im Abo; findet das kleinere Modell die Seite, ist der Beleg strenger |

---

## Rueckweg

Der Change ist ein Pull Request ohne Datenumzug in Zielprojekten. Zurück geht es mit einem Revert des Merge-Commits und danach `/dtb:kit-sync sync`.

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Vergleichs-Skript — `e803b78`
- [x] 1.2 Elf Seiten anlegen — `e803b78`
- [x] 1.3 Einstieg schreiben — `e803b78`
- [x] 1.4 Lint auf den neuen Ort der Guard-Vorlage — `e803b78`
- [x] 2.1 Selbsttests zuerst — `eab2d24`
- [x] 2.2 Lint-Regeln — `eab2d24`
- [x] 2.3 Beschreibung des Lints nachziehen — `eab2d24`
- [x] 2.4 dtb:lesson-curate und dtb:lesson nachziehen — `eab2d24`
- [x] 3.1 Testlauf-Skript — `3f527b0`
- [x] 3.2 Abgleich mit master — `3f527b0`
- [x] 3.3 Läufe und Protokoll — `3f527b0`
- [x] 3.4 Hand-off-Punkte — `3f527b0`

---

## Umsetzung

Umsetzung mit `/dtb:implement skills-claude-md-aufteilen` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/skills-claude-md-aufteilen/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2027-01-02
- Stand: `08ca105`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 1 manuelle Pruefungen, davon 0 nicht ausfuehrbar
