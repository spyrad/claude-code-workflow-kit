## Parallele Sessions (Schreibgrenze, Orchestrator-Muster, Worktree-Guard)

### Schreibgrenzen-Regel (die eine Quelle)

**Global geteilte Dateien haben genau einen Schreiber: die Session im Haupt-Checkout
(Orchestrator).** Global geteilt ist alles ausserhalb des eigenen Change-Ordners
`features/<slug>/`: `WORKFLOW_STATUS.md`, `BACKLOG.md`, `INBOX.md`,
Changelog-Tagesdateien, `project-rules/lessons.md`, `project-meetings/`, `archive/`.
In einem verlinkten Worktree entstehen ausschliesslich Feature-Artefakte des eigenen
Changes; alles Globale erreicht das Projekt erst ueber den Orchestrator (Hand-off) bzw.
die Abnahme.

Diese Regel ist bewusst NUR hier ausformuliert — die Worktree-Guards der Skills und die
Autonomie-Regel von `dtb:worker` verweisen hierher, kein zweiter gepflegter Wortlaut.

### Orchestrator-Muster

- Genau EINE Orchestrator-Session pro Projekt-Checkout: sie fuehrt alle global
  schreibenden Skills aus (Checkpoint, INBOX, Backlog, Archiv, Lektionen samt Kuratierung,
  Meetings) — der Checkpoint schreibt seit 2026-09-08 auch selbst nach
  `project-rules/lessons.md`/`INBOX-BEFUNDE.md` (Verlustfunde, seit 2026-11-03 ohne Rueckfrage —
  nur moegliche Duplikate fragt der Kontrollpunkt)
- N Worker-Sessions, je eine pro Change, je in einem eigenen Worktree — empfohlener Weg
  sind die nativen CC-Worktree-Tools (`EnterWorktree`/`ExitWorktree`, Subagents mit
  `isolation: worktree`); sie uebernehmen Pfad, Branch-Anlage und Aufraeumen
- Worker-Sessions uebergeben ihre Session-Inhalte am Ende als Hand-off an die
  Orchestrator-Session, die den Checkpoint ausfuehrt (Transport in der Herdr-App: Block in
  die Hand-off-Datei im Git-Verwaltungsordner, dann per `hc send` an das
  Orchestrator-Terminal; Fallback: Text der Guard-Abbruchmeldung manuell tragen).
  Format: `skills/dtb-workflow-checkpoint/worktree.md` → „Hand-off-Block", Empfangsseite:
  `handoff-empfang.md` im selben Ordner (die eine Quelle — hier nur der Verweis)
- **Pane-Worker (automatisierte Variante):** `dtb:worker` kann Worker als echte
  Claude-Code-Sessions in eigenen, benannten Tabs der Herdr-App fuehren (Traeger `pane`
  statt Subagent; seit 2026-11-12 ueber `hc`/`herdr-app`, die alte `herdr`-CLI ist
  abgeloest) — Worktree-Anlage, Beauftragung und Rueckweg des Hand-off-Blocks laufen dann
  automatisiert; Rueckfrage und Ende meldet die App von selbst, ein Hook oder Takt ist
  nicht noetig, nur die Zeit misst ein einmaliger Wecker. Der Mensch behaelt Freigabe und
  Diff-Abnahme. Die Schreibgrenze setzt hier zusaetzlich Claude Code durch: Der Worker startet mit eigenen
  Settings, die Push, Pull Request, zentrale Dateien, MCP-Dienste und Write/Edit ausserhalb des Worktrees
  ablehnen. Luecken bleiben, vor allem Umwege ueber die Shell (`sh -c`, eigenes Skript, Schreiben
  ausserhalb der zentralen Dateien); deshalb stehen die Verbote weiter im Auftrag. Interaktive Tabs aus
  `dtb:pane-start` und Subagenten haben diese Sperren nicht. Mechanik, Auftragstext, Luecken
  und Gate: `skills/dtb-worker/SKILL.md` → „Traeger-Weiche" / „Pane-Auftrag"
  (die eine Quelle — hier nur der Verweis)
- **Bekannte Grenze:** Der Guard erkennt nur verlinkte Worktrees. Zwei Sessions im
  SELBEN Checkout oder Schreiber aus fremden Projekten verletzen das Muster, ohne dass
  der Guard feuert — Leitplanke ist diese Konvention, Auffangnetz die Lesestand-Pruefung
  der lesend-entscheidenden Skills (`idea-review`, `workflow-resume`)

