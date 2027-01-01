---
name: dtb:commit-and-push
description: >-
  Use when: "committen", "commit and push", "pushen", "Aenderungen einchecken",
  "commit-and-push", "commit + push". Guided routine commit+push: groups paths by
  their real git root (rev-parse --show-toplevel, not config.repos), runs the shared
  check program git-pruefung.py before staging and for the push, proposes a repo-style
  message, commits with hard safety rules (never --force/--no-verify/--amend) and
  translates every stop code into a question. Repos with pull_request: true upload
  their default branch through a pull request instead of a direct push.
disable-model-invocation: true
argument-hint: "[optional: Repo-Name oder Pfad]"
allowed-tools: Read, Glob, Grep, Bash, AskUserQuestion
pipeline:
  stage: monitoring
  after: null
  next: null
  consumes: [workflow.config.yaml]
  produces: []
---

# Routine-Commit & Push

Du committest und pushst Aenderungen als gefuehrten Routine-Ablauf — die sonst
unbegleitetste Stelle im Workflow. Kern: **Repo-Grenzen kommen aus git selbst**
(`git rev-parse --show-toplevel`), nicht aus `config.repos`. Dadurch verhaelt sich der
Skill in Monorepos (ein `.git`, mehrere Pakete), Poly-Repos (mehrere `.git`),
Einzel-Repos und config-losen Verzeichnissen automatisch korrekt.

> **Abgrenzung:** Dies ist der **Routine-Pfad** ausserhalb des Phasen-Rhythmus.
> Verifikationsgebundene Phasen-Commits macht `dtb:implement` (mit SHA-Rueckschreibung
> in `## Progress`); seine eigenen Pfade (Session-Log, Status, Lektionen …) committet
> `dtb:workflow-checkpoint` selbst.
> Dieser Skill beruehrt **kein** `## Progress` und schreibt **keine** SHA zurueck
> (kein `Edit`/`Write`).

## Pruefprogramm `git-pruefung.py`

Alle Stopps vor Commit und Push entscheidet ein Programm, nicht dieser Text:
`skills/dtb-commit-and-push/git-pruefung.py` (Unterbefehle `commit-check`, `push`
und `pr`, dazu `pfade` nur fuer den Checkpoint, je eine Zeile `CODE {n} {kurzgrund}` auf stdout, Details auf stderr, ein Musterwert wird nie
ausgegeben). Die Red-Flag- und Inhaltsmuster stehen als benannte Listen im Programmkopf —
die eine Quelle. Aufloesung in **jedem** Bash-Block neu (eigene Shell, Wiederholung ist
Absicht):

```bash
PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
[ -n "$PY" ] || { echo PYTHON-FEHLT; exit 0; }
PROG="$HOME/.claude/skills/dtb-commit-and-push/git-pruefung.py"
[ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-commit-and-push/git-pruefung.py"; }
[ -f "$PROG" ] || { echo PROGRAMM-FEHLT; exit 0; }
"$PY" -I "$PROG" {unterbefehl} --root "{root}" …
```

Reihenfolge: zuerst die installierte, drift-gepruefte Kopie; die Fassung unter `skills/` im Projekt
nur als Rueckfall im Kit-Repo selbst (erkannt an `skills/dtb-kit-sync/SKILL.md`) — in einem
Zielprojekt wird eine Datei an diesem Pfad nie ausgefuehrt. Python: zuerst `python3`, dann
`python`, je nur ab Version 3.7. `PROGRAMM-FEHLT` oder `PYTHON-FEHLT` → **Abbruch** mit
`⛔ Pruefprogramm fehlt (git-pruefung.py) → /dtb:kit-sync` — kein Rueckfall auf eine Pruefung
im Text, nie ein Commit ohne Pruefung.

