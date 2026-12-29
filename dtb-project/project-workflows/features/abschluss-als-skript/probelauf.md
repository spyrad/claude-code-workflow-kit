# Probelauf: Abschluss als Skript

Belege und Protokolle zu `plan.md`. Keine Benutzerpfade, keine Rechnernamen (L109).

## Werkzeug-Belege

Aufgenommen 2026-12-29 unter Windows 11 mit Python 3.11.6 und git 2.47.0, alle Aufrufe aus Python per
`subprocess` ohne Shell.

**`hc ls --all`**
- Exit 0, 0,05 s, nichts auf stderr. Echte `.exe`, keine Batch-Hülle.
- JSON-Objekt mit `terminals[]`. In allen 16 Einträgen: `address`, `agent`, `cwd`, `state`, `turn`, `where`.
- Nur teilweise vorhanden: `status` (5 von 16), `name` und `parent` (1 von 16), `exit_code` und `reason`
  (nur beendete Einträge).
- `name` und `parent` trägt nur ein Terminal, das per `hc run --name` aus einem anderen Terminal
  gestartet wurde. `parent` ist die Adresse des Starters als Text.
- Gesehene Paare aus `state` und `status`: `live` ohne `status` (9), `live`/`working` (2), `live`/`done` (2),
  `live`/`idle` (1), `finished` ohne `status` (2). `blocked` und `error` kamen nicht vor, sie stehen so im
  Text von `dtb:worker`.
- Terminals anderer Rechner tragen eine Adresse mit Vorsatz `{rechner}/`.

**`herdr-app ls`**
- Exit 0, 0,02 s, echte `.exe`.
- JSON-Objekt mit `spaces[].tabs[].terminals[]`, Felder je Terminal: `app`, `name`, `pane`, `status`,
  `sub_agents`, `terminal`.
- Tab-Kennungen in drei Formen: `tb…` (11), `adopt:tb:…` (1), `{rechner}/…` (2).

**`git worktree remove` bei einer Sperre** (Wegwerf-Repo, zwei Lagen: offene Datei, Prozess mit
Arbeitsordner im Worktree)

| Lage | 1. Aufruf | danach | 2. Aufruf |
|------|-----------|--------|-----------|
| offene Datei | Exit 255, `failed to delete … Invalid argument` | Registrierung weg, Ordner mit Dateien steht noch | Exit 128, `is not a working tree` |
| Prozess im Ordner | Exit 255, `failed to delete … Permission denied` | Registrierung weg, leerer Ordner steht noch | Exit 128, `is not a working tree` |

Nach dem Lösen der Sperre bleibt es bei Exit 128. Die Annahme in Schritt 1.4 Punkt 4 stimmt also: Der
Ordnerrest muss vom Programm selbst gelöscht werden.

**Folgen für den Plan**
- Ein Terminal mit einer reinen Shell hat keinen `status` und endet deshalb mit Code 62. Das ist gewollt
  (Erlaubnisliste). Der Probelauf in Schritt 3.1 braucht dadurch ein Terminal mit einem Agenten, eine
  wartende Shell reicht nicht.
- Die Tabelle „Ausgänge des Tab-Glieds" hat eine Zeile mehr bekommen (siehe nächster Abschnitt, Punkt 6).

## Was die Tab-Frage abfing

Was der Mensch an der Zeile `Tab von {slug} schliessen?` nebenbei bemerken konnte, und was es künftig
abfängt:

| # | Bemerkt am Tab | Künftig |
|---|----------------|---------|
| 1 | Die Session arbeitet noch oder wartet auf eine Antwort | Code 62 (`status` nicht `done` oder `idle`) |
| 2 | Es ist der falsche Tab (gleicher Name, von Hand gestartet, anderer Rechner) | Code 62 (`parent`, mehrere Terminals, Tab nicht eindeutig) |
| 3 | Es gibt noch Änderungen, die nicht committet sind | Code 61 |
| 4 | Es gibt Commits nach der Abnahme | Code 60 |
| 5 | Die Session hat nach der Übernahme gewechselt, die Notiz ist nicht gesendet | Code 50 |
| 6 | Im Arbeitsordner läuft noch ein zweites Terminal (Server, von Hand geöffnete Shell) | Code 62, neue Zeile der Tabelle. Ohne sie entfernte git erst die Registrierung und scheiterte dann am Ordner (Code 63) |
| 7 | Ein Text ist getippt, aber nicht abgeschickt | nichts, er geht verloren (Entscheid 2026-12-28) |
| 8 | Der Gesprächsverlauf wird noch gebraucht | nichts, das Ja zur Abnahme deckt das Schließen (Abschnitt „Rueckweg" im Plan) |

## Bewusst unverändert

Treffer der Suche nach `nach menschlicher Diff-Abnahme`, `Abschluss Punkt`, `git-pruefung.py pr` und
`worktree remove` über `skills/`, `agents/`, `CLAUDE.md` und `scripts/`, die stehen bleiben:

| Stelle | Grund |
|--------|-------|
| `dtb-backlog-status`, `dtb-workflow-next`, `dtb-workflow-resume`: `gemergt → aufraeumen (git worktree remove …)` | Hinweis an den Menschen, gilt auch für Worktrees ohne `dtb`-Abschluss. Drei wortgleiche Kopien von `DERIVED_STATE_RULES.md` §10 |
| `DERIVED_STATE_RULES.md` §10.3 | derselbe Hinweis, der Text ist ein Seed und erreicht Bestandsprojekte nicht |
| `dtb-worker` Schritt 9: `git worktree remove {Pfad}` (`--force` bei verworfenem Stand) | Subagenten-Träger, außerhalb dieser Fassung |
| `dtb-worker` (Auftragsdatei, Restrisiko), `dtb-workflow-checkpoint` (Pfad der Notiz) | beschreiben nur, was beim Entfernen verschwindet |
| `dtb-commit-and-push`: Notweg `git-pruefung.py pr --root .` | gilt für die Notizen des Haupt-Checkouts, nicht für einen Arbeitsplatz |
| Root-`CLAUDE.md`, Absatz „Pull requests only" | stimmt weiter: `abschluss.py` übernimmt über `git-pruefung.py pr` |

Mitgezogen außerhalb der drei Dateien des Schritts: der Kopplungs-Hinweis zum Notiz-Format in
`dtb-workflow-checkpoint` (der Leser ist jetzt `abschluss.py`) und fünf Stellenangaben in
`skills/CLAUDE.md` (`worker` „Uebernahme per Pull Request" heißt jetzt „Abschluss, Lauf 1").

## Kürzung CLAUDE.md

Gestrichen im Absatz „There are no build steps …": „internal providers are set per machine in
`~/.claude/dtb-zweit-pruefer.json`, never in the repo". Fundort derselben Aussage:
`skills/dtb-project-init/SKILL.md`, Zeile 149 („Ob ein Anbieter **intern** ist, steht nie im Repo, sondern
lokal je Rechner in …").
