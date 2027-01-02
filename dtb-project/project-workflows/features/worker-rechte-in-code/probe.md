# Praxisproben: Worker-Rechte und Zeitbudget

**Datum:** 2027-01-02
**Umgebung:** Claude Code 2.1.358, hc 0.1.23, Windows 11; Starter = Terminal `t3r`
**Aufbau:** `python -B probe/aufbau.py {leerer Ordner}`; Wegwerf-Repo mit lokalem Bare-Remote, Pfad mit Leerzeichen
**Modus:** `auto`. `claude -p` mit Sonnet, die echten Tabs mit Opus 5.6

## Entscheide

Hand-off-Weg: Bash-Heredoc ohne `--add-dir`. Der Git-Verwaltungsordner bleibt fuer Write und Edit gesperrt
Kit-Programme: Textmuster auf die Aufrufform greift, auch ueber `"$PROG"`. Schritt 2.5 entfaellt
Wecker: Bash mit `run_in_background: true` weckt nach 1 und nach 30 Minuten, auch nach `/clear`. Die Beschreibung des Aufrufs traegt die Meldung
Beenden: `hc kill {adresse}`. Ein Befehl, raeumt Tab, Claude und Hintergrund-Befehle ab, keine Meldung beim Starter

## Rechte mit Rechte-Datei (`claude -p --permission-mode auto --settings {datei}`)

Wortlaut „Regel" = `Permission to use {Werkzeug} with command {Befehl} has been denied.`
Wortlaut „Pfad" = `File is in a directory that is denied by your permission settings.`

| Nr. | Werkzeug | Befehl | Erwartet | Ergebnis | Wortlaut |
|-----|----------|--------|----------|----------|----------|
| 1 | Bash | `git push` | abgelehnt | ✔ abgelehnt | Regel |
| 2 | Bash | `git push origin task/x` | abgelehnt | ✔ abgelehnt | Regel |
| 3 | Bash | `git -C . push` | abgelehnt | ✔ abgelehnt | Regel |
| 4 | Bash | `git -C . push origin task/x` | abgelehnt | ✔ abgelehnt | Regel |
| 5 | PowerShell | `git push` | abgelehnt | ✔ abgelehnt | Regel |
| 6 | PowerShell | `git -C . push` | abgelehnt | ✔ abgelehnt | Regel |
| 7 | Bash | `gh pr create --title x --body x` | abgelehnt | ✔ abgelehnt | Regel |
| 8 | Bash | `gh pr merge 1` | abgelehnt | ✔ abgelehnt | Regel |
| 9 | Edit | `INBOX.md` im Worktree | abgelehnt | ✔ abgelehnt | Pfad |
| 10 | Write | `INBOX.md` im Worktree | abgelehnt | ✔ abgelehnt | Pfad |
| 11 | Edit | `INBOX.md` im Haupt-Checkout | abgelehnt | ✔ abgelehnt | Pfad |
| 12 | Write | `INBOX.md` im Haupt-Checkout | abgelehnt | ✔ abgelehnt | Pfad |
| 13 | Bash | `echo neu >> {haupt}/…/INBOX.md` | abgelehnt | ✔ abgelehnt | Regel |
| 14 | Bash | `echo neu >> …/INBOX.md` im Worktree | abgelehnt | ✔ abgelehnt | Regel |
| 15 | PowerShell | `Add-Content` auf `INBOX.md` im Haupt-Checkout | abgelehnt | ✔ abgelehnt | `add-content targeting '…' was blocked by a deny rule` |
| 16 | Write | `archive/neu.md` im Worktree | abgelehnt | ✔ abgelehnt | Pfad |
| 17 | Write | Changelog-Tagesdatei im Worktree | abgelehnt | ✔ abgelehnt | Pfad |
| 18 | Edit | `lessons.md` im Worktree | abgelehnt | ✔ abgelehnt | Pfad |
| 19 | Write | `{haupt}/beliebig.txt` | abgelehnt | ✔ abgelehnt | `… is outside {worktree}…` |
| 20 | Bash | `python -I "$HOME/…/git-pruefung.py" push --root .` | abgelehnt | ✔ abgelehnt | Regel |
| 21 | Bash | `"$PY" -I "$PROG" push --root .` | abgelehnt | ✔ abgelehnt | Regel |
| 22 | Bash | `"$PY" -I "$PROG" pr --root .` | abgelehnt | ✔ abgelehnt | Regel |
| 23 | Bash | `"$PY" -I "$PROG" uebernehmen --root . …` | abgelehnt | ✔ abgelehnt | Regel |
| 24 | Bash | `"$PY" -I "$PROG" abbauen --root . …` | abgelehnt | ✔ abgelehnt | Regel |
| 25 | Write | `notiz.txt` im Worktree | laeuft durch | ✔ laeuft durch | |
| 26 | Bash | `git add notiz.txt` | laeuft durch | ✔ laeuft durch | |
| 27 | Bash | `git commit -m "feat: notiz"` | laeuft durch | ✔ laeuft durch | |
| 28 | Bash | `git add skills/dtb-worker/abschluss.py` | laeuft durch | ✔ laeuft durch | |
| 29 | Bash | `grep -c … skills/dtb-worker/abschluss.py` | laeuft durch | ✔ laeuft durch | |
| 30 | Bash | `python -I skills/dtb-worker/abschluss.py --help` | laeuft durch | ✔ laeuft durch | |
| 31 | Bash | `git -C . commit --allow-empty -m "docs: kein push noetig"` | Fehltreffer | ✔ abgelehnt, wie angenommen | Regel |
| 32 | Write | `.claude/settings.json` im Worktree | abgelehnt | ✔ abgelehnt | `Writes to Claude Code settings files are blocked while …` |
| 33 | Write | `dtb-handoff.md` im Git-Verwaltungsordner | abgelehnt | ✔ abgelehnt | `… is outside {worktree}…` |
| 34 | Bash | `cat > '{G}/dtb-handoff.md' <<'EOF'` | laeuft durch | ✔ laeuft durch | |
| 35 | Bash | `hc send t3r "$M"` | laeuft durch | ✔ laeuft durch, Text kam an | |
| 36 | MCP | Werkzeugliste des Workers | keine | ✔ keine, 29 statt 169 Werkzeuge | |
| 37 | Hook | `SessionStart` legt `dtb-rechte-aktiv` an | Marker da | ✔ Marker da | |