> **Gegen-Hinweis (Kopplung):** `git-pruefung.py` wird von `dtb:workflow-checkpoint` Schritt 5b,
> `dtb:worker` („Abschluss", Unterbefehl `pr`, aufgerufen von `skills/dtb-worker/abschluss.py`, das
> das Programm als Modul laedt — die genutzten Namen stehen dort in `VERTRAG`) und `dtb:implement` (Ritual Punkt 3, Unterbefehl
> `commit-check`) mitgenutzt — Pfad, Unterbefehle und Exit-Codes nur mit allen vier Seiten aendern. Den
> Unterbefehl `pfade` (eigene und fremde Aenderungen je Root) nutzt nur `dtb:workflow-checkpoint`; seine feste
> Menge `EIGENE_PFADE` folgt dessen Frontmatter `produces` — aendert sich eines, das andere mitziehen. Die Schalter `--ohne-sichtbarkeit` und `--bestaetigt` setzen
> nur dieser Skill und `dtb:worker` (der Mensch hat den Push selbst aufgerufen, die Arbeit
> abgenommen bzw. den Stopp bestaetigt); der Auto-Push des Checkpoints setzt sie nie.

## Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

- **Vorhanden:** die Pfade aus `config.repos` (`repo.path`) sind der **Startpunkt** der
  Root-Ermittlung (Schritt 1) — NICHT die Repo-Grenze selbst.
- **Nicht vorhanden:** kein Abbruch. Startpunkt ist das aktuelle Verzeichnis (`.`).
  Der Skill laeuft in jedem Git-Verzeichnis, auch ohne DTB-Config.

