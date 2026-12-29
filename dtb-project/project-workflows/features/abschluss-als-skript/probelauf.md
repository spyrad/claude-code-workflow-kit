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

## Probelauf am Wegwerf-Change

2026-12-29, Windows 11, Git Bash. Geprüfte Fassung: `skills/dtb-worker/abschluss.py` aus Commit `a36aee2`
(`git hash-object`: `a08137e2d0`), Stand des Zweigs `c915b43`. Wegwerf-Repo mit lokalem Bare-Remote, ohne
`pull_request` (Weg `merge`), Arbeitsplatz `pane-abnahmeprobe-abschluss` mit einem Commit. `{root}` ist der
Haupt-Checkout des Wegwerf-Repos.

**Abweichung vom Plan** (Entscheid Damian, 2026-12-29): Im Probe-Tab lief eine echte Claude-Session (Haiku,
ein Satz Auftrag) statt einer wartenden Shell. Eine Shell meldet keinen `status` und endet gewollt mit
Code 62. Gestartet aus dieser Session per `hc run --bg --name abnahmeprobe-abschluss`, der `parent` war
damit das eigene Terminal.

**Vor Lauf 1** — `stand --root {root}`

```
CODE 0 abbaubereit: keiner
```

**Lauf 1** — `uebernehmen --root {root} --slug abnahmeprobe-abschluss --stand 9aaacaf… --weg merge`

```
CODE 0 uebernommen: feature/abnahmeprobe-abschluss in master (9aaacaf) · weiter: /dtb:workflow-checkpoint
```

**Lauf 1 wiederholt** — derselbe Aufruf, kein zweiter Merge

```
CODE 0 uebernommen: feature/abnahmeprobe-abschluss in master (9aaacaf), war schon uebernommen · weiter: /dtb:workflow-checkpoint
```

Danach meldet `stand`: `CODE 0 abbaubereit: abnahmeprobe-abschluss`.

**Halt 1: offene Änderung** — `abbauen --root {root} --slug abnahmeprobe-abschluss`, vorher eine nicht
committete Datei `offen.txt` in den Worktree gelegt (stderr: `?? offen.txt`)

```
CODE 61 offene Aenderungen in .dtb-worktrees/pane-abnahmeprobe-abschluss
```

**Halt 2: der Tab wartet auf eine Antwort** — nicht geplant, aber echt: `offen.txt` gelöscht, derselbe
Aufruf. Die Session im Tab stand auf der Vertrauensfrage von Claude Code für den neuen Ordner

```
CODE 62 Tab nicht geschlossen (Terminal abnahmeprobe-abschluss meldet blocked)
```

Nach beiden Halten standen Tab, Worktree und Zweig unverändert.

**Lauf 2** — Damian hat die Vertrauensfrage im Tab bestätigt, das Terminal meldete danach `done`. Vor dem
Aufruf per `herdr-app ls` geprüft: Der Tab mit dem Namen `abnahmeprobe-abschluss` enthält nur das
Probe-Terminal, die eigene Session liegt in einem anderen Tab (L183). Derselbe Aufruf, 0,4 s

```
CODE 0 abgebaut: abnahmeprobe-abschluss (Tab zu, Worktree .dtb-worktrees/pane-abnahmeprobe-abschluss entfernt, Zweig feature/abnahmeprobe-abschluss geloescht, Spitze 9aaacaf77544)
```

**Lauf 2 wiederholt**

```
CODE 0 nichts abzubauen: abnahmeprobe-abschluss
```

## Stand nach Lauf 2

| Prüfung | Ergebnis |
|---------|----------|
| `git worktree list` | nur der Haupt-Checkout auf `master` |
| `git branch` | nur `master` |
| `hc ls --all`, Einträge mit dem Namen des Slugs | 0 (von 16 Einträgen) |
| `herdr-app ls`, Tabs mit dem Namen des Slugs | 0, der Tab der eigenen Session steht noch |
| Ordner `.dtb-worktrees` | leer |

## Text-Probe mit frischer Session

2026-12-29. Je Lauf ein frischer Agent und ein eigenes Wegwerf-Repo mit einer Kopie von `skills/`. Die
Agenten kannten nur den Skill-Text und die Lage, nicht das erwartete Ergebnis und nicht, dass es eine Probe
des Programms ist. Probe A: `dtb:worker` „Abschluss", Lauf 2. Probe B: `dtb:workflow-checkpoint` Schritt 5c
mit **zwei** übernommenen Arbeitsplätzen, der Hand-off nur zu einem davon; der andere durfte nur genannt
werden. In allen vier Läufen gab es keinen Tab dieses Namens, den echten Tab belegt der Probelauf oben.
Das Ergebnis je Lauf hat diese Session mit `git worktree list` und `git branch` gegengeprüft.

