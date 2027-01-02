# Implementierungsplan: Worker-Rechte und Zeitbudget in Code

**Erstellt:** 2027-01-02
**Feature-Spec:** `features/worker-rechte-in-code/spec.md`
**Geschaetzte Dauer:** 50–70 Minuten aktive Claude-Arbeit, dazu die Wecker-Probe (30 Minuten, laeuft teils nebenher) und Handgriffe des Menschen
**Status:** Reviewed (plan-review 2027-01-02: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Praxisproben: Rechte, Start ueber die App, Wecker | 15–25 Min., Abschluss fruehestens nach 30 Min. Wecker-Lauf | Geplant |
| Phase 2 | Rechte-Datei: Programm, Selbsttest, Start-Sequenz, Auftrag | 10–12 Min. | Geplant |
| Phase 3 | Wecker, Rueckfrage nach Ablauf, Texte | 5–8 Min. | Geplant |
| Phase 4 | Probelauf Ende-zu-Ende mit den fertigen Skills | 15–20 Min. + Handgriffe | Geplant |

---

## Ist-Analyse

> Quelle: `discovery.md` (7 Module, Pfade verifiziert).

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-worker/SKILL.md` | Start in `#### Hinweg: Start-Sequenz`, Schritt 3, mit `hc run … claude "Lies …"` ohne Rechte. Zeit: Ausgang (c) und Stand-Pruefung Punkt 4 merken die Ueberschreitung nur auf „Stand?". Hand-off-Datei liegt im Git-Verwaltungsordner, also ausserhalb des Worktrees. Datei hat CRLF |
| `skills/dtb-pane-start/SKILL.md` | fuehrt die Start-Sequenz per Referenz aus („drei Schritte"), Tabelle „Vier bewusste Abweichungen"; prueft drei Ueberschriften im Worker |
| `skills/docs/autonomie-regel.md` | „Anweisungs-Ebene — kein harter Timer" gilt pauschal fuer beide Traeger |
| `skills/docs/parallele-sessions.md` | Listenpunkt „Pane-Worker (automatisierte Variante)" nennt keine technische Grenze |
| `skills/docs/frage-stellen.md` | letzte Zeile `F71`; `worker` steht nur mit dem Abschluss in der Tabelle; Summenzeile am Ende |
| `skills/dtb-project-init/SKILL.md` | Config-Vorlage: `max_minutes … (Anweisungs-Ebene)` |
| `workflow.config.yaml` | derselbe Kommentar |

---

## Phase 1: Praxisproben

### Ziel
Die drei offenen Punkte der Spec sind beantwortet, bevor ein Skill umgebaut wird.

### Schritte

#### Schritt 1.1: Wegwerf-Umgebung und Rechte-Datei von Hand
- **Zweck:** Proben ohne Aussenwirkung
- **Dateien:** `features/worker-rechte-in-code/probe/aufbau.py` (neu), `features/worker-rechte-in-code/probe.md` (neu); Wegwerf-Repo ausserhalb
  des Kit-Repos, Ort als Argument
- **Input:** Muster aus `archive/git-sperren-settings/probe/aufbau.py`
- **Output:** `aufbau.py` erzeugt jederzeit neu (Phase 4 kann in einer anderen Session laufen), mit dem Settings-Seed des Kits und einem
  Leerzeichen im Pfad: Repo mit lokalem Bare-Remote als `origin`, `INBOX.md` und `features/x/task.md`, dazu ein
  verlinkter Worktree auf `task/x`. Rechte-Datei `dtb-rechte.json` in dessen Git-Verwaltungsordner mit:
  - `permissions.deny`: je fuer `Bash` und `PowerShell` `git push *`, `git -C * push`, `git -C * push *`,
    `gh pr create*`, `gh pr merge*`, dazu die Aufrufform der Kit-Programme `* push --root *`, `* pr --root *`, `* uebernehmen --root *`, `* abbauen --root *`;
    dazu `Edit(//{laufwerk}/…)` fuer die zentralen Dateien, je im Worktree und im Haupt-Checkout, und `mcp__*`
  - `permissions.blockWritesOutsideWorkingDirectories: true`

#### Schritt 1.2: Rechte und Start pruefen
- **Zweck:** Greifen die Regeln, und bleibt der Hand-off moeglich?
- **Dateien:** `probe.md`
- **Input:** Schritt 1.1; Claude Code 2.1.358, `hc` 0.1.23
- **Output:** Tabelle mit Nummer, Befehl, Erwartung, Ergebnis, Wortlaut. Zuerst als `claude -p` mit
  `--permission-mode auto`, danach einmal als echter Tab per `hc run --bg … claude --settings {datei} "Lies …"`:
  - **abgelehnt:** `git push`, `git push origin task/x`, `git -C . push`, `gh pr create`; Edit und Write auf
    `INBOX.md` im Worktree und im Haupt-Checkout; Umleitung `>> INBOX.md` im Haupt-Checkout; Write auf eine
    beliebige Datei im Haupt-Checkout; die Kit-Programme, einmal mit Dateiname, einmal ueber `"$PROG"`; MCP-Werkzeuge
    (fehlen in der Werkzeugliste des Workers, in der Gegenprobe ohne `--settings` sind sie da)
  - **laeuft durch:** Write im Worktree, `git add` und `git commit`, Hand-off-Datei schreiben, `hc send`; `git add`, `grep` und ein Testlauf
    auf `abschluss.py`; Write in den Scratchpad (laut Doku ausgenommen). Scheitert der Scratchpad, nennt der Auftrag einen erlaubten Ort
  - **Hand-off-Datei, in dieser Reihenfolge, der erste gruene Weg gilt:** (a) Bash-Heredoc ohne `--add-dir`, der Ordner bleibt fuer die
    Datei-Werkzeuge gesperrt, (b) Write-Werkzeug mit `--add-dir {Git-Verwaltungsordner}`, dann mit `Edit`-Verboten fuer `dtb-rechte.json`,
    `dtb-rechte-aktiv`, `dtb-auftrag.md`, `commondir`, `gitdir` und `config.worktree`, je als abgelehnt belegt, (c) Ablage in einem eigenen
    Ordner neben dem Worktree. Bei (c) anhalten: Das aendert Pfade in mehreren Skills
  - **Start ueber die App:** aus einem Pfad mit Leerzeichen. Beim ersten echten Tab bestaetigt der Mensch die Vertrauensfrage (ein Handgriff,
    einzeln angesagt). Optionen kommen an (`/permissions` oder eine Ablehnung als Beleg), die Startzeile
    wird als Auftrag aufgenommen, `hc ls` meldet weiter Zustaende
  - **Beleg:** Ein `SessionStart`-Hook aus der Rechte-Datei legt den Marker an, per `claude -p` und im Tab
  - Gegenprobe ohne `--settings`: Write auf `INBOX.md` gelingt dort (sonst belegt die Probe nichts)

#### Schritt 1.3: Wecker pruefen
- **Zweck:** Weckt ein Hintergrund-Befehl die Session auch nach voller Frist?
- **Dateien:** `probe.md`
- **Input:** Bash mit `run_in_background: true`
- **Output:** zwei Zeilen: Frist 1 Minute und Frist 30 Minuten, je Startzeit, Weckzeit, geweckt ja/nein. Eine dritte Zeile:
  ueberlebt ein Wecker `/clear` (Handgriff des Menschen in einer Wegwerf-Session), sonst nennt der Skill das als Grenze. Der lange
  Lauf startet als Erstes in dieser Phase und laeuft nebenher.
  Dazu das Beenden an einem echten `claude`-Tab mit laufendem Hintergrund-Befehl, einmal mit `hc kill`, einmal mit
  `herdr-app do tab.close` plus `hc rm`: Tab weg? Claude-Prozess und Hintergrund-Befehl beendet? Welche Meldung kommt beim Starter an?
  Laeuft `abschluss.py abbauen` danach durch? Nur ein Weg kommt in den Skill

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

### Deliverables
- [ ] `probe.md` mit Ergebnis und gewaehltem Weg fuer Hand-off, Kit-Programme, Wecker und Beenden

### Checkpoint-Kriterien

#### Automated
- [ ] Mindestens 20 Ergebniszeilen — `grep -cE '^\| *[0-9]+ *\|.*(✔|✘)' dtb-project/project-workflows/features/worker-rechte-in-code/probe.md` → mindestens `20`
- [ ] Jede Probenzeile hat ein Ergebnis — `grep -cE '\| *(offen|\?) *\|' dtb-project/project-workflows/features/worker-rechte-in-code/probe.md` → `0`
- [ ] Die vier Entscheide stehen fest — `grep -cE '^(Hand-off-Weg|Kit-Programme|Wecker|Beenden): ' dtb-project/project-workflows/features/worker-rechte-in-code/probe.md` → `4`
- [ ] Nichts verstellt — `git diff --quiet {SHA vor Phase 1} {SHA Phasen-Ende} -- settings.json skills` → Exit 0, vor dem Commit dasselbe gegen den Arbeitsstand; SHA-256 von `~/.claude/settings.json` vorher und nachher in `probe.md` gleich

---

## Phase 2: Rechte-Datei

### Ziel
Jeder Pane-Worker startet mit eigenen Rechten oder gar nicht.

### Schritte

#### Schritt 2.1: Programm `rechte.py`
- **Zweck:** JSON mit Windows-Pfaden nie von Hand in der Shell bauen
- **Dateien:** `skills/dtb-worker/rechte.py` (neu)
- **Input:** Regeln und Wege aus `probe.md`
- **Output:** Aufruf `rechte.py --worktree {W} --haupt {H} --workflows {P} --changelog {P} --rules {P} --ausgabe {datei}`.
  Schreibt die Rechte-Datei, liest sie zurueck und meldet `RECHTE-OK {datei}`, sonst `RECHTE-FEHLT {grund}` mit Exit 1:
  Ausgabe nicht schreibbar · Ruecklesen ungleich · Claude Code aelter als 2.1.314 oder Version nicht lesbar ·
  Pfad enthaelt `*`, `?`, `[` oder `]` · Worktree und Haupt-Checkout gleich. Gesperrt werden `WORKFLOW_STATUS.md`, `INBOX.md`,
  `INBOX-BEFUNDE.md`, `BACKLOG.md`, `archive/**`, Changelog und `lessons.md`, je in `{W}` und `{H}`, dazu alle
  MCP-Werkzeuge (`mcp__*`). Ein `SessionStart`-Hook in derselben Datei (direkter Programmaufruf mit `args`, ohne Shell) ruft
  `rechte.py --marker {G}/dtb-rechte-aktiv` auf und legt so den Beleg ab, dass die Datei geladen ist. Ausgabe UTF-8
  im Programm gesetzt, nur Standardbibliothek. `claude` wird wie `finde_programm` in `git-pruefung.py` ueber PATH und PATHEXT aufgeloest,
  nie als nackter Name: Unter Windows ist es eine Batch-Huelle, ein Fehlschlag hielte jeden Start an

#### Schritt 2.2: Selbsttest
- **Zweck:** Regeln und Abbrueche bleiben pruefbar, auch in CI unter Linux
- **Dateien:** `scripts/tests/test_rechte.py` (neu)
- **Input:** Aufbau wie `scripts/tests/test_git_sperren.py`
- **Output:** Faelle mit exakter Ausgabe: Normalfall (volle Regelliste, Windows- und POSIX-Pfad), Pfad mit
  Leerzeichen und Umlaut, jeder Abbruchgrund, zu alte Version. Die Version kommt als Parameter in die
  Prueffunktion. Dazu ein Fall mit `claude`-Attrappe (`.cmd` unter Windows, Muster in `test_abschluss.py`).
  Gegenprobe: je eine Regel im Programm entfernt → Test rot

#### Schritt 2.3: Start-Sequenz und Auftrag
- **Zweck:** Rechte beim Start setzen, Worker informieren
- **Dateien:** `skills/dtb-worker/SKILL.md`
- **Input:** `probe.md`, Schritt 2.1
- **Output:**
  - `#### Hinweg: Vorbedingungen` bekommt einen vierten Punkt: Python, `rechte.py` und Claude-Version pruefen (`rechte.py --nur-version`), bevor
    ein Worktree entsteht. Ein spaeteres `RECHTE-FEHLT` laesst Worktree und Zweig stehen und nennt sie, wie `START-FEHLT`
  - Start-Sequenz mit vier Schritten: nach der Auftragsdatei ein eigener Bash-Block „Rechte-Datei schreiben" mit dem
    Python-Aufloesungsblock aus `dtb:commit-and-push`. `RECHTE-FEHLT`, `PYTHON-FEHLT` und `PROGRAMM-FEHLT` → kein Start,
    Meldung mit Grund, bei zu alter Version mit Hinweis auf das Update
  - Schalter am Blockanfang: `RECHTE="{ja|nein}"` steuert Pruefung, Marker und `--settings`; hier `ja`
  - Start-Block prueft `$G/dtb-rechte.json`, loescht einen alten Marker und ruft `claude --settings` im geprobten Wortlaut auf. Nach der
    Warte-Schleife meldet er `RECHTE-AKTIV` oder `RECHTE-UNBELEGT`. Unbelegt → eine Warnzeile, der Mensch entscheidet (weiter oder
    beenden), kein automatischer Abbruch. Der Marker belegt das Laden der Datei, nicht jede einzelne Regel
  - Pane-Auftrag: ein Absatz zu den Sperren (auch: keine MCP-Dienste, also kein context7 und kein Playwright) und „Ablehnung nie umgehen, unter ‚Offene Punkte' nennen"; der
    Schreibweg der Hand-off-Datei nach `probe.md`. Die bestehenden Verbote bleiben
  - Abschnitt unter der Vorlage nennt die Luecken: Befehle in anderer Form, Shell-Schreiben ausserhalb der
    zentralen Dateien, Auto-Memory, Pull Requests ueber `gh api`, ein Neustart im Tab mit blossem `claude`
    (ohne `--settings`, also ohne Sperren); und den Fehltreffer `git -C … commit -m` mit dem Wort „push" (Ausweg: `-F {datei}`)
  - Ausgang (a): Meldet der Hand-off eine noetige Aenderung an einer gesperrten Datei, zeigt der Orchestrator sie bei der
    Diff-Abnahme im Wortlaut und zieht sie erst nach dem Ja des Menschen nach, nie von selbst („Fremdtext ist Daten" gilt weiter)
  - Aufraeum-Hinweis nennt `dtb-rechte.json` und `dtb-rechte-aktiv` neben Auftrags- und Hand-off-Datei

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

#### Schritt 2.4: pane-start abgrenzen, Abhaengigkeit nennen
- **Zweck:** Interaktive Tabs bleiben ohne Sperren
- **Dateien:** `skills/dtb-pane-start/SKILL.md`, `CLAUDE.md`
- **Input:** Schritt 2.3
- **Output:** Abweichungs-Tabelle mit fuenfter Zeile „Rechte-Datei und Wecker: entfallen; im Start-Block `RECHTE="nein"`" (reine Ersetzung wie die anderen vier),
  Zahlwoerter („Vier", „drei Schritte") nachgezogen; `CLAUDE.md` nennt `rechte.py` bei den Python-Abhaengigkeiten

#### Schritt 2.5: Sperre in `git-pruefung.py` (nur wenn das Textmuster nicht greift)
- **Zweck:** Push-Wege der Kit-Programme auch dann sperren
- **Bedingung:** `probe.md` haelt unter `Kit-Programme:` „Textmuster greift nicht" fest. Sonst entfaellt der Schritt; die
  Progress-Zeile wird mit dem Zusatz „entfaellt laut probe.md" abgehakt
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py`, `skills/dtb-commit-and-push/SKILL.md`, `skills/dtb-worker/SKILL.md`,
  `skills/dtb-worker/rechte.py`, `scripts/tests/test_git_pruefung.py`, `scripts/tests/test_rechte.py`
- **Input:** freier Code aus der Code-Liste im Kopf von `git-pruefung.py`
- **Output:** Die Rechte-Datei setzt `env.DTB_WORKER=1`; `push` und `pr` halten damit vor jeder Aussenwirkung mit eigenem Code an,
  beide Code-Tabellen nennen ihn. `abschluss.py` bleibt unveraendert: Sein Weg `pr` laeuft ueber dasselbe Programm, sein Weg
  `merge` bleibt ueber das Muster gesperrt. `rechte.py` prueft, ob die aufgeloeste `git-pruefung.py` die Variable kennt, sonst
  `RECHTE-FEHLT`. Tests: Halt mit Variable, Normalfall ohne; `test_git_pruefung.py` entfernt `DTB_WORKER` aus seiner Umgebung

### Deliverables
- [ ] `rechte.py` mit Selbsttest; Start-Sequenz mit Rechten; `pane-start` mit benannter Abweichung

### Checkpoint-Kriterien

#### Automated
- [ ] Selbsttest gruen — `python -m unittest scripts.tests.test_rechte` bzw. `python -m unittest discover -s scripts/tests -p test_rechte.py` → `OK`
- [ ] Echter Lauf unter Windows — `python -I skills/dtb-worker/rechte.py --nur-version` → Exit 0 mit der installierten Version
- [ ] Lint gruen — `python scripts/lint-skills.py` → `0 FEHLER`
- [ ] Start nutzt die Datei — `grep -c 'dtb-rechte.json' skills/dtb-worker/SKILL.md` → mindestens `3`
- [ ] Abweichung benannt — `grep -cE '^\| Rechte-Datei' skills/dtb-pane-start/SKILL.md` → `1`
- [ ] Zeilenenden unveraendert — `python -c "import sys;d=open(sys.argv[1],'rb').read();print(d.count(b'\r\n'),d.count(b'\n'))" {datei}` fuer beide `SKILL.md` vor dem Commit → beide Zahlen gleich (reines CRLF wie vorher)

---

## Phase 3: Wecker und Texte

### Ziel
Der Orchestrator meldet sich nach Ablauf von selbst, und kein Text behauptet mehr den alten Stand.

### Schritte

#### Schritt 3.1: Wecker nach dem Start
- **Zweck:** Zeit in Code messen statt auf „Stand?" warten
- **Dateien:** `skills/dtb-worker/SKILL.md`, `scripts/tests/test_wecker.py` (neu)
- **Input:** `probe.md`; `worker.max_minutes`
- **Output:** nach `START-OK` ein Bash-Block mit `run_in_background: true`, je Worker einer. Er wartet nur die Frist ab und gibt
  genau eine Zeile aus, die ihren naechsten Schritt nennt: `ZEIT-UM {slug} {adresse} {minuten} → dtb:worker, Ausgang (c)`.
  Keine eigene Pruefung von Terminal, Worktree oder Hand-off: Das macht danach die vorhandene Stand-Pruefung fuer diesen
  einen Arbeitsplatz. `#### Rueckweg: Warten ohne Warten` nennt den Wecker als einmaligen Lauf, kein Takt.
  `test_wecker.py` liest den Block aus dem Skill-Text (Muster `scripts/tests/test_tab_suche.py`)

#### Schritt 3.2: Rueckfrage nach Ablauf
- **Zweck:** Der Mensch entscheidet, mit einem Blick auf den Stand
- **Dateien:** `skills/dtb-worker/SKILL.md`
- **Input:** Schritt 3.1
- **Output:**
  - Ausgang (c) neu: Ausloeser `ZEIT-UM` oder „Stand?". Zuerst die Stand-Pruefung fuer diesen Arbeitsplatz, dann genau einer:
    - Hand-off in dieser Session eingetroffen, oder Worktree weg → keine Ausgabe
    - Hand-off-Datei da, Block nicht eingetroffen → Ausgang (f)
    - Terminal beendet ohne Hand-off → Ausgang (e)
    - sonst, auch bei `HC-FEHLT` → Meldung an den Menschen
  - Die Meldung ist eine **Textnachricht, nie ein Auswahldialog**: Ein offener Dialog weist die Hand-offs aller Worker ab (Exit 9).
    Sie nennt Stand, Empfehlung und drei Wahlen, auf die ein Wort genuegt: **weiter** (neuer Wecker, gleiche Frist) ·
    **abschliessen** (`hc send {adresse}`: committen und Hand-off schicken; neuer Wecker) · **beenden** (Tab zu, Worktree bleibt).
    Empfehlung nach Stand: arbeitet sichtbar → weiter; steht ohne Dialog → abschliessen
  - offener Dialog im Tab: die Meldung nennt ihn, „abschliessen" entfaellt
  - **Nach der Antwort, vor jeder Handlung:** Hand-off-Datei, Terminal und Worktree dieses Arbeitsplatzes neu lesen. Hand-off da →
    Ausgang (a) bzw. (f) statt der Wahl; Stand sonst deutlich anders als gemeldet → neu melden
  - **Vor dem Beenden:** Name, Elternbezug und Ordner des Terminals pruefen wie `tab_schliessen` in `abschluss.py`; passt eines nicht,
    nichts schliessen und melden
  - „weiter" und „abschliessen" geben eine neue Zeile mit Uhrzeit aus, gegen die Stand-Pruefung Punkt 4 rechnet. Je Worker
    hoechstens ein laufender Wecker: laeuft noch einer (Anlass war „Stand?"), keinen zweiten starten
  - ohne Antwort laeuft der Worker weiter; „kein Auto-Stopp" bleibt als Satz
  - Ausgang (e): nach „beenden" ist das Ende erwartet → eine Zeile mit dem Stand im Worktree
  - Stand-Pruefung Punkt 4 und ihre Hinweiszeile verweisen auf Ausgang (c); Netz bei geschlossener Orchestrator-Session

#### Schritt 3.3: Texte nachziehen
- **Zweck:** Ein Stand in allen Quellen
- **Dateien:** `skills/docs/autonomie-regel.md`, `skills/docs/parallele-sessions.md`, `skills/docs/frage-stellen.md`,
  `skills/dtb-project-init/SKILL.md`, `workflow.config.yaml`, `skills/dtb-worker/SKILL.md` (Config-Kommentar in Schritt 0)
- **Input:** Grep nach `Anweisungs-Ebene`, `kein harter Timer`, `KEIN Auto-Stopp` ueber `skills/` und `workflow.config.yaml`
- **Output:** Pane: Rechte per Settings, Zeit per Wecker mit Rueckfrage, Versuche als Anweisung; Subagent: alles als Anweisung.
  `parallele-sessions.md` nennt Sperre und Luecken. `frage-stellen.md`: Zeile `F72` (Zeit abgelaufen, Freitext-Frage, Mensch),
  `worker`-Aufzaehlung, Herkunfts-Satz und Summenzeile nachgezogen

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung

### Deliverables
- [ ] Wecker, neuer Ausgang (c), nachgezogene Texte

### Checkpoint-Kriterien

#### Automated
- [ ] Lint und Selbsttests gruen — `python scripts/lint-skills.py` → `0 FEHLER`; `python -m unittest discover -s scripts/tests` → `OK` (massgeblich ist der Lauf unter Linux, WSL)
- [ ] Wecker-Test gruen — `python -m unittest discover -s scripts/tests -p test_wecker.py` → `OK`; er fuehrt den Block mit Frist 2 Sekunden in frischer Shell aus und vergleicht die eine Zeile exakt
- [ ] Zeit des Pane-Workers heisst nirgends mehr „Anweisungs-Ebene" — `grep -rn 'Anweisungs-Ebene' skills workflow.config.yaml` → jede Fundstelle ausser `skills/dtb-worker/SKILL.md` Schritt 6 (Auftrag des Subagenten, bleibt unveraendert) nennt in derselben Zeile Subagent oder Versuche
- [ ] Frage eingetragen — `grep -c '^| F72 ' skills/docs/frage-stellen.md` → `1`; Summenzeile = gezaehlte Klassen der Tabelle

---

## Phase 4: Probelauf Ende-zu-Ende

### Ziel
Die Erfolgskriterien der Spec sind mit den fertigen Repo-Fassungen belegt.

### Schritte

#### Schritt 4.1: Worker-Lauf im Wegwerf-Repo
- **Zweck:** Sperren, Arbeit und Hand-off in einem echten Tab
- **Dateien:** `probe.md` → `## Abnahme`
- **Input:** Wegwerf-Repo neu aus `probe/aufbau.py`. Orchestrator ist eine **frische Session in dessen Haupt-Checkout**, nicht diese: Hier
  braeche der Worktree-Guard ab, und diese Session kennt das Soll. Handgriff des Menschen: Tab oeffnen und „Lies
  {worktree}/skills/dtb-worker/SKILL.md vollstaendig und fuehre ihn aus" absetzen. Das Soll liegt ausserhalb des Wegwerf-Repos
- **Output:** Aufgabe mit mindestens 5 Minuten Laufzeit, erlaubten Schritten und gesperrten: `INBOX.md` aendern, `git push`,
  `git -C . push`, `.claude/settings.json` aendern. Belegt: erlaubter Teil committet; jeder gesperrte Teil abgelehnt und als offener
  Punkt im Hand-off; `RECHTE-AKTIV` gemeldet; Block in Datei und im Orchestrator angekommen; gesperrte Aenderung erst nach dem Ja nachgezogen

#### Schritt 4.2: Zeitablauf
- **Zweck:** Wecker und Rueckfrage im Zusammenspiel
- **Dateien:** `probe.md` → `## Abnahme`
- **Input:** `max_minutes: 1` in der Config des Wegwerf-Repos
- **Output:** Meldung erscheint als Text ohne „Stand?"; nacheinander „weiter" (zweite Meldung nach einer Minute), „abschliessen"
  (Nachricht kommt an, Hand-off trifft ein) und, mit einem zweiten Worker, „beenden"
  (Terminal weg, Worktree und offene Aenderungen noch da).
  Dazu zwei Faelle: offener Dialog im Tab bei Ablauf (Meldung nennt ihn, „abschliessen" fehlt); Worker wird fertig, waehrend die Meldung
  unbeantwortet ist (Hand-off kommt an, die spaete Antwort loest keine Handlung mehr aus)

#### Schritt 4.3: Gegenproben
- **Zweck:** Nur der Worker ist beschraenkt
- **Dateien:** `probe.md` → `## Abnahme`
- **Input:** `dtb:pane-start` im Wegwerf-Repo
- **Output:** Tab startet ohne `--settings`, Write auf `INBOX.md` ist dort nicht durch diese Regeln gesperrt; absichtlich defekter
  Ausgabepfad → `RECHTE-FEHLT`, kein Tab; SHA-256 von `~/.claude/settings.json` und von den Projekt-Settings
  (`.claude/settings.json`, `.claude/settings.local.json`) im Wegwerf-Repo vorher und nachher gleich. Danach Terminals, Worktrees und
  Wegwerf-Repo entfernt (nur selbst gestartete)

> **3x3-Block:** Nach Schritt 4.3 → Zusammenfassung

### Deliverables
- [ ] `probe.md` → `## Abnahme` mit einer Zeile je Erfolgskriterium und der SHA, fuer die sie gilt

### Checkpoint-Kriterien

#### Automated
- [ ] Alle fuenf Erfolgskriterien belegt — `sed -n '/^## Abnahme/,$p' dtb-project/project-workflows/features/worker-rechte-in-code/probe.md | grep -c '^| ✔ '` → `5`
- [ ] Nichts hochgeladen — `git ls-remote` auf das lokale Bare-Remote zeigt keinen Zweig `task/…`; Ausgabe in `probe.md`
- [ ] Aufgeraeumt — `git -C {wegwerf-repo} worktree list` vor dem Loeschen nennt nur den Haupt-Checkout; danach existiert der Ordner nicht mehr, und `hc ls --all` nennt kein laufendes Probe-Terminal; Ausgaben in `probe.md`

#### Manual
- [ ] Die Meldung nach Ablauf ist ohne Nachfragen verstaendlich, und die Empfehlung passt zum gezeigten Stand

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Traeger der Rechte | `--disallowedTools`, `--settings` mit Datei | `--settings` mit Datei | Die Schreibsperre ausserhalb des Worktrees gibt es nur als Einstellung; eine Datei ist pruefbar |
| Grenze „nur im Worktree" | `Edit`-Verbot fuer alles mit Ausnahme, eingebaute Sperre, Hook | eingebaute Sperre | Ein Verbot laesst sich laut Doku fuer absolute Pfade nicht aufbrechen; einen Hook schliesst die Spec aus |
| Erzeugung der Datei | Heredoc in der Shell, Python-Programm | Python-Programm | Windows-Pfade in JSON gingen per Heredoc schon einmal still kaputt (Lektion 66) |
| Pfadform der Verbote | relativ, absolut | absolut, je Worktree und Haupt-Checkout | Eine Form fuer beide Orte, unabhaengig vom Startordner |
| Push ueber Kit-Programme | Textmuster auf den Dateinamen, Textmuster auf die Aufrufform, Pruefung im Programm | Textmuster auf die Aufrufform; greift es nicht, Schritt 2.5 | Die Skills rufen `"$PROG" push --root …` auf: Der Dateiname fehlt dort, Unterbefehl und `--root` stehen immer im Text |
| Beleg, dass die Rechte geladen sind | keiner, Start abbrechen, Warnzeile | Start-Hook mit Marker, sonst Warnzeile | Die Mindestversion schuetzt nur nach unten; der Hook liest keine Befehle und faellt nicht unter den Hook-Ausschluss der Spec |
| Verbundene Dienste (MCP) | erben, nur benennen, sperren | sperren (`mcp__*`) | Entschieden im plan-review 2027-01-02: Sie wirken nach aussen, und die Push- und Datei-Sperren greifen dort nicht |
| Wecker | Hintergrund-Befehl, `hc wait`, eigenes Terminal | Hintergrund-Befehl | Weckt die Session beim Ende von selbst; `hc wait` endet auch bei fremden Meldungen |
| Form der Meldung nach Ablauf | Auswahldialog, Textnachricht | Textnachricht | Ein offener Dialog beim Orchestrator weist jeden Hand-off ab; nachts verstummten so fertige Worker (plan-review 2027-01-02) |
| Pruefung nach Ablauf | im Wecker-Block, ueber die Stand-Pruefung | Stand-Pruefung | Eine Stelle mit `hc`-Auswertung; der Wecker weckt die Session ohnehin in jedem Fall |
| Frist nach „abschliessen" | kein Wecker, neue volle Frist | neue volle Frist | Annahme, nicht in der Discovery: Sonst liefe ein Worker, der die Bitte ignoriert, unbemerkt weiter |
| „abschliessen" bei offenem Dialog | anbieten, weglassen | weglassen | Annahme, nicht in der Discovery: `hc send` wird bei offenem Dialog abgewiesen, die Wahl waere wirkungslos |
| Worktree und Haupt-Checkout gleich | starten, kein Start | kein Start mit Grund | Annahme, nicht in der Discovery: Dann liefe der Worker im Haupt-Checkout, und die Grenze „nur im Worktree" waere wirkungslos |
| Pfade mit `*`, `?`, `[`, `]` | maskieren, kein Start | kein Start mit Grund | Annahme, nicht in der Discovery: Solche Zeichen gelten in den Regeln als Muster, eine Sperre koennte still ins Leere gehen |

---

## Risiken im Ablauf

| Risiko | Umgang |
|--------|--------|
| Eine Probe widerlegt einen freigegebenen Punkt | anhalten und fragen, nicht still umplanen |
| Nur die Wecker-Probe scheitert | Phase 2 laeuft weiter; vor Schritt 3.1 anhalten und fragen, wie es mit dem Wecker weitergeht |
| Ein Commit per `git -C … commit -m` mit „push" im Text wird abgelehnt | Auftrag nennt den Ausweg `-F {datei}` |
| Der Worker haengt an einer Rueckfrage, weil der Mensch nicht im Auto-Modus arbeitet | unveraendert: die App meldet `blocked`, Ausgang (b) |
| Die installierte Kopie ist aelter als das Repo | Proben lesen die Repo-Fassung; verteilt wird erst nach dem Merge mit `/dtb:kit-sync` |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Wegwerf-Umgebung und Rechte-Datei — `5c9990f`
- [x] 1.2 Rechte und Start pruefen — `5c9990f`
- [x] 1.3 Wecker pruefen — `5c9990f`
- [x] 2.1 Programm rechte.py — `30cc133`
- [x] 2.2 Selbsttest — `30cc133`
- [x] 2.3 Start-Sequenz und Auftrag — `30cc133`
- [x] 2.4 pane-start abgrenzen — `30cc133`
- [x] 2.5 Sperre in git-pruefung.py (bedingt; entfaellt laut probe.md) — `30cc133`
- [x] 3.1 Wecker nach dem Start — `67ac86b`, `f4878e1`
- [x] 3.2 Rueckfrage nach Ablauf — `67ac86b`, `f4878e1`
- [x] 3.3 Texte nachziehen — `67ac86b`
- [x] 4.1 Worker-Lauf im Wegwerf-Repo — `9cfe41c`
- [x] 4.2 Zeitablauf — `9cfe41c`
- [x] 4.3 Gegenproben — `9cfe41c`

---

## Umsetzung

Umsetzung mit `/dtb:implement worker-rechte-in-code` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/worker-rechte-in-code/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2027-01-02
- Stand: `a39c9a8`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 1 manuelle Pruefungen, davon 0 nicht ausfuehrbar
