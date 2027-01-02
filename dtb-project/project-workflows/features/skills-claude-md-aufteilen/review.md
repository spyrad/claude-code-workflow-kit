# Review-Snapshot: skills-claude-md-aufteilen
Scope: `skills/CLAUDE.md`, elf Seiten unter `skills/docs/`, drei Skills, Lint samt Selbsttest, Change-Ordner (25 Dateien aus 3 Commits) · Geprueft bis: `3f527b0` · Datum: 2027-01-02
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

Hinweis zu den Fixes: F1 bis F7 ändern den Text, den die neun Testläufe geprüft haben (Hash `13590b224270`).
Die Fixes sind angewendet, danach lief einmal gemeinsam Runde 2 der Testläufe: 9 von 9 bestanden, Hash `aad22ef3ec4f`
(`probelauf.md`, 3,08 $ über das Abo). Das Kriterium „Geprüfter Stand ist der Endstand" ist damit wieder erfüllt.

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Hoch]
skills/CLAUDE.md:4 — Alle Lese-Bedingungen gelten nur fürs Anlegen und Ändern. Wer einen Skill plant oder ein Review macht, hatte die Regeln früher automatisch im Kontext und hat jetzt keinen Anlass, eine Seite zu öffnen. `dtb:impl-review` gleicht das nicht aus: Es lädt nur `project-rules/`, und dort liegen im Kit keine Coding-Regeln.
Fix: Im Kopfsatz „bevor du einen Skill anlegst oder änderst" ersetzen durch „bevor du einen Skill planst, anlegst, änderst oder im Review prüfst".
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Mittel]
skills/CLAUDE.md:14 — Die Pflicht, für einen neuen Struktur-Check je Anker einen Eintrag in `ANCHORS` anzulegen (`skills/docs/frontmatter.md:57`), löst keine Lese-Bedingung aus. Der Lint bemerkt einen zusätzlichen Anker in einem schon eingetragenen Skill nicht, eine spätere Umbenennung bricht dann still.
Fix: Die Lese-Bedingung zu `frontmatter.md` ergänzen um „einen Struktur-Check auf einen anderen Skill einbaust oder änderst".
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Mittel]
skills/CLAUDE.md:104 — Die Lese-Bedingung zu `mechanik-regeln.md` lässt Format-Änderungen, Datei-Erzeugung und Vergleiche aus. Beispiel: Eine neue Spalte in `INBOX.md` löst nichts aus, die Eval-Fälle bleiben auf dem alten Format.
Fix: Ergänzen um „ein Datei- oder Tabellenformat änderst, eine Datei-Erzeugung anfasst oder mehrere Stände vergleichst".
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Mittel]
skills/CLAUDE.md:56 — „nur im eigenen Worktree" gibt die Seite zu weit wieder: Die Grenze gilt nur für Worker (`skills/docs/autonomie-regel.md:5`). `dtb:implement` läuft auch im Haupt-Checkout, die Lese-Bedingung nennt es aber ausdrücklich.
Fix: „Autonom gearbeitet wird nur zwischen ausdrücklicher Freigabe und Abnahme; Worker schreiben dabei nur in ihrem eigenen Worktree."
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/lint-skills.py:410 — Eine `@docs/name.md`-Einbindung im Einstieg lädt die ganze Seite wieder bei jeder Arbeit mit. Der Lint misst nur die Dateigröße und meldet das nicht; geprüft hat es nur das Einmal-Skript `vergleich.py`.
Fix: Sechste Regel `einstieg-import` als FEHLER bei `@….md` außerhalb von Code und Backticks im Einstieg, dazu ein Selbsttest und je ein Halbsatz in `skills/docs/frontmatter.md`, im Kopf des Lints und in Check 8 von `dtb:project-health`.
Decision: FIXED

### F6 — Architecture — [S:Mittel × I:Niedrig]
skills/docs/frontmatter.md:57 — Alle elf Verweise von Seite zu Seite stehen in Backticks. Der Lint sieht Backticks nicht: Wird eine Seite umbenannt, zeigen sie ins Leere, und der Lint bleibt grün.
Fix: Die elf Verweise als `[name.md](name.md)` schreiben und die `NEU:`-Zeilen in `abweichungen.md` mitziehen.
Decision: FIXED

### F7 — Plan Adherence — [S:Niedrig × I:Mittel]
skills/CLAUDE.md:77 und :51 — Zwei Lese-Bedingungen passen nicht zur geplanten Form: Bei `fremdtext.md` steht „bevor ein Skill … liest" statt „bevor du …", bei `zwei-becken-regel.md` nur „änderst", obwohl die Seite auch für neue Skills gilt.
Fix: An beiden Stellen „bevor du einen Skill anlegst oder änderst, der …".
Decision: FIXED

### F8 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-feature-plan/SKILL.md:244 — Vier Dateien schreiben `skills/CLAUDE.md` noch Inhalte zu, die jetzt auf Seiten stehen: `dtb:feature-plan` (Zitat der Schrittnummern), `dtb:meeting-dump` (Zeile 43, Hard-Gate-Tabelle), `scripts/evals/README.md` (Zeile 69, feste Meldezeile) und die Root-`CLAUDE.md` (Zeilen 26 und 140).
Fix: An den fünf Stellen die Seite nennen; die Root-`CLAUDE.md` darf dabei nicht wachsen. `dtb-workflow-checkpoint/worktree.md` bleibt unverändert, weil der Einstieg das „Orchestrator-Muster" weiter nennt.
Decision: FIXED

### F9 — Architecture — [S:Niedrig × I:Niedrig]
scripts/lint-skills.py:184, :381 und :414 — `AUTHOR_GUIDE` meint nur noch die Seite mit der Guard-Vorlage, der Kommentar in Zeile 381 stimmt nicht mehr, und `check_guide` liest den Ordner selbst ein statt über `read_parts`. Ein Ordner namens `x.md` unter `skills/docs/` ließe den Lint deshalb abstürzen.
Fix: In `GUARD_TEMPLATE_PAGE` umbenennen (Lint und Selbsttest), den Kommentar anpassen und `read_parts` verwenden.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Niedrig]
probelauf.md — Zwei Angaben fehlen im Protokoll: die Gegenprobe zu `vergleich.py` (Schritt 1.1, belegt nur in der Übergabe-Notiz) und der Hinweis, dass „Lauf-Fehler" als vierter Grund für „nicht gewertet" über den Plan hinausgeht.
Fix: Beides mit je einem Satz nachtragen, die Gegenprobe mit ihrer Herkunft.
Decision: FIXED