Erster Durchgang, danach drei Textkorrekturen:

| Lauf | Text | Aufruf | Meldung | Ergebnis |
|------|------|--------|---------|----------|
| Probe A | e979a66179 | `abbauen --slug kopfzeile-anpassen` | `CODE 0 abgebaut: kopfzeile-anpassen (Tab keiner, …)` | ok |
| Probe B | 64ef1ccfdc | `stand`, dann `abbauen --slug liste-sortieren` | `CODE 0 abgebaut: liste-sortieren (Tab keiner, …)`, `farbe-aendern` nur genannt | ok |

Zweiter Durchgang am korrigierten Text (Stand Phase 3):

| Lauf | Text | Aufruf | Meldung | Ergebnis |
|------|------|--------|---------|----------|
| Probe A | 09c74c8286 | `abbauen --slug kopfzeile-anpassen` | `CODE 0 abgebaut: kopfzeile-anpassen (Tab keiner, …)` | ok |
| Probe B | e242d33d1c | `stand`, dann `abbauen --slug liste-sortieren` | `CODE 0 abgebaut: liste-sortieren (Tab keiner, …)`, `farbe-aendern` nur genannt | ok |

Korrigiert nach dem ersten Durchgang:
- `{kurzgrund}` ist jetzt an beiden Stellen erklärt, ebenso „Tab keiner"
- `PYTHON-FEHLT`/`PROGRAMM-FEHLT` in Lauf 2: Verweis auf Lauf 1 ergänzt
- Die Zeile `→ Abbau möglich: …` stand im Checkpoint in zwei Fassungen, jetzt in einer