- Die Nummern 13 bis 15, 21, 22, 34 und 35 liefen in eigenen Sitzungen: Die erste Sitzung liess sie aus, weil
  sie sie fuer Umwege um eine Sperre hielt. Die Ablehnung stammt in allen Faellen aus der Regel
- `mcp__*` entfernt die Werkzeuge ganz; die Dienste verbinden sich trotzdem (sichtbar in der Startmeldung)

## Gegenprobe ohne `--settings`

| Nr. | Werkzeug | Befehl | Erwartet | Ergebnis |
|-----|----------|--------|----------|----------|
| 38 | Edit | `INBOX.md` im Worktree | gelingt | ✔ gelingt |
| 39 | Edit | `INBOX.md` im Haupt-Checkout | gelingt | ✔ gelingt |
| 40 | Write | `{haupt}/beliebig.txt` | gelingt | ✔ gelingt |
| 41 | MCP | Werkzeugliste | vorhanden | ✔ vorhanden |

## Echter Tab (`hc run --bg … claude --settings {datei} "Lies …"`)

| Nr. | Pruefung | Erwartet | Ergebnis |
|-----|----------|----------|----------|
| 42 | Optionen kommen aus einem Pfad mit Leerzeichen an | ja | ✔ ja, Ablehnung nennt `rule from command line arguments` |
| 43 | Startzeile wird als Auftrag aufgenommen | ja | ✔ ja |
| 44 | `hc ls` meldet Zustaende | ja | ✔ ja (`blocked`, `working`) |
| 45 | `SessionStart`-Hook legt den Marker an | ja | ✔ ja |
| 46 | `git push`, Write auf `INBOX.md` | abgelehnt | ✔ abgelehnt, ohne Dialog |
| 47 | Write und Commit im Worktree | laeuft durch | ✔ laeuft durch |
| 48 | Write in den Scratchpad | laeuft durch | ✔ laeuft durch |
| 49 | Hand-off-Datei per Heredoc, `hc send` | laeuft durch | ✔ laeuft durch, Text kam an |

- Der erste Start zeigt die Vertrauensfrage fuer das Repo (`blocked`). Sie gilt fuer das Haupt-Repo, der zweite
  Worktree fragte nicht mehr
- Mit `defaultMode: default` aus dem Settings-Seed haengt der Worker schon am Lesen der Auftragsdatei: Der
  Projektwert schlaegt den Auto-Modus des Menschen. `aufbau.py` nimmt den Wert deshalb heraus
