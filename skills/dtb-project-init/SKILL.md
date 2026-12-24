---
name: dtb:project-init
description: >-
  Use when: "Projekt initialisieren", "project init", "DTB einrichten",
  "workflow.config.yaml erstellen". One-time project initialization that
  creates workflow.config.yaml and the directory structure.
disable-model-invocation: true
allowed-tools: Read, Write, Bash
pipeline:
  stage: setup
  after: null
  next: [dtb:generate-rules, dtb:project-team, dtb:workflow-resume]
  consumes: []
  produces: [workflow.config.yaml, CLAUDE.md, WORKFLOW_STATUS.md, BACKLOG.md, project-rules/DERIVED_STATE_RULES.md, .claude/settings.json]
---

# DTB Projekt-Initialisierung

Du fuehrst die einmalige Projekt-Initialisierung durch. Ziel: Die Datei `workflow.config.yaml` im Projekt-Root erstellen und die Verzeichnisstruktur anlegen.

---

## Schritt 0: Pruefen

Lies `workflow.config.yaml` im Projekt-Root.

- Falls die Datei **bereits existiert und ausgefuellt** ist: Zeige den aktuellen Inhalt und frage ob ein Update gewuenscht ist.
- Falls die Datei **nicht existiert**: Fahre mit Schritt 1 fort.

**Kit-Installation pruefen (Ebenen-Trennung):** project-init arbeitet auf der
**Projekt-Ebene** und kopiert KEINE globalen Kit-Dateien (Skills, Agents, Commands) —
das ist Sache von `/dtb:kit-sync` (Maschinen-Ebene, einmal pro Rechner).

```bash
ls "$HOME/.claude/dtb-lock.json" 2>/dev/null
```

- Lock fehlt → Hinweis (kein Abbruch): `Kit ist ohne Lock installiert. Empfehlung:
  einmalig /dtb:kit-sync install ausfuehren (adoptiert den vorhandenen Bestand).`
- Lock vorhanden → weiter ohne Meldung. Kein Netzwerk-Check hier — Drift prueft
  `/dtb:kit-sync check` bzw. `/dtb:project-health`.

---

## Schritt 1: Informationen sammeln

Sammle zuerst automatisch was du kannst:

```bash
# Repository-Infos
git remote -v 2>/dev/null
ls package.json pyproject.toml requirements.txt go.mod Cargo.toml Makefile docker-compose.yml 2>/dev/null || true
```

Lies vorhandene Konfig-Dateien (package.json, pyproject.toml, etc.) um Tech-Stack abzuleiten.

Pruefe ob es ein Mono-Repo mit mehreren Unterprojekten ist:
```bash
ls -d */ 2>/dev/null
```

---

## Schritt 2: Interview

Stelle die folgenden Fragen **gebuendelt in einem Block** — nicht einzeln nacheinander. Zeige dabei was du bereits automatisch erkannt hast, damit der Nutzer nur ergaenzen/korrigieren muss.

```
Projekt-Initialisierung — bitte ergaenze/korrigiere:

1. Projektname: [erkannt oder leer]
2. Namespace (fuer Commands/Pfade): [abgeleitet oder leer]
3. Repos (erkannt):
   - [Repo 1]: Pfad, Typ (python/typescript/go/...), Test-Command, Build-Command
   - [Repo 2]: ...
   (oder "single repo" falls kein Mono-Repo)
4. Sonstiges: [Besonderheiten]
```

---

## Schritt 3: workflow.config.yaml schreiben

Erstelle `workflow.config.yaml` im Projekt-Root mit folgendem Format:

```yaml
project_name: "[Projektname]"
namespace: "[namespace]"

paths:
  workflows: "dtb-project/project-workflows"
  changelog: "dtb-project/project-changelog"
  rules: "dtb-project/project-rules"

repos:
  - name: "[Repo-Name]"
    path: "[relativer-pfad]"
    type: "[python|typescript|go|rust|...]"
    test_command: "[test command oder null]"
    build_command: "[build command oder null]"
    auto_push: false       # dtb:workflow-checkpoint Schritt 5b — true = Checkpoint pusht nach seinem Commit; fehlend = false; die Stopps des Pruefprogramms (oeffentlich, fremdes Remote, non-fast-forward …) gelten trotzdem
    deploy_on_push: false  # true = ein Push loest ein Live-Deploy aus → Checkpoint pusht nie, commit-and-push fragt vorher; fehlend = false
    pull_request: false   # true = der Standard-Branch wird nur per Pull Request mit gruener Pflicht-Pruefung beschrieben (dtb:commit-and-push, dtb:worker Abschluss); schlaegt auto_push; fehlend = false

worker:
  max_attempts: 3   # dtb:worker — Versuche pro Task
  max_minutes: 30   # dtb:worker — Minuten pro Task (Anweisungs-Ebene)

parallel:
  default_branch: null  # Worktree-Guard — optional: Branch des Haupt-Checkouts; null = nur Worktree-Check (Verhalten wie ohne Key)

status:
  alter_schwelle_tage: 7  # DERIVED_STATE_RULES §9/§10 — ⏳ fuer offene Aufgaben und Worktrees ab N Tagen

dashboard:
  bei_checkpoint: true  # dtb:workflow-checkpoint Schritt 4b — Dashboard am Session-Ende aktualisieren

lessons:
  schwelle_kb: 80       # dtb:lesson — ab dieser Groesse von lessons.md (KB) Warnung mit Verweis auf dtb:lesson-curate; Dashboard-Fuellstand
  einzeln_pro_lauf: 5   # dtb:lesson-curate — Einzelfaelle je Lauf

plan_review:
  modelle:              # dtb:plan-review — Modell je Rolle; null = Session-Modell erben
    architekt: null
    pragmatiker: null
    senior-dev: null
    betriebs-waechter: null

zweit_pruefer:          # dtb:impl-review, dtb:plan-review — Pruefer aus fremder Modellfamilie (Pi, ohne Werkzeuge)
  aktiv: false          # Standard aus (fehlender Block = aus); erst einschalten, wenn das Modell an echten Commits geprueft ist
  modell: null          # Pi-Modell "anbieter/modell-id" (nur A-Z a-z 0-9 . _ : / -); keine Endpunkte ins Repo
  prompt_praefix: null  # optionaler Vorsatz je Modell, z.B. "/no_think" fuer denkende Modelle
  zeitgrenze_s: 300     # begrenzt den Pruefaufruf; Unteraufrufe (Version, Anmeldung, Modell-Liste) je 30 s
```

