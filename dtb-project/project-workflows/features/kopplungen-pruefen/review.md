# Review-Snapshot: kopplungen-pruefen
Scope: `scripts/lint-skills.py`, `scripts/tests/test_lint_skills.py`, `CLAUDE.md`, `skills/CLAUDE.md`, 12 `SKILL.md`, Change-Ordner (20 Dateien aus 2 Commits) · Geprueft bis: `28beed1` · Datum: 2027-01-01
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | PASS |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | PASS |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/tests/test_lint_skills.py:626 — Die drei Tests am echten Bestand werden bei jedem Befund uebersprungen, auch bei einer reinen WARNUNG. Der Lint endet dann mit Exit 0, die CI bleibt gruen, und der Nachweis fuer beide Register laeuft in keinem Pull Request mehr.
Fix: Nur bei `report.errors` ueberspringen; die drei Tests vergleichen nur die FEHLER-Zeilen.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Mittel]
scripts/lint-skills.py:459 — `names_anchor` prueft den Anker nur als Praefix. Sucht ein Leser inzwischen `## Ablauf der Seite`, gilt `## Ablauf` weiter als genannt: 0 Befunde, zur Laufzeit scheitert der Struktur-Check (nachgestellt).
Fix: Den schliessenden Backtick mitpruefen, dazu ein Test „Leser sucht laengeren Anker → Warnung". Alle 36 Eintraege erfuellen die strengere Form (nachgezaehlt).
Decision: FIXED

### F3 — Architecture — [S:Mittel × I:Niedrig]
scripts/lint-skills.py:571 — `Report._add` ersetzt den Gedankenstrich auch in den zitierten Blockzeilen. Besteht die Abweichung genau darin, lautet die Meldung `"- x - y" statt "- x - y"` (nachgestellt).
Fix: In `first_difference` den Gedankenstrich in beiden Zitaten sichtbar als `\u2014` ausgeben, dazu ein Test.
Decision: FIXED

### F4 — Plan Adherence — [S:Niedrig × I:Niedrig]
dtb-project/project-workflows/features/kopplungen-pruefen/spec.md — Unter „Enthalten" steht „25 Anker-Hinweise an den Ziel-Abschnitten (10 Skills)", Plan und Umsetzung haben 26 in 11.
Fix: In der Spec auf 26 in 11 Skills aendern.
Decision: FIXED

### F5 — Pattern Consistency — [S:Niedrig × I:Niedrig]
scripts/lint-skills.py:554 — Eine unbekannte Schaerfe ergibt den klaren FEHLER `anker-schaerfe`, eine unbekannte Block-Art dagegen `block-referenz` am unschuldigen Referenz-Skill.
Fix: Tupel der drei Arten wie `SHARPNESS`; bei unbekanntem Wert FEHLER `block-art` an `lint-skills`, dazu ein Test.
Decision: FIXED

### F6 — Architecture — [S:Niedrig × I:Niedrig]
scripts/lint-skills.py:489 — Der Zweig `if skill == AUTHOR_GUIDE: continue` ist ueber `lint()` unerreichbar, weil der Guide erst nach `check_anchors` ins Woerterbuch kommt. Die Korrektheit haengt doppelt an Reihenfolge und Ausnahme. Kam in Phase 2 ungeplant dazu (im Commit offengelegt).
Fix: `check_blocks` bekommt ein eigenes Woerterbuch mit dem Guide; Zweig und zugehoeriger Test entfallen, `RealTreeTests` reicht den Guide nur an `check_blocks`. Ein Test ueber `lint()` mit „Anker fehlt" in `skills/CLAUDE.md` ersetzt den gestrichenen.
Decision: FIXED

### F7 — Safety & Quality — [S:Niedrig × I:Niedrig]
scripts/lint-skills.py:567 — Der Platzhalter `dtb:{skill}` kann selbst im Skill stehen. Ein Guard mit nicht ausgefuelltem `⛔ dtb:{skill} …` gilt deshalb als gleich.
Fix: Platzhalter `dtb:<eigener Name>`, dazu ein Test.
Decision: FIXED

### F8 — Pattern Consistency — [S:Niedrig × I:Niedrig]
.github/workflows/lint-skills.yml:3 — Der Kopfkommentar nennt nur die Frontmatter-Regeln, der Lint prueft jetzt auch Kopplungen.
Fix: Im Kommentar „und die Kopplungen zwischen Skills" ergaenzen; die Schritte des Workflows bleiben unveraendert (Plan, plan-review Nr. 7).
Decision: FIXED

### F9 — Pattern Consistency — [S:Niedrig × I:Niedrig]
scripts/lint-skills.py:67 — „Schaerfe wie beim Leser" stimmt fuer `feature-fast` nicht: Der Leser sucht ohne Zeilenanfang, das Register bewusst mit `anfang`. Dieselbe Aussage steht in `skills/CLAUDE.md`.
Fix: An beiden Stellen ergaenzen: `feature-fast` sucht lockerer, das Register dort bewusst strenger.
Decision: FIXED

### F10 — Safety & Quality — [S:Niedrig × I:Niedrig]
scripts/tests/test_lint_skills.py — Der Mutationstest der Anker vergleicht nur die Anzahl der FEHLER am Ziel, nicht Leser und Anker. Der Plan verlangt „genau die Eintraege mit diesem Ziel und Anker".
Fix: Die erwarteten Befunde samt Leser und Anker aus `ANCHORS` bilden und vergleichen.
Decision: FIXED