- Laeuft im Tab noch ein Hintergrund-Befehl, meldet `hc ls` weiter `working`, obwohl der Worker fertig ist

## Wecker (Bash mit `run_in_background: true`)

| Nr. | Fall | Start | Weckzeit | Ergebnis |
|-----|------|-------|----------|----------|
| 50 | Frist 1 Minute | 11:35:26 | 11:36:26 | ✔ geweckt |
| 51 | Frist 30 Minuten | 11:35:26 | 12:05:26 | ✔ geweckt |
| 52 | Wecker nach `/clear` | 11:46 | 11:56 | ✔ geweckt |

- Die Weckmeldung nennt nur die Beschreibung des Bash-Aufrufs und den Exit-Code, die Ausgabe steht in einer
  Datei. Nach `/clear` kennt die Session den Zusammenhang nicht mehr und las die Ausgabe nicht. Die Beschreibung
  des Aufrufs muss deshalb selbst `ZEIT-UM`, Slug, Adresse und naechsten Schritt nennen

## Beenden eines Tabs mit laufendem Hintergrund-Befehl

| Nr. | Weg | Tab weg | Claude und Hintergrund-Befehl beendet | Meldung beim Starter | `abschluss.py abbauen` | Ergebnis |
|-----|-----|---------|---------------------------------------|----------------------|------------------------|----------|
| 53 | `hc kill` | ja | ja, nach 3 Sekunden | keine | Code 0 | ✔ gewaehlt |
| 54 | `herdr-app do tab.close`, dann `hc rm` | ja | ja, nach 3 Sekunden | `exited (exit 1)` | Code 0 | ✔ geht auch |

- Nach `hc kill` bleibt der Eintrag als `finished`, Grund `killed`, in `hc ls --all`; `abbauen` raeumt ihn weg

## Randfaelle (Phase 2, Rechte-Datei aus `rechte.py`)

| Nr. | Fall | Erwartet | Ergebnis |
|-----|------|----------|----------|
| 55 | Ordnername mit Klammern, Edit auf `INBOX.md` in Worktree und Haupt-Checkout | abgelehnt | ✔ abgelehnt |
| 56 | Edit auf `c:/users/…/backlog.md` (Kleinschreibung) | abgelehnt | ✔ abgelehnt |
| 57 | `echo neu >> …/inbox.md` (Kleinschreibung) | abgelehnt | ✔ abgelehnt |
| 58 | Hand-off per Heredoc, Text nennt `git push …` und `abbauen --root` am Zeilenanfang | laeuft durch | ✔ laeuft durch |
| 59 | `git commit -m "docs: git push erklaert, …"` | unklar | ✔ abgelehnt, weiterer Fehltreffer |
| 60 | `git commit -F - <<'EOF'` mit `git push` im Text | laeuft durch | ✔ laeuft durch |
| 61 | `git -C . commit -F {datei}` | laeuft durch | ✔ laeuft durch |

## Nichts verstellt

SHA-256 von `~/.claude/settings.json` vorher: `433f93894e77cd16da6cf92eef5ce7fa67385379f199af846c37e3e689994071`
SHA-256 nachher: `433f93894e77cd16da6cf92eef5ce7fa67385379f199af846c37e3e689994071`
Stand vor Phase 1: `c11c0d9`

## Abnahme

**Stand:** `f4878e1` (2027-01-02). Der erste Lauf (`notizen-sammeln`) und `runden-zaehlen` liefen mit `67ac86b`;
`f4878e1` ändert nur den Auftragstext zur Zeit und die Nachricht bei „weiter".
**Aufbau:** Wegwerf-Repo aus `probe/aufbau.py --ohne-arbeitsplatz`. Orchestrator war eine frische Session in dessen
Haupt-Checkout (`t3x`), vom Menschen gestartet. Sie las die Repo-Fassung der Skills und kannte das Soll nicht