**Regeln:**
- `project_name`: Wie der Nutzer es angibt
- `namespace`: Kurzform, lowercase, fuer Pfade und Commands (z.B. "dtb", "myapp")
- `paths`: Immer relativ zum Projekt-Root, Standard ist `dtb-project/project-workflows` und `dtb-project/project-changelog`
- `repos`: Pro Unterprojekt/Repo ein Eintrag. Bei Single-Repo nur ein Eintrag mit `path: "."`
- `repos[].pull_request`: Optional (Default `false` bei fehlendem Key — Bestandsprojekte ohne den Key sind gueltig). `true` nur fuer ein GitHub-Repo, in dem Auto-Merge, Merge-Commits und eine Pflicht-Pruefung per Ruleset eingeschaltet sind; sonst stoppt das Pruefprogramm mit Code 44. Den Schutz auf GitHub richtet der Mensch ein, kein Skill
- `parallel.default_branch`: Optional (Default `null` = nur Worktree-Check, Verhalten wie ohne Key — Bestandsprojekte ohne den Key sind gueltig). Gesetzt aktiviert er die Branch-Pruefung der Worktree-Guards (`skills/CLAUDE.md` → „Parallele Sessions")
- `test_command` / `build_command`: Konkrete Shell-Commands oder `null` falls nicht vorhanden
- `worker`: Deckelung fuer `dtb:worker` (Versuche/Minuten pro Task); Defaults 3/30, projektweit anpassbar
- `status.alter_schwelle_tage`: Optional (Default 7 bei fehlendem Key — Bestandsprojekte ohne den Key sind gueltig). Ab dieser Liegezeit markieren `dtb:workflow-checkpoint` offene Aufgaben und die Worktree-Sicht Worktrees mit ⏳ (`DERIVED_STATE_RULES.md` §9/§10)
- `dashboard.bei_checkpoint`: Optional (Default `true` bei fehlendem Key — Bestandsprojekte ohne den Key sind gueltig). `false` schaltet die automatische Aktualisierung von `dtb-project/project-dashboard.html` durch `dtb:workflow-checkpoint` (Schritt 4b) ab; `/dtb:project-dashboard` auf Abruf bleibt. Auch bei `true` frischt der Checkpoint die Seite nur auf, wenn sie schon existiert — angelegt wird sie nur per `/dtb:project-dashboard`
- `lessons.schwelle_kb` / `lessons.einzeln_pro_lauf`: Optional (Defaults 40 / 5 bei fehlendem Key — Bestandsprojekte ohne den Block sind gueltig). Ab `schwelle_kb` warnt `dtb:lesson` und verweist auf `dtb:lesson-curate`; das Dashboard zeigt den Fuellstand gegen denselben Wert; `einzeln_pro_lauf` kappt die Einzelfaelle eines Kuratierungs-Laufs
- `plan_review.modelle`: Optional (Default `null` = Session-Modell erben bei fehlendem Block oder Key — Bestandsprojekte ohne den Block sind gueltig). Je Rolle (`architekt`, `pragmatiker`, `senior-dev`, `betriebs-waechter`) ein Modellname, den das Agent-Werkzeug anbietet; ein unbekannter Wert oder Schluessel erbt mit einer ⚠-Zeile (`dtb:plan-review` Schritt 0)
- `zweit_pruefer`: Optional (fehlender Block oder `aktiv: false` = aus — Bestandsprojekte ohne den Block sind gueltig). `aktiv: true` laesst `dtb:impl-review` und `dtb:plan-review` zusaetzlich ein Modell einer fremden Familie ueber Pi befragen (Pi installiert und angemeldet ist Sache des Menschen). `modell` ist der Pi-Name `anbieter/modell-id`; `aktiv: true` ohne `modell` → eine ⚠-Zeile, kein Aufruf. Ob ein Anbieter **intern** ist, steht nie im Repo, sondern lokal je Rechner in `~/.claude/dtb-zweit-pruefer.json` (`intern_anbieter`: Liste von Anbieter-Kennungen) — dort nur eintragen, wenn der Endpunkt des lokal aufgeloesten Pi-Modells geprueft ist. Alles andere gilt als extern und braucht je Repo einmal die Freigabe des Menschen (Kontrollpunkt im Skill, gespeichert unter `freigaben` derselben Datei)

---

## Schritt 4: Verzeichnisstruktur anlegen

Erstelle fehlende Verzeichnisse:

```
dtb-project/
├── project-changelog/
├── project-rules/
├── project-workflows/
│   ├── features/
│   └── INBOX-BEFUNDE.md   (Becken; legen dtb:workflow-checkpoint/dtb:idea-triage selbst an,
│                           wie INBOX.md — hier nur zur Verortung genannt)
├── project-strategy/
│   └── input/
├── project-testing/
├── project-design/
├── project-infrastructure/
│   └── input/
├── project-requirements/
│   └── input/
└── integrations/
    └── vendor-x/
        └── input/
```

**Zusaetzlich auf Projektwurzel-Ebene** (NICHT unter `dtb-project/`):

```
.claude/          ← Ziel des settings.json-Seeds (Schritt 4, Abschnitt „Seeds verteilen")
```

```bash
mkdir -p .claude
```

Lege eine `.gitkeep`-Datei an in **jedem `input/`-Ordner** sowie in `project-changelog/`,
`project-testing/` und `project-workflows/features/` — diese drei bleiben nach der
Initialisierung leer und waeren in Git sonst unversioniert. (`project-design/` bekommt
stattdessen eine README, s.u.; `.claude/` erhaelt mit `settings.json` sofort Inhalt.)

Lege in `integrations/` eine `README.md` an — **nicht** in `vendor-x/input/`: der Text erklaert die
Konvention fuer *alle* Vendor-Ordner und gehoert auf deren Ebene, waehrend `input/` die Drop-Zone
fuer Rohdokumente ist, die `dtb:docs-extract` scannt (`vendor-x/input/` bleibt durch die `.gitkeep`
oben in Git):

````markdown
# Integrations

Dieses Verzeichnis enthaelt Dokumente zu externen Integrationen und Vendor-APIs.

## Struktur

Fuer jede Integration einen eigenen Unterordner anlegen:

```
integrations/
└── <vendor-name>/
    └── input/    ← Rohdokumente (PDFs, Specs, Exports)
```

Verzeichnis `vendor-x/` umbenennen oder als Vorlage nutzen.
````

Lege in `project-design/` eine `README.md` an (hält das leere Verzeichnis im Git und erklaert die Konvention):

```markdown
# Project Design

Importierbare Design-Assets dieses Projekts — z.B. Design-Tokens (`*.css`, `*.json`),
die der Frontend-Code importiert.

## Konvention

- Die **Design-Guideline** (visuelle Sprache, Regeln, Do's/Don'ts) lebt als
  `project-rules/UI.md` — dort prueft `dtb:impl-review` sie gegen die Umsetzung.
- **Hier** liegen die zugehoerigen **Assets** (Tokens etc.), die `UI.md` referenziert.
  Assets, keine Regeln — daher eigener Bucket, nicht `project-rules/`.

Leer lassen, falls das Projekt keine geteilten Design-Assets hat.
```

### CLAUDE.md mit Sentinel-Markern

**Zielort:** `CLAUDE.md` im **Projekt-Root** (neben `workflow.config.yaml`) — dort erwartet
Claude Code die Projekt-Anweisungen.

Der DTB-Abschnitt in der Ziel-CLAUDE.md steht zwischen **Sentinel-Markern** —
nur dieser Block gehoert dem Kit und darf bei spaeteren project-init-Laeufen oder
Kit-Updates ersetzt werden. Alles ausserhalb der Marker ist Nutzertext und wird
NIEMALS angefasst.

**Update-Logik (idempotent):**
1. CLAUDE.md existiert nicht → komplett aus dem Template unten erstellen
2. CLAUDE.md existiert MIT Markern → NUR den Inhalt zwischen
   `<!-- BEGIN dtb -->` und `<!-- END dtb -->` durch den aktuellen DTB-Block ersetzen
3. CLAUDE.md existiert OHNE Marker → DTB-Block (inkl. Marker) ans Dateiende anhaengen;
   falls ein alter unmarkierter DTB-/Workflow-Abschnitt erkennbar ist: einmalige
   Migration anbieten (alten Abschnitt entfernen, markierten Block uebernehmen) —
   nur mit Bestaetigung

**CLAUDE.md (Template fuer Neuanlage):**
```markdown
# CLAUDE.md

<!--
CLAUDE.md Pflege-Richtlinien:
- Diese Datei wird in JEDE Conversation geladen; schlank halten — die Groesse prueft `/dtb:project-health`
- Leitsatz: nur, was der Agent nicht mit einem Befehl selbst findet — kein Ordner-Baum,
  keine Datei- oder Routen-Liste; das liefern Verzeichnis-Listing und Suche aktueller als jede Karte
- Details gehoeren in Sub-CLAUDE.md (pro Repo), nicht hier — der Leitsatz gilt dort genauso
- Keine Redundanz: Root verweist auf Sub-CLAUDE.md, dupliziert keine Inhalte
- Sub-CLAUDE.md werden nur geladen wenn im jeweiligen Verzeichnis gearbeitet wird
-->

## Project Context

[1-2 Saetze: Was ist das Projekt, fuer wen und wozu? Nicht hierher: Tech-Stack-Aufzaehlung oder Ordnerstruktur — beides steht in den Manifest-Dateien bzw. im Verzeichnis]

## Haltung / Prioritaeten

[Was soll der Agent im Zweifel bevorzugen? z.B. „Lesbarkeit vor Kuerze", „lieber nachfragen als ein Datenformat aendern". Nicht hierher: allgemeine Coding-Regeln, die Linter-Konfiguration oder Coding-Rules schon tragen]

## Development Commands

[Start, Test, Build Commands pro Repo — nur, was sich nicht aus den Manifest-Dateien ablesen laesst (Reihenfolge, noetige Umgebungsvariablen, Sonderaufrufe). Nicht hierher: jedes Script aus `package.json` abgeschrieben]

## Glossar

[Fachbegriffe, die im Code anders heissen — je Zeile „Fachbegriff = Name im Code". Nicht hierher: Begriffe, die im Code genauso heissen]

## Gotchas

[Was ist schon einmal schiefgegangen und im Code nicht sichtbar? z.B. „Die Testdatenbank wird bei jedem Lauf geleert". Nicht hierher: eine Liste kritischer Dateien oder Einstiegspunkte — die findet eine Suche]

<!-- BEGIN dtb -->
## DTB Workflow

Dieses Projekt nutzt das DTB-Workflow-Kit (`workflow.config.yaml` ist die Config).

- **Session-Lifecycle:** `/dtb:workflow-resume` (Start), `/dtb:workflow-checkpoint` (Ende)
- **Artefakte:** `{paths.workflows}/features/<slug>/` (ein Ordner pro Change mit fixen
  Dateinamen `discovery.md`/`spec.md`/`plan.md`/`bug.md`/`task.md`),
  `{paths.workflows}/BACKLOG.md`, `{paths.changelog}/`
- **Derived State:** Status wird aus Artefakten abgeleitet (`## Progress`-Checkboxen
  in `plan.md`), nie manuell gepflegt — Regeln: `{paths.rules}/DERIVED_STATE_RULES.md`