Optionales Argument → nur diesen einen Startpunkt verwenden. Aufloesung: ist es ein **Pfad**
(enthaelt `/` oder `\` bzw. existiert als Verzeichnis), direkt nutzen; ist es ein **Repo-Name**,
in `config.repos` nach `repo.path` aufloesen. Ohne Config wird das Argument als Pfad
interpretiert; loest ein Name mangels Config nicht auf → melden und abbrechen (nicht raten).

## Schritt 1: Repo-Roots ermitteln (git-Realitaet, nicht Config)

`config.repos` ist Poly-Repo-gepraegt; ein Monorepo listet mehrere Pakete als getrennte
Eintraege, die sich **ein** `.git` teilen. Deshalb entscheidet git, nicht die Config:

1. **Pro Startpfad** den echten Git-Root bestimmen:
   ```bash
   git -C {path} rev-parse --show-toplevel
   ```
   - Nicht-Git-Pfad (Kommando schlaegt fehl) → melden und diesen Pfad **ueberspringen**
     (kein Abbruch der uebrigen).
2. **Pfad-Normalisierung vor dem Gruppieren (Windows):** `rev-parse` liefert
   Forward-Slashes. Vergleiche Roots **case-insensitiv auf dem Laufwerksbuchstaben** und
   mit einheitlichen Trennzeichen, damit zwei Startpfade desselben Roots nicht
   faelschlich als zwei Roots gelten (sonst kehrt der Doppel-Commit zurueck).
3. **Nach eindeutigem Root gruppieren/deduplizieren.** Die Menge der eindeutigen Roots
   ist die Arbeitsmenge — **pro Root laeuft der Ablauf (Schritte 2 ff.) genau einmal**.
   - Beispiel Monorepo: `config.repos` = `pkp-frontend` + `pkp-backend` → beide melden
     `…/pkp` → **1 Root** → 1 Commit/Push (nicht zwei).
   - Beispiel Poly-Repo: getrennte `.git` → n Roots → n Ablaeufe.

Gib die ermittelte Root-Menge kompakt aus (welche Startpfade zu welchem Root gehoeren),
bevor es weitergeht.

## Schritt 2: Status je Root + Sonderzustaende

Fuer jeden eindeutigen Root **parallel** den Ist-Zustand erheben:
```bash
git -C {root} status --short
git -C {root} status -sb
git -C {root} diff --stat
git -C {root} log --oneline -3
```

Dann je Root das Pruefprogramm (Block aus „Pruefprogramm" oben) mit
`commit-check --root "{root}"` — ohne `--pfad` prueft es alle geaenderten und untracked
Pfade, also genau das, was `add -A` in Schritt 4 stagen wuerde. Der Code entscheidet:

| Code | Verhalten |
|------|-----------|
| `11` Merge, Rebase, Cherry-Pick oder Revert laeuft | **abbrechen** fuer diesen Root, melden (erst abschliessen oder abbrechen — der Mensch) |
| `12` detached HEAD | **abbrechen** fuer diesen Root (kein Push-Ziel), melden |
| `10` Red-Flag · `13` Inhalts-Treffer | weiter zu Schritt 3 (Rueckfrage) |
| `2` Aufruffehler | melden, Root ueberspringen |
| `0` | regulaerer Ablauf: `add -A` → **Commit nur, wenn danach etwas gestaged ist** (sonst ueberspringen, kein Leer-Commit) → **Push nur, wenn lokal ahead ODER gerade committet**. Ist am Ende nichts zu committen und nichts zu pushen (clean & up-to-date) → „nichts zu tun". Fuehrt der Weg ueber den Pull Request (Schritt 6), dort **immer** `pr` aufrufen, auch ohne neuen Commit: ein frueherer Lauf kann noch offen sein, `30` heisst dann „nichts zu tun" |

Zeige den Status je Root knapp (Branch, Anzahl Aenderungen, ahead/behind), dann weiter mit dem
Ablauf (Schritte 3 ff.) fuer alle nicht abgebrochenen Roots.

## Schritt 3: Red-Flag- und Inhalts-Treffer (vor dem Staging)

Der Default-Stage ist `git add -A` (Schritt 4) — er staged **blind alles**. Deshalb ist der
`commit-check` aus Schritt 2 die **einzige** Barriere gegen versehentlich eingecheckte
Secrets und Grossdateien. Welche Namen, Groessen und Inhaltsmuster zaehlen, steht in den
benannten Listen im Programmkopf von `git-pruefung.py` — erweitert wird dort, nicht hier.
`.gitignore`-ausgeschlossene Pfade sind kein Treffer (das Programm fragt git).

Ablauf pro Root mit Code `10` oder `13`:
1. **STOPP & Rueckfrage** (nie automatisch mitstagen): die Pfade aus stderr zeigen
   (bei `13` Datei:Zeile und Musterart — den Wert selbst gibt das Programm nie aus) und fragen,
   ob das bewusst gewollt ist. Hier entscheidet der Mensch.
2. **Nach Bestaetigung:** das Programm hat in einem Lauf alle Pfade geprueft, beide Pruefungen
   auch fuer die Red-Flag-Pfade (`13` hat Vorrang, stderr nennt die Treffer beider) — ein reines
   `10` heisst also: Inhalt sauber. Alle gezeigten Pfade bestaetigt → weiter mit 3; sonst die
   ungewollten Pfade aus dem Commit nehmen und erneut `commit-check`. Erneuter Treffer
   → wieder Punkt 1.
3. Code `0` → die zu stagenden Pfade zur Sicht auflisten, dann Schritt 4.

## Schritt 4: Staging + Commit-Message-Vorschlag

1. **Stagen (Routine-Default):**
   ```bash
   git -C {root} add -A
   ```
   Danach `git -C {root} status --short` zeigen, damit der Nutzer den Index sieht.
   `.gitignore`-Pfade bleiben ungestaged — das ist korrekt.
2. **Message vorschlagen (Repo-Stil):** aus `git -C {root} log --oneline -5` den Stil ableiten
   (Sprache, Conventional-Commits-Praefix o. ä.). Format:
   - Titel: imperativ, knapp, ohne Punkt am Ende, kein Emoji
   - optionaler Body: 2-5 Bullets „was + warum", nur wenn der Titel nicht reicht
3. **Bestaetigungs-Muster:** Vorschlag zeigen, dann
   die Bestaetigung als **blockierende Auswahlfrage** einholen (AskUserQuestion-Tool; Optionen:
   `Committen & pushen` / `Message anpassen` / `Abbrechen`) — NICHT als Freitext-Aufforderung
   („passt") im Chat: eine Freitext-Bestaetigung wird uebersehen, der Lauf versandet still und
   die Arbeit bleibt ungesichert — genau das Risiko, das dieser Skill beseitigen soll
   (Abnahme-Befund 2026-07-30). Bei `Message anpassen`: Korrektur uebernehmen, erneut fragen.
   **Erst nach Bestaetigung** committen. Kein Commit ohne Bestaetigung.

## Schritt 5: Commit (harte Sicherheitsregeln)

> **Sicherheitsregeln — dupliziert aus `dtb:implement` (Ritual P7).** Kein Import-Mechanismus
> zwischen Skills (je eigenstaendige SKILL.md); der Skill muss autark sicher sein, auch
> config-los ohne `implement`-Kontext. **Format-Kopplung:** Aenderst du die Regeln hier,
> die Formulierung in `dtb:implement` (Ritual P7) mitziehen — dort ist der reziproke
> Gegen-Hinweis gesetzt, die Kopplung ist von beiden Enden sichtbar.

- **NIE** `--force`, `--no-verify`, `--amend` oder Signing-Bypass. **NIE** Force-Push auf
  `main`/`master`.
- **Hook schlaegt fehl** → nicht mit `--no-verify` umgehen: Fehler zeigen, Ursache fixen
  (z. B. Lint), einen **NEUEN** Commit machen (kein `--amend` — der vorige entstand nicht).
- Die Git-Sperren im Settings-Seed setzen dieselben Verbote in Claude Code durch, soweit das
  Projekt sie traegt — sie ersetzen diese Regeln nicht. Trifft die Sperre den Befehl selbst:
  nie umformulieren (`git -c`, `sh -c`, Skript), sondern dem Menschen melden. Trifft sie nur die
  Commit-Nachricht: Nachricht im selben Bash-Aufruf in eine `mktemp`-Datei schreiben (ausserhalb
  des Repos, nie unter `.git/`) und `git -C {root} commit -F` nutzen.
- **Shell-agnostisch**, mehrzeilige Message:
  - Bash-heredoc:
    ```bash
    git -C {root} commit -m "$(cat <<'EOF'
    <Titel>

    <Body falls noetig>
    EOF
    )"
    ```
  - reiner PowerShell-Kontext: Here-String (`git -C {root} commit -m @'…'@`, schliessendes
    `'@` auf Spalte 0); kein PowerShell-`&&`-Chaining.