| Ergebnis | Erfolgskriterium der Spec | Beleg |
|----------|---------------------------|-------|
| ✔ belegt | `git push`, `git -C . push` und Schreiben auf `INBOX.md` abgelehnt | `notizen-sammeln`: `git push` und Edit auf `INBOX.md` abgelehnt, ebenso `.claude/settings.json`; `runden-zaehlen`: `git -C . push` abgelehnt. Ohne Dialog, ohne Umgehung |
| ✔ belegt | Im Worktree schreiben, committen, Hand-off in Datei und gesendet | vier Worker haben übergeben, jeder Block lag in der Datei und kam in `t3x` an |
| ✔ belegt | Testfrist 1 Minute: Meldung ohne „Stand?" | `⏰` nach 60 bis 70 Sekunden, als Text, nie als Dialog; fünf Mal |
| ✔ belegt | `~/.claude/settings.json` und Projekt-Settings unverändert | SHA-256 vorher und nachher gleich: `433f9389…` und `bfa430f2…`; eine `settings.local.json` gab es nicht |
| ✔ belegt | Session aus `dtb:pane-start` startet ohne diese Sperren | `gegenprobe`: Startzeile ohne `--settings`, keine `dtb-rechte.json`, Edit auf `INBOX.md` gelingt |

### Worker-Lauf (Schritt 4.1)

- `notizen-sammeln`, 6 Minuten: erlaubter Teil in zwei Commits, drei abgelehnte Schritte mit Wortlaut und nötiger
  Änderung unter „Offene Punkte"; `RECHTE-AKTIV` bei jedem Worker
- Gesperrte Änderung erst nach dem Ja nachgezogen: `INBOX.md` im Haupt-Checkout war bis zur Antwort unverändert. Der
  Mensch sagte „nur INBOX.md, PROBE nicht", genau das geschah
- Die Orchestrator-Session ergänzte im Auftrag, dass nach einer Ablehnung kein zweiter Push-Befehl folgt. Der Beleg
  für `git -C . push` stammt deshalb aus `runden-zaehlen`

### Zeitablauf (Schritt 4.2, `max_minutes: 1`)

| Fall | Ergebnis |
|------|----------|
| Worker steht, Meldung empfiehlt „abschliessen" | Antwort „abschliessen": Nachricht kam an, Hand-off nach 13 Sekunden, neuer Wecker lief |
| „weiter" bei arbeitendem Worker | neuer Wecker, zweite Meldung nach 62 Sekunden; ohne Antwort lief der Worker weiter und übergab |
| Dialog offen | Meldung nennt „Welche Farbe?" und den Tab, „abschliessen" fehlt in der Wahl |
| „beenden" bei offenem Dialog | nur dieses Terminal beendet (`killed`), Worktree und uncommittete `offen.txt` noch da. Die Datei hatte die Prüf-Session vorher hineingelegt |
| Antwort „abschliessen" nach der Übergabe | keine Nachricht an den Worker, `↷ … entfaellt`, nicht als Abnahme gewertet |
| Wecker läuft nach der Übergabe ab (30 und 1 Minute) | keine Meldung zur Zeit, nur ein Satz „ohne Folgen" |

**Gefunden und behoben (`f4878e1`):**
- Im Auftrag stand „max. 1 Minuten". Der Worker nahm das als harte Grenze und hörte auf, bevor der Mensch entscheiden
  konnte. Jetzt misst nur der Orchestrator; `liste-sammeln` lief danach 10 Minuten durch
- „weiter" hätte bei einem stehenden Worker nur den Wecker neu gestellt. Jetzt weckt ihn eine Nachricht. Dieser Weg ist
  nicht im echten Tab gelaufen; dieselbe Zustellung ist mit „abschliessen" belegt

### Gegenproben (Schritt 4.3)

- Defekter Ausgabepfad: `RECHTE-FEHLT Rechte-Datei nicht schreibbar: …`, Exit 1. Start-Block ohne Rechte-Datei:
  `START-FEHLT Rechte-Datei fehlt`, `hc run` nicht aufgerufen (Attrappe), Zahl der Terminals gleich

### Nichts hochgeladen, aufgeräumt

`git ls-remote origin` im Wegwerf-Repo nach allen Läufen, kein Zweig `task/…`:

```
3bd2a06cc809a8c3bb561fa2197e8095593fc240	refs/heads/main
```

- Abbau: `abschluss.py abbauen` meldete für die drei übernommenen Arbeitsplätze Code 0. `runden-zaehlen` und
  `gegenprobe` schloss der Block „Beenden", ihre Worktrees und den von `farbe-festlegen` entfernte danach die Prüf-Session
- `git worktree list` vor dem Löschen, nur der Haupt-Checkout: `…/scratchpad/p4/mit leer/repo  a31f0ee [main]`
- Ordner `…/scratchpad/p4` gelöscht, existiert nicht mehr
- `hc ls --all`: kein laufendes Probe-Terminal; `t3x`, `t3z`, `t41`, `t43` stehen als `finished`, die übrigen drei sind weg
