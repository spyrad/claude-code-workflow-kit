# Ausgemusterte Skills

> Append-only. Aus dem Kit entfernte Skills mit Grund, Ersatz und Rückweg. Nichts wird hier gelöscht.
> Wiederherstellen: `git checkout {Letzter Stand} -- skills/dtb-{Skill}`, dann die Spalte „Nach dem
> Zurückholen" abarbeiten. Dazu immer: Zeile in `README.md`, Name in `CLAUDE.md` und, wo der Skill dort stand,
> sein Eintrag in `skills/CLAUDE.md` (Stellen: `git show e72b7da`). Auf den Rechnern ist der Skill erst nach Pull Request und `/dtb:kit-sync sync`.
> Entfernte Kopien unter `~/.claude/skills/` meldet `/dtb:kit-sync sync` als „verwaist" und fragt vor dem Löschen.

| Ausgemustert am | Skill | Grund | Ersatz | Letzter Stand | Nach dem Zurückholen |
|-----------------|-------|-------|--------|---------------|----------------------|
| 2027-01-01 | build-check | In keiner Messung gelaufen; startet nur die Test- und Build-Befehle aus der Config, und die sind in fast allen Projekten leer | `dtb:implement` prüft je Phase; vor einem Release die Befehle von Hand | `ae0a7f4` | `build_command` wieder in die Config-Vorlage von `skills/dtb-project-init/SKILL.md` |
| 2027-01-01 | repo-sync | In keiner Messung gelaufen; `git status` je Repo | `dtb:commit-and-push` prüft die Repos vor dem Push selbst | `ae0a7f4` | nichts weiter |
| 2027-01-01 | project-team | In keiner Messung gelaufen; kein anderer Skill liest die erzeugte `TEAM.md` | keiner, `TEAM.md` von Hand | `ae0a7f4` | `dtb:project-team` wieder in `next` von `skills/dtb-project-init/SKILL.md`, sonst Lint-FEHLER `gegenkante` |
| 2027-01-01 | pipeline-graph | Letzter belegter Lauf 2026-09-11; das feste Diagramm veraltet mit jeder Skill-Änderung | Skill-Tabelle in `README.md` | `ae0a7f4` | nichts weiter |
| 2027-01-01 | workflow-status | In keiner Messung gelaufen, obwohl das Modell ihn starten durfte | `dtb:project-dashboard`, im Chat `dtb:workflow-next` | `ae0a7f4` | Spiegel in `DERIVED_STATE_RULES.md` §7.3 und §8; Auslöser „wo steckt was", „Workflow Status" aus `dtb:project-dashboard` zurücknehmen |

Geprüft und bewusst behalten wurden fünf weitere Skills, Gründe in `archive/skills-ausmisten/spec.md`.
