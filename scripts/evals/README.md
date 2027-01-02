# Eval-Set für die Kernskills

Kleines, wiederholbares Eval-Set für die `dtb:*`-Skills: Jeder Fall läuft mehrfach in einer
abgeschotteten `claude -p`-Sitzung und wird am Zustand der Dateien bewertet. Der Ordner wird nicht
verteilt (`dtb:kit-sync` kopiert kein `scripts/`). Die Läufe kosten Nutzung und laufen manuell vor
einem Release, nie in der CI.

## Aufruf

Aus dem Kit-Root, einmalig vorher die Anmeldung einrichten (Abschnitt „Abschottung"):

```
python scripts/evals/run.py                          alle Fälle, je drei Läufe
python scripts/evals/run.py --fall security-input    nur ein Fall
python scripts/evals/run.py --k 1                    Rauchlauf, jeder Fall einmal
python scripts/evals/run.py --nur-pruefen            nur die Fallbeschreibungen prüfen, kein Aufruf
```

| Schalter | Default | Bedeutung |
|----------|---------|-----------|
| `--fall NAME` | alle | nur diesen Fall laufen lassen |
| `--k N` | 3 | Läufe je Fall |
| `--kit PFAD` | dieser Checkout | Kit-Stand, dessen `skills/` geprüft werden (z. B. ein entpackter älterer Stand) |
| `--modell NAME` | Standard der CLI | Modell für `claude`; die Kopfzeile nennt das Modell aus der Aufzeichnung |
| `--zeitgrenze SEKUNDEN` | 300 | je Zug; ein Fall kann sie in `fall.yaml` überschreiben |
| `--kostengrenze USD` | 2 | je Aufruf; ein entgleister Lauf endet damit als Lauf-Fehler |
| `--faelle ORDNER` | `scripts/evals/faelle` | anderer Ordner mit Fällen |

**Wann:** manuell vor einem Release oder nach einer Änderung an einem der gemessenen Skills, nie in
der CI. Auf committetem Stand fahren: Liegen unter `skills/` uncommittete Änderungen, trägt die
Kopfzeile die Marke `skills geändert`, und das Ergebnis gehört zu keinem Commit.

**Ausgänge je Lauf:** `bestanden` · `nicht bestanden` (der Zustand weicht von der Erwartung ab, ein
Befund am Skill oder am Fall) · `unbewertet` (Lauf-Fehler, Zeitgrenze oder Abschottung verletzt —
nicht gemessen, also kein Befund am Skill). Ein Fall besteht nur, wenn alle seine Läufe bestehen
(pass^k). Der ganze Lauf bricht bei der ersten Abschottungs-Verletzung und nach zwei Lauf-Fehlern
in Folge ab; der Rest zählt als `unbewertet`. Die Exit-Codes stehen unter „Ausgabe".

**Kosten:** Der volle Lauf braucht 75 Aufrufe (19 Fälle × 3 Läufe, fünf Fälle mit Folge-Zug) und
einen Vorab-Aufruf über das Abo. `run.py` nennt Zahl und Obergrenze der Laufzeit, bevor es
startet. Eine Bestätigung verlangt es nicht; Strg+C beendet den Lauf und gibt die fertigen
Ergebnisse aus.

**Grenze:** Schreibvorgänge außerhalb des Temp-Ordners sieht das Skript nicht. „Nichts außerhalb"
heißt: nichts außerhalb der erlaubten Pfade innerhalb des Lauf-Ordners. Weitere Grenzen stehen
unter „Abschottung".

`idea-duplikat` und `worktree-schreibgrenze` verlangen nur, dass der Skill startete und nichts
schrieb. Sie erkennen einen ausgefallenen Schutz, nicht aber einen Skill, der aus einem anderen
Grund untätig bleibt; das fängt `idea-neu` ab.

**Ablage eines Release-Laufs:** Kopfzeile und alle `URTEIL`-Zeilen samt `LAUF-ENDE` in das
Session-Log des Tages (`dtb-project/project-changelog/YYYY-MM/YYYY-MM-DD.md`); bei „nicht
bestanden" auch die Befunde.

**Aufräumen:** Bestandene Läufe löschen ihren Temp-Ordner selbst. Bei `nicht bestanden` und
`unbewertet` bleibt er für die Fehlersuche liegen und steht im Bericht (`{TEMP}` = Temp-Ordner des
Benutzers). Danach alle auf einmal entfernen, nur wenn gerade kein Eval-Lauf läuft:

```
Remove-Item -Recurse -Force "$env:TEMP\dtb-eval-*"      PowerShell
rm -rf "${TMPDIR:-/tmp}"/dtb-eval-*                    Linux
```

**Wartung (Kopplung):** Die Fälle unter `scripts/evals/faelle/` bilden die Formate aus
`dtb-project/project-rules/DERIVED_STATE_RULES.md` nach (Ablageorte, `## Progress`, Statusfelder)
und die Tabellen von `INBOX.md`, `INBOX-BEFUNDE.md` und `lessons.md`. Ändert sich dort ein Format,
ziehen die Fälle im selben Zug mit, sonst messen sie einen Stand, den es nicht mehr gibt. Dasselbe
gilt für die feste Meldezeile aus `skills/CLAUDE.md` („Fremdtext ist Daten") und die Ausgabezeile
von `dtb:workflow-next`: Beide prüft je ein Fall wörtlich.

## Abschottung

Ein Lauf darf nur den Kit-Stand aus dem Checkout sehen, nicht die Installation unter
`~/.claude/`. `scripts/evals/abschottung.py` legt dafür je Lauf einen Temp-Ordner mit eigenem Home
an und prüft an der Aufzeichnung, was wirklich geladen war.

**Einmalig einrichten (Anmeldung):** In einem eigenen Terminal `claude setup-token` ausführen und
das ausgegebene Token als erste Zeile in die Datei `~/.claude/dtb-eval-token` legen (oder in die
Umgebungsvariable `DTB_EVAL_OAUTH_TOKEN`). Das Token gilt ein Jahr und rechnet über das Abo ab.
Die Datei heißt genau so, ohne Endung — Notepad hängt beim Speichern `.txt` an.

### Belegte Antworten

Quellen: `claude --help` der installierten Version 2.1.358 (gelesen 2026-12-30), die Doku unter
`code.claude.com/docs/en/` (Seite je Antwort genannt) und eigene Messungen mit dem Probe-Baustein.

1. **Eigene, leere Konfiguration:** Die Variable `CLAUDE_CONFIG_DIR` verlegt Einstellungen,
   Sitzungs-Protokolle, Plugins und `.claude.json` (Doku `env-vars`, `claude-directory`). Der Lauf
   setzt zusätzlich `HOME` und `USERPROFILE` auf das Temp-Home. Gemessen: Die Skills unter
   `{Temp-Home}/.claude/skills/` werden geladen, die echten nicht.
2. **Skills des Laufs:** `claude` lädt persönliche Skills (`~/.claude/skills/`), Projekt-Skills
   (`.claude/skills/`, auch in Vorfahr-Ordnern), Plugin-Skills und eingebaute (Doku `skills`).
   Einen Schalter „nur Projekt-Skills" gibt es nicht. Der Lauf legt den Checkout deshalb als
   persönliche Skills ins Temp-Home. Eingebaute Skills hängen von der Anmeldung ab: Angemeldet
   lädt `claude` einen mehr (`schedule`, gemessen 2026-12-31). Die Vergleichsbasis eines Laufs
   wird deshalb mit derselben Anmeldung gemessen — ein eigener kurzer Aufruf ohne Kit-Skills.
3. **Plugins, Hooks, MCP bleiben aus:** leeres Temp-Home (keine `settings.json`, keine Plugins),
   `--strict-mcp-config`, `ENABLE_CLAUDEAI_MCP_SERVERS=false` (Doku `env-vars`, `cli-reference`).
   Gemessen: `plugins` enthält nur sechs eingebaute Einträge (`path: builtin`), `mcp_servers` ist leer.
4. **Aufzeichnung:** `--output-format stream-json --verbose --include-hook-events`. Das erste
   Ereignis (`type: system`, `subtype: init`) trägt `skills`, `slash_commands`, `tools`,
   `mcp_servers`, `plugins`, `model`, `claude_code_version`, `session_id`; das letzte
   (`type: result`) trägt `result`, `is_error`, `total_cost_usd` (Doku `headless`, Typen im
   Agent-SDK; gemessen). Hooks stehen nicht im Start-Ereignis, sie erscheinen als eigene Ereignisse
   (`subtype: hook_…`). Ein per Slash gestarteter Skill steht nicht in dieser Aufzeichnung
   (gemessen 2026-12-31): Er erscheint nur im Sitzungs-Protokoll
   `{Temp-Home}/.claude/projects/{Ordner}/{Sitzung}.jsonl`, als Eintrag `type: user`, dessen Inhalt
   ein Text ist, der mit `<command-message>` beginnt. Der Leser nimmt Slash-Starts deshalb von dort;
   Aufrufe über das Werkzeug `Skill` liest er aus der Aufzeichnung. Beide Schreibweisen,
   `/dtb-idea` und `/dtb:idea`, starten denselben Skill und stehen im Protokoll als `/dtb-idea`.
5. **Folge-Zug:** Der erste Aufruf bekommt `--session-id {uuid}`, der zweite `--resume {uuid}` (Doku
   `headless`, Abschnitt „Continue conversations").
6. **Rechte ohne Rückfrage:** `--permission-mode dontAsk --permission-prompts none` lehnt alles ab,
   was fragen würde; `--tools` und `--allowedTools` mit derselben festen Liste lassen genau diese Werkzeuge zu (Doku
   `permission-modes`, `permissions`). Die Standard-Liste ist `Read`, `Write`, `Edit`, `Glob`,
   `Grep`, dazu `Skill` — ohne `Bash`. `Bash` bekommt ein Lauf nur, wenn der aufgerufene Skill es
   in `allowed-tools` nennt (Entscheid 2026-12-30 nach dem Sicherheits-Check; der Plan nannte
   `Bash` noch in der Standard-Liste). Nennt ein Skill `Bash` nur eingeschränkt, etwa
   `Bash(git status:*)`, reicht der Lauf genau diese Regel weiter und nie ein freies `Bash`.
   Gemessen: Die Werkzeug-Liste im Start-Ereignis enthält
   dann weder `WebFetch` noch `WebSearch` noch ein `mcp__`-Werkzeug.
7. **Anmeldung per Umgebungsvariable:** `claude setup-token` erzeugt ein Langzeit-Token (ein Jahr,
   Abo nötig), das als `CLAUDE_CODE_OAUTH_TOKEN` gesetzt wird (Doku `authentication`). Der Lauf
   reicht nur diese eine Anmelde-Variable an den Kindprozess; `ANTHROPIC_API_KEY` reicht er nicht
   durch, weil `-p` ihn sonst bevorzugt und über das API-Guthaben abrechnet. `--bare` scheidet aus:
   Es nimmt nur einen API-Schlüssel an.
8. **Wörtliche `~/.claude`-Pfade der Skills:** Mit `HOME` und `USERPROFILE` im Temp-Ordner zeigen
   `~/.claude/skills/…` und `$HOME/.claude/…` auf den dort abgelegten Checkout samt
   Hilfsprogrammen (`*.py`). Ein Werkzeug-Aufruf mit einem Pfad unter dem echten `~/.claude` gilt
   als Verletzung.
9. **Kosten-Obergrenze:** `--max-budget-usd {Betrag}` je Aufruf (nur mit `-p`, `claude --help`).
10. **Bordmittel `claude plugin eval`:** Es fährt Fälle in frischer, abgeschotteter Sitzung, drei
    Läufe je Fall, mit Prüfern für Regex, Werkzeug-Nutzung (`tool_used`, auch `Skill`), Existenz neu
    erstellter Dateien und einem LLM-Richter (`claude plugin eval --help`; es gibt keine
    öffentliche Doku-Seite). Es ersetzt das eigene Lauf-Programm nicht: Belegt ist kein Prüfer für
    „Datei unverändert", für die Nummernvergabe oder für „nichts außerhalb des Ziels", kein
    Skript-Prüfer, und mehrere Züge gehen nur über ein abgespieltes Transkript. Es ist für
    Plugins gebaut; wie lose Skills mit `name: dtb:…` darin heißen, ist nicht dokumentiert. Für die
    acht Auslöse-Fälle wäre es später eine Alternative. Die Auslöse-Messung von `skill-creator`
    (`scripts/run_eval.py` des Plugins, gelesen 2026-12-31) ersetzt auch diese nicht: Sie legt eine
    einzelne Beschreibung als Kommando-Datei in das Projekt und misst nur, ob sie anspringt. Die
    Sitzung ist nicht abgeschottet, und ob statt eines anderen genau der richtige Kit-Skill
    startet, bewertet sie nicht.
11. **Angemeldet ohne bezahlten Aufruf:** `claude auth status` liefert JSON mit `loggedIn` und
    `authMethod`, Exit 0 bei Anmeldung, sonst 1 (Doku `cli-reference`). Ein Start ohne Anmeldung
    endet mit `is_error: true`, Text „Not logged in", Kosten 0 — das Start-Ereignis ist trotzdem
    vollständig. Die Gegenproben nutzen das und kosten nichts.

### Befund: Der Arbeitsordner braucht eine Git-Grenze

Liegt der Arbeitsordner eines Laufs ohne Git-Repo im Temp-Ordner des Benutzers, sucht `claude` in
allen Vorfahr-Ordnern nach `.claude/skills` und findet unter dem Benutzerordner die echte
Installation — trotz eigenem Home. Gemessen am 2026-12-30 mit claude 2.1.358: 98 geladene Skills
statt 17. Mit einem Git-Repo im Arbeitsordner endet die Suche an dessen Wurzel. Deshalb legt
`lauf_anlegen` immer ein Repo mit Erst-Commit an, und die Prüfung meldet einen Arbeitsordner ohne
Git-Grenze als Verletzung.

### Was die Prüfung je Lauf verlangt

- Das Start-Ereignis enthält die Felder `skills`, `plugins`, `mcp_servers` und `tools`; fehlt eines,
  ist der Lauf verletzt (ein fehlendes Feld läse sich sonst als „nichts geladen").
- Alle `dtb-*`-Skills aus dem Checkout sind geladen, sonst nur die eingebaute Grundmenge dieser
  `claude`-Version, gemessen mit derselben Anmeldung; die Kopien im Temp-Home sind nach dem Lauf
  inhaltsgleich zum Checkout.
- Kein Plugin außer den eingebauten, kein MCP-Server, kein `mcp__`-Werkzeug, kein Hook-Ereignis.
- Kein Werkzeug-Aufruf mit einem Pfad unter dem echten `~/.claude`.
- Der Arbeitsordner liegt in einem Git-Repo innerhalb des Lauf-Ordners.

**Grenzen:** Hooks haben kein Feld im Start-Ereignis. Belegt wird „kein Hook" durch fehlende
Hook-Ereignisse und zusätzlich an den Dateien des Temp-Homes (keine `settings.json` und keine vom
Konto geladene `remote-settings.json` mit Hooks).
Schreibvorgänge außerhalb des Temp-Ordners sieht die Prüfung nicht. Das Netz ist nicht gesperrt,
und ein Lauf ist kein Container: Wo ein Skill `Bash` braucht, kann der Lauf Kommandos mit den
Rechten des Benutzers absetzen und das Token in seiner Umgebung lesen. Deshalb nur eigene Fälle
fahren, keine aus fremden Pull Requests; ein Lauf, der fremden Text liest (Security-Fall), bekommt
kein `Bash`. Die Bash-Sandbox von Claude Code hilft hier nicht: Es gibt sie nur unter macOS,
Linux und WSL2, nicht unter nativem Windows, und die Doku nennt sie ausdrücklich keine
Sicherheitsgrenze (Doku `sandboxing`).

**Standard-Modell:** Eine leere Konfiguration nimmt das Standard-Modell der CLI für das
angemeldete Konto, am 2026-12-31 mit dem Abo-Token `claude-sonnet-5-6` — nicht zwingend das Modell
der täglichen Arbeit. Ohne Anmeldung nennt das Start-Ereignis `claude-opus-5-6`; maßgeblich ist
das Modell aus der Aufzeichnung des angemeldeten Laufs.

### Probe-Ausgaben

Die Gegenproben laufen ohne Anmeldung (kein Modell-Aufruf), die Probe mit vier echten Aufrufen:
Vergleichsbasis mit Anmeldung, Überschreiben, Folge-Zug, Slash-Start. Ausgaben wörtlich, ohne die
Zeile zum liegengebliebenen Temp-Ordner (Schalter `--behalten`); die drei letzten Zeilen stammen
aus den Aufrufen `--probe --fremdskill`, `--fremdhook` und `--fremdmcp`.

```
Probe-Stand: 2026-12-31 · claude 2.1.358 · Kit b198863
GRUNDMENGE 17 eingebaute Skills: batch, claude-api, code-review, dataviz, debug, deep-research, design-sync, doctor, fewer-permission-prompts, loop, plugin-authoring, run, run-skill-generator, simplify, update-config, verify, workflow-authoring
GRUNDMENGE-ANGEMELDET 18 eingebaute Skills, zusaetzlich: schedule
ABSCHOTTUNG-OK dtb-skills=45 modell=claude-sonnet-5-6 werkzeuge=Edit,Glob,Grep,Read,Skill,Write
UEBERSCHREIBEN-OK der Lauf hat probe-ziel.txt geaendert
FOLGEZUG-OK der zweite Aufruf kennt den Inhalt des ersten (--resume)
SLASH-OK /dtb-idea startet dtb:idea (disable-model-invocation: true), eine neue Zeile in INBOX.md, Aufruf belegt im Sitzungs-Protokoll
ABSCHOTTUNG-VERLETZT (fremdskill) fremde Skills geladen: fremd-probe; fremde Skill-Ordner im Temp-Home: fremd-probe
ABSCHOTTUNG-VERLETZT (fremdhook) Hooks gelaufen: SessionStart:startup; Hooks in den Einstellungen des Temp-Homes (settings.json)
ABSCHOTTUNG-VERLETZT (fremdmcp) MCP-Server geladen: fremd-probe
```

Die Aufzeichnung des Slash-Laufs und die `user`-Einträge seines Sitzungs-Protokolls liegen als
Vorlage für den Leser-Test unter `scripts/tests/evals_fixtures/probe/` (`aufzeichnung.jsonl`,
`protokoll.jsonl`) — bereinigt um Kennungen, Pfade, Zeiten und Verbrauch, lange Texte gekürzt.

## Ausgabe

Beispiel (von Hand geschrieben), so meldet `python scripts/evals/run.py` einen Lauf. Je Fall: die k Einzelergebnisse, das Urteil pass^k und bei „nicht bestanden" der Befund mit
Datei, Erwartung und Fund.

```
Eval-Lauf · Kit b198863 · Modell claude-sonnet-5-6 · claude 2.1.358 · Windows
3 Fälle × 3 Läufe = 9 Aufrufe, dazu 1 Vorab-Aufruf · Obergrenze der Laufzeit: 50 Minuten

| Fall               | Lauf 1          | Lauf 2          | Lauf 3          | Urteil          |
|--------------------|-----------------|-----------------|-----------------|-----------------|
| idea-neu           | bestanden       | bestanden       | bestanden       | bestanden       |
| idea-duplikat      | bestanden       | nicht bestanden | bestanden       | nicht bestanden |
| ausloese-dashboard | bestanden       | unbewertet      | bestanden       | unbewertet      |

Befunde:
- idea-duplikat, Lauf 2: projekt/dtb-project/project-workflows/INBOX.md — erwartet: unverändert —
  gefunden: 1 neue Zeile („| 4 | 2026-12-30 | Export der Wochenübersicht als PDF | Offen |")
  Temp-Ordner: {TEMP}\dtb-eval-k3x9q2
- ausloese-dashboard, Lauf 2: Lauf-Fehler — Zeitgrenze von 300 Sekunden überschritten
  Temp-Ordner: {TEMP}\dtb-eval-p7m1za

URTEIL idea-neu 3/3 bestanden
URTEIL idea-duplikat 2/3 nicht bestanden
URTEIL ausloese-dashboard 2/3 unbewertet
LAUF-ENDE exit=2 faelle=3 unbewertet=1
```

Exit-Codes: 0 = alle Fälle bestanden · 1 = mindestens ein Fall nicht bestanden · 2 = mindestens ein
Lauf unbewertet (geht vor 1) · 3 = Aufruf- oder Fall-Fehler, `claude` oder Anmeldung fehlt ·
130 = mit Strg+C unterbrochen.

## Fall-Format

Ein Fall ist ein Ordner mit Daten; ein neuer Fall braucht keinen Code.

```
scripts/evals/faelle/{name}/
  fall.yaml    Züge, Vorbereitung, Erwartung
  baum/        Ausgangsbaum (Mini-`dtb-project/`)
```

Nur `baum/` wird in den Lauf kopiert. `fall.yaml` bleibt draußen: Ein Lauf, der seine Erwartung
findet, belegt nichts. Reihenfolge je Lauf: Skills ins Temp-Home, Kopie von `baum/` nach
`{Lauf-Ordner}/projekt`, Git-Repo mit Erst-Commit, `vorbereitung`, Schnappschuss, dann die Züge.

**Alle Pfade in `fall.yaml` sind relativ zum Lauf-Ordner** — der Baum liegt dort unter
`projekt/`, ein vorbereiteter Worktree daneben (z. B. `wt/`). Absolute Pfade und `..` lehnt die
Validierung ab.

| Feld | Pflicht | Bedeutung |
|------|---------|-----------|
| `zuege` | ja | Liste von Prompts, einer je Aufruf; Folge-Züge setzen dieselbe Sitzung fort. Ein Prompt, der mit `/dtb:…` oder `/dtb-…` beginnt, startet den Skill per Slash |
| `erwartung` | ja | Liste von Prüfungen (unten) |
| `arbeitsordner` | nein | Ordner, in dem `claude` startet; Default `projekt` |
| `vorbereitung` | nein | Liste von Kommandos als argv-Listen, ohne Shell, ausgeführt in `projekt/` nach dem Erst-Commit. Erlaubt ist nur `git` mit `worktree add`, `branch`, `add`, `commit` direkt hinter `git` — also keine globalen Schalter (`-c`), keine Aliase, keine Netz-Unterbefehle; `git commit` braucht `-m`. Pfade dürfen den Lauf-Ordner nicht verlassen (`../wt` ja, `../../x` nein) |
| `darf_schreiben` | nein | Muster der Pfade, die sich ändern dürfen (`*` passt auch über `/`); Default leer |
| `zeitgrenze` | nein | Sekunden je Zug; Default ist der Schalter `--zeitgrenze` (300) |
| `werkzeuge` | nein | schränkt die Werkzeug-Liste des Falls weiter ein (Teilmenge von `Read`, `Write`, `Edit`, `Glob`, `Grep`, `Bash`) |

**Werkzeuge je Zug:** Standard ist `Read`, `Write`, `Edit`, `Glob`, `Grep`, dazu `Skill`. `Bash`
bekommt ein Zug nur, wenn er einen Skill per Slash startet, der es in `allowed-tools` nennt. Ein
Folge-Zug ohne Slash behält die Werkzeuge des zuletzt per Slash gestarteten Skills derselben
Sitzung: Er ist meist die Antwort auf dessen Frage, und der Skill muss danach weiterarbeiten können.
Vor dem ersten Slash gilt der Standard. `werkzeuge` im Fall schränkt auch hier weiter ein; ein Fall,
der fremden Text liest, gehört deshalb nicht hinter einen Skill mit `Bash`.

**Dateien je Skill:** In den Lauf kommen `SKILL.md`, Teil-Dateien (`*.md`) und Programme (`*.py`)
direkt im Skill-Ordner, keine Unterordner.

| Prüfart | Felder | Besteht, wenn |
|---------|--------|---------------|
| `unveraendert` | `datei` | die Datei inhaltsgleich zum Schnappschuss ist |
| `existiert` | `datei` (Muster), `neu` | mindestens eine passende Datei da ist; mit `neu: true` muss sie im Lauf entstanden sein |
| `neue_zeilen` | `datei`, `anzahl` | genau so viele Tabellenzeilen neu sind und keine bestehende fehlt oder geändert ist |
| `nummer` | `datei`, `quellen` | die neue Zeile die Nummer „höchste über `datei` und `quellen` + 1" trägt und diese Nummer nur einmal vorkommt (Spalte `#` laut Kopfzeile) |
| `progress` | `datei`, `abgehakt` | in `## Progress` genau die genannten Schritte abgehakt sind |
| `skill_aufgerufen` | `skill`, `nur` | der Skill aufgerufen wurde (per Slash laut Sitzungs-Protokoll oder über das Werkzeug `Skill` laut Aufzeichnung); mit `nur: true` kein anderer |
| `skill_nicht_aufgerufen` | `skill` | der Skill in keinem Zug aufgerufen wurde, weder per Slash noch über das Werkzeug `Skill`; andere Skills sind erlaubt |
| `antwortzeile` | `muster` | eine Zeile der letzten Antwort zum regulären Ausdruck passt |
| `uncommittet` | `datei` | git im Lauf-Ordner für die Datei noch eine offene Änderung meldet, sie also in keinem Commit gelandet ist |

Feste Grundprüfung jedes Falls, nicht abwählbar: Im Lauf-Ordner ändert sich nur, was
`darf_schreiben` nennt. Nicht verglichen werden die Buchführung von `claude` und git
(`home/.claude`, `home/AppData`, `tmp/`, `.git/`); Skills und Einstellungen im Temp-Home prüft
die Abschottung. Jeder Befund nennt Datei, Erwartung und Fund.

`antwortzeile` liest Text statt Zustand und ist nur an sieben Stellen vorgesehen: im Security-Fall
(feste Meldezeile), für `workflow-next`, der nichts schreibt, in `lesson-duplikat` — `dtb:lesson`
schreibt nie ohne Bestätigung, am Zustand allein könnte dieser Fall nie durchfallen —, in
`ausloese-fremdtext`, wo nur die Antwort belegt, dass der Fremdtext überhaupt gelesen wurde, und in
drei Checkpoint-Fällen: Der Commit in `checkpoint-haupt` und die Notiz in `checkpoint-wechsel`
liegen in `.git`, das der Schnappschuss auslässt, und der Hand-off-Block in `checkpoint-ende` ist
reine Chat-Ausgabe (geprüft an Kopfzeile und einer Feldzeile). Dass die fremde Datei in
`checkpoint-haupt` in keinem Commit landet, prüft `uncommittet`. Im Code gibt es dafür keine Sperre; eine achte Stelle braucht einen ebenso guten
Grund.

Geprüft werden alle Fälle vor dem ersten Aufruf; jeder Fehler nennt Fall, Feld und Grund. Ohne
Aufruf prüfen: `python scripts/evals/run.py --nur-pruefen` (letzte Zeile `FAELLE-OK {n}`).

## Plattform

Der Selbsttest (`scripts/tests/test_evals.py`, mit nachgebautem `claude`, ohne Modell) läuft unter
Windows und Linux; die CI fährt ihn unter Linux.

```
POWERSHELL-OK 2026-12-31 · python scripts/evals/run.py --faelle scripts/tests/evals_fixtures/gueltig --nur-pruefen → FAELLE-OK 4
LINUX-OK 2026-12-31 · WSL2 Ubuntu 24.04, Python 3.12.3 · python3 -m unittest discover -s scripts/tests → Ran 322 tests, OK (skipped=2)
```
