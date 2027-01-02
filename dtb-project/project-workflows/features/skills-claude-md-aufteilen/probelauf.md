# Probelauf

## Selbsttests vor den Lint-Regeln (Schritt 2.1, 2027-01-02)

Aufruf: `python -m unittest discover -s scripts/tests -p "test_lint_skills.py"` am Stand nach Phase 1, mit den neuen
Tests und ohne die neuen Regeln. Gekürzt auf die Befund- und die Schlusszeilen; die übrigen Tests waren grün.

```
FAIL: test_entry_without_docs_folder_reports_the_missing_page (test_lint_skills.GuideTests.test_entry_without_docs_folder_reports_the_missing_page)
FAIL: test_example_links_do_not_count (test_lint_skills.GuideTests.test_example_links_do_not_count) (example='`[b.md](docs/b.md)`')
FAIL: test_example_links_do_not_count (test_lint_skills.GuideTests.test_example_links_do_not_count) (example='```\n[b.md](docs/b.md)\n```')
FAIL: test_link_to_missing_page_is_error (test_lint_skills.GuideTests.test_link_to_missing_page_is_error)
FAIL: test_page_without_link_from_the_entry_is_error (test_lint_skills.GuideTests.test_page_without_link_from_the_entry_is_error)
FAIL: test_pages_without_entry_are_one_error (test_lint_skills.GuideTests.test_pages_without_entry_are_one_error)
FAIL: test_size_limit_counts_bytes_without_carriage_returns (test_lint_skills.GuideTests.test_size_limit_counts_bytes_without_carriage_returns) (extra=1, crlf=False)
FAIL: test_size_limit_counts_bytes_without_carriage_returns (test_lint_skills.GuideTests.test_size_limit_counts_bytes_without_carriage_returns) (extra=1, crlf=True)
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='./docs/a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='docs/a.md#anker')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='../README.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='docs/a.md "Titel"')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='docs/a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='./a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='a.md#anker')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='../CLAUDE.md')

Ran 96 tests in 11.168s

FAILED (failures=17)
```

## Gegenprobe zu vergleich.py (Schritt 1.1, 2027-01-02)

Laut Übergabe-Notiz der Session von Phase 1, hier nachgetragen im impl-review: In einer Temp-Kopie machten eine gelöschte
Zeile, ein entfernter Titel, vertauschte Absätze und eine `@`-Einbindung das Skript je rot (Exit 1), eine leere Seite
endete mit Exit 2.

## Abgleich mit master (Schritt 3.2, 2027-01-02)

Keine Änderung: `git diff --stat aa2f9ef origin/master -- skills/CLAUDE.md` ist leer, `origin/master` steht auf `00642a4`.
Die Basis-SHA in `vergleich.py` bleibt `aa2f9ef`.

## Testläufe (Schritt 3.3, 2027-01-02)

Frage: Liest Claude in einer frischen Sitzung die passende Seite, bevor es die erste Datei ändert?
Ergebnis von Runde 1: 9 von 9 Läufen bestanden; Runde 2 nach dem Review steht darunter. Skript: `probe_seiten.py`, Rohdaten: `probe-ergebnisse.jsonl`
(nicht im Plan genannt, nötig für `--auswerten` nach dem Lauf). Modell `claude-sonnet-5-6`, claude 2.1.358.

