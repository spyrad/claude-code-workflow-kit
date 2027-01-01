---
name: dtb:kit-sync
description: >-
  Use when: "kit sync", "kit check", "kit installieren", "skills aktualisieren",
  "drift pruefen", "installierte kopien pruefen", "kit updaten". Detects and
  reconciles drift between the kit repo (GitHub) and installed copies under
  ~/.claude using a lock file with content hashes (modes: check/sync/install);
  check also reports, read-only, whether the working project's
  DERIVED_STATE_RULES.md seed differs from the kit version and whether
  Git-Sperren are missing from the project and user settings.
disable-model-invocation: true
argument-hint: "[check|sync|install]"
allowed-tools: Read, Write, Glob, Grep, Bash
pipeline:
  stage: monitoring
  after: null
  next: null
  consumes: [dtb-lock.json, workflow.config.yaml, project-rules/DERIVED_STATE_RULES.md, .claude/settings.json, ~/.claude/settings.json]
  produces: [dtb-lock.json]
---

# Kit-Sync (Distribution)

Du haeltst die installierten Kit-Kopien unter `~/.claude/` mit dem Kit-Repo synchron.
Drei Modi: `check` (read-only Drift-Report), `sync` (kontrollierter Abgleich),
`install` (Erstinstallation/Adoption).

> **Ebenen-Trennung:** kit-sync arbeitet auf der **Maschinen-Ebene** (einmal pro Rechner,
> plus bei Kit-Updates). Projekt-Scaffolding (Ordner, Vorlagen, Regel-Datei, CLAUDE.md)
> ist Sache von `dtb:project-init` — kit-sync schreibt NIE in Zielprojekt-Dateien. Zwei
> Lese-Ausnahmen, beide in check Schritt 6, beide melden nur: `check` liest
> `workflow.config.yaml` des Arbeitsprojekts und vergleicht dessen Regel-Datei mit der
> Kit-Fassung (Seed-Hinweis), und es prueft `.claude/settings.json` des Arbeitsprojekts
> zusammen mit `~/.claude/settings.json` auf fehlende Git-Sperren.

> **Determinismus-Regel:** Alle Vergleiche laufen ueber die festen Kommando-Sequenzen
> in diesem Dokument. Nicht improvisieren, keine alternativen Hash- oder Diff-Methoden.

---

## Referenz 1: Lock-Datei `~/.claude/dtb-lock.json`

Lock und Install-Manifest in EINER Datei. Sie ist die dritte Bezugsgroesse des
Drei-Punkte-Vergleichs: **Repo ↔ Lock ↔ installierte Kopie**.

```json
{
  "version": 1,
  "source": "https://github.com/spyrad/claude-code-workflow-kit.git",
  "sourceType": "github",
  "ref": "master",
  "sourceCommit": "ccc7f9e",
  "localPath": "C:/Users/SpyraD/Desktop/Projekte/claude-code-workflow-kit",
  "updatedAt": "2026-07-08",
  "artifacts": {
    "skills/dtb-workflow-next/SKILL.md": {
      "mode": "synced",
      "target": "~/.claude/skills/dtb-workflow-next/SKILL.md",
      "hash": "0fa49c58c95fc61ca988ed99d51598aa4aa4688b",
      "installedAt": "2026-07-08"
    }
  },
  "seeds": {}
}
```

| Feld | Bedeutung |
|------|-----------|
| `source` | Kanonische Quelle (GitHub-URL) — Wahrheit ist der gepushte Stand von `ref`. Traegt das Kit-Repo `pull_request: true`, heisst „gepusht" ueberall in diesem Skill „uebernommen": ein hochgeladener Branch oder offener Pull Request zaehlt noch nicht |
| `ref` | Default-Branch, beim install **dynamisch erfasst** (nie hartkodieren) |
| `sourceCommit` | Commit-SHA des Repo-Stands beim letzten install/sync |
| `localPath` | Optionaler lokaler Klon als Offline-/Schnellweg |
| `artifacts` | Ein Eintrag pro Klasse-A-Datei, Schluessel = Repo-Pfad |
| `hash` | Hash der installierten Kopie zum Zeitpunkt von install/sync (Referenz 3) |
| `seeds` | Projektlokale Seed-Ereignisse (befuellt von `dtb:project-init`, nicht von kit-sync) |

### Artefakt-Klassen