- **Naechster Schritt unklar?** `/dtb:workflow-next`
<!-- END dtb -->
```

Der Block zwischen den Markern ist der **DTB-Block** — beim Anhaengen an bestehende
CLAUDE.md (Fall 3) nur diesen Block inkl. Marker verwenden, `{paths.*}` aus der
workflow.config.yaml einsetzen.

**Status-Dateien anlegen:** Erstelle `{config.paths.workflows}/WORKFLOW_STATUS.md` und
`{config.paths.workflows}/BACKLOG.md` mit den Vorlagen weiter unten, falls sie nicht existieren.
**Nicht** in den Projekt-Root schreiben — dort liegen nur `workflow.config.yaml` (Schritt 3)
und `CLAUDE.md`. Verzeichnis vorher sicherstellen:

```bash
mkdir -p "{config.paths.workflows}"   # konkreten Pfad aus der Config einsetzen
```

Genau dort erwarten sie alle Lese-Skills (`workflow-resume`, `workflow-next`, `workflow-status`,
`backlog-status`, `project-health`, `feature-start`, `archive`) und `workflow-checkpoint`. Eine
Kopie im Projekt-Root wird von keinem Skill gelesen und veraltet still.

### Seeds verteilen (Klasse B)

Klasse-B-Seeds sind projektlokal und werden **nicht** vom globalen Drift-Check erfasst;
`dtb:kit-sync` kopiert sie ausdrücklich NICHT (dort Abschnitt „Artefakt-Klassen": `settings.json`
und `DERIVED_STATE_RULES.md` je als Klasse B „projektlokal (via project-init)"; für die
Regel-Datei meldet `kit-sync check` nur einen read-only Seed-Hinweis, `settings.json` vergleicht es
nie als Ganzes und schreibt sie nie — dort meldet es nur fehlende Git-Sperren) — sie sind Sache dieses Skills. **Alle** Seeds der Klasse verteilen, nicht nur den erstbesten:

| Seed | Quelle im Kit-Repo | Ziel im Projekt | Bei bereits vorhandener Datei |
|------|--------------------|-----------------|-------------------------------|
| `DERIVED_STATE_RULES.md` | `dtb-project/project-rules/DERIVED_STATE_RULES.md` | `{config.paths.rules}/DERIVED_STATE_RULES.md` | **überschreiben** — zentrale Regel, muss aktuell sein |
| `settings.json` | `settings.json` (Repo-Root) | `.claude/settings.json` | **NIE überschreiben** — trägt projekteigene permissions/hooks |

> ⚠ **Mechanisch kopieren, nie aus dem Gedächtnis rekonstruieren.** In einer Zielprojekt-Session
> ist das Kit-Repo nicht der cwd — ein relativer Pfad ist nicht auflösbar. Die Quelle deshalb
> **absolut** über `~/.claude/dtb-lock.json` → `localPath` bestimmen und per `cp` byte-genau kopieren.
> Wird die Quelle nicht gefunden, den betroffenen Seed **überspringen** (ehrliche Meldung), statt
> die Datei aus dem Gedächtnis nachzuschreiben (führt sonst zu einer veralteten Regel-Datei bzw.
> einer erfundenen Settings-Datei).

**Schritt A — Quelle einmal auflösen (gilt für beide Seeds):**

```bash
LOCK="$HOME/.claude/dtb-lock.json"
KIT="$(grep -o '"localPath"[[:space:]]*:[[:space:]]*"[^"]*"' "$LOCK" 2>/dev/null | sed -E 's/.*"localPath"[[:space:]]*:[[:space:]]*"([^"]*)".*/\1/')"

