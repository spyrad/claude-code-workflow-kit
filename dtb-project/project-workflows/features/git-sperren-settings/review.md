# Review-Snapshot: git-sperren-settings
Scope: 13 Dateien aus 2 Commits (settings.json, kit-sync mit git-sperren.py, commit-and-push, implement, workflow-checkpoint, project-init, Doku, Selbsttest, Probe) · Geprueft bis: `cf556ec` · Datum: 2026-12-23
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | FAIL |
| Rules | uebersprungen |

## Findings
### F1 — Pattern Consistency — [S:Hoch × I:Mittel]
skills/dtb-commit-and-push/SKILL.md:180-184 — Der Ausweg nennt `git commit -F` ohne `-C {root}`; bei mehreren Repos kann der Commit im falschen Repo landen (Regel „Multi-Root: git -C in jeder Variante").
Fix: dort `git -C {root} commit -F`, in skills/dtb-implement/SKILL.md:238-242 `git commit -F` mit Zusatz „bei Multi-Repo mit `-C {repo.path}`"
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:920-922 — Die Regel „Message ohne ‚push' und Git-Schalter" steht erst in Schritt 5b; die Mitnehmen-Message ist da schon gezeigt und bestaetigt (Zeile 706).
Fix: Regel fuer die Mitnehmen-Message an Zeile 706 ziehen, in 5b nur die fuers Kurzthema lassen
Decision: FIXED

### F3 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-kit-sync/git-sperren.py:80-83 und skills/dtb-kit-sync/SKILL.md:346-358 — Das Programm kennt die fehlenden Regeln, meldet aber nur die Anzahl; bei „1 von 35 fehlen" muss der Mensch selbst suchen.
Fix: fehlende Regeln einzeln ausgeben und im Report als Einfuegeliste zeigen; Anzeige-Befehl und localpath entfallen (geht ueber Plan-Schritt 2.1 hinaus)
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-kit-sync/SKILL.md:352-354 — Die Folge des globalen Eintrags nennt nur die Sperren, nicht dass jeder direkte `git push` ueberall nachfragt.
Fix: ergaenzen, samt „in unbeaufsichtigten Laeufen (claude -p, dontAsk) wird er abgelehnt"
Decision: FIXED

### F5 — Safety & Quality — [S:Niedrig × I:Mittel]
skills/dtb-project-init/SKILL.md:400-406 — Die Lueckenliste wirkt abschliessend, ist es aber nicht (andere globale Optionen, abgekuerzte Schalter wie `--amen`, Fehltreffer `git -C … stash push`).
Fix: „u. a." davor und die drei Faelle ergaenzen
Decision: FIXED

### F6 — Architecture — [S:Niedrig × I:Mittel]
scripts/tests/test_git_sperren.py:84 — Kein Test sichert, dass jede Bash-Sperre im Seed ein PowerShell-Gegenstueck hat.
Fix: Vergleich beider Reihen als Testfall aufnehmen
Decision: FIXED

### F7 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-kit-sync/SKILL.md:234 — „Der Block laeuft immer" stimmt nicht: ohne Lock oder Quelle endet check vorher.
Fix: „in jedem Lauf, der Schritt 6 erreicht"
Decision: FIXED

### F8 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-kit-sync/SKILL.md:220 — „Schlusszeile wie bisher" beim Zustand AKTUELL gilt nur noch, wenn auch die Git-Sperren vollstaendig sind.
Fix: „Schlusszeile laut Report-Format"
Decision: FIXED

### F9 — Plan Adherence — [S:Niedrig × I:Niedrig]
dtb-project/project-workflows/features/git-sperren-settings/probe/ergebnis.md:39-51 — Bei den 10 Rueckfragen steht die Git-Ausgabe nach dem Ja, nicht der im Plan verlangte Wortlaut der Rueckfrage.
Fix: einen Satz ergaenzen, der das als Abweichung benennt
Decision: FIXED