| Klasse | Repo-Quelle | Globales Ziel | mode | Drift-Check |
|--------|------------|---------------|------|-------------|
| A | `skills/dtb-*/*.md` | `~/.claude/skills/dtb-*/*.md` | synced | ja |
| A | `skills/dtb-*/*.py` | `~/.claude/skills/dtb-*/*.py` | synced | ja |
| A | `agents/*.md` | `~/.claude/agents/*.md` | synced | ja |
| A | `commands/dtb-*.md` | `~/.claude/commands/dtb-*.md` | synced | ja |
| A | `output-styles/dtb-*.md` | `~/.claude/output-styles/dtb-*.md` | synced | ja |
| B | `settings.json` | projektlokal (via project-init) | seed | nein — nie als Drift melden, nie als Ganzes verglichen, nie geschrieben (projekteigen, Abweichung ist Normalfall); `check` meldet nur fehlende **Git-Sperren** (Schritt 6) |
| B | `dtb-project/project-rules/DERIVED_STATE_RULES.md` | projektlokal (via project-init) | seed | nein — nie als Drift melden; `check` meldet eine Abweichung im Arbeitsprojekt als **Seed-Hinweis** (Schritt 6) |

`skills/dtb-*/*.md` sind `SKILL.md` und die Teil-Dateien, auf die sie verweist (flach daneben, ohne
Unterordner). Sie gehoeren zusammen: Ein Skill mit gemischten Staenden arbeitet mit halber Anleitung.

`skills/dtb-*/*.py` sind Hilfsprogramme, die ein Skill zur Laufzeit aufruft (z.B.
`skills/dtb-commit-and-push/git-pruefung.py`, mitgenutzt von `dtb:workflow-checkpoint`, `dtb:worker` und `dtb:implement`) —
gleiches Hash-Verfahren (`kithash`, CR-bereinigt) wie die `.md`-Artefakte. Probe-Suiten und
Messwerkzeuge liegen deshalb im Change-Ordner, nie unter `skills/`: das Muster wuerde sie
sonst nach `~/.claude/` verteilen.

Nicht Teil des Kits: `personas/` (2026-07-23 entfernt — Personas leben im separaten
`oma-personas`-Repo). Nicht in v1: projektlokale Ziele. Klasse B wird weder kopiert noch
im Lock gefuehrt; die Regel-Datei verteilt `dtb:project-init`.

---

## Referenz 2: Hashing (verbindlich)

```bash
kithash() { tr -d '\r' < "${1}" | git -c core.autocrlf=false hash-object --stdin; }
```

Begruendung (Spike 2026-07-08): `git hash-object` allein ist **config-abhaengig** —
mit autocrlf=true normalisiert es, mit false nicht. `tr -d '\r'` + erzwungenes
`core.autocrlf=false` liefert auf jeder Maschine denselben Hash; LF- und CRLF-Kopien
mit gleichem Inhalt gelten damit korrekt als identisch.

---

## Referenz 3: Quelle beschaffen (feste Sequenz)

```bash
SRC="{scratchpad}/kit-src"
rm -rf "$SRC"
git clone --depth 1 "{source}" "$SRC"          # bei Erfolg: Online-Stand
REF=$(git -C "$SRC" symbolic-ref --short HEAD)  # Default-Branch dynamisch
COMMIT=$(git -C "$SRC" rev-parse --short HEAD)
```

- `sourceType: local-path` → `source` ist ein lokaler Klon-Pfad; die Sequenz ist
  identisch (git warnt harmlos, dass `--depth` bei lokalen Klonen ignoriert wird),
  KEIN Offline-Fallback-Vermerk im Report
- Clone schlaegt fehl (offline/Auth) UND `localPath` existiert → `SRC="{localPath}"`,
  im Report kennzeichnen: `Quelle: localPath (offline-Fallback — Stand kann vom
  GitHub-Stand abweichen)`
- Clone schlaegt fehl UND kein localPath → Meldung ausgeben und den Lauf regulaer
  beenden (das IST das definierte Ende dieses Randfalls — kein Fehlerzustand,
  kein leerer Report): `Quelle nicht erreichbar. Netzverbindung pruefen oder
  localPath im Lock hinterlegen.`
- Nach Abschluss des Laufs: `rm -rf "{scratchpad}/kit-src"` (Scratch aufraeumen)

---

## Modus: check (read-only)

### Sequenz

1. **Lock lesen:** `~/.claude/dtb-lock.json`. Fehlt es oder ist es kein gueltiges JSON
   → Randfall 1/10 (siehe Tabelle), Ende.