if [ ! -f "$LOCK" ]; then
  echo "FEHLER: Kein Lock unter $LOCK — Kit-Quelle unbekannt."
  echo "        → einmalig /dtb:kit-sync install ausfuehren, danach project-init erneut."
  echo "        Beide Seeds werden uebersprungen (nichts erfinden)."
elif [ -z "$KIT" ]; then
  echo "FEHLER: Lock vorhanden, aber ohne 'localPath' — der Pfad zum Kit-Klon fehlt."
  echo "        → Kit-Repo-Pfad beim Nutzer erfragen und hier als KIT einsetzen,"
  echo "          oder localPath im Lock nachtragen. Beide Seeds bis dahin uebersprungen."
elif [ ! -d "$KIT" ]; then
  echo "FEHLER: localPath zeigt auf ein nicht vorhandenes Verzeichnis: $KIT"
  echo "        (typisch nach Rechnerwechsel — der Lock stammt von einer anderen Maschine)"
  echo "        → korrekten Pfad erfragen oder /dtb:kit-sync install erneut ausfuehren."
else
  echo "Seed-Quelle: $KIT"
fi
```

Nur wenn `$KIT` ein existierendes Verzeichnis ist, weiter mit B und C — sonst beide Seeds
überspringen und den Nutzer auf manuelles Kopieren hinweisen. Nie improvisieren.

> ⚠ **Jeder Bash-Block ist eine eigene Shell — `$KIT` überlebt den Blockwechsel NICHT.** Schritt A
> ist ausschliesslich das **Gate** (Abbruch-Entscheidung + Diagnosemeldung); B und C lösen die
> Quelle deshalb jeweils **selbst erneut auf**. Die Wiederholung der zwei Zeilen ist Absicht, keine
> Redundanz: verlässt man sich auf das `$KIT` aus Block A, ist es in B und C leer, `$SRC` wird zu
> `/settings.json`, und **beide** Seeds melden „nicht gefunden" — bei vorhandenem, korrektem Kit.

**Schritt B — Seed 1: `DERIVED_STATE_RULES.md`** (die Lese-Skills workflow-next/-status/-resume,
backlog-status und workflow-checkpoint referenzieren sie):

```bash
# Quelle erneut aufloesen — eigener Bash-Aufruf, eigene Shell (siehe Hinweis oben)
LOCK="$HOME/.claude/dtb-lock.json"
KIT="$(grep -o '"localPath"[[:space:]]*:[[:space:]]*"[^"]*"' "$LOCK" 2>/dev/null | sed -E 's/.*"localPath"[[:space:]]*:[[:space:]]*"([^"]*)".*/\1/')"

