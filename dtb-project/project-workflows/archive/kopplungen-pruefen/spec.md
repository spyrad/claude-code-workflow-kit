# Feature: Kopplungen pruefen

**Erstellt:** 2027-01-01
**Ziel:** Eine umbenannte Textstelle, die ein anderer Skill sucht, und ein abweichender Pflicht-Block fallen im Pull Request auf, nicht erst beim Benutzen eines installierten Skills.
**Prioritaet:** Mittel (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Acht Kit-Skills fuehren Regeln anderer Skills per Referenz aus und suchen dafuer 36 feste Textstellen („Anker"); elf Skills tragen denselben Worktree-Guard-Block. Beides wird heute nur durch Hinweistexte zusammengehalten. Der Skill-Lint prueft diese Kopplungen kuenftig bei jedem Pull Request, die Hinweistexte werden entsprechend kuerzer.

---

## Scope / Abgrenzung

### Enthalten
- Register der Anker in `scripts/lint-skills.py` nach dem Muster `EDGE_EXCEPTIONS`: je Eintrag Leser-Skill, Ziel-Skill, Anker-Text, Grund
- Alle 36 Anker, die 8 Leser-Skills heute zur Laufzeit suchen: `feature-discover` 4, `feature-fast` 3, `feature-plan` 5, `idea-rank` 6, `idea-triage` 7, `pane-start` 3, `project-dashboard` 1, `workflow-checkpoint` 7
- Auch die 7 Anker, die keine Ueberschrift sind (Fettzeilen, Tabellenzeilen, die Freigabe-Zeile)
- Pruefung: Der Anker steht im Ziel-Skill am Zeilenanfang
- Verwaiste Eintraege werden gemeldet
- Gleichheits-Pruefung des Worktree-Guard-Blocks (Bash-Block und ⛔-Meldung) gegen die Referenz `skills/dtb-idea/SKILL.md`; in der Meldung darf nur der Skill-Name abweichen
- Dieselbe Pruefung fuer den Block „In Worktrees" in `workflow-next`, `backlog-status` und `workflow-resume`
- Meldung, wenn ein Skill einen Struktur-Check traegt, aber keinen Eintrag im Register hat
- Selbsttests in `scripts/tests/test_lint_skills.py`
- Die 26 Anker-Hinweise an den Ziel-Abschnitten (11 Skills) werden auf einen Verweis auf das Register gekuerzt; Leser-Name und Warnung vor inhaltlichem Umbau bleiben
- `idea-triage` wird in der Tabelle „Skill-Kategorien" als Voll-Guard-Skill nachgetragen

### Nicht enthalten
- Struktur-Checks zur Laufzeit in den Skills: bleiben unveraendert, installierte Skills sehen das Repo nicht
- Inhaltliche Drift: Ob der Text unter einer Ueberschrift noch zur Nutzung passt, prueft das Skript nicht
- Andere gespiegelte Stellen wie die operativen Kopien von `DERIVED_STATE_RULES.md` und der Fremdtext-Block: sie sind angepasst statt wortgleich
- Laufzeit-Pruefung in `feature-fast`, die den Anker nicht am Zeilenanfang sucht (Becken #194): ungesichteter Befund, hier nicht behoben
- Zufluss neuer Funde in den Lint (#233) und Aufteilung grosser Skills (#219)
- Verteilung des Skripts an Zielprojekte

### Geklaerte Anforderungen

**Verhalten**
- Der Lint laeuft wie bisher mit `python scripts/lint-skills.py` und in der Pflicht-Pruefung `lint` jedes Pull Requests
- Ausgabeform bleibt `{FEHLER|WARNUNG} {skill}: {regel} — {detail}`
- Fehlender Anker = FEHLER, der Pull Request wird rot; das Detail nennt Leser, Ziel und Anker
- Jeder Eintrag sagt, wie scharf gesucht wird: ganze Zeile, Zeilenanfang oder Text irgendwo. `idea-triage` und `workflow-checkpoint` Schritt 0 suchen die ganze Zeile
- „Text irgendwo" gilt nur fuer `Spec-Freigabe:` in `feature-plan`, weil der Leser dort ohne Zeilenanfang sucht
- Verwaist = der Leser nennt den Anker nicht mehr oder Leser fehlt: WARNUNG
- Eintrag ohne Grund = FEHLER
- Abweichender Block = FEHLER; das Detail nennt den Skill, die Referenz und die erste abweichende Zeile
- Leser ohne Eintrag wird am Text „Anker fehlt" erkannt, den heute genau die 8 Leser tragen: FEHLER
- Fehlt der Guard-Block in einem der 11 Skills mit Voll-Guard ganz, ist das ebenfalls ein FEHLER (feste Liste im Skript)
- Gekuerzter Hinweis, Beispiel: „Anker von `dtb:idea-rank`, geprueft im Register von `scripts/lint-skills.py`. Inhaltlicher Umbau → 4.5 dort mitziehen."

**Randfaelle**
- Ziel-Skill fehlt → ein FEHLER je Eintrag
- Ziel oder Leser hat kaputtes Frontmatter → nur der vorhandene Frontmatter-FEHLER, keine Folgemeldungen
- Referenz-Block in `dtb-idea` fehlt oder ist unlesbar → ein FEHLER an der Referenz, kein Folgefehler in den uebrigen Skills
- Zeilenenden CRLF und LF gelten als gleich
- Einrueckung zaehlt beim Gleichheits-Vergleich mit
- Anker mehrfach im Ziel → kein Befund, mindestens ein Treffer genuegt
- Anker steht nur noch im Hinweistext, nicht mehr als Zeile → FEHLER
- Leser schreiben Anker als Suchmuster mit Backslash und `^`; der Vergleich fuer „verwaist" ignoriert diese Zeichen

**Einschraenkungen**
- Die Register sind Parameter der Pruef-Funktion, Tests uebergeben eigene Listen; `--ohne-ausnahmen` schaltet sie fuer Test-Baeume ab
- Selbsttests pruefen die exakte Befundmenge, nicht nur das Vorkommen
- Keine neuen Abhaengigkeiten ausser dem vorhandenen PyYAML
- Jobname `lint` bleibt
- Regel-Aenderung in `skills/CLAUDE.md`, Skript und Selbsttest im selben Change
- Der heutige Bestand ist ohne inhaltliche Korrektur gruen: 36 Anker vorhanden, 11 Guard-Bloecke gleich, 3 „In Worktrees"-Bloecke gleich (geprueft 2027-01-01)

**Integrationspunkte**
- `dtb:project-health` Check 8 uebernimmt die Befunde des Skripts; die Aufzaehlung dort wird ergaenzt
- Der Bash-Block des Guards steht zusaetzlich in der Vorlage `skills/CLAUDE.md` und ohne Abbruch in `dtb-project-dashboard`; beide werden mitverglichen
- Gekuerzte Skill-Texte erreichen installierte Kopien ueber `dtb:kit-sync`; das Skript wird nicht verteilt
- Fehlertexte der Leser verweisen auf die „Kopplungs-Hinweise dort"; deshalb nennen die gekuerzten Hinweise den Leser weiter

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Falscher Alarm sperrt fremde Pull Requests | Niedrig (Vorschlag) | Mittel (Vorschlag) | Bestand vor dem Commit gruen; Register ist im selben Pull Request anpassbar |
| Beim Kuerzen geht eine inhaltliche Warnung verloren | Mittel (Vorschlag) | Mittel (Vorschlag) | Leser-Namen vorher/nachher vergleichen, Texte am Abnahme-Gate ansehen |
| Register und Laufzeit-Checks laufen auseinander | Mittel (Vorschlag) | Mittel (Vorschlag) | Warnung fuer verwaiste Eintraege, FEHLER fuer Leser ohne Eintrag |

---

## Dependencies

### Erforderlich vor Start
- [x] Keine: 0 aktive Features, kein weiterer Worktree (Stand 2027-01-01)

### Beruehrung ohne Konflikt
- #233 (Zufluss neuer Lint-Checks) und #219 (Skills aufteilen) bauen spaeter auf diesem Register auf bzw. muessen es mitziehen

### Referenz-Dokumente
- `features/kopplungen-pruefen/discovery.md` - freigegebene Discovery
- `skills/CLAUDE.md` - „Machine check", „Worktree-Guard (kanonische Vorlage)", „Kopplungs-Hinweise"
- `archive/skill-lint/` - Vorgaenger-Feature (#214)

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] `python scripts/lint-skills.py` meldet auf dem fertigen Stand 0 FEHLER und 0 WARNUNGEN
- [ ] Wird einer der 36 Anker im Ziel-Skill umbenannt, meldet der Lint einen FEHLER mit Leser, Ziel und Anker
- [ ] Wird ein Zeichen im Guard-Block eines Skills geaendert, meldet der Lint einen FEHLER fuer genau diesen Skill
- [ ] `python -m unittest discover -s scripts/tests -p test_lint_skills.py` ist gruen und enthaelt je neuer Regel mindestens einen gruenen und einen roten Fall
- [ ] Die gekuerzten Hinweise nennen weiterhin jeden Leser

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-plan`
