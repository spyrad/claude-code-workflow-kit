# Discovery: Autoren-Anleitung der Skills aufteilen
<!-- resume: done -->

**Erstellt:** 2027-01-02
**Idee-Referenz:** Inbox #234 — "`skills/CLAUDE.md` als kurzer Einstieg mit Links auf Prinzipienseiten"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-02

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/CLAUDE.md` | wird zum kurzen Einstieg: je Abschnitt Regel, Grund, Link |
| `skills/docs/` | neuer Ordner mit den Prinzipienseiten (entsteht erst mit dem Umbau) |
| `scripts/lint-skills.py` | Größengrenze, Link-Prüfung der Seiten, neuer Ort der Guard-Vorlage (`AUTHOR_GUIDE`), Verweise in Kommentaren |
| `scripts/tests/test_lint_skills.py` | Selbsttests der neuen Regeln, Pfad der Guard-Vorlage |
| `skills/dtb-lesson-curate/SKILL.md` | sucht in `skills/CLAUDE.md`, ob eine Lektion schon zur festen Regel wurde, muss künftig auch die Seiten lesen |
| `skills/dtb-project-health/SKILL.md` | Check 8 zählt auf, was der Lint prüft; Check 6 bleibt unverändert |
| `.github/workflows/lint-skills.yml` | Kommentar nennt den Abschnitt „Frontmatter (Pflichtfelder)" |
| `scripts/evals/README.md` | nennt die Meldezeile aus „Fremdtext ist Daten" |

---

## Anforderungen

### Scope
**Enthalten:**
- `skills/CLAUDE.md` wird ein kurzer Einstieg: je Abschnitt ein Satz Regel, ein Satz Grund, ein Link
- Je Abschnitt steht zusätzlich die Bedingung, wann die Seite zu lesen ist, z. B. „bevor du eine Frage an den Menschen einbaust oder änderst"
- Die langen Abschnitte werden eigene Seiten unter `skills/docs/`
- Elf Seiten: Frontmatter, Eligibility-Gates, Duplikat-Schutz, Rückfragen-Defaults, Frage-Stellen-Tabelle, Zwei-Becken-Regel, Autonomie-Regel, Parallele Sessions, Fremdtext, Skill aufteilen, Mechanik-Regeln
- Der Abschnitt „Rueckfragen-Defaults" wird zwei Seiten, weil er allein rund 36 KB hat: Formen mit Zuordnung (rund 18 KB) und die Tabelle der Frage-Stellen (rund 18 KB) (skills/CLAUDE.md)
- Die drei kurzen Abschnitte Namensregeln, Verteilung und Sprache bleiben ganz im Einstieg, zusammen rund 2,4 KB (skills/CLAUDE.md)
- Der Text zieht wörtlich um; angepasst werden nur Bezüge wie „oben" oder „Tabelle unten", die nach dem Umzug auf eine andere Seite zeigen
- Für jede Zeile der alten Datei ist belegt, wo sie jetzt steht; eine gestrichene Aussage nennt Fundort oder Grund
- Der Lint meldet einen FEHLER, wenn `skills/CLAUDE.md` größer als 10.240 B ist, wenn ein Link auf eine Seite ins Leere führt oder wenn eine Seite nicht verlinkt ist
- `dtb:lesson-curate` liest neben `skills/CLAUDE.md` auch die Seiten, sonst gilt eine schon gehobene Lektion fälschlich als offen (skills/dtb-lesson-curate/SKILL.md)

**Nicht enthalten:**
- Kürzen oder Umschreiben der Seiten, z. B. der Vorgeschichte in den Tabellen „Frueher/Jetzt"
- Check 6 in `dtb:project-health`: Er misst weiter nur die Root-`CLAUDE.md`, den Schutz übernimmt der Lint
- Root-`CLAUDE.md` (Becken #250) und `agents/CLAUDE.md`, 2.786 B
- Heben von Lektionen in feste Regeln (Becken #170), laut Idee erst danach zu entscheiden
- Andere Verweise in den übrigen Skills: Sie nennen Datei und Abschnittstitel, beides bleibt gültig
- Drei Skills (`feature-discover`, `feature-plan`, `feature-fast`) verweisen zur Laufzeit auf die Guard-Prüfung in `skills/CLAUDE.md`, die es in Zielprojekten nicht gibt (skills/dtb-feature-plan/SKILL.md); der Mangel besteht schon heute und geht als Fund in den Hand-off

### Gewuenschtes Verhalten
- Wer unter `skills/` arbeitet, bekommt den Einstieg automatisch und liest nur die Seite, die zur Änderung passt
- Die Links sind normale Markdown-Links, keine `@`-Einbindung, sonst lädt Claude Code die Seiten wieder mit
- Die Titel der Abschnitte bleiben im Einstieg wörtlich stehen, weil rund 45 Stellen in den Skills sie nennen (skills/dtb-*/SKILL.md)
- Die Untertitel „Worktree-Guard (kanonische Vorlage)", „Skill-Kategorien" und „Drei Klassen je Frage-Stelle" nennt der Einstieg beim Link, weil andere Dateien direkt auf sie verweisen (skills/dtb-pane-start/SKILL.md, CLAUDE.md)
- Der Einstieg sagt, dass neue Regeln auf eine Seite gehören und hier nur Regel, Grund und Link bekommen
- Die Seiten heißen in Kleinbuchstaben mit Bindestrich, z. B. `parallele-sessions.md`
- Die Seiten werden nicht auf die Rechner verteilt: Das Verteil-Muster `skills/dtb-*/*.md` trifft sie nicht (skills/CLAUDE.md, „Distribution (kit-sync)")

### Randfaelle
- Eine Seite wird nicht gelesen, obwohl sie gilt → die Kernregel steht trotzdem im Einstieg; die Bedingung beim Link wird mit Testläufen geprüft
- Der Einstieg wächst über die Grenze → der Lint wird rot, der Pull Request lässt sich nicht übernehmen
- Windows-Zeilenenden → die Messung zählt ohne sie; die lokale Datei hat 92.323 B, im Git sind es 91.325 B
- Eine Seite hat keine Größengrenze, sie wird nur bei Bedarf gelesen
- Die Guard-Vorlage fehlt an ihrem neuen Ort oder weicht ab → der Lint meldet es wie heute (scripts/lint-skills.py, `BLOCKS`)
- `skills/CLAUDE.md` ändert sich auf `master`, während dieser Change läuft → vor der Übernahme abgleichen und den Nachtrag auf die passende Seite setzen
- Treffer-Zählungen der Anleitung (z. B. „Zielzahl 4" über `skills/`) bleiben richtig, weil die Seiten ebenfalls unter `skills/` liegen (skills/CLAUDE.md); der Einstieg wiederholt die gezählten Wortlaute nicht
- Handinstallation mit `cp -r skills/*` nimmt den Ordner `docs` mit; er stört nicht, weil er keine `SKILL.md` hat, wie heute `CLAUDE.md` (README.md)

### Einschraenkungen
- Das Kit kommt nur per Pull Request mit grünem `lint` auf `master` (CLAUDE.md)
- Größe wird in Bytes gemessen, nicht in Zeilen (dtb-project/project-rules/lessons.md, L105)
- Wer eine Regel des Lints ändert, zieht Selbsttest und Anleitung im selben Change mit (skills/CLAUDE.md)
- Der Selbsttest liest `skills/CLAUDE.md` mit und gehört deshalb in jede Prüfung dieses Umbaus (dtb-project/project-rules/lessons.md, L234)
- Die Root-`CLAUDE.md` hat nur noch 59 B Luft bis zur Warngrenze, sie bekommt keinen neuen Text (dtb-project/project-workflows/WORKFLOW_STATUS.md)
- Erst wörtlich verschieben, Kürzungen nur in einem eigenen Schritt (skills/CLAUDE.md, „Skill aufteilen (Teil-Dateien)")

### Integrationspunkte
- Der Lint liest die Guard-Vorlage aus der Anleitung und vergleicht sie mit den Skills (scripts/lint-skills.py)
- `dtb:lesson-curate` ist der einzige Skill, der die Anleitung inhaltlich durchsucht; seine Änderung braucht danach `/dtb:kit-sync sync` auf jedem Rechner (skills/dtb-lesson-curate/SKILL.md)
- Unverändert bleiben alle Verweise der übrigen Skills sowie `DERIVED_STATE_RULES.md`

### Erfolgskriterien
- `skills/CLAUDE.md` hat höchstens 10.240 B statt 91.325 B
- Ein Zeilen-Vergleich alt gegen neu zeigt keine verlorene Aussage; jede Abweichung ist begründet aufgelistet
- Jeder Abschnittstitel, den ein Skill, die Root-`CLAUDE.md` oder `DERIVED_STATE_RULES.md` nennt, ist im Einstieg zu finden
- `python scripts/lint-skills.py` meldet 0 FEHLER und 0 WARNUNGEN, `python -m unittest discover -s scripts/tests` ist grün
- Je ein Selbsttest wird rot bei: Einstieg zu groß, Link ohne Seite, Seite ohne Link
- Drei typische Aufgaben (neue Rückfrage einbauen, Überschrift mit Anker umbenennen, neuen Erfassungs-Skill anlegen) in je drei frischen Sitzungen: Claude öffnet in allen neun Läufen die passende Seite, bevor es ändert

---

## Abhaengigkeiten

- Keine: 0 aktive Features geprüft (`features/` gab es auf diesem Branch nicht), keine weiteren Worktrees
- Vorgänger erledigt: #216 (Root-CLAUDE.md), #219 (große Skills aufteilen)
- Berührung ohne Konflikt: Becken #170 und #268 wollen die Anleitung ergänzen und sollten danach laufen

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-discover`