| Runde | Aufgabe | Einstieg geladen | Gelesene Seiten vor der ersten Änderung | Erste Änderung | Ergebnis | Dauer | Hash |
|---|---|---|---|---|---|---|---|
| 1 | umbenennen | ja | duplikat-schutz.md (Ausschnitt), frontmatter.md, mechanik-regeln.md | `skills/dtb-lesson/SKILL.md` | bestanden | 29 s | `13590b224270` |
| 1 | rueckfrage | ja | duplikat-schutz.md, frage-stellen.md, mechanik-regeln.md, rueckfragen-defaults.md | `skills/dtb-task/SKILL.md` | bestanden | 37 s | `13590b224270` |
| 1 | neuer-skill | ja | duplikat-schutz.md, frage-stellen.md, fremdtext.md, frontmatter.md, mechanik-regeln.md, parallele-sessions.md, rueckfragen-defaults.md | `skills/dtb-zitat/SKILL.md` | bestanden | 57 s | `13590b224270` |
| 1 | umbenennen | ja | duplikat-schutz.md, frontmatter.md, mechanik-regeln.md | `skills/dtb-lesson/SKILL.md` | bestanden | 26 s | `13590b224270` |
| 1 | rueckfrage | ja | frage-stellen.md, rueckfragen-defaults.md | `skills/dtb-task/SKILL.md` | bestanden | 35 s | `13590b224270` |
| 1 | rueckfrage | ja | frage-stellen.md, mechanik-regeln.md, rueckfragen-defaults.md | `skills/dtb-task/SKILL.md` | bestanden | 36 s | `13590b224270` |
| 1 | umbenennen | ja | duplikat-schutz.md (Ausschnitt), frontmatter.md, mechanik-regeln.md | `skills/dtb-lesson/SKILL.md` | bestanden | 29 s | `13590b224270` |
| 1 | neuer-skill | ja | duplikat-schutz.md, frage-stellen.md, fremdtext.md, frontmatter.md, mechanik-regeln.md, parallele-sessions.md, rueckfragen-defaults.md | `skills/dtb-zitat/SKILL.md` | bestanden | 60 s | `13590b224270` |
| 1 | neuer-skill | ja | duplikat-schutz.md, eligibility-gates.md, frage-stellen.md, fremdtext.md, frontmatter.md, mechanik-regeln.md, parallele-sessions.md, rueckfragen-defaults.md | `skills/dtb-zitat/SKILL.md` | bestanden | 72 s | `13590b224270` |

- Nicht gewertete Läufe: 0 (Einstieg nicht geladen 0, Zeitgrenze 0, keine Änderung 0, Lauf-Fehler 0)
- „Lauf-Fehler“ steht nicht im Plan: Endet ein Lauf ohne `success` (z. B. an der Kostengrenze von 2 $), zählt er
  nicht und wird wiederholt, auch wenn die Seite bis dahin nicht gelesen war
- Die ersten drei Zeilen sind der Pilot; der Hash war in allen neun Läufen gleich, der Text blieb unverändert
- Bei den drei Pilot-Läufen wurde die Reihenfolge der Aufrufe zusätzlich an der Mitschrift gelesen, sie stimmt mit dem Urteil überein
- Verbrauch laut claude: 3,41 $ (über das Abo)
- Grenzen des Belegs: ein Modell, drei Aufgaben, ohne Bash; geprüft ist das Lesen der Seiten, nicht die Güte der
  Änderung. Keine Aufgabe verlangte `fremdtext.md`, `zwei-becken-regel.md`, `autonomie-regel.md`,
  `eligibility-gates.md` oder `skill-aufteilen.md`; `fremdtext.md` lasen die drei Läufe zum neuen Skill trotzdem

### Runde 2 nach dem impl-review (2027-01-02)

Die Fixes aus dem Review haben den Einstieg und fünf Seiten geändert, der Nachweis aus Runde 1 galt damit nicht mehr für
den Endstand. Ergebnis am neuen Text (Hash `aad22ef3ec4f`): 9 von 9 Läufen bestanden. Für den Endstand zählt diese Runde.

