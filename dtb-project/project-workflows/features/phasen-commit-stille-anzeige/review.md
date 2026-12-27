# Review-Snapshot: phasen-commit-stille-anzeige
Scope: 7 Skill-/Doku-Dateien (`skills/dtb-implement/SKILL.md` als Hauptgegenstand) + 4 Change-Artefakte · Geprueft bis: `56da538` · Datum: 2026-12-27
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | WARNING |
| Safety & Quality | FAIL |
| Architecture | FAIL |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
`skills/dtb-implement/SKILL.md`:315, 377 — Inhaltsvergleich per `hash-object` gegen `ls-tree HEAD` meldet falsche Abweichungen bei Dateien, die mit CRLF im Repo liegen (nachgemessen mit `core.autocrlf=true`, ohne Hook). Ein geaendertes Submodul laesst `hash-object` abbrechen.
Fix: `hash-object --no-filters` am Gate festhalten, nach dem Commit erneut berechnen und vergleichen, dazu `git diff --quiet HEAD -- {Set}`; Submodule ausnehmen.
Decision: FIXED

### F2 — Architecture — [S:Hoch × I:Mittel]
`skills/dtb-implement/SKILL.md`:277, 380, 124 — „Abbrechen" am Gate nach einer Abweichung meldet „ohne Phasen-Commit", obwohl der Commit existiert; beim Wiedereinstieg ist das Set leer und die Zeilen bleiben dauerhaft SHA-los.
Fix: eigene Zeile `⚠ Commit {SHA} nicht bestaetigt — Wiedereinstieg: …`; Wiedereinstieg mit leerem Set sucht den letzten Commit mit den geflippten Zeilen der Phase und stellt das Abweichungs-Gate erneut.
Decision: FIXED

### F3 — Safety & Quality — [S:Hoch × I:Mittel]
`skills/dtb-implement/SKILL.md`:429 — Ein Schritt mit Dateien in zwei Repos bekommt nach einem Teilfehler eine SHA; der offene Root ist ueber den Wiedereinstieg nicht mehr erreichbar.
Fix: SHA nur in Zeilen eintragen, deren Roots alle committet sind.
Decision: FIXED

### F4 — Safety & Quality — [S:Hoch × I:Niedrig]
`skills/dtb-implement/SKILL.md`:286, 321, 339 — `git rm --cached` wird durch den Commit per Pfadangabe still rueckgaengig gemacht (nachgemessen), ohne Ausweg ueber „Korrekturen".
Fix: Status `D` bei noch vorhandener Datei erkennen, aus dem Set nehmen und im Gate mit ⚠ zum getrennten Commit zeigen.
Decision: FIXED

### F5 — Scope Discipline — [S:Mittel × I:Mittel]
`skills/dtb-implement/SKILL.md`:124 — „Offenes Ritual geht vor" kann eine alte SHA-lose Phase oeffnen und den Code einer spaeteren Phase darunter committen.
Fix: ohne `phase N` nur die letzte Phase mit geflippten Zeilen beruecksichtigen, und nur wenn in keiner spaeteren Phase etwas geflippt ist.
Decision: FIXED

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
`skills/dtb-implement/SKILL.md`:312 — `bestaetigt: {Pfad}` beim einzigen Pfad im Set fuehrt zu einem Aufruf ohne `--pfad`; das Programm prueft dann den ganzen Root und sperrt erneut (nachgemessen).
Fix: immer das volle Set pruefen, bestaetigte Pfade erst beim Auswerten der Fundstellen abziehen.
Decision: FIXED

### F7 — Pattern Consistency — [S:Mittel × I:Mittel]
`skills/dtb-implement/SKILL.md`:304, 321, 339 — `{root}` nur im Pruefaufruf gequotet, sonst nicht; Apostroph im Pfad nicht geregelt.
Fix: eine Quoting-Regel in Punkt 3, alle Vorlagen auf `git -C '{root}'`.
Decision: FIXED

### F8 — Plan Adherence — [S:Mittel × I:Niedrig]
`skills/CLAUDE.md`:324, 461 · `skills/dtb-commit-and-push/git-pruefung.py`:1077 — Bedienregel und F22 kennen den zweiten Knopf nach einer Abweichung nicht; Kommentar „Vertrag mit allen drei Skills".
Fix: Ausnahme in Bedienregel und F22 nennen, Kommentar auf „vier".
Decision: FIXED

### F9 — Plan Adherence — [S:Niedrig × I:Mittel]
`probe-protokoll.md` — `bestaetigt:` nie erprobt und nicht als Luecke genannt; Gate-Block von Lauf 3 fehlt; Erwartungen in Lauf 1 und 3 ohne Aussage; zweiter Knopf in Lauf 6 nicht eingeordnet; Gegenlesen des Kanons nicht vermerkt.
Fix: Protokoll ergaenzen.
Decision: FIXED

### F10 — Architecture — [S:Niedrig × I:Mittel]
`skills/dtb-implement/SKILL.md`:219, 281, 329 — Ausfuehrungsreihenfolge des Rituals weicht von der Nummerierung ab und steht nur verteilt im Text.
Fix: Reihenfolge-Zeile unter der Ueberschrift von Schritt 4.
Decision: FIXED