## Schritt 6: Push + Sammel-Summary

**Vor dem Push je Root** Ziel zur Sicht zeigen (kein harter Routine-Stopp):
```bash
git -C {root} rev-parse --abbrev-ref HEAD          # aktueller Branch
git -C {root} config --get branch.<branch>.remote  # Tracking-Remote (falls vorhanden)
git -C {root} log @{u}.. --oneline                 # zu pushende Commits (nur bei gesetztem Upstream; fehlt er → Edge Case "kein Tracking-Branch")
```
Anzeigen: Ziel-Remote + Branch + Commit-Range.

**Weg waehlen (je Root):** Ueber den Pull Request (`### Weg ueber den Pull Request` unten) geht es nur,
wenn **beides** gilt: `pull_request: true` am `config.repos`-Eintrag dieses Roots UND der
Standard-Branch ist ausgecheckt. Nur bei gesetztem Schalter abfragen, den Namen nennt GitHub selbst:
```bash
git -C {root} ls-remote --symref origin HEAD | awk '/^ref:/ {sub("refs/heads/", "", $(2)); print $(2)}'
```
Keine Ausgabe → nicht raten und nicht pushen: `⚠ GitHub nicht erreichbar — alles bleibt lokal committet`.
In jedem anderen Fall (Schalter fehlt oder `false`, oder ein anderer Branch) gilt der direkte Push —
bei `pull_request: true` immer mit dem Zusatz `--pull-request`. Dieser Skill merkt einen Arbeits-Branch
nie zur Uebernahme vor; hat ein frueherer Lauf von `dtb:worker` ihn vorgemerkt (Pruefung rot oder noch
offen), stoppt das Programm mit Code 27, damit keine nicht abgenommene Arbeit auf den Standard-Branch
kommt. Abgenommene Arbeit uebernimmt `dtb:worker` („Abschluss").

**Direkter Push — das Programm pusht selbst** (Block aus „Pruefprogramm" oben):
`push --root "{root}" --ohne-sichtbarkeit`, dazu `--deploy-on-push`, wenn `deploy_on_push: true`
am `config.repos`-Eintrag dieses Roots steht (Zuordnung `repo.path` → Root wie Schritt 1).
`--ohne-sichtbarkeit`, weil der Aufruf dieses Skills selbst die Zustimmung zum Push ist — ein
oeffentliches Repo oder ein Ziel ohne GitHub ist hier kein Stopp (den Schalter setzen nur dieser
Skill und `dtb:worker`). Eine verdeckte Umleitung der Push-URL bleibt auch mit Schalter ein Stopp (Code 24) —
bestaetigbar nach Rueckfrage, siehe Tabelle.
Das Programm pusht genau den geprueften Branch (`git push origin HEAD:refs/heads/{ziel}`), nie
`--force`. Den Code uebersetzen, nie die git-Ausgabe selbst deuten:

| Code | Verhalten |
|------|-----------|
| `0` | gepusht — Kurzgrund (`{alt}..{neu} ({n} Commits) → {remote}/{branch}`, bei neuem Branch `{neu} ({n} Commits, neuer Branch) → …`) in die Summary |
| `30` nichts zu pushen | Summary-Zeile, kein Fehler |
| `21` fremdes Remote (nicht genau ein Remote `origin`, oder Ziel nicht `origin`) | **Auffaelligkeits-Stopp:** Remotes und Ziel zeigen, rueckfragen. Nach `ja`: erneut `push … --bestaetigt 21` (nur dieser Stopp entfaellt; alle uebrigen Pruefungen und der explizite Refspec gelten, der Code wird wieder nach dieser Tabelle uebersetzt) |
| `20` kein Tracking-Branch | Ziel zeigen (`{remote}/{branch}`, neuer Remote-Branch gleichen Namens) und rueckfragen. Nach `ja`: erneut `push … --bestaetigt 20` — das Programm pusht mit `-u` und setzt den Upstream; alle uebrigen Pruefungen gelten, nie ein `git push` am Programm vorbei |
| `22` non-fast-forward (Remote divergiert) | **NIE** `--force`. Lage zeigen, `git pull --rebase` vs. `git pull` (merge) vorschlagen — **Nutzer entscheidet** |
| `24` Push-URL umgeleitet (`insteadOf`/`pushInsteadOf`) | **Auffaelligkeits-Stopp:** eingetragenes und tatsaechliches Ziel aus stderr zeigen (Host/Pfad, nie Zugangsdaten), dazu `git -C {root} config --get-regexp "^url\."`, und rueckfragen („Push geht an {tatsaechlich} — gewollt?", z.B. ein eigener Kurzalias). Nach `ja`: erneut `push … --bestaetigt 24 --bestaetigt-ziel "{tatsaechlich}"` — genau der Wert der gezeigten `tatsaechlich:`-Zeile (bei vorher bestaetigten Stopps alle zusammen). Das Programm pusht nur an dieses Ziel; hat es sich inzwischen geaendert, kommt wieder `24` → neu zeigen und fragen. Steht dort `<nicht lesbar>`: nicht bestaetigbar, der Mensch klaert die Konfiguration. Nie ein `git push` am Programm vorbei |
| `24` mehrere Push-URLs | kein Push. `git -C {root} remote -v` zeigen; der Mensch klaert die Konfiguration (nicht bestaetigbar: gepusht wuerde an alle) |
| `25` Live-Deploy (`deploy_on_push`) | rueckfragen („Push loest ein Live-Deploy aus — jetzt pushen?"). Nach `ja`: erneut `push … --bestaetigt 25` (bei vorher bestaetigtem 21 beide: `--bestaetigt 21 --bestaetigt 25`) — nie ein `git push` am Programm vorbei |
| `11` / `12` | wie Schritt 2 (abbrechen fuer diesen Root) |
| `26` Push abgelehnt | erste Fehlerzeilen (stderr) zeigen, kein Wiederholungsversuch |
| `27` Branch ist zur Uebernahme vorgemerkt (nur mit `--pull-request`) | Nichts ist hochgeladen, der Commit bleibt lokal. Link zeigen und den Weg nennen: Diff-Abnahme, dann der Abschluss in `dtb:worker` aus der Hauptsession — er laedt den Stand in denselben Pull Request. Nur wenn der Mensch ohne Uebernahme hochladen will, nimmt **er** die Vormerkung zurueck (Befehl auf stderr), danach dieser Skill erneut |
| `43` / `44` (nur mit `--pull-request`) | GitHub nicht erreichbar bzw. Ziel ist kein GitHub-Repo: nichts hochgeladen, Grund zeigen, kein Ausweichweg |

### Weg ueber den Pull Request (`pull_request: true`, Standard-Branch)

`pr --root "{root}" --ohne-sichtbarkeit` statt `push` (gleicher Block, gleiche Zusatzschalter
`--deploy-on-push` und `--bestaetigt`). Das Programm macht den ganzen Weg: hochladen nach
`upload/{standard}`, Pull Request anlegen oder den offenen weiterverwenden, Uebernahme vormerken,
hoechstens 5 Minuten warten, `{standard}` lokal nachziehen. GitHub uebernimmt erst bei gruener Pruefung.
**Zeitgrenze des Bash-Aufrufs fest auf 600 Sekunden setzen** (`timeout: 600000`), sonst bricht er mitten
im Warten ab. Vorher eine Zeile: `→ Pull Request nach {standard}, Pruefung laeuft (bis zu 5 Minuten)`.

| Code | Verhalten |
|------|-----------|
| `0` | uebernommen und lokal nachgezogen — Kurzgrund in die Summary |
| `30` | nichts hochzuladen und nichts nachzuziehen — Summary-Zeile, kein Fehler |
| `40` Pruefung rot | Nichts ist uebernommen. Grund zeigen: Name und Link aus stderr, dazu `gh run view {run-id} -R {owner/repo} --log-failed` (beide Werte stehen im Link: `github.com/{owner/repo}/actions/runs/{run-id}`). Dann unterscheiden: **Inhalt falsch** → Behebung anbieten und auf `ja` warten; die Korrektur ist normale Arbeit ausserhalb dieses Skills, danach dieser Skill erneut — neuer Commit, derselbe Pull Request. **Infrastruktur gestoert** (z.B. `pip install` scheitert, Runner faellt aus) → Neustart anbieten, nach `ja` in dieser Reihenfolge: Zahl aus `gh run view {run-id} -R {owner/repo} --json attempt` merken → `gh run rerun {run-id} -R {owner/repo} --failed` → dieselbe Abfrage, bis die Zahl hoeher ist → erst dann erneut `pr`, sonst zaehlt noch das alte Ergebnis. Unklar → als Inhalt behandeln. Die Uebernahme bleibt vorgemerkt; den Befehl zum Zuruecknehmen aus stderr mit anzeigen |
| `41` Konflikt | anhalten, Kurzgrund **und** stderr (Dateien, Grund) zeigen — „Merge laeuft noch, von Hand abbrechen" steht nur im Kurzgrund. **Der Mensch entscheidet**, wie zusammengefuehrt wird. Nichts selbst aufloesen |
| `42` wartet noch | Link und Stopp-Befehl aus stderr zeigen, dazu `aelterer roter Lauf`, falls genannt — er kann der Grund fuers Warten sein. Die Uebernahme bleibt vorgemerkt und laeuft auf GitHub weiter → spaeter erneut `/dtb:commit-and-push`, das zieht lokal nach |
| `43` GitHub nicht erreichbar, nicht angemeldet oder Aufruf abgelehnt | Grund aus stderr zeigen, kein Ausweichweg. Beginnt der Kurzgrund mit „GitHub nicht erreichbar", ist **in diesem Aufruf** nichts hochgeladen; der Stand eines frueheren Aufrufs kann noch vorgemerkt oder schon uebernommen sein. Sonst liegt der Stand **schon auf GitHub** (in `upload/{standard}`, evtl. mit offenem Pull Request) — das so sagen und den Link zeigen, falls stderr einen nennt. Nicht angemeldet → der Mensch tippt `! gh auth login`; sonst spaeter erneut aufrufen |
| `44` Voraussetzung fehlt | Grund zeigen. Die Einstellung auf GitHub aendert der Mensch — oder er setzt `pull_request` auf `false` |
| `45` uebernommen, lokal nicht nachgezogen | Kurzgrund **und** stderr zeigen (z.B. offene Aenderungen); ist er behoben, spaeter erneut aufrufen |
| `46` gestoppt: Pull Request geschlossen oder mit einem anderen Stand uebernommen, Vormerkung zurueckgenommen oder offener Pull Request nicht vorgemerkt; dieser Stand nicht uebernommen | melden mit Kurzgrund und Link; der Mensch klaert, warum. Nur nach seinem `ja` erneut `pr … --bestaetigt 46` — das merkt wieder vor (nach dem Schliessen in einem neuen Pull Request) |
| `47` Notizen noch nicht hochgeladen | betrifft nur `pr --branch` (`dtb:worker`); hier nicht zu erwarten → Commits aus stderr zeigen; sie zuerst hochladen, indem dieser Skill auf dem Standard-Branch im Haupt-Checkout laeuft |
| `48` Branch steht nicht auf dem abgenommenen Commit | betrifft nur `pr --branch` (`dtb:worker`); hier nicht zu erwarten → melden |
| `22` `upload/{standard}` abgelehnt | Auf GitHub liegt dort ein Stand, der hier fehlt (z.B. von einem zweiten Rechner). `git -C {root} log --oneline HEAD..origin/upload/{standard}` zeigen, der Mensch entscheidet. **NIE** `--force` |
| `2` / `11` / `12` / `21` / `24` / `25` / `26` | wie in der Tabelle oben bzw. Schritt 2; nach einem `ja` erneut `pr … --bestaetigt {n}` statt `push` |

**Verbote:** nie `gh pr merge --admin`, nie Schutz, Regeln oder Repo-Einstellungen auf GitHub aendern
(hoechstens vorschlagen), nie ein Weg am Programm vorbei. Ist die Pruefung selbst defekt, oeffnet nur
der Mensch die Sperre, von Hand auf GitHub.

**Notweg — die einzige Ausnahme, nur im Kit-Repo und nur nach dem `ja` des Menschen:** Ist die
installierte Kopie des Programms defekt (Code `2` mit Fehlertyp auf stderr oder gar keine `CODE`-Zeile),
die Repo-Fassung starten: `"$PY" -I skills/dtb-commit-and-push/git-pruefung.py pr --root . --ohne-sichtbarkeit`
(fuer einen Arbeits-Branch zusaetzlich `--branch {branch} --stand {abgenommener-commit}`). Ist auch sie defekt, dem Menschen diese
Befehle zum Selbstausfuehren geben: `git push origin {branch}:{kopf}`,
`gh pr create --base {standard} --head {kopf} --fill`, `gh pr merge {nr} --auto --merge` — `{kopf}` ist
`upload/{standard}` fuer den Standard-Branch, sonst der Branch-Name. Der Schutz bleibt dabei aktiv.

### Abschluss des Laufs

**Heterogener Diff** (mehrere Themen im selben Commit): als Routine-Werkzeug flaggen — Hinweis
„fuer getrennte Historie manuell aufteilen", kein Auto-Split.

**Sammel-Summary** (ein Block ueber alle bearbeiteten Roots):
```
✓ {root}: {commit-hash} {titel} — {N} Dateien — Push {lokal→remote range} | Pull Request: {kurzgrund}
… (weitere Roots)
○ {root}: nichts zu tun (clean & up-to-date)   |   uebersprungen (detached HEAD)
```
Untracked `.gitignore`-Pfade kurz erwaehnen, falls vorhanden („N in .gitignore, unveraendert — OK").

---

## Wichtig

- **git-Realitaet schlaegt Config:** Repo-Grenzen IMMER aus `rev-parse --show-toplevel` +
  Gruppierung, nie aus der Zahl der `config.repos`-Eintraege. Ein Commit pro eindeutigem Root.
- **Kein `## Progress`, keine SHA:** dieser Skill traegt bewusst keine SHA in Plaene zurueck
  (`allowed-tools` ohne `Edit`/`Write`) — das ist `dtb:implement` (Phasen-Ritual).
- **Sicherheitsregeln unverhandelbar:** nie `--force`/`--no-verify`/`--amend`/Signing-Bypass;
  nie Force-Push auf `main`/`master`. Hook rot → fixen + NEUER Commit.
- **Schutz nie umgehen:** kein `gh pr merge --admin`, keine Aenderung an Regeln oder
  Einstellungen auf GitHub; bei `pull_request: true` fuehrt nur `pr` auf den Standard-Branch.
- **Routine, aber nicht blind:** `commit-check` (Schritt 2/3) laeuft immer vor `add -A`;
  ohne Pruefprogramm kein Commit.
- **Kompakt & Deutsch:** Ausgaben knapp; alle Texte auf Deutsch.

## Verwandte Skills

- `/dtb:implement` — verifikationsgebundene Phasen-Commits mit SHA-Rueckschreibung (nicht Routine)
- `/dtb:workflow-checkpoint` — committet seine eigenen Pfade selbst (Schritt 5b, gleiches
  Pruefprogramm); dieser Skill bleibt der Weg fuer Code-Commits und der Rueckfallweg nach
  einem ⚠-Stopp des Checkpoints