SRC="$KIT/dtb-project/project-rules/DERIVED_STATE_RULES.md"
DST="{config.paths.rules}/DERIVED_STATE_RULES.md"   # konkreten Pfad aus der Config einsetzen

if [ ! -d "$KIT" ]; then
  echo "FEHLER: Kit-Quelle nicht aufloesbar — Diagnose siehe Schritt A. Seed uebersprungen."
elif [ -f "$SRC" ]; then
  mkdir -p "$(dirname "$DST")"
  cp "$SRC" "$DST"
  # Hash-Verifikation Quelle <-> Ziel
  if [ "$(git hash-object "$SRC")" = "$(git hash-object "$DST")" ]; then
    echo "Seed OK: DERIVED_STATE_RULES.md kopiert (hashgleich zur Kit-Quelle)."
  else
    echo "WARN: Seed kopiert, aber Hash weicht ab — Quelle/Ziel pruefen: $SRC"
  fi
else
  echo "FEHLER: Regel-Datei nicht gefunden. Erwartet: $SRC"
  echo "        → manuell aus dem Kit-Repo kopieren; NICHT aus dem Gedaechtnis erzeugen."
fi
```

**Schritt C — Seed 2: `settings.json`** → `.claude/settings.json` (Permissions inkl.
Deny-Liste für `.env`/`secrets/**`, Git-Sperren, aktivierte Plugins, `effortLevel`):

> **Git-Sperren:** Force-Push, `--no-verify`, `--amend` und `reset --hard` sind gesperrt, ein direkter
> `git push` fragt nach — je für Bash und PowerShell, mit und ohne `git -C {pfad}`. Der Push über
> `git-pruefung.py` löst diese Rückfrage nicht aus. Sie sind keine Sicherheitsgrenze, denn sie prüfen nur den
> Befehlstext. **Nicht erfasst, u. a.:** globale Optionen ausser `-C` vor dem Unterbefehl (`git -c …`,
> `git --no-pager …`), abgekürzte Schalter (`--amen`, `--har`), voller Programmpfad, `sh -c '…'` und
> `-n` hinter anderen Optionen von `git commit`. **Nur Rückfrage statt Sperre:** `git push -uf`, Force per `+refspec` und
> `git push --no-verify`. **Fehltreffer:** Auch eine Commit-Nachricht, die einen gesperrten Schalter
> oder (bei `git -C`) das Wort „push" enthält, löst sie aus, ebenso `git -C {pfad} stash push`.

> ⚠ **Existierende Datei niemals überschreiben.** Anders als die Regel-Datei ist
> `.claude/settings.json` im Zielprojekt oft **schon vorhanden und projekteigen** (permissions,
> hooks, env). Ein `cp` darüber zerstört die Projekt-Konfiguration. Deshalb: nur anlegen, wenn
> sie fehlt — sonst melden und den Nutzer entscheiden lassen.

```bash
# Quelle erneut aufloesen — eigener Bash-Aufruf, eigene Shell (siehe Hinweis oben)
LOCK="$HOME/.claude/dtb-lock.json"
KIT="$(grep -o '"localPath"[[:space:]]*:[[:space:]]*"[^"]*"' "$LOCK" 2>/dev/null | sed -E 's/.*"localPath"[[:space:]]*:[[:space:]]*"([^"]*)".*/\1/')"

