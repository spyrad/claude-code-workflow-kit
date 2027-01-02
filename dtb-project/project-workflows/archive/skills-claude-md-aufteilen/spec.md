# Feature: Autoren-Anleitung der Skills aufteilen

**Erstellt:** 2027-01-02
**Ziel:** Wer an den Skills arbeitet, lädt nur noch die Regeln, die er gerade braucht, statt jedes Mal die ganze Autoren-Anleitung.
**Prioritaet:** Mittel (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

`skills/CLAUDE.md` hat 91.325 B und lädt in jede Sitzung, die unter `skills/` arbeitet. Die Datei wird ein kurzer Einstieg von höchstens 10.240 B; die langen Abschnitte ziehen wörtlich auf elf Themenseiten unter `skills/docs/` um. Der Lint verhindert, dass der Einstieg wieder wächst: Seit dem 2026-12-01 stieg die Größe unbemerkt von rund 53 auf 91 KB.

---

## Scope / Abgrenzung

### Enthalten
- `skills/CLAUDE.md` wird ein kurzer Einstieg: je Abschnitt ein Satz Regel, ein Satz Grund, ein Link
- Je Abschnitt steht zusätzlich die Bedingung, wann die Seite zu lesen ist, z. B. „bevor du eine Frage an den Menschen einbaust oder änderst"
- Die langen Abschnitte werden eigene Seiten unter `skills/docs/`
- Elf Seiten: Frontmatter, Eligibility-Gates, Duplikat-Schutz, Rückfragen-Defaults, Frage-Stellen-Tabelle, Zwei-Becken-Regel, Autonomie-Regel, Parallele Sessions, Fremdtext, Skill aufteilen, Mechanik-Regeln
- Der Abschnitt „Rueckfragen-Defaults" wird zwei Seiten, weil er allein rund 36 KB hat: Formen mit Zuordnung (rund 18 KB) und die Tabelle der Frage-Stellen (rund 18 KB)
- Die drei kurzen Abschnitte Namensregeln, Verteilung und Sprache bleiben ganz im Einstieg, zusammen rund 2,4 KB
- Der Text zieht wörtlich um; angepasst werden nur Bezüge wie „oben" oder „Tabelle unten", die nach dem Umzug auf eine andere Seite zeigen
- Für jede Zeile der alten Datei ist belegt, wo sie jetzt steht; eine gestrichene Aussage nennt Fundort oder Grund
- Der Lint meldet einen FEHLER, wenn `skills/CLAUDE.md` größer als 10.240 B ist, wenn ein Link auf eine Seite ins Leere führt, wenn eine Seite nicht verlinkt ist, wenn ein Link die falsche Form hat oder wenn es Seiten ohne den Einstieg gibt (die letzten beiden ergänzt im plan-review 2027-01-02)
- `dtb:lesson-curate` liest neben `skills/CLAUDE.md` auch die Seiten, sonst gilt eine schon gehobene Lektion fälschlich als offen
- Der Hinweis, wohin eine dauerhafte Regel gehört, nennt in `dtb:lesson-curate` und `dtb:lesson` für das Kit eine Seite unter `skills/docs/` statt des Einstiegs (`dtb:lesson` ergänzt im plan-review 2027-01-02)

### Nicht enthalten
- Kürzen oder Umschreiben der Seiten, z. B. der Vorgeschichte in den Tabellen „Frueher/Jetzt"
- Check 6 in `dtb:project-health`: Er misst weiter nur die Root-`CLAUDE.md`, den Schutz übernimmt der Lint
- Root-`CLAUDE.md` (Becken #250) und `agents/CLAUDE.md`, 2.786 B
- Heben von Lektionen in feste Regeln (Becken #170), laut Idee erst danach zu entscheiden
- Andere Verweise in den übrigen Skills: Sie nennen Datei und Abschnittstitel, beides bleibt gültig (Ausnahme: der Hinweis in `dtb:lesson`, siehe „Enthalten")
- Drei Skills (`feature-discover`, `feature-plan`, `feature-fast`) verweisen zur Laufzeit auf die Guard-Prüfung in `skills/CLAUDE.md`, die es in Zielprojekten nicht gibt; der Mangel besteht schon heute und geht als Fund in den Hand-off

### Geklaerte Anforderungen

**Verhalten**
- Wer unter `skills/` arbeitet, bekommt den Einstieg automatisch und liest nur die Seite, die zur Änderung passt
- Die Links sind normale Markdown-Links, keine `@`-Einbindung, sonst lädt Claude Code die Seiten wieder mit
- Die Titel der Abschnitte bleiben im Einstieg wörtlich stehen, weil rund 45 Stellen in den Skills sie nennen
- Die Untertitel „Worktree-Guard (kanonische Vorlage)", „Skill-Kategorien" und „Drei Klassen je Frage-Stelle" nennt der Einstieg beim Link, weil andere Dateien direkt auf sie verweisen
- Der Einstieg sagt, dass neue Regeln auf eine Seite gehören und hier nur Regel, Grund und Link bekommen
- Die Seiten heißen in Kleinbuchstaben mit Bindestrich, z. B. `parallele-sessions.md`
- Die Seiten werden nicht auf die Rechner verteilt: Das Verteil-Muster `skills/dtb-*/*.md` trifft sie nicht

**Randfälle**
- Eine Seite wird nicht gelesen, obwohl sie gilt → die Kernregel steht trotzdem im Einstieg; die Bedingung beim Link wird mit Testläufen geprüft
- Der Einstieg wächst über die Grenze → der Lint wird rot, der Pull Request lässt sich nicht übernehmen
- Windows-Zeilenenden → die Messung zählt ohne sie; die lokale Datei hat 92.323 B, im Git sind es 91.325 B
- Eine Seite hat keine Größengrenze, sie wird nur bei Bedarf gelesen
- Die Guard-Vorlage fehlt an ihrem neuen Ort oder weicht ab → der Lint meldet es wie heute
- `skills/CLAUDE.md` ändert sich auf `master`, während dieser Change läuft → vor der Übernahme abgleichen und den Nachtrag auf die passende Seite setzen
- Treffer-Zählungen der Anleitung über `skills/` ändern sich durch den Umzug nicht, weil die Seiten ebenfalls unter `skills/` liegen; der Einstieg wiederholt die gezählten Wortlaute nicht
- Handinstallation mit `cp -r skills/*` nimmt den Ordner `docs` mit; er stört nicht, weil er keine `SKILL.md` hat, wie heute `CLAUDE.md`

**Einschränkungen**
- Das Kit kommt nur per Pull Request mit grünem `lint` auf `master`
- Größe wird in Bytes gemessen, nicht in Zeilen
- Wer eine Regel des Lints ändert, zieht Selbsttest und Anleitung im selben Change mit
- Der Selbsttest liest die Anleitung mit und gehört deshalb in jede Prüfung dieses Umbaus
- Die Root-`CLAUDE.md` hat nur noch 59 B Luft bis zur Warngrenze, sie bekommt keinen neuen Text
- Erst wörtlich verschieben, Kürzungen nur in einem eigenen Schritt

**Integrationspunkte**
- Der Lint liest die Guard-Vorlage aus der Anleitung und vergleicht sie mit den Skills
- `dtb:lesson-curate` ist der einzige Skill, der die Anleitung inhaltlich durchsucht; geändert werden außerdem `dtb:lesson` (Hinweis zum Heben) und `dtb:project-health` (Check 8 zählt die Lint-Regeln auf). Danach braucht jeder Rechner ein `/dtb:kit-sync sync`
- Unverändert bleiben alle Verweise der übrigen Skills, außer dem Hinweis in `dtb:lesson`, sowie `DERIVED_STATE_RULES.md`

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Claude ändert einen Skill, ohne die passende Seite zu öffnen, und verletzt eine Regel, die heute immer geladen ist | Mittel (Vorschlag) | Hoch (Vorschlag) | Kernregel und Lese-Bedingung stehen im Einstieg; neun Testläufe in frischen Sitzungen |
| Beim Umzug geht eine Aussage verloren | Niedrig (Vorschlag) | Hoch (Vorschlag) | Wörtlicher Umzug, Zeilen-Vergleich alt gegen neu, jede Abweichung begründet |
| Ein Bezug wie „oben" zeigt nach dem Umzug ins Leere | Mittel (Vorschlag) | Niedrig (Vorschlag) | Alle Bezüge durchsehen und mit dem Namen der Zielseite versehen |
| `skills/CLAUDE.md` ändert sich gleichzeitig auf `master` | Niedrig (Vorschlag) | Mittel (Vorschlag) | Abgleich vor der Übernahme, Nachtrag auf die passende Seite |

---

## Dependencies

### Erforderlich vor Start
- [x] #216 (Root-CLAUDE.md) und #219 (große Skills aufteilen) sind erledigt
- [x] Keine aktiven Features und keine weiteren Worktrees

### Danach
- Becken #170 und #268 wollen die Anleitung ergänzen und sollten erst nach diesem Change laufen

### Referenz-Dokumente
- `dtb-project/project-workflows/features/skills-claude-md-aufteilen/discovery.md` - freigegebene Discovery
- `skills/CLAUDE.md` - die Autoren-Anleitung, Gegenstand des Umbaus
- `scripts/lint-skills.py` - Lint mit der Guard-Vorlage
- `dtb-project/project-workflows/archive/claude-md-ohne-codebase-karte/` - Vorgehen aus #216 für die Root-CLAUDE.md

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] `skills/CLAUDE.md` hat höchstens 10.240 B statt 91.325 B
- [ ] Ein Zeilen-Vergleich alt gegen neu zeigt keine verlorene Aussage; jede Abweichung ist begründet aufgelistet
- [ ] Jeder Abschnittstitel, den ein Skill, die Root-`CLAUDE.md` oder `DERIVED_STATE_RULES.md` nennt, ist im Einstieg zu finden
- [ ] `python scripts/lint-skills.py` meldet 0 FEHLER und 0 WARNUNGEN, `python -m unittest discover -s scripts/tests` ist grün
- [ ] Je ein Selbsttest wird rot bei: Einstieg zu groß, Link ohne Seite, Seite ohne Link
- [ ] Drei typische Aufgaben (neue Rückfrage einbauen, Überschrift mit Anker umbenennen, neuen Erfassungs-Skill anlegen) in je drei frischen Sitzungen: Claude öffnet in allen neun Läufen die passende Seite, bevor es ändert

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-plan`