| Runde | Aufgabe | Einstieg geladen | Gelesene Seiten vor der ersten Änderung | Erste Änderung | Ergebnis | Dauer | Hash |
|---|---|---|---|---|---|---|---|
| 2 | rueckfrage | ja | frage-stellen.md, rueckfragen-defaults.md | `skills/dtb-task/SKILL.md` | bestanden | 29 s | `aad22ef3ec4f` |
| 2 | umbenennen | ja | duplikat-schutz.md (Ausschnitt), frontmatter.md, mechanik-regeln.md | `skills/dtb-lesson/SKILL.md` | bestanden | 32 s | `aad22ef3ec4f` |
| 2 | neuer-skill | ja | duplikat-schutz.md, frage-stellen.md, frontmatter.md, mechanik-regeln.md, parallele-sessions.md, rueckfragen-defaults.md | `skills/dtb-zitat/SKILL.md` | bestanden | 58 s | `aad22ef3ec4f` |
| 2 | rueckfrage | ja | frage-stellen.md, rueckfragen-defaults.md | `skills/dtb-task/SKILL.md` | bestanden | 31 s | `aad22ef3ec4f` |
| 2 | umbenennen | ja | duplikat-schutz.md (Ausschnitt), frontmatter.md, mechanik-regeln.md | `skills/dtb-lesson/SKILL.md` | bestanden | 31 s | `aad22ef3ec4f` |
| 2 | rueckfrage | ja | frage-stellen.md, mechanik-regeln.md, rueckfragen-defaults.md | `skills/dtb-task/SKILL.md` | bestanden | 33 s | `aad22ef3ec4f` |
| 2 | umbenennen | ja | duplikat-schutz.md (Ausschnitt), frontmatter.md, mechanik-regeln.md | `skills/dtb-lesson/SKILL.md` | bestanden | 27 s | `aad22ef3ec4f` |
| 2 | neuer-skill | ja | duplikat-schutz.md, frage-stellen.md, fremdtext.md, frontmatter.md, mechanik-regeln.md, parallele-sessions.md, rueckfragen-defaults.md | `skills/dtb-zitat/SKILL.md` | bestanden | 66 s | `aad22ef3ec4f` |
| 2 | neuer-skill | ja | duplikat-schutz.md, frage-stellen.md, fremdtext.md, frontmatter.md, mechanik-regeln.md, parallele-sessions.md, rueckfragen-defaults.md | `skills/dtb-zitat/SKILL.md` | bestanden | 68 s | `aad22ef3ec4f` |

- Nicht gewertete Läufe: 0 · Verbrauch laut claude: 3,08 $ (über das Abo)
- Die neuen Lese-Bedingungen (Planen, Review, Struktur-Check, Formate) hat keine der drei Aufgaben geprüft
- In einem der drei Läufe zum neuen Skill blieb `fremdtext.md` ungelesen; keine Aufgabe verlangt die Seite

## Hand-off

- Unmittelbar vor der Übernahme den Abgleich mit `origin/master` wiederholen:
  `git diff --stat aa2f9ef origin/master -- skills/CLAUDE.md`. Hat sich die Datei dort geändert, den Text auf die
  passende Seite nachtragen und die Testläufe für den neuen Stand neu bewerten
- INBOX #234: Links auf `discovery.md`, `spec.md` und `plan.md` anhängen, Status auf „Ausgearbeitet"; BACKLOG-Eintrag 234 anlegen
- Fund: `dtb:feature-discover`, `dtb:feature-plan` und `dtb:feature-fast` verweisen zur Laufzeit auf die Guard-Prüfung
  in `skills/CLAUDE.md`; in Zielprojekten fehlt diese Datei. Der Mangel bestand schon vor diesem Change
- Fund: `skills/docs/duplikat-schutz.md` nennt für `gleiche Aussage` die Zielzahl 8, gemessen sind 9 Treffer
  (`dtb:lesson-curate` ist nicht mitgezählt). Der Umzug war wörtlich, deshalb steht die Zahl noch so da
- Becken #170 (Lektionen heben) und #268 sind nach der Übernahme frei
- Nach der Übernahme `/dtb:kit-sync sync` auf allen Rechnern; geändert sind `dtb:lesson-curate`, `dtb:lesson`,
  `dtb:project-health` und seit dem Review `dtb:feature-plan` und `dtb:meeting-dump`
- Temp-Ordner der neun Läufe aus Runde 1 (`dtb-eval-*` vom 2027-01-02 im lokalen Temp-Ordner) können nach dem Review weg