2. **Quelle beschaffen** (Referenz 3).
3. **Repo-Bestand erfassen:** alle Klasse-A-Dateien im `$SRC` gemaess Klassen-Tabelle
   auflisten — woertlich die fuenf Muster `skills/dtb-*/*.md`, `skills/dtb-*/*.py`,
   `agents/*.md`, `commands/dtb-*.md`, `output-styles/dtb-*.md` —, je `kithash` berechnen.
   Lesefehler abfangen statt einen Leer-Hash zu werten (in der Pipe zaehlt sonst nur der
   Exit von `git hash-object`): `H=$(set -o pipefail; kithash "$f") || { echo
   "WERKZEUG-FEHLSCHLAG: $f nicht einlesbar"; exit 1; }` — Werkzeug-Fehlschlag, kein Datenbefund.
4. **Pro Repo-Datei klassifizieren** (R = Repo-Hash, L = Lock-Hash, K = Hash der
   installierten Kopie):

| Vergleich | Zustand |
|-----------|---------|
| R = L = K | synchron |
| R ≠ L, K = L | **Update verfuegbar** (Repo ist weitergezogen) |
| R = L, K ≠ L | **lokal geaendert** (Kopie weicht ab) |
| R ≠ L, K ≠ L, K = R | **Lock veraltet** (Kopie wurde manuell aktualisiert, z.B. cp am Skill vorbei) |
| R ≠ L, K ≠ L, K ≠ R | **Konflikt** (beide Seiten geaendert) |
| Lock-Eintrag vorhanden, Kopie am `target` fehlt | **fehlt** |
| Datei im Repo, KEIN Lock-Eintrag (Kopie egal) | **neu** — "neu" hat Vorrang vor "fehlt": ohne Lock-Eintrag gibt es kein `target`, das fehlen koennte |

5. **Verwaiste Kopien** (zwei Quellen, beide → **verwaist**):
   - Lock-Eintraege, deren Repo-Pfad in `$SRC` nicht mehr existiert (deckt auch
     Artefakte ohne dtb-Praefix ab, z.B. geloeschte `agents/*.md`)
   - `dtb-*`-Dateien in den vier Zielverzeichnissen (skills/, agents/, commands/,
     output-styles/ unter `~/.claude/`) ohne Repo-Entsprechung und ohne
     Lock-Eintrag (Altbestand, z.B. umbenannter Skill oder Teil-Datei; die Heuristik deckt sich mit den
     Praefix-Klassen-Mustern `skills/dtb-*/*.md`, `skills/dtb-*/*.py`, `commands/dtb-*`
     und `output-styles/dtb-*.md` — `agents/*.md` ohne Praefix wird ueber die
     Lock-Eintrags-Quelle oben abgedeckt)
   Nutzer-eigene Dateien OHNE dtb-Praefix und OHNE Lock-Eintrag (z.B. fremde Agents)
   werden ignoriert — sie gehoeren nicht dem Kit.