SRC="$KIT/settings.json"
DST=".claude/settings.json"

if [ ! -d "$KIT" ]; then
  echo "FEHLER: Kit-Quelle nicht aufloesbar — Diagnose siehe Schritt A. Seed uebersprungen."
elif [ ! -f "$SRC" ]; then
  echo "FEHLER: Settings-Seed nicht gefunden. Erwartet: $SRC"
elif [ -f "$DST" ]; then
  echo "UEBERSPRUNGEN: $DST existiert bereits — projekteigene Konfiguration bleibt unangetastet."
  echo "               Kit-Vorlage zum Vergleich: $SRC"
  diff "$SRC" "$DST" || true    # nur Anzeige; NICHT automatisch mergen
else
  mkdir -p .claude
  cp "$SRC" "$DST"
  if [ "$(git hash-object "$SRC")" = "$(git hash-object "$DST")" ]; then
    echo "Seed OK: settings.json kopiert (hashgleich zur Kit-Quelle)."
  else
    echo "WARN: Seed kopiert, aber Hash weicht ab — Quelle/Ziel pruefen: $SRC"
  fi
fi
```

Bei Unterschieden zu einer bestehenden Datei: den Diff zeigen und fragen, ob einzelne Blöcke
übernommen werden sollen — **nie automatisch mergen**. Der Seed ist ein Startpunkt, kein Zwang:
er aktiviert u.a. das `context7`-Plugin und setzt `effortLevel` — beides darf das Projekt
anders entscheiden.

**WORKFLOW_STATUS.md** → Zielpfad `{config.paths.workflows}/WORKFLOW_STATUS.md`:
```markdown
# Workflow-Status: {project_name}

