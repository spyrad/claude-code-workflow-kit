---
name: dtb:project-health
description: >-
  Use when: "Health Check", "Projekt pruefen", "Konsistenz check",
  "Projekt-Linting". Project linting: checks consistency, cross-references,
  freshness, and naming conventions of all project artifacts.
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Bash
pipeline:
  stage: monitoring
  after: null
  next: null
  consumes: [workflow.config.yaml, BACKLOG.md, features/*/discovery.md, features/*/spec.md, features/*/plan.md, features/*/bug.md, features/*/task.md, INBOX.md, INBOX-BEFUNDE.md, WORKFLOW_STATUS.md, CLAUDE.md, project-rules/*.md, project-rules/DERIVED_STATE_RULES.md, ~/.claude/dtb-lock.json, ~/.claude/settings.json]
  produces: []
---

# DTB Projekt-Health

Projekt-Linting: Pruefe Konsistenz, Querverweise, Frische und Namenskonventionen aller Projekt-Artefakte.

## Aufgabe

### Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

Falls nicht vorhanden:
```
workflow.config.yaml nicht gefunden. Bitte zuerst /dtb:project-init ausfuehren.
```
→ Abbruch.

### Schritt 1: Alle Checks ausfuehren

Fuehre die folgenden 12 Check-Kategorien aus. Sammle Ergebnisse mit Status-Emojis: `✅` (OK), `⚠️` (Warnung), `❌` (Fehler).

**WARN-AND-CONTINUE:** Ein Einzel-Check, der nicht ausfuehrbar ist (fehlende Datei, Git-Fehler,
nicht parsbares YAML), bricht den Gesamt-Report NICHT ab. Melde ihn als `⚠️` mit kurzer Ursache
(`Check uebersprungen: {Grund}`) und fahre mit den restlichen Checks fort. Nur ein fehlendes
`workflow.config.yaml` (Schritt 0) ist ein harter Abbruch — alles danach laeuft best-effort.

---

#### Check 1: Config-Integritaet

- `workflow.config.yaml` existiert und ist valides YAML
- Alle Verzeichnisse aus `config.paths.*` existieren
- Alle `config.repos[].path` existieren und sind Git-Repos (pruefe mit `git -C {path} rev-parse --git-dir`)

#### Check 2: Querverweise (Dead Links + Orphans)

**BACKLOG → Features:**
- Lies BACKLOG.md, extrahiere alle `Datei`-Spalten-Eintraege (Pattern: `` `features/<slug>/spec.md` `` bzw. `bug.md`/`task.md`)
- Pruefe ob jede referenzierte Datei unter `{config.paths.workflows}/features/` existiert
- Ignoriere Eintraege mit `-` (kein Feature-File)

**Features → BACKLOG (Orphan-Check):**
- Liste alle Change-Ordner mit `features/*/spec.md`
- Pruefe ob jede `spec.md` in BACKLOG.md referenziert wird
- Nicht referenzierte = Orphan → FEHLER

**Bugs → BACKLOG (Orphan-Check):**
- Liste alle `features/*/bug.md`
- Pruefe ob jede Datei in BACKLOG.md referenziert wird
- Nicht referenzierte = INFO (Bugs muessen nicht zwingend im Backlog stehen, aber Warnung bei Severity "Kritisch" oder "Hoch")

**Tasks → BACKLOG (Orphan-Check):**
- Liste alle `features/*/task.md`
- Pruefe ob jede Datei in BACKLOG.md (Abschnitt "Aufgaben") referenziert wird
- Nicht referenzierte = INFO (Tasks muessen nicht zwingend im Backlog stehen, aber Warnung bei Prioritaet "Hoch")

**Bug-Status-Konsistenz:**
- Pruefe ob jede `bug.md` einen gueltigen Status hat (Offen, Analysiert, In Arbeit, Behoben)
- Bugs mit Status "Analysiert" sollten einen Analyse-Abschnitt enthalten → WARNUNG wenn fehlend
- Bugs mit Status "Offen" aelter als 14 Tage → WARNUNG

**Ordner-Vollstaendigkeit (ersetzt PLAN ↔ FEATURE Pairing):**
- Fuer jeden Change-Ordner `features/<slug>/`:
  - `plan.md` ohne `spec.md` im selben Ordner = FEHLER (Change ohne Spec)
  - `spec.md` ohne `plan.md` = INFO (kein Fehler — Plan kann spaeter mit `/dtb:impl-plan` erstellt werden)
  - leerer Ordner = WARNUNG
- **Flache Alt-Dateien** (`FEATURE_*.md`/`PLAN_*.md`/… direkt in `features/`) = FEHLER: nicht migrierter Altbestand → `/dtb:migrate-change-folders` empfehlen

**INBOX → Features:**
- Lies INBOX.md, filtere Eintraege mit Status `Ausgearbeitet`
- Pruefe den Change-Link (operative Kopie von `DERIVED_STATE_RULES.md` §8): gueltig ist
  `→ features/<slug>/spec.md`, `→ features/<slug>/task.md` oder `→ features/<slug>/bug.md` mit
  existierender Datei, oder `→ archive/<slug>/…` mit existierendem Ordner (ein Link nur auf
  `discovery.md` belegt nicht — dann Zusatz `(nur Discovery verlinkt — Status waere In Arbeit)`)
- Links stehen in der Spalte „Idee", Pfade relativ zu `{config.paths.workflows}`; mindestens ein gueltiger Link genuegt (ein zusaetzlicher toter Link macht die Zeile nicht ungueltig); ein toter `features/{slug}/`-Link gilt als belegt, wenn `archive/{slug}/` existiert (Change inzwischen archiviert).
- Kein oder kein gueltiger Link = WARNUNG `#{N} Ausgearbeitet, Change fehlt` (Report-Zeile ⚠).
  Kernsatz: `Ausgearbeitet` ohne gueltigen Change-Link (8.1) ist „Ausgearbeitet, Change fehlt" und zaehlt als offen.
  Naechster Schritt bei „Change fehlt" (erster zutreffender Zweig gilt): Vermerk „als Aufgabe geroutet" → `/dtb:task {N}`; Link auf `features/{slug}/` mit vorhandener `discovery.md` → `/dtb:feature-plan {slug}`; sonst → `/dtb:feature-discover {N}`.
  Read-only: das Feld wird nicht korrigiert. Jede Idee bekommt genau EINE Warnung (die Pruefung
  „INBOX ↔ Feature-Status" unten verweist nur hierher und meldet nicht erneut)
- Eintraege mit Status `Offen` oder `Verworfen` brauchen keinen Link

> **Wartungs-Hinweis (Format-Kopplung):** spiegelt `DERIVED_STATE_RULES.md` §8
> (Kopie ist Absicht — Seed erreicht Bestandsprojekte nicht automatisch, INBOX #22, §8);
> Aenderung dort → hier mitziehen.

**INBOX Integritaet:**
- Pruefe ob alle Eintraege einen gueltigen Status haben (Offen, In Arbeit, Ausgearbeitet, Verworfen)
- Luecken in den Nummern sind erlaubt (entstehen durch Archivierung)

**INBOX-BEFUNDE Integritaet** (Becken, falls vorhanden — fehlt es, still ueberspringen):
- Pruefe die Sichtung-Spalte jeder Zeile: erlaubt sind leer, `L1 YYYY-MM-DD` und `Altbestand`
- Pruefe die Spaltenzahl jeder Zeile gegen den Tabellenkopf (bare Pipes im Befund-Text brechen die Zeile)
- **Nummernkreis:** melde jede Nummer, die in `INBOX.md` UND `INBOX-BEFUNDE.md` vorkommt — eine
  doppelt vergebene Nummer laesst zwei Vorgaenge dieselbe ID tragen
- Zaehle die ungesichteten Eintraege — ungesichtet = Sichtung `leer` ODER `L1 …` ODER
  `Altbestand` (Definition im Becken-Kopf) — und melde sie als eine Zeile

**Archiv-Integritaet:**
- Falls `{config.paths.workflows}/archive/` existiert:
  - Pruefe ob ARCHIVE_LOG.md vorhanden ist
  - Pruefe ob jeder archivierte Change-Ordner `archive/<slug>/` einen Eintrag im ARCHIVE_LOG hat
  - Warnung bei verwaisten Changes im Archiv (ohne Log-Eintrag)

**Archiv-Empfehlung:**
- Zaehle verworfene Eintraege und ausgearbeitete Eintraege MIT gueltigem Change-Link (§8) in INBOX.md, abgeschlossene Features in BACKLOG.md und behobene Bugs — „Change fehlt" zaehlt NICHT (offen, von `dtb:archive` nicht archivierbar)
- Warnung wenn mehr als 5 archivierbare Eintraege vorhanden → Empfehlung: `/dtb:archive`

**WORKFLOW_STATUS → Logs:**
- Extrahiere alle Session-Log-Links aus WORKFLOW_STATUS.md (Pattern: `` `project-changelog/...` ``)
- Pruefe ob jeder referenzierte Log existiert

**WORKFLOW_STATUS → Plans:**
- Extrahiere alle Plan-Links (Pattern: `` `.claude/plans/*.md` ``)
- Pruefe ob jeder referenzierte Plan existiert

#### Check 3: Derived-State-Konsistenz

Grundlage: `{config.paths.rules}/DERIVED_STATE_RULES.md` (Fallback:
`dtb-project/project-rules/DERIVED_STATE_RULES.md`). Leite den Status jedes Items aus
den Artefakten ab (Artefakt-Existenz + `## Progress`-Checkboxen) und pruefe:

**Anzeige-Drift (WARNUNG, kein FEHLER — Anzeige-Felder sind nachlaufend):**
- BACKLOG-Status-Spalte oder `**Status:**`-Zeile in `spec.md`/`task.md` weicht vom abgeleiteten
  Status ab → WARNUNG mit Fix-Hinweis: `/dtb:workflow-checkpoint` synchronisiert die Anzeige
  - **Nicht pruefen:** das Kopf-Statusfeld in `plan.md` — es ist ein Review-Nachweis und
    **status-neutral** (Regel-Datei §7.4), gehoert also nie gegen den abgeleiteten Status
    gehalten; sein Pfleger ist `dtb:plan-review`, NICHT `workflow-checkpoint` (§7.2)
- WORKFLOW_STATUS "Status (generiert)"-Block widerspricht der Ableitung → WARNUNG (veraltet)

**Unvollstaendige Change-Ordner (FEHLER):**
- `features/<slug>/plan.md` ohne `spec.md` im selben Ordner → Change ohne Spec
- Flache Alt-Dateien direkt in `features/` (nicht migriert) → Migration empfehlen

**Checkbox-Hygiene (WARNUNG):**
- `plan.md` "In Arbeit" (teilweise abgehakt), aber abgehakte Schritte ohne SHA-Beleg UND
  `git log` zeigt neuere Commits, die das Feature betreffen → moeglicherweise vergessene Checkboxen
- `plan.md` ohne `## Progress`-Sektion → Nachruestung empfehlen (Fallback §1.4)

**Alt-Bestand (WARNUNG):**
- Flache `FEATURE_*.md`/`PLAN_*.md`/… oder `IMPL_STATUS_*.md` direkt in `features/` (abgeschaffte/nicht
  migrierte Artefakte) → Migration empfehlen: `/dtb:migrate-change-folders`

**INBOX ↔ Feature-Status:**
- Idee "In Arbeit" → es sollte noch keine `features/<slug>/spec.md` existieren (sonst muesste Status "Ausgearbeitet" sein). Ein `discovery.md`-Link ist erlaubt (Discovery-Phase laeuft)
- Idee "Ausgearbeitet" → gueltiger Change-Link nach §8 (spec/task/bug oder archive); ohne Link ist die Warnung bereits unter „INBOX → Features" gemeldet — hier nicht erneut

#### Check 4: Namenskonventionen

**dtb-project/ Root-Dateien:**
- Alle `.md`-Dateien direkt in `dtb-project/project-workflows/`, `dtb-project/project-strategy/`, `dtb-project/project-infrastructure/` und `dtb-project/project-requirements/` muessen UPPER_SNAKE_CASE sein (z.B. BACKLOG.md, GPU_SERVERS.md, TEAM.md)
- `.md`-Dateien in `integrations/*/` (ausser `input/`) muessen ebenfalls UPPER_SNAKE_CASE sein
- Warnung bei Abweichung

**Change-Ordner & -Dateien:**
- Direkte Kinder von `{config.paths.workflows}/features/` muessen **Ordner** in kebab-case sein (Slug, §4) — keine losen `.md`-Dateien (flache Alt-Dateien = FEHLER, Migration noetig)
- Dateien in einem Change-Ordner muessen `discovery.md`, `spec.md`, `plan.md`, `bug.md` oder `task.md` heissen
- FEHLER bei Abweichung

**Skills:**
- Alle Skill-Verzeichnisse in `.claude/skills/` muessen kebab-case sein (kleinbuchstaben, bindestriche)
- Jedes Skill-Verzeichnis muss eine `SKILL.md` enthalten
- Warnung bei Abweichung

#### Check 5: Frische / Aktualitaet

- Lies WORKFLOW_STATUS.md → `**Letztes Update:**` Datum → Warnung wenn aelter als 7 Tage
- Lies BACKLOG.md → `**Letzte Aktualisierung:**` Datum → Warnung wenn aelter als 14 Tage
- Finde den neuesten Session-Log in `{config.paths.changelog}/` → Warnung wenn aelter als 7 Tage

#### Check 6: CLAUDE.md Compliance

Prueft nur die Groesse der Root-CLAUDE.md — die Kostenart einer Datei, die in jede Session geladen
wird. Grenze: **15 KB** (fest; die einzige Datei, in der die Zahl steht — die CLAUDE.md-Vorlage von
`dtb:project-init` verweist hierher).

- Groesse in Bytes messen: `wc -c < CLAUDE.md | tr -d ' '` (Projekt-Root); verglichen wird in Bytes, angezeigt in KB (/1024, eine Nachkommastelle)
- Gemessen wird die ganze Datei inkl. DTB-Block (der Agent laedt die ganze Datei)
- Bis 15 360 B (15 KB) → ✅, darueber → ⚠️, nie als Fehler — bewusst eine eigene Grenze, nicht die KB-Regel der Lektions-Schwelle (`dtb:lesson`) — eine grosse CLAUDE.md bricht nichts, sie kostet Kontext
- Fehlt die Datei → ⚠️ keine Root-CLAUDE.md (kein Fehler, Check laeuft weiter)
- Sub-CLAUDE.md prueft dieser Check nicht

#### Check 7: Git-Status

Fuer jedes Repo in `config.repos`:
```bash
git -C {repo.path} branch --show-current
git -C {repo.path} status --porcelain
git -C {repo.path} log -1 --format="%cr"
```
- Zeige: Branch, Uncommitted Changes (Warnung wenn vorhanden), letzter Commit-Zeitpunkt

#### Check 8: Skill-Frontmatter-Konsistenz

**Pruefskript zuerst (Kit-Repo):** Liegt `scripts/lint-skills.py` im Projekt-Root, fuehre es aus
(`python scripts/lint-skills.py` — ohne `-I`, sonst fehlt PyYAML) und uebernimm seine Befunde
unveraendert (je Zeile `{FEHLER|WARNUNG} {skill}: {regel} — {detail}`). Das Skript prueft die
Quelle `skills/dtb-*/SKILL.md` und deckt ab: Pflichtfelder, `name` = Verzeichnis,
`Use when:`-Praefix, Listenform von `after`/`next`, Kanten-Ziel, Gegenkante (mit Ausnahmeliste
im Skript), Stage im Wertebereich, Beschreibungslaenge, `Bash`-Pflicht bei Shell-Block oder
Worktree-Guard, das Anker-Register (`ANCHORS`: Textstellen, die ein Skill zur Laufzeit in einem anderen
sucht), wortgleiche Bloecke (`BLOCKS`: Worktree-Guard, „In Worktrees"), Teil-Dateien neben
`SKILL.md` (Verweis ohne Datei, Datei ohne Verweis, Frontmatter in einer Teil-Datei) und die Autoren-Anleitung
(`skills/CLAUDE.md` zu gross, fehlend oder mit `@`-Einbindung, Link auf eine fehlende Seite unter `skills/docs/`, falsche Link-Form,
Seite ohne Link aus `skills/CLAUDE.md`). Die Modell-Sicht unten prueft dann nur noch, was das Skript nicht abdeckt:
verwaiste `consumes`, zirkulaere `next`-Ketten und `Write` im Body ohne `allowed-tools`-Eintrag —
und zwar ueber dieselbe Quelle `skills/dtb-*/SKILL.md` (im Kit-Repo gibt es kein `.claude/skills/`).
Endet das Skript mit Exit 2 (Aufruf-/Umgebungsfehler, z.B. PyYAML fehlt) → seine Meldung als
WARNUNG zeigen und die volle Modell-Sicht laufen lassen. **Fehlt das Skript** (Zielprojekt —
`dtb:kit-sync` verteilt kein `scripts/`) → unveraendert die volle Modell-Sicht unten.

Scanne alle `.claude/skills/dtb-*/SKILL.md` im Projekt:

**Pflichtfelder pruefen:**
- `name` vorhanden → FEHLER wenn fehlend
- `description` vorhanden → FEHLER wenn fehlend
- `disable-model-invocation` vorhanden → WARNUNG wenn fehlend
- `allowed-tools` vorhanden → WARNUNG wenn fehlend
- `pipeline` Block vorhanden → WARNUNG wenn fehlend

**Pipeline-Konsistenz pruefen:**
- `pipeline.after`/`pipeline.next` sind **Listen** (oder null) — pruefe **jedes Listen-Element** als existierenden Skill (Verzeichnis `.claude/skills/dtb-*/SKILL.md` muss existieren) → FEHLER wenn ein Element nicht existiert
- `pipeline.consumes` Artefakte: Pruefe ob mindestens ein anderer Skill diese in `produces` listet → WARNUNG wenn verwaist
- Zirkulaere Referenzen (A→B→A via `next`, ueber alle `next`-Listenelemente) → FEHLER

**allowed-tools vs. Body pruefen:**
- Skill-Body samt Teil-Dateien (`*.md` neben `SKILL.md`) enthaelt einen Shell-Block (```` ```bash ````/`sh`/`shell`) oder einen Worktree-Guard-Anker
  (`## Worktree-Guard`, `**Teil-Guard (Worktree):**`), aber `allowed-tools` enthaelt `Bash` nicht → FEHLER
  (gleiche Einstufung wie `scripts/lint-skills.py`)
- Verweis `[name.md](name.md)` ohne Datei im Skill-Ordner, relativer `.md`-Link in anderer Form (Anker, `./`, Unterordner) oder Teil-Datei, zu der von `SKILL.md` aus kein Verweis fuehrt → FEHLER
- Skill-Body referenziert sonst `Write` oder `Bash` Aktionen, aber `allowed-tools` enthaelt es nicht → WARNUNG

#### Check 9: Memory-Health

- `MEMORY.md` existiert unter dem Memory-Pfad (`~/.claude/projects/.../memory/MEMORY.md`)
- Suche alle `.md`-Dateien im Memory-Verzeichnis (ausser MEMORY.md)
- Pruefe ob jede Memory-Datei in MEMORY.md referenziert ist (und umgekehrt)
- Pruefe ob Memory-Dateien gueltiges Frontmatter haben (name, type, description)

#### Check 10: Rules-Konsistenz

- `{config.paths.rules}/` Verzeichnis existiert → INFO wenn fehlend (kein Fehler — Rules sind optional)
- Falls vorhanden: Zaehle Rules-Dateien — **`lessons.md` und `DERIVED_STATE_RULES.md` ausnehmen**
  (keine Coding-Rules: `lessons.md` ist die Lektionen-Sammlung von `dtb:lesson`,
  `DERIVED_STATE_RULES.md` die Statusregel)
- Pruefe ob Rules-Dateien das erwartete Format haben (Titel `# Coding Rules:`, Sektionen wie `## Do's`, `## Don'ts`) — nur fuer echte Coding-Rules, nicht fuer die ausgenommenen Dateien
- Pruefe ob `**Manuell angepasst:**` Feld vorhanden → INFO wenn noch "Nein" (Hinweis: Review empfohlen)

#### Check 11: Kit-Drift (leichtgewichtig, ohne Netzwerk)

Kurzform des Drift-Checks aus `dtb:kit-sync` — nur melden, nie abgleichen.
Logik NICHT duplizieren: Hashing-Methode und Zustaende sind in
`skills/dtb-kit-sync/SKILL.md` definiert (Referenz 2).

- `~/.claude/dtb-lock.json` fehlt → INFO: Kit ohne Lock installiert, `/dtb:kit-sync install` empfohlen (adoptiert den Bestand)
- Lock korrupt (kein gueltiges JSON) → WARNUNG: `/dtb:kit-sync install` (Randfall 10)
- Pro `mode: synced`-Eintrag im Lock:
  - Kopie am `target` fehlt → WARNUNG
  - `kithash(Kopie)` ≠ Lock-`hash` → WARNUNG "weicht vom Lock ab"
- Falls `localPath` im Lock existiert: zusaetzlich Repo ↔ Lock vergleichen (Updates
  zaehlen) — sonst nur Hinweis: `Vollstaendiger Drei-Punkte-Check: /dtb:kit-sync check`
- Seeds (`mode: seed`) NIE pruefen

#### Check 12: Output-Style aktiviert (installiert vs. geschaltet)

Prueft, ob ein per kit-sync installierter Output-Style auch geschaltet ist — der Schalter
(`outputStyle` in `~/.claude/settings.json`) reist bei der Distribution NICHT mit; ohne diesen
Check laege die Datei auf einer frisch gesyncten Maschine stumm herum. Read-only, kein Netzwerk.

- Lock fehlt/korrupt ODER kein `output-styles/dtb-*`-Eintrag im Lock → eine ✅-Zeile
  „kein Output-Style im Lock nachweisbar" (bei fehlendem/korruptem Lock ist das keine
  Installations-Aussage — den Lock-Zustand meldet Check 11), kein Befund
- Sonst: `outputStyle`-Feld in `~/.claude/settings.json` pruefen
  - Feld gesetzt → ✅ aktiv (der Wert wird bewusst NICHT gegen den Style-Namen abgeglichen —
    einfacher Existenz-Check)
  - Feld fehlt → ℹ️ INFO mit beiden Wegen:
    `Style installiert, aber nicht aktiviert. Aktivierung: "outputStyle" in ~/.claude/settings.json setzen + Session-Neustart. Rueckweg: Feld entfernen + Session-Neustart.`
- Projektlokale Overrides (`.claude/settings.local.json`) bewusst NICHT pruefen —
  gewollte Settings-Praezedenz von Claude Code, kein Befund

---

### Schritt 2: Report generieren

Erstelle einen kompakten Report (max 80 Zeilen) im folgenden Format. Zeige Details nur bei FEHLER und WARNUNG — bei OK nur die Zusammenfassung.

```markdown
# Projekt-Health: {project_name}

**Datum:** YYYY-MM-DD
**Checks:** ✅ X bestanden, ⚠️ Y Warnungen, ❌ Z Fehler

---

## Config-Integritaet
- ✅/❌ workflow.config.yaml — {Status}
- ✅/❌ Pfade: {Anzahl}/{Anzahl} existieren
- ✅/❌ Repos: {Details pro Repo}

## Querverweise
- ✅/❌ BACKLOG → Features: {X}/{Y} Referenzen gueltig
- ✅/❌ Features → BACKLOG: {Orphan-Details falls vorhanden}
- ✅/ℹ️ Bugs → BACKLOG: {N} Bugs, davon {M} ohne Backlog-Eintrag
- ✅/⚠️ Bug-Status: {N}/{M} konsistent
- ✅/ℹ️ Tasks → BACKLOG: {N} Aufgaben, davon {M} ohne Backlog-Eintrag
- ✅/⚠️ Task-Status: {N}/{M} konsistent
- ✅/⚠️ INBOX → Features: {X}/{Y} ausgearbeitete Ideen mit gueltigem Link{; Change fehlt: #N, #M}
  {je „Change fehlt" eine Detailzeile: `  - #{N} → {naechster Schritt}{ (nur Discovery verlinkt — Status waere In Arbeit)}`}
- ✅/❌ Archiv: {Status}
- ✅/⚠️ Archivierbare Eintraege: {N} (Empfehlung: /dtb:archive bei >5)
- ✅/❌ WORKFLOW_STATUS → Logs: {Status}
- ✅/❌ WORKFLOW_STATUS → Plans: {Status}

## Status-Konsistenz
- ✅/❌ Feature-Status: BACKLOG ↔ Specs {konsistent/inkonsistent}
- ✅/❌ Laufende Arbeit: {Status}

## Namenskonventionen
- ✅/⚠️ dtb-project/: {Status}
- ✅/⚠️ features/: {Status}
- ✅/⚠️ skills/: {Status}

## Frische
- ✅/⚠️ WORKFLOW_STATUS: Aktualisiert vor {N} Tagen
- ✅/⚠️ BACKLOG: Aktualisiert vor {N} Tagen
- ✅/⚠️ Letzter Session-Log: {Datum}

## CLAUDE.md
- ✅/⚠️ Root: {{N} KB (Limit: 15) / keine Root-CLAUDE.md}

## Git
- ✅/⚠️ {Repo}: `{Branch}` — letzter Commit vor {N}, {Changes}

## Skill-Frontmatter
- ✅/⚠️ Pflichtfelder: {N}/{M} Skills vollstaendig
- ✅/⚠️ Pipeline: {N}/{M} Skills mit Pipeline-Block
- ✅/❌ Pipeline-Referenzen: {Status}
- ✅/⚠️ allowed-tools: {N}/{M} konsistent

## Memory
- ✅/❌ MEMORY.md: {N} Eintraege, {Status}

## Rules
- ✅/ℹ️ Rules-Verzeichnis: {vorhanden/nicht vorhanden}
- ✅/ℹ️ Rules-Dateien: {N} vorhanden
- ✅/ℹ️ Manuell reviewed: {N}/{M}

## Kit-Drift
- ✅/ℹ️/⚠️ Lock: {vorhanden ({N} Artefakte) / fehlt / korrupt}
- ✅/⚠️ Installierte Kopien: {N} synchron zum Lock, {M} abweichend, {K} fehlend → /dtb:kit-sync sync

## Output-Style
- ✅/ℹ️ {kein Output-Style im Lock nachweisbar / outputStyle gesetzt: {wert} / installiert, nicht aktiviert → Hinweis}
```

### Schritt 3: Empfohlene Aktionen

Am Ende des Reports: konkrete Handlungsempfehlungen, gruppiert in **zwei Kategorien** (nicht nur
nach Emoji sortiert). Jede Aktion bekommt einen konkreten Fix und eine Aufwandsschaetzung.

**Kategorisierung:**
- **A — Jetzt:** alle FEHLER (`❌`) sowie WARNungen, die die Verlaesslichkeit abgeleiteter
  Zustaende oder Querverweise brechen (unvollstaendige Change-Ordner, flache Alt-Dateien,
  kaputte Links/Orphans, Change-Datei-Namens-FEHLER).
- **B — Spaeter:** nachlaufende bzw. kosmetische WARNungen — Anzeige-Drift (per
  `/dtb:workflow-checkpoint` behebbar), Frische/Alter, Archiv-Empfehlung, Alt-Bestand-Migration,
  Namens-Warnungen ausserhalb `features/` — und `ℹ️`-Hinweise. Kein Handlungsdruck.
- **Tiebreak (Grenzfall):** Betrifft der Befund die Verlaesslichkeit abgeleiteter
  Zustaende/Querverweise → **A**, sonst → **B**.

**Aufwand:** `klein` (1 Kommando / <5 min), `mittel` (mehrere Schritte / Nachpflege),
`gross` (Migration / mehrere Dateien).

```markdown
---

## Zusammenfassung

✅ X bestanden | ⚠️ Y Warnungen | ❌ Z Fehler

### A — Jetzt
1. ❌ {Beschreibung} — Fix: `{Kommando/Aktion}` — Aufwand: {klein/mittel/gross}
2. ⚠️ {Beschreibung} — Fix: `{Kommando/Aktion}` — Aufwand: {klein/mittel/gross}

### B — Spaeter
1. ⚠️/ℹ️ {Beschreibung} — Fix: `{Kommando/Aktion}` — Aufwand: {klein/mittel/gross}
```

Leere Kategorie weglassen. Falls keine Fehler/Warnungen: "✅ Alle Checks bestanden — keine Aktionen noetig."

---

## Richtlinien

- **Readonly:** Keine Dateien aendern, nur lesen und pruefen
- **Schnell:** Kein Build, kein Test — nur Dateisystem + Git
- **Kompakt:** Max 80 Zeilen Output (Details nur bei Fehlern/Warnungen)
- **Deutsch:** Alle Texte auf Deutsch
- **Idempotent:** Kann jederzeit ohne Seiteneffekte ausgefuehrt werden
- **Kein Overkill:** Bei OK-Checks eine Zeile, nicht auswalzen
- **WARN-AND-CONTINUE:** Kein Einzel-Check-Fehler bricht den Report ab (Ausnahme: fehlende Config); nicht ausfuehrbare Checks als `⚠️` melden und weiterlaufen
- **Handlungsleitend:** Empfehlungen in A (jetzt) / B (spaeter) gruppieren, je mit konkretem Fix-Kommando + Aufwand

## Verwandte Skills

- `/dtb:kit-sync` — Kit-Drift im Detail pruefen und abgleichen (check/sync/install)
- `/dtb:backlog-status` — Backlog-Details
- `/dtb:archive` — Abgeschlossene/verworfene Eintraege archivieren
- `/dtb:workflow-resume` — Session fortsetzen
- `/dtb:project-init` — Erstinitialisierung

---

Fuehre jetzt den Health-Check durch und erstelle den Report.