6. **Seed-Hinweis (read-only, kein Drift):** Die Regel-Datei `DERIVED_STATE_RULES.md` ist
   ein Klasse-B-Seed — einmal pro Projekt verteilt, danach von keinem Drift-Check
   beobachtet. Global verteilte Skills setzen aber laufend neuere Abschnitte voraus; ein
   Projekt mit altem Seed laeuft dann still auf veralteten Regeln (Feldbeleg 2026-11-03:
   vier Monate Rueckstand bei „53 synchron"). Deshalb vergleicht `check` die Regel-Datei
   des **Arbeitsverzeichnisses** (= Projekt-Root, von dem aus kit-sync gestartet wurde) mit
   der Kit-Fassung. `settings.json` wird nicht als Ganzes verglichen (projekteigen) — dort
   meldet `check` nur fehlende Git-Sperren (zweiter Block unten). Fester
   Block — eigene Shell, `{SRC}` durch den Quellpfad aus Referenz 3 ersetzen (frischer
   Klon bzw. `localPath` beim Offline-Fallback):

   ```bash
   SRC="{SRC}"
   kithash() { tr -d '\r' < "${1}" | git -c core.autocrlf=false hash-object --stdin; }
   LOCK="$HOME/.claude/dtb-lock.json"
   LP="$(grep -o '"localPath"[[:space:]]*:[[:space:]]*"[^"]*"' "$LOCK" 2>/dev/null | sed -E 's/.*"localPath"[[:space:]]*:[[:space:]]*"([^"]*)".*/\1/')"
   [ -d "$LP" ] || LP=""   # toter Pfad (z.B. Lock von anderer Maschine) = wie ohne localPath
   if [ -f skills/dtb-kit-sync/SKILL.md ]; then echo "ZUSTAND=KIT-REPO"; exit 0; fi
   if [ ! -f workflow.config.yaml ]; then echo "ZUSTAND=NICHT-GEPRUEFT"; echo "grund=keine workflow.config.yaml"; exit 0; fi
   RULES=$(awk '/^paths:/{p=1;next} p&&/^[^[:space:]#]/{p=0} p&&/^[[:space:]]+rules:/{sub(/^[^:]*:[[:space:]]*/,""); sub(/[[:space:]]*#.*/,""); gsub(/["\047]/,""); sub(/[[:space:]]+$/,""); print; exit}' workflow.config.yaml)
   [ -n "$RULES" ] || RULES="dtb-project/project-rules"
   P="$RULES/DERIVED_STATE_RULES.md"
   K="$SRC/dtb-project/project-rules/DERIVED_STATE_RULES.md"
   if [ ! -f "$P" ]; then echo "ZUSTAND=NICHT-GEPRUEFT"; echo "grund=keine Regel-Datei unter $P"; exit 0; fi
   [ -s "$K" ] || { echo "WERKZEUG-FEHLSCHLAG: Kit-Seite leer oder fehlt ($K)"; exit 1; }
   [ -r "$P" ] || { echo "WERKZEUG-FEHLSCHLAG: Projekt-Seite nicht lesbar ($P)"; exit 1; }
   HP=$(set -o pipefail; kithash "$P") || { echo "WERKZEUG-FEHLSCHLAG: Projekt-Seite nicht einlesbar ($P)"; exit 1; }
   HK=$(set -o pipefail; kithash "$K") || { echo "WERKZEUG-FEHLSCHLAG: Kit-Seite nicht einlesbar ($K)"; exit 1; }
   if [ "$HP" = "$HK" ]; then echo "ZUSTAND=AKTUELL"; echo "pfad=$P"
   else
     echo "ZUSTAND=WEICHT-AB"; echo "pfad=$P"
     echo "zeilen_projekt=$(wc -l < "$P" | tr -d ' ')"; echo "zeilen_kit=$(wc -l < "$K" | tr -d ' ')"
     echo "localpath=$LP"
   fi
   ```

   Ausgabe: erste Zeile `ZUSTAND=…`, danach **ein Feld pro Zeile** (`schluessel=wert` bis
   zum Zeilenende — Pfade duerfen Leerzeichen enthalten). Eine leere Regel-Datei im Projekt
   ist ein echter Befund (kaputter Seed) und laeuft als `WEICHT-AB` mit `zeilen_projekt=0`;
   Werkzeug-Fehlschlag ist nur eine fehlende/leere Kit-Seite oder ein Lesefehler.

   | Ausgabe | Bedeutung | Report (Seed-Block, Format unten) |
   |---------|-----------|-----------------------------------|
   | `KIT-REPO` | Arbeitsverzeichnis ist das Kit-Repo (oder ein Worktree davon) — die Regel-Datei ist hier die Quelle | eine Zeile „Kit-Repo", kein Vergleich, keine Abhilfe |
   | `NICHT-GEPRUEFT` | keine `workflow.config.yaml` bzw. keine Regel-Datei am aufgeloesten Pfad (`paths.rules`, Fallback `dtb-project/project-rules`) | eine Zeile „nicht geprueft" mit Grund, kein Fehler |
   | `AKTUELL` | Projekt-Seed = Kit-Fassung | Tabellenzeile „aktuell", Schlusszeile laut Report-Format |
   | `WEICHT-AB` | Projekt-Seed ≠ Kit-Fassung | Tabellenzeile mit Zeilenzahlen, Vergleichs- und Uebernahme-Befehl, gekoppelte Schlusszeile |
   | `WERKZEUG-FEHLSCHLAG` | Kit-Seite fehlt/leer oder eine Seite nicht einlesbar | eine Zeile „Seed-Vergleich fehlgeschlagen (Werkzeug-Fehlschlag, kein Datenbefund)" — nie als Abweichung werten, nie als „Alles synchron" |

   **Meldeform „weicht ab" statt „veraltet":** `dtb:project-init` ueberschreibt die
   Regel-Datei bei jeder Verteilung, eine Projekt-Anpassung ist also nicht vorgesehen — der
   Wortlaut behauptet trotzdem nur, was der Vergleich belegt. **Abhilfe ist die Uebernahme
   von Hand** (Befehle im Report): `dtb:project-init` hat keinen Weg „nur Seeds erneuern".
   kit-sync schreibt den Seed NIE selbst — er gehoert dem Projekt. Die Seed-Ausgaenge zaehlen
   nicht in die Drift-Zahlen der Zusammenfassung, `sync` fuehrt nur die Schritte 1-5 aus und
   kennt den Seed-Hinweis nicht.

   **Git-Sperren (read-only, kein Drift):** Der Settings-Seed traegt Sperren und Rueckfragen
   fuer riskante Git-Befehle, erreicht aber nur neue Projekte. Deshalb prueft `check` zusaetzlich,
   ob sie im Arbeitsprojekt oder in den Benutzer-Settings stehen. Der Block laeuft in **jedem**
   Lauf, der Schritt 6 erreicht, auch bei `KIT-REPO` und `NICHT-GEPRUEFT` oben, und braucht keine
   `workflow.config.yaml`. Eigene Shell — die Wiederholung von `SRC` ist Absicht; Python- und
   Programmsuche wie in `dtb:commit-and-push`:

   ```bash
   SRC="{SRC}"
   PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
   [ -n "$PY" ] || { echo "WERKZEUG-FEHLSCHLAG: Python ab 3.7 fehlt"; exit 1; }
   PROG="$HOME/.claude/skills/dtb-kit-sync/git-sperren.py"
   [ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-kit-sync/git-sperren.py"; }
   [ -f "$PROG" ] || { echo "WERKZEUG-FEHLSCHLAG: Pruefprogramm git-sperren.py fehlt, /dtb:kit-sync sync installiert es"; exit 1; }
   OUT=$("$PY" -I "$PROG" --soll "$SRC/settings.json" --projekt . --home "$HOME")
   case "$OUT" in
     GIT-SPERREN=*) echo "$OUT" ;;
     WERKZEUG-FEHLSCHLAG*) echo "$OUT"; exit 1 ;;
     *) echo "WERKZEUG-FEHLSCHLAG: git-sperren.py ohne Ergebnis"; exit 1 ;;
   esac
   ```

   | Ausgabe | Bedeutung | Report (Git-Sperren-Zeile, Format unten) |
   |---------|-----------|------------------------------------------|
   | `GIT-SPERREN=VOLLSTAENDIG` | alle Git-Regeln der Kit-Fassung stehen im Projekt oder in den Benutzer-Settings | keine Zeile |
   | `GIT-SPERREN=FEHLEN` + `fehlend={n}`, `gesamt={m}`, danach je fehlender Regel eine Zeile `deny={regel}` bzw. `ask={regel}` | {n} von {m} Regeln stehen in keiner der beiden Dateien | ⚠-Zeile mit Einfuegeliste, gekoppelte Schlusszeile |
   | `WERKZEUG-FEHLSCHLAG: {grund}` | Python oder Programm fehlt, Kit-Seite ohne Git-Regeln, Settings-Datei nicht lesbar oder kein gueltiges JSON | ⚠-Zeile „nicht geprueft" — nie als „fehlen" werten, nie als „Alles synchron" |

   Regeln des Vergleichs: eine Sperre zaehlt nur in `deny`, eine Rueckfrage in `ask` oder strenger
   in `deny`, `allow` nie. `settings.local.json` wird nicht gelesen; stehen die Regeln nur dort,
   erscheint ein Hinweis zu viel. Auch die Git-Sperren zaehlen nicht in die Drift-Zahlen, `sync`
   kennt sie nicht, und kit-sync traegt sie NIE selbst ein — Settings gehoeren dem Projekt bzw.
   dem Benutzer.
7. **Report ausgeben** (Format fix), Scratch aufraeumen.

### Report-Format (fix)

```
Kit-Sync Check
Quelle: {source} @ {REF} ({COMMIT})   [ggf. "localPath (offline-Fallback)"]
Lock:   {updatedAt}, {N} Artefakte    [N = Anzahl der artifacts-Eintraege im Lock]

Abweichungen:
| Artefakt | Zustand |
|----------|---------|
| {repo-pfad} | {Zustand} |

Zusammenfassung: {N} synchron, {N} Update verfuegbar, {N} lokal geaendert,
{N} Lock veraltet, {N} Konflikt, {N} neu, {N} fehlt, {N} verwaist

{Seed-Block — genau eine der Varianten unten}

{Git-Sperren-Zeile — nur bei FEHLEN oder WERKZEUG-FEHLSCHLAG, Varianten unten}

{Falls Abweichungen} → Abgleich: /dtb:kit-sync sync
{Falls alles synchron UND Seed AKTUELL, KIT-REPO oder NICHT-GEPRUEFT UND Git-Sperren VOLLSTAENDIG} Alles synchron — keine Aktion noetig.
{Falls alles synchron, sonst} Kit-Kopien synchron — {Befunde} (siehe oben).
```

`{Befunde}` nennt jeden zutreffenden Befund, mehrere durch `, ` getrennt, in dieser Reihenfolge:
`Seed weicht ab` (Seed WEICHT-AB) · `Seed-Vergleich fehlgeschlagen` (Seed WERKZEUG-FEHLSCHLAG) ·
`Git-Sperren fehlen` (FEHLEN) · `Git-Sperren nicht geprueft` (Git-Sperren WERKZEUG-FEHLSCHLAG).

Synchrone Artefakte werden NUR gezaehlt, nie einzeln gelistet.

**Seed-Block (aus Schritt 6):**

`AKTUELL`:
```
Seed im Arbeitsprojekt:
| Seed | Zustand |
|------|---------|
| DERIVED_STATE_RULES.md | aktuell |
```

`WEICHT-AB` (`{pfad}`, `{zeilen_*}`, `{localpath}` aus der Ausgabe von Schritt 6, `{COMMIT}`
aus Referenz 3):
```
Seed im Arbeitsprojekt:
| Seed | Zustand |
|------|---------|
| DERIVED_STATE_RULES.md | weicht von der Kit-Fassung ab (Projekt {zeilen_projekt} Zeilen, Kit {zeilen_kit} Zeilen) |

→ Vergleichen: git -C "{localpath}" fetch -q; diff -u "{pfad}" <(git -C "{localpath}" show {COMMIT}:dtb-project/project-rules/DERIVED_STATE_RULES.md)
→ Uebernehmen (der Seed gehoert dem Projekt — kit-sync schreibt ihn nie): git -C "{localpath}" show {COMMIT}:dtb-project/project-rules/DERIVED_STATE_RULES.md > "{pfad}.neu" && mv "{pfad}.neu" "{pfad}" || rm -f "{pfad}.neu"
```
Beide Befehle lesen die **verglichene** Fassung (Commit `{COMMIT}`) aus dem lokalen Klon —
nie dessen Arbeitsbaum, der auf einem anderen Branch oder ungepushtem Stand stehen kann; der
Klon selbst bleibt unveraendert (`fetch` holt nur, im Offline-Fallback schlaegt er harmlos
fehl). Das Schreiben ueber `.neu` + `mv` laesst den Seed bei einem Fehlschlag unangetastet.
Ohne nutzbaren `localPath` (Feld leer oder Verzeichnis fehlt) stehen statt der beiden `→`-Befehle:
`→ Kit-Fassung: dtb-project/project-rules/DERIVED_STATE_RULES.md in {source} @ {COMMIT} — von Hand vergleichen und uebernehmen`

`KIT-REPO`:
```
Seed im Arbeitsprojekt: Kit-Repo — die Regel-Datei ist hier die Quelle, nicht geprueft
```

`NICHT-GEPRUEFT`:
```
Seed im Arbeitsprojekt: nicht geprueft — {grund} im Arbeitsverzeichnis
```

`WERKZEUG-FEHLSCHLAG`:
```
Seed im Arbeitsprojekt: Seed-Vergleich fehlgeschlagen ({Meldung}) — Werkzeug-Fehlschlag, kein Datenbefund
```

**Git-Sperren-Zeile (aus Schritt 6, zweiter Block):**

`FEHLEN` (`{n}`, `{m}` und die Regeln aus der Ausgabe; jede Regel woertlich, eine Liste ohne
fehlende Regel entfaellt):
```
⚠ Git-Sperren: {n} von {m} fehlen — Claude Code haelt Force-Push, --no-verify, --amend, reset --hard und direkten Push hier nicht zuverlaessig auf.

→ Von Hand eintragen, unter "permissions" jeweils oben in die Liste; bestehende Eintraege bleiben stehen. Ist die Liste neu oder leer, beim letzten Eintrag das Komma weglassen.
  In "deny":
    "{regel}",
  In "ask":
    "{regel}",
→ Wohin:
  1. Empfohlen: ~/.claude/settings.json — einmal je Rechner, gilt in allen Projekten, auch ohne Kit.
     Folge: --amend, reset --hard und jeder Force-Push (auch --force-with-lease) sind fuer Claude ueberall gesperrt, kein Projekt kann das aufheben. Jeder direkte git push fragt ueberall nach; in unbeaufsichtigten Laeufen (claude -p, dontAsk) wird er abgelehnt.
     Rueckweg: die Eintraege von Hand wieder entfernen.
  2. Sonst: .claude/settings.json in diesem Projekt — gilt nur hier.
```

`WERKZEUG-FEHLSCHLAG`:
```
⚠ Git-Sperren nicht geprueft: {grund} (Werkzeug-Fehlschlag, kein Datenbefund)
```

---

## Modus: install

Erstinstallation ODER Adoption eines bestehenden Setups (Lock fehlt/wird neu aufgebaut).

### Sequenz

1. **Quelle beschaffen** (Referenz 3). `REF` und `COMMIT` erfassen.
2. **Bestehendes Lock?** Falls gueltiges Lock existiert: Hinweis ausgeben, dass install
   das Lock neu aufbaut (Adoption), und Bestaetigung einholen.
3. **Pro Klasse-A-Datei im Repo** (Ziel gemaess Klassen-Tabelle):
   - **Ziel fehlt** → kopieren, `kithash` der neuen Kopie in den Lock-Eintrag
   - **Ziel existiert, Hash = Repo-Hash** → adoptieren: nur Lock-Eintrag schreiben
   - **Ziel existiert, Hash ≠ Repo-Hash** → **NICHT ueberschreiben**; Hash der
     VORHANDENEN Kopie in den Lock-Eintrag (der naechste check diagnostiziert dann
     korrekt "Update verfuegbar") und Datei in der Abschlussliste unter
     "adoptiert mit Abweichung" auffuehren
4. **Klasse B (Seeds):** wird von install NICHT kopiert — Seeds sind projektlokal und
   Sache von `dtb:project-init`; die `seeds`-Sektion bleibt unberuehrt.
5. **Lock schreiben:** `version`, `source`, `sourceType`, `ref: REF`,
   `sourceCommit: COMMIT`, `localPath` (falls bekannt, z.B. aus altem Lock oder wenn
   die Quelle ein lokaler Klon war), `updatedAt` (heutiges Datum), alle Artefakt-Eintraege.
6. **Abschlussreport:** Anzahl kopiert / adoptiert / adoptiert mit Abweichung;
   Empfehlung `/dtb:kit-sync check` als Verifikation. Scratch aufraeumen.

---

## Modus: sync

Kontrollierter Abgleich nach Drift-Befund. Grundregel: **NIE stillschweigend
ueberschreiben oder loeschen** — aber unkritische Aktionen buendeln, damit der
Normalfall (Updates einspielen) ein einziges Ja ist.

### Sequenz

1. **check-Sequenz ausfuehren** (Schritte 1-5 des check-Modus) — liefert die
   Klassifikation. Alles synchron → `Nichts abzugleichen.`, Ende.
2. **Aktionsliste zeigen, gebuendelt nach Kritikalitaet:**

   **Buendel 1 — unkritisch (EINE Sammel-Bestaetigung fuer alle):**
   | Zustand | Aktion |
   |---------|--------|
   | Update verfuegbar | Repo-Version an `target` kopieren, Lock-Hash aktualisieren |
   | neu | installieren (kopieren + Lock-Eintrag) |
   | fehlt | neu installieren (kopieren, Lock-Eintrag aktualisieren) |
   | Lock veraltet | NUR Lock-Eintrag nachziehen (Kopie ist schon aktuell, keine Datei-Aktion) |

   **Buendel 2 — einzeln bestaetigen (potenziell destruktiv):**
   | Zustand | Aktion |
   |---------|--------|
   | lokal geaendert | einfache Wahl: `Repo-Version uebernehmen / ueberspringen` (kein Diff-Dialog — Entscheidung 2026-07-08) |
   | Konflikt | einfache Wahl: `Repo-Version uebernehmen / ueberspringen` |
   | verwaist | einfache Wahl: `entfernen / behalten` (behalten = bleibt ausserhalb des Locks) |

   **Ein Skill, ein Stand:** Ist in einem Skill-Ordner (`skills/dtb-<name>/`) mindestens eine Datei
   lokal geaendert oder im Konflikt, wandern alle abweichenden Dateien dieses Skills aus Buendel 1
   hierher, und der Mensch entscheidet einmal fuer alle gemeinsam: `Repo-Version fuer alle {n} Dateien
   uebernehmen / alle ueberspringen`. Keine davon laeuft vorab mit — sonst traefe ein neuer Einstieg
   auf alte Teil-Dateien. Nur „Lock veraltet" bleibt in Buendel 1 (keine Datei-Aktion).

3. **Aktionen ausfuehren** in der bestaetigten Reihenfolge; uebersprungene Artefakte
   bleiben unveraendert und erscheinen beim naechsten check erneut.
4. **Lock schreiben:** betroffene Eintraege (`hash`, `installedAt`), `sourceCommit`,
   `updatedAt` aktualisieren.
5. **Abschlussreport (fix):**

```
Kit-Sync Abgleich
  uebernommen:   {N} (Updates/neu/fehlt)
  Lock gepflegt: {N} (Lock veraltet)
  entfernt:      {N} (verwaist)
  uebersprungen: {N}

Verifikation: /dtb:kit-sync check
```

6. Scratch aufraeumen (`rm -rf "{scratchpad}/kit-src"`).
7. **Hat dieser Lauf `skills/dtb-kit-sync/SKILL.md` selbst aktualisiert**, zuletzt diese Zeile zeigen —
   der Lauf folgte noch der alten Fassung und kennt neue Verteil-Muster nicht:
   `→ kit-sync wurde selbst aktualisiert: /dtb:kit-sync sync noch einmal starten`

---

## Randfaelle (kein Abbruch — immer definiertes Verhalten)

| # | Situation | Verhalten |
|---|-----------|-----------|
| 1 | Kein Lock vorhanden | check/sync: Hinweis auf `/dtb:kit-sync install`; kein Abbruch |
| 2 | Kopien vorhanden, aber kein Lock (Bestand) | install adoptiert (Sequenz Schritt 3), ueberschreibt nichts |
| 3 | GitHub nicht erreichbar | localPath-Fallback, sonst Meldung (Referenz 3) |
| 4 | Artefakt im Repo geloescht/umbenannt (auch eine einzelne Teil-Datei eines Skills) | check: "verwaist"; sync bietet Entfernen an (mit Bestaetigung) |
| 5 | Neues Artefakt im Repo | check: "neu"; sync bietet Installation an |
| 6 | Installierte Kopie geloescht | check: "fehlt"; sync bietet Neuinstallation an |
| 7 | Konflikt (beide Seiten geaendert) | melden + einfache Wahl: Repo-Version uebernehmen / ueberspringen (kein Diff-Dialog) |
| 8 | Zeilenenden LF vs. CRLF | durch Hashing-Methode (Referenz 2) kein Drift |
| 9 | Seed-Artefakte veraendert | nie als Drift melden — Bestimmungszweck; nur `check` meldet eine abweichende Regel-Datei im Arbeitsprojekt als Seed-Hinweis (Schritt 6); `settings.json` wird nie als Ganzes verglichen, dort meldet `check` nur fehlende Git-Sperren |
| 10 | Lock korrupt (ungueltiges JSON) | wie "kein Lock" behandeln: Meldung + install (Adoption) anbieten. `check` bleibt dabei strikt read-only (nur melden); die Sicherung nach `dtb-lock.json.bak` (gleicher Ordner) erfolgt erst durch install/sync, unmittelbar bevor das Lock neu geschrieben wird |
| 11 | Kein DTB-Projekt im Arbeitsverzeichnis (keine `workflow.config.yaml` bzw. keine Regel-Datei) | check: Seed-Block „nicht geprueft" mit Grund, kein Fehler; der Drift-Teil und die Pruefung der Git-Sperren laufen unveraendert |
| 12 | check laeuft im Kit-Repo (oder einem Worktree davon) | Seed-Block „Kit-Repo — die Regel-Datei ist hier die Quelle", kein Vergleich (ein Vergleich gegen den gepushten Stand wuerde bei ungepushten Aenderungen faelschlich eine Uebernahme empfehlen); die Git-Sperren werden auch hier geprueft |

---

## Verwandte Skills

- `/dtb:project-health` — prueft Drift als Check 11 (read-only, verweist hierher)
- `/dtb:project-init` — Projekt-Ebene: Scaffolding, Seeds, CLAUDE.md-Bloecke