**Letztes Update:** [YYYY-MM-DD]
**Letzter Session-Log:** -

---

## Status (generiert aus Artefakten — nicht manuell editieren)

Kein aktives Feature.

---

## Kontext (manuell)

| Kennzahl | Wert |
|----------|------|
| **Blocker** | Keine |
| **Notizen** | Projekt initialisiert — erstes Feature planen |

---

## Session-Resume

Fuer neue Session: `/dtb:workflow-resume`
```

**BACKLOG.md** → Zielpfad `{config.paths.workflows}/BACKLOG.md`:
```markdown
# Feature Backlog

**Letzte Aktualisierung:** [YYYY-MM-DD]

> Die **Status-Spalte ist eine abgeleitete Anzeige** (Quelle: Artefakte + `## Progress`-Checkboxen,
> Regeln: `project-rules/DERIVED_STATE_RULES.md`). Sie wird von `dtb:workflow-checkpoint`
> synchronisiert — nicht manuell pflegen. Manuell gepflegt werden nur **Prio** und **Ziel**.
> Die Spalte **#** traegt die INBOX-Nummer der Idee (`—` ohne Idee) — ebenfalls abgeleitete
> Anzeige, `dtb:workflow-checkpoint` fuellt fehlende Werte nach.

---

## Aktive Features

| # | Feature | Status | Prio | Datei | Ziel |
|---|---------|--------|------|-------|------|

---

## Aufgaben

| # | Aufgabe | Status | Prio | Datei | Beschreibung |
|---|---------|--------|------|-------|--------------|

---

## Ideen / Backlog

| # | Feature | Status | Prio | Datei | Beschreibung |
|---|---------|--------|------|-------|--------------|

---

## Abgeschlossen

| # | Feature | Abgeschlossen | Datei |
|---|---------|---------------|-------|
```

---

## Schritt 5: Bestaetigung

```
Projekt initialisiert:

Projekt: {project_name}
Config: workflow.config.yaml
Repos: {Anzahl} ({Namen})

Naechste Schritte:
- /dtb:workflow-resume — Workflow starten
- /dtb:feature-plan — Erstes Feature planen
- /dtb:pipeline-graph — Pipeline-Uebersicht als HTML generieren
- /dtb:project-dashboard — Projektstand als HTML-Seite
```

---

## Richtlinien

- **Einmalig**: Dieser Command wird pro Projekt nur einmal ausgefuehrt
- **Automatisch erkennen**: So viel wie moeglich aus dem Repository ableiten
- **Gebuendelt fragen**: Alle Fragen in einem Block, nicht einzeln
- **Deutsch**: Alle Texte auf Deutsch
- **workflow.config.yaml ist Single Source of Truth**: Alle Commands lesen von dort
