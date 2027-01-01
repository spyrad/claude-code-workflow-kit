# Discovery: Kopplungen pruefen
<!-- resume: done -->

**Erstellt:** 2027-01-01
**Idee-Referenz:** Inbox #235 — "Kopplungs-Anker und Byte-Gleichheit in `lint-skills.py` prüfen statt per Prosa-Hinweis"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-01

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `scripts/lint-skills.py` | Register der Anker, Gleichheits-Pruefung, neue Befund-Regeln |
| `scripts/tests/test_lint_skills.py` | Selbsttests je neuer Regel (gruen und rot) |
| `skills/CLAUDE.md` | Abschnitt „Machine check", Guard-Vorlage, „Kopplungs-Hinweise: Spiegel mitziehen", Skill-Tabelle |
| `CLAUDE.md` | Satz zum Lint („lints the frontmatter") |
| `skills/dtb-project-health/SKILL.md` | Check 8 zaehlt auf, was das Skript abdeckt |
| `skills/dtb-feature-discover/SKILL.md` | Anker-Hinweis kuerzen; Leser von `feature-plan` |
| `skills/dtb-feature-plan/SKILL.md` | Anker-Hinweise kuerzen; Leser von `impl-plan` |
| `skills/dtb-impl-plan/SKILL.md` | Anker-Hinweise kuerzen |
| `skills/dtb-idea/SKILL.md` | Anker-Hinweis kuerzen; Referenz des Guard-Blocks |
| `skills/dtb-idea-review/SKILL.md` | Anker-Hinweis kuerzen |
| `skills/dtb-idea-triage/SKILL.md` | Anker-Hinweis kuerzen; Leser von `lesson`, `open-question`, `idea` |
| `skills/dtb-lesson/SKILL.md` | Anker-Hinweise kuerzen |
| `skills/dtb-open-question/SKILL.md` | Anker-Hinweise kuerzen |
| `skills/dtb-project-dashboard/SKILL.md` | Anker-Hinweise kuerzen; Leser von `workflow-next`; traegt den Guard-Bash-Block ohne Abbruch |
| `skills/dtb-worker/SKILL.md` | Anker-Hinweise kuerzen |

---

## Anforderungen

### Scope
**Enthalten:**
- Register der Anker in `scripts/lint-skills.py` nach dem Muster `EDGE_EXCEPTIONS`: je Eintrag Leser-Skill, Ziel-Skill, Anker-Text, Grund
- Erfasst werden alle 36 Anker, die 8 Leser-Skills heute zur Laufzeit suchen: `feature-discover` 4, `feature-fast` 3, `feature-plan` 5, `idea-rank` 6, `idea-triage` 7, `pane-start` 3, `project-dashboard` 1, `workflow-checkpoint` 7 (skills/dtb-*/SKILL.md, am 2027-01-01 einzeln geprueft, alle vorhanden)
- Auch Anker, die keine Ueberschrift sind (7 der 36: Fettzeilen, Tabellenzeilen, die Freigabe-Zeile), gehoeren ins Register
- Pruefung: Der Anker steht im Ziel-Skill am Zeilenanfang
- Verwaiste Eintraege werden gemeldet
- Gleichheits-Pruefung des Worktree-Guard-Blocks (Bash-Block und ⛔-Meldung) gegen die Referenz `skills/dtb-idea/SKILL.md`; in der Meldung darf nur der Skill-Name abweichen (skills/CLAUDE.md)
- Dieselbe Pruefung fuer den Block „In Worktrees", der in `workflow-next`, `backlog-status` und `workflow-resume` wortgleich stehen muss
- Meldung, wenn ein Skill einen Struktur-Check traegt, aber keinen Eintrag im Register hat
- Selbsttests in `scripts/tests/test_lint_skills.py`
- Die 25 Anker-Hinweise an den Ziel-Abschnitten (10 Skills) werden auf einen Verweis auf das Register gekuerzt; Leser-Name und Warnung vor inhaltlichem Umbau bleiben
- `idea-triage` fehlt in der Tabelle „Skill-Kategorien" als Voll-Guard-Skill, obwohl es den Guard traegt; nachtragen

**Nicht enthalten:**
- Struktur-Checks zur Laufzeit in den Skills: bleiben unveraendert, installierte Skills sehen das Repo nicht
- Inhaltliche Drift: Ob der Text unter einer Ueberschrift noch zur Nutzung passt, prueft das Skript nicht
- Andere gespiegelte Stellen wie die operativen Kopien von `DERIVED_STATE_RULES.md` und der Fremdtext-Block: sie sind angepasst statt wortgleich
- Laufzeit-Pruefung in `feature-fast`, die den Anker nicht am Zeilenanfang sucht (Becken #194): ungesichteter Befund, hier nicht behoben
- Zufluss neuer Funde in den Lint (#233) und Aufteilung grosser Skills (#219)
- Verteilung des Skripts an Zielprojekte (archive/skill-lint/discovery.md)

### Gewuenschtes Verhalten
- Der Lint laeuft wie bisher mit `python scripts/lint-skills.py` und in der Pflicht-Pruefung `lint` jedes Pull Requests (.github/workflows/lint-skills.yml)
- Ausgabeform bleibt `{FEHLER|WARNUNG} {skill}: {regel} — {detail}` (scripts/lint-skills.py)
- Fehlender Anker = FEHLER, der Pull Request wird rot; das Detail nennt Leser, Ziel und Anker
- Jeder Eintrag sagt, wie scharf gesucht wird: ganze Zeile, Zeilenanfang oder Text irgendwo. `idea-triage` und `workflow-checkpoint` Schritt 0 suchen die ganze Zeile, sonst bliebe ein angehaengtes Wort im Lint unbemerkt und fiele erst zur Laufzeit auf (skills/dtb-idea-triage/SKILL.md, skills/dtb-workflow-checkpoint/SKILL.md)
- „Text irgendwo" gilt nur fuer `Spec-Freigabe:` in `feature-plan`, weil der Leser dort ohne Zeilenanfang sucht (skills/dtb-feature-discover/SKILL.md)
- Verwaist = der Leser nennt den Anker nicht mehr oder Leser fehlt: WARNUNG, wie bei ueberfluessigen Ausnahmen (scripts/lint-skills.py)
- Eintrag ohne Grund = FEHLER, wie bei `EDGE_EXCEPTIONS` (scripts/lint-skills.py)
- Abweichender Block = FEHLER; das Detail nennt den Skill, die Referenz und die erste abweichende Zeile
- Leser ohne Eintrag wird am Text „Anker fehlt" erkannt, den heute genau die 8 Leser tragen: FEHLER
- Fehlt der Guard-Block in einem der 11 Skills mit Voll-Guard ganz, ist das ebenfalls ein FEHLER (feste Liste im Skript)
- Gekuerzter Hinweis, Beispiel: „Anker von `dtb:idea-rank`, geprueft im Register von `scripts/lint-skills.py`. Inhaltlicher Umbau → 4.5 dort mitziehen."

### Randfaelle
- Ziel-Skill fehlt → ein FEHLER je Eintrag
- Ziel oder Leser hat kaputtes Frontmatter → nur der vorhandene Frontmatter-FEHLER, keine Folgemeldungen (scripts/lint-skills.py)
- Referenz-Block in `dtb-idea` fehlt oder ist unlesbar → ein FEHLER an der Referenz, kein Folgefehler in den uebrigen Skills
- Zeilenenden CRLF und LF gelten als gleich (scripts/lint-skills.py)
- Einrueckung zaehlt beim Gleichheits-Vergleich mit; heute sind alle Bloecke auch darin gleich (am 2027-01-01 per Pruefsumme verglichen)
- Anker mehrfach im Ziel → kein Befund, mindestens ein Treffer genuegt
- Anker steht nur noch im Hinweistext, nicht mehr als Zeile → FEHLER
- Leser schreiben Anker als Suchmuster mit Backslash und `^`; der Vergleich fuer „verwaist" ignoriert diese Zeichen

### Einschraenkungen
- Die Register sind Parameter der Pruef-Funktion, Tests uebergeben eigene Listen; `--ohne-ausnahmen` schaltet sie fuer Test-Baeume ab (lessons.md L143)
- Selbsttests pruefen die exakte Befundmenge, nicht nur das Vorkommen (lessons.md L144)
- Nur Python-Standardbibliothek und PyYAML (scripts/lint-skills.py)
- Jobname `lint` bleibt (.github/workflows/lint-skills.yml)
- Regel-Aenderung in `skills/CLAUDE.md`, Skript und Selbsttest im selben Change (skills/CLAUDE.md)
- Der heutige Bestand ist ohne inhaltliche Korrektur gruen: 36 Anker vorhanden, 11 Guard-Bloecke gleich, 3 „In Worktrees"-Bloecke gleich (am 2027-01-01 geprueft)

### Integrationspunkte
- `dtb:project-health` Check 8 uebernimmt die Befunde des Skripts; die Aufzaehlung dort wird ergaenzt (skills/dtb-project-health/SKILL.md)
- Der Bash-Block des Guards steht zusaetzlich in der Vorlage `skills/CLAUDE.md` und ohne Abbruch in `dtb-project-dashboard`; beide werden mitverglichen
- Gekuerzte Skill-Texte erreichen installierte Kopien ueber `dtb:kit-sync`; das Skript wird nicht verteilt (CLAUDE.md)
- Fehlertexte der Leser verweisen auf die „Kopplungs-Hinweise dort"; deshalb nennen die gekuerzten Hinweise den Leser weiter (skills/dtb-pane-start/SKILL.md)

### Erfolgskriterien
- `python scripts/lint-skills.py` meldet auf dem fertigen Stand 0 FEHLER und 0 WARNUNGEN
- Wird einer der 36 Anker im Ziel-Skill umbenannt, meldet der Lint einen FEHLER mit Leser, Ziel und Anker
- Wird ein Zeichen im Guard-Block eines Skills geaendert, meldet der Lint einen FEHLER fuer genau diesen Skill
- `python -m unittest discover -s scripts/tests -p test_lint_skills.py` ist gruen und enthaelt je neuer Regel mindestens einen gruenen und einen roten Fall
- Die gekuerzten Hinweise nennen weiterhin jeden Leser

---

## Abhaengigkeiten

- Keine: 0 aktive Features im Repo, kein weiterer Worktree
- Beruehrung ohne Konflikt: #233 (Zufluss neuer Lint-Checks) und #219 (Skills aufteilen) bauen spaeter auf diesem Register auf bzw. muessen es mitziehen

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-discover`