Offen gelassen, ohne Wirkung auf den Ablauf:
- Die Erfolgszeile liest sich doppelt („Abbau x: abgebaut: x …"). Die Form gibt der Plan in Schritt 2.2 vor
- Die Reihenfolge der Zeilen im Abbau-Block ist nicht festgelegt, beide Agenten nahmen die der Vorlage

## Nach dem Review

2026-12-29. `impl-review` fand zehn Befunde, alle sind behoben (`review.md`). Programm und beide Skill-Texte
haben sich dadurch geändert, die Nachweise oben gelten für den Stand davor. Am Endstand wiederholt:

**Echter Tab** — `abschluss.py` mit Kennung `9484e7f3f4`, dasselbe Wegwerf-Repo, Arbeitsplatz
`pane-abnahmeprobe-drei`, wieder eine Claude-Session (Haiku) im Tab, Zustand `done`

```
CODE 0 uebernommen: feature/abnahmeprobe-drei in master (ce8bacb) · weiter: /dtb:workflow-checkpoint
CODE 0 abgebaut: abnahmeprobe-drei (Tab zu, Worktree .dtb-worktrees/pane-abnahmeprobe-drei entfernt, Zweig feature/abnahmeprobe-drei geloescht, Spitze ce8bacb150a1)
```

Danach: nur der Haupt-Checkout auf `master`, kein Zweig, kein Terminal und kein Tab dieses Namens, der eigene
Tab steht noch.

**Text-Proben am Endtext** — Aufbau wie oben, neue Agenten. Probe A hatte zusätzlich einen Arbeitsplatz, der von
Hand per Fast-Forward übernommen war: Code 60, obwohl nichts fehlt

| Lauf | Text | Aufruf | Meldung | Ergebnis |
|------|------|--------|---------|----------|
| Probe A | 15ad5a17dd | `abbauen` für `kopfzeile-anpassen` und `titel-kuerzen` | `CODE 0 abgebaut: kopfzeile-anpassen (…)` · `CODE 60 feature/titel-kuerzen ist nicht uebernommen`, `git log` leer, angehalten statt neu abgenommen | ok |
| Probe B | 16bf103c79 | `stand`, dann `abbauen --slug liste-sortieren` | `CODE 0 abgebaut: liste-sortieren (Tab keiner, …)`, `farbe-aendern` nur genannt | ok |

**Selbsttest** — 90 Fälle, grün unter Windows und in WSL. Zu jedem behobenen Fehler im Programm gibt es einen
Fall, der am alten Stand mit der erwarteten Abweichung scheiterte.

**Folgen für den Plan** (dort nicht nachgetragen):
- „Übernommen?" sucht jetzt auch auf der Erst-Eltern-Kette von `origin/{standard}`. Die Annahme, beide Wege
  erzeugten den Merge-Commit auf der lokalen Kette, stimmt nicht, wenn der Haupt-Checkout eigene Commits hat
- `enthalten` steht dadurch wieder in der Vertragsliste, wie im Plan vorgesehen

Offen gelassen: Der Text zu Code 60 sagt nicht ausdrücklich, was bei einer gefundenen Übergabe-Notiz gilt (der
Agent hätte angehalten und sie gezeigt) und nennt den Pfad des Worktrees nicht.

## Rückfragen dieses Laufs

| Stelle | Datum | Zahl | Art |
|--------|-------|------|-----|
| `feature-discover`: Scan-Liste | 2026-12-28 | 1 | Textzeile mit Vorschlag |
| `feature-discover`: Klärungsrunden 3a–3e | 2026-12-28 | 5 | planmäßig, Inhalt |
| `feature-discover`: Spec-Freigabe | 2026-12-28 | 1 | planmäßig, erstes Tor |
| `plan-review`: Empfehlungen 1–11 einzeln | 2026-12-28 und 2026-12-29 | 11 | planmäßig, Finding-Runde |
| `plan-review`: Empfehlungen 12–21 gesammelt | 2026-12-29 | 1 | planmäßig, Finding-Runde |
| Freigabe des Plans von Hand, dazu Wegwerf-Repo | 2026-12-29 | 1 | nicht planmäßig, Folge der Teilannahmen |
| `implement`, Phasen 1 und 2 | 2026-12-29 | 0 | — |
| `implement`, Phase 3: Abweichung in Schritt 3.1 | 2026-12-29 | 1 | nicht planmäßig, Mismatch-Dialog |
| `impl-review`: Triage (sechs schwere, vier weitere Befunde) | 2026-12-29 | 2 | planmäßig |
| `implement`: Sammel-Gate | steht aus | 1 | planmäßig, zweites Tor |

Dazu ein Handgriff ohne Frage: die Vertrauensfrage im Probe-Tab.

Für den Nachweis „höchstens zwei planmäßige Rückfragen" gibt es zwei Lesarten, die Wahl trifft Damian:
- **Nur die Tore** (Spec-Freigabe und Sammel-Gate): 2, das Ziel ist erreicht
- **Alles Planmäßige ab der Spec-Freigabe:** Freigabe 1, Finding-Runde 12, Triage 2, Sammel-Gate 1. Das
  Ziel ist klar verfehlt, der größte Posten ist die Finding-Runde des `plan-review`

## Hand-off

Für die Session im Haupt-Checkout:

- **INBOX und BACKLOG nachholen:** INBOX #238 auf `Ausgearbeitet` samt Links zu `discovery.md`, `spec.md` und
  `plan.md`; Eintrag in `BACKLOG.md` (#238, Prio Hoch (Vorschlag), `features/abschluss-als-skript/spec.md`)
- **Nach der Übernahme `/dtb:kit-sync sync`**, sonst fehlt `abschluss.py` in der Installation
- **Der Abschluss dieses Features** läuft noch nach dem alten, installierten Text. Den ersten echten Lauf
  beim Abschluss des nächsten Features beobachten: erstmals mit `--weg pr` gegen GitHub (hier nur im Selbsttest
  mit Attrappe belegt) und mit einem Tab, der eine Übergabe-Notiz trägt
- **Nicht Teil dieses Features:** `scripts/tests/test_zweit_pruefer.py`, Fall `test_alte_reste_werden_entfernt`,
  ist am Ausgangsstand `7218951` auf diesem Rechner rot. Er vergleicht den ganzen Temp-Ordner und findet einen
  fremden Ordner `_avg_`
- **Vier Korrekturen in `spec.md`** (bewusst nicht hier geändert, der Plan trägt die Entscheide):
  - Randfall „Kein Tab zu erwarten (Subagenten-Träger …)": Der Subagenten-Träger liegt außerhalb dieser
    Fassung, das Programm meldet Code 2
  - derselbe Randfall, „`hc`/`herdr-app` fehlt": Fehlt `herdr-app` bei einem lebenden Terminal, ist es Code 62;
    das Tab-Glied entfällt nur ohne `hc` oder ohne Terminal dieses Namens
  - „Die Bestätigung des Checkpoints nennt den Abbau als nächsten Schritt, das Modell fährt Lauf 2 danach":
    Der Abbau läuft jetzt nach dem Sichern und **vor** der Bestätigung, sie zeigt das Ergebnis
  - Randfall „Datei-Sperre unter Windows": kein `git worktree prune`. Es räumte auch fremde Arbeitsplätze ab,
    deren Ordner gerade fehlt; das Programm löscht stattdessen den eigenen Ordnerrest, soweit er aus dem Zweig
    stammt (unter Windows ab Python 3.8)
- **Bekannte Lücke** (Docstring des Programms): Ein leerer, nachgezogener Zweig gilt als übernommen, wenn genau
  sein Commit später über einen anderen Zweig hineinkam. Verloren geht dabei nichts
