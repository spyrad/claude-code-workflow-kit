---
name: dtb:commit-and-push
description: >-
  Use when: "committen", "commit and push", "pushen", "Aenderungen einchecken",
  "commit-and-push", "commit + push". Guided routine commit+push: groups paths by
  their real git root (rev-parse --show-toplevel, not config.repos), runs the shared
  check program git-pruefung.py before staging and for the push, proposes a repo-style
  message, commits with hard safety rules (never --force/--no-verify/--amend) and
  translates every stop code into a question.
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
> `dtb:workflow-checkpoint` selbst; read-only Multi-Repo-Status liefert `dtb:repo-sync`.
> Dieser Skill beruehrt **kein** `## Progress` und schreibt **keine** SHA zurueck
> (kein `Edit`/`Write`).

## Pruefprogramm `git-pruefung.py`

Alle Stopps vor Commit und Push entscheidet ein Programm, nicht dieser Text:
`skills/dtb-commit-and-push/git-pruefung.py` (Unterbefehle `commit-check` und `push`, je
eine Zeile `CODE {n} {kurzgrund}` auf stdout, Details auf stderr, ein Musterwert wird nie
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

> **Gegen-Hinweis (Kopplung):** `git-pruefung.py` wird von `dtb:workflow-checkpoint` Schritt 5b
> mitgenutzt — Pfad, Unterbefehle und Exit-Codes nur mit beiden Seiten aendern. Die Schalter
> `--ohne-sichtbarkeit` und `--bestaetigt` gehoeren nur diesem Skill (der Mensch hat den Push
> selbst aufgerufen bzw. den Stopp bestaetigt); der Auto-Push des Checkpoints setzt sie nie.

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
| `0` | regulaerer Ablauf: `add -A` → **Commit nur, wenn danach etwas gestaged ist** (sonst ueberspringen, kein Leer-Commit) → **Push nur, wenn lokal ahead ODER gerade committet**. Ist am Ende nichts zu committen und nichts zu pushen (clean & up-to-date) → „nichts zu tun" |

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
3. **Bestaetigungs-Muster** (wie `dtb:implement`, Medium hier gehaertet): Vorschlag zeigen, dann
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

**Push — das Programm pusht selbst** (Block aus „Pruefprogramm" oben):
`push --root "{root}" --ohne-sichtbarkeit`, dazu `--deploy-on-push`, wenn `deploy_on_push: true`
am `config.repos`-Eintrag dieses Roots steht (Zuordnung `repo.path` → Root wie Schritt 1).
`--ohne-sichtbarkeit`, weil der Aufruf dieses Skills selbst die Zustimmung zum Push ist — ein
oeffentliches Repo oder ein Ziel ohne GitHub ist hier kein Stopp (der Schalter gehoert nur diesem
Skill). Eine verdeckte Umleitung der Push-URL bleibt auch mit Schalter ein Stopp (Code 24) —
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

**Heterogener Diff** (mehrere Themen im selben Commit): als Routine-Werkzeug flaggen — Hinweis
„fuer getrennte Historie manuell aufteilen", kein Auto-Split.

**Sammel-Summary** (ein Block ueber alle bearbeiteten Roots):
```
✓ {root}: {commit-hash} {titel} — {N} Dateien — Push {lokal→remote range}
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
- **Routine, aber nicht blind:** `commit-check` (Schritt 2/3) laeuft immer vor `add -A`;
  ohne Pruefprogramm kein Commit.
- **Kompakt & Deutsch:** Ausgaben knapp; alle Texte auf Deutsch.

## Verwandte Skills

- `/dtb:implement` — verifikationsgebundene Phasen-Commits mit SHA-Rueckschreibung (nicht Routine)
- `/dtb:workflow-checkpoint` — committet seine eigenen Pfade selbst (Schritt 5b, gleiches
  Pruefprogramm); dieser Skill bleibt der Weg fuer Code-Commits und der Rueckfallweg nach
  einem ⚠-Stopp des Checkpoints
- `/dtb:repo-sync` — read-only Multi-Repo-Status (committet nie)