### Skill-Kategorien (Worktree-Verhalten)

| Kategorie | Verhalten im verlinkten Worktree | Skills |
|-----------|----------------------------------|--------|
| **Voll-Guard** (nur Orchestrator) | Harter Abbruch vor dem ersten Schreiben (Vorlage unten) | `workflow-checkpoint` (Sonderfall: schreibt im verlinkten Worktree ausschliesslich die Uebergabe-Notiz im Git-Verwaltungsordner — ausserhalb des Arbeitsbaums, nie committet, nie global; die Schreibgrenzen-Regel bleibt unberuehrt), `idea`, `idea-review`, `idea-triage`, `archive`, `lesson`, `lesson-curate`, `meeting-dump`, `task`, `bug-report`, `pane-start` (Sonderfall: `produces` leer — Voll-Guard aus betrieblichem Grund, verlinkte Worktrees legt man nur vom Haupt-Checkout aus an) |
| **Teil-Guard** (hybrid) | Laeuft normal am EIGENEN Change, ueberspringt aber die globalen Schreibschritte (INBOX-Status/-Link, BACKLOG-Eintrag) mit einer Hinweiszeile; das Uebersprungene gehoert in den Hand-off | `feature-discover`, `feature-plan`, `feature-fast` |
| **Worktree-faehig** | Unveraendert (schreiben nur `features/<slug>/` des eigenen Changes) | `impl-plan`, `implement`, `debug-plan`, `impl-review`, `open-question` |
| **Read-only-Sichten** | Unveraendert — Lesen ist ungefaehrlich (Lesestand kann veraltet sein) | `workflow-next`, `backlog-status`, `session-summary`, `meeting-agenda`, `idea-rank`, `no-loss-check`, `project-dashboard`, `feature-start` (seit 2026-11-10 `produces: []` — laedt nur Bug-/Aufgaben-Kontext), … |

Einteilungs-Kriterium ist das `produces:`-Frontmatter — mechanisch pruefen, nie
schaetzen: Erzeugt ein Skill NEUE Change-Ordner oder schreibt er quer (zentrale Dateien,
fremde Changes) → **Voll-Guard**. Arbeitet er am eigenen Change und zieht global nur
Status/Links nach → **Teil-Guard**. Schreibt er nur den eigenen Change-Ordner →
**worktree-faehig**. Ein NEUER Skill mit globalen `produces`-Eintraegen uebernimmt die
Guard-Vorlage ab dem ersten Tag. Betrieblich begruendete Ausnahmen schlagen das
`produces`-Kriterium — sie stehen als benannter Sonderfall direkt in der Tabelle
(derzeit nur `pane-start`: legt Worktrees vom Haupt-Checkout an). Der Sonderfall bei
`workflow-checkpoint` ist davon verschieden: keine Kategorie-Ausnahme, sondern eine benannte
Schreibstelle ausserhalb des Arbeitsbaums (Uebergabe-Notiz) innerhalb des Voll-Guards.

### Worktree-Guard (kanonische Vorlage)

Jeder **Voll-Guard**-Skill traegt frueh (vor seinem ersten schreibenden Schritt) eine
Sektion, die mit der Zeile `## Worktree-Guard` beginnt — sie ist der Grep-Anker der
Spiegel-Verifikation (bewusst OHNE Schritt-Nummer: die Skills haben eigene
Schritt-0-Sektionen, eine zweite Null waere ambig). **Bash-Block und ⛔-Fence sind
byte-identisch zu uebernehmen** (im Fence variiert nur der Skill-Name); Rahmenprosa und
Echo-Absatz gemaess der Referenz-Instanz `skills/dtb-idea/SKILL.md` — bei Abweichung
zwischen dieser Vorlage und der Referenz-Instanz gilt die Referenz-Instanz, und die
Abweichung ist ein Befund. Die Byte-Gleichheit prueft `scripts/lint-skills.py` (Register `BLOCKS`): Bash-Block
und ⛔-Fence jedes Skills, von dieser Vorlage nur den Bash-Block. Ein neuer Voll-Guard-Skill kommt dort in
`GUARD_SKILLS`; verglichen wird er auch ohne Eintrag, aber nur mit Eintrag faellt ein spaeter verlorener Guard auf:

Pruefung in EINEM selbstaendigen Bash-Block (eigene Shell — Setup nie auslagern; die
cd/pwd-Normalisierung ist Pflicht: ohne sie liefert der Vergleich in Unterverzeichnissen
des Haupt-Checkouts False Positives, und `--path-format` existiert erst ab Git 2.31):

```bash
G=$(git rev-parse --git-dir 2>/dev/null) || { echo DURCHLASS-NOGIT; exit 0; }
C=$(git rev-parse --git-common-dir 2>/dev/null) || { echo DURCHLASS-NOGIT; exit 0; }
G=$(cd "$G" 2>/dev/null && pwd) || { echo DURCHLASS-NOGIT; exit 0; }
C=$(cd "$C" 2>/dev/null && pwd) || { echo DURCHLASS-NOGIT; exit 0; }
if [ "$G" = "$C" ]; then echo HAUPT-CHECKOUT; else echo "WORKTREE (Haupt-Checkout: $(dirname "$C"))"; fi
```

- `DURCHLASS-NOGIT` (kein Git-Repo/Fehlschlag) oder `HAUPT-CHECKOUT` → **Durchlass, kein
  Output** (der Guard ist im Normalfall unsichtbar — keine Bestaetigungszeile; jeder
  Fehlschlag der Erkennung failt einheitlich offen und markiert als `DURCHLASS-NOGIT`)
- **Branch-Pruefung (optional, nur im `HAUPT-CHECKOUT`-Fall):** Ist `parallel.default_branch`
  in `workflow.config.yaml` gesetzt (nicht `null`) und `git branch --show-current` ungleich
  diesem Wert → Abbruch mit Hinweis „globale Dateien gehoeren auf `{default_branch}`".
  Bei `null` oder fehlendem Key entfaellt die Pruefung ersatzlos (Bestandsprojekte
  verhalten sich unveraendert)
- `WORKTREE` (verlinkter Worktree) → **harter Abbruch** vor jedem Schreiben:

```
⛔ {skill} schreibt globale Dateien und laeuft nur in der Orchestrator-Session
   (Schreibgrenzen-Regel: globale Dateien haben genau einen Schreiber —
   die Session im Haupt-Checkout).
   Haupt-Checkout: {Pfad aus der WORKTREE-Ausgabezeile}
   {Capture-Skills mit uebergebenem Text: „Dein Text geht nicht verloren — dort absetzen:"
    + fertiger Befehl `/dtb:{skill} "{erfasster Text}"`}
```

- **Echo-Verhalten:** Nur bereits uebergebener/erfasster Text wird geechot. Greift der
  Abbruch VOR einem Erfassungs-Dialog, gibt es nichts zu echoen — die Meldung nennt nur
  den Befehl ohne Text-Anteil
- **Teil-Guard-Variante:** Teil-Guard-Skills fuehren dieselbe Pruefung aus, brechen aber
  NICHT ab — im Worktree ueberspringen sie ihre globalen Schreibschritte mit genau einer
  Hinweiszeile `↷ {Datei}-Update uebersprungen (Worktree) — in den Hand-off aufnehmen`
  und arbeiten normal weiter. Ihr Grep-Anker ist die Zeile `**Teil-Guard (Worktree):**`
  an der uebersprungenen Schreibstelle (zusaetzlich in `open-question` fuer den
  Slug-Override auf fremde Changes — die worktree-faehig-Einstufung gilt nur fuer den
  abgeleiteten Default-Fall)

### Lesestand-Pruefung (Spiegel-Anker)

Die lesend-entscheidenden Skills tragen eine Sektion mit der Anker-Zeile
`Lesestand-Pruefung (Lese-Seite)` — Ueberschriftsebene folgt der lokalen Konvention des
Skills, der Anker ist der Zeilentext. Spiegel: `dtb-idea-review`, `dtb-workflow-resume`.
Woertlich gespiegelte 3-Schritte-Struktur: (1) beim Einlesen mtime der Steuer-Dateien
merken, (2) unmittelbar vor dem Trigger erneut pruefen — bei Abweichung Re-Read +
genau eine ⚠-Zeile nur bei tatsaechlicher Inhaltsabweichung (mtime-only = still,
geloeschte Datei = Abweichung), (3) bewusste Restluecke (kein Locking) benennen.
Deklarierte Anpassungspunkte je Skill: der **Trigger** (idea-review: vor jeder
Statusentscheidung; workflow-resume: vor der Report-Ausgabe) und die **Dateiliste**.
