# Checkpoint im verlinkten Worktree

> Teil von `dtb:workflow-checkpoint`, gelesen aus dem Ordner seiner `SKILL.md`.

## Sende-Seite

**Sende-Seite (Weiche Wechsel/Ende):** Direkt nach der ⛔-Meldung genau diese Zeile:
`↳ Global wird nichts geschrieben — lokal nur die Uebergabe-Notiz (Git-Verwaltungsordner, nie committet)`

„Nichts schreiben" im Guard (`SKILL.md`) heisst in diesem Zweig: keine Datei im Arbeitsbaum und
nichts Globales, kein Commit — die einzige Schreibstelle ist die Notiz im Git-Verwaltungsordner.

Dann den Notiz-Stand in EINEM selbstaendigen Bash-Block lesen (eigene Shell — die
Pfad-Aufloesung steht in jedem Notiz-Block bewusst erneut):

```bash
G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/dev/null && pwd) || { echo NOTIZ-PFAD-FEHLT; exit 0; }
N="$G/dtb-session-uebergabe.md"
[ -f "$N" ] || { echo "KEINE-NOTIZ $N"; exit 0; }
case "$(grep '^## ' "$N" | tail -1)" in "## Ende-Block erzeugt"*) echo "ZUSTAND ERZEUGT $N";; *) echo "ZUSTAND OFFEN $N";; esac
grep '^Orchestrator:' "$N" | tail -1
```

`NOTIZ-PFAD-FEHLT` → fail-open: keine Weiche, nur der Ende-Zweig ohne Notiz (Punkt 3).
`ZUSTAND ERZEUGT` → alle Abschnitte sind schon in einem Block gemeldet; ein neuer
Ende-Block kumuliert nur, was danach kam. Ist danach nichts gekommen (diese Session hat seit
dem Marker nichts erledigt) → KEINE Weiche, kein leerer Block, kein Marker; genau eine Zeile:
`↳ Ende-Block schon erzeugt ({Zeitstempel des letzten Markers}), seither nichts Neues — kein neuer Block`.

1. **Vorschlag ableiten** (Slug aus dem Branch `feature/{slug}`, sonst aus dem
   Sitzungskontext): **Ende**, wenn die Fortschritts-Checkliste des eigenen Changes
   vollstaendig abgehakt ist (`plan.md` → `## Progress`; ohne Plan `## Fix-Schritte` in
   `bug.md` bzw. `## Schritte` in `task.md`) UND `features/{slug}/review.md` (falls
   vorhanden) keine Zeile mehr traegt, die mit `Decision: PENDING` BEGINNT (das
   Gesamt-Verdikt zaehlt nicht) UND, nur bei Changes mit `plan.md`, die Abnahme am Sammel-Gate gilt (Pfade
   relativ zum Git-Root, jeder Befehl mit `git -C '{root}'`; bei SHAs `repo-name@SHA` je Root): `## Abnahme`
   steht in `show 'HEAD:{plan.md}'` (ignoriert: in der Datei), ihr `{Stand}` ist ein Commit (`cat-file -e
   '{Stand}^{commit}'`), `log --no-merges --format='%h %s' {Stand}..HEAD -- . ':(exclude){Change-Ordner}'` nennt
   keinen Commit des Changes (auf `feature/{slug}` mit `--first-parent` jeder, sonst nur mit `({slug})` im
   Subject), und `diff --quiet {Stand} -- {Dateien der Phasen-Commits ausserhalb des Change-Ordners}` → Exit 0; sonst **Wechsel**.
   Als Textzeile ausgeben und auf die Antwort warten:
   `→ Vorschlag: {Wechsel | Ende} ({Grund}) · Antwort: „Wechsel" oder „Ende"`
   Nur diese beiden Woerter entscheiden, auch „weiter" nicht (gemeint ist oft „die Arbeit
   geht weiter"). Jede andere Antwort → genau eine Rueckfrage
   `„Wechsel" oder „Ende"?`; bleibt sie unklar → nichts schreiben, die Weiche endet.
2. **Wechsel** (Folgesession im selben Tab, z.B. Kontext voll):
   - Orchestrator-Adresse: juengste Angabe im Verlauf (Begruessungstext, Resume-Bericht
     oder Antwort auf dessen Adress-Rueckfrage — auch „ohne") → sonst juengster
     `Orchestrator:`-Wert der Notiz → sonst Textzeile
     `Orchestrator-Adresse? · weiter = ohne (Block manuell tragen)` („weiter" → `Orchestrator: —`).
     Die Adresse ist die Terminal-ID des Orchestrators in der Herdr-App (z.B. `t13`); ein
     Wert im Schema der alten `herdr`-CLI aus einer aelteren Notiz wird unveraendert
     uebernommen — die Leseseite meldet ihn als nicht erreichbar und fragt neu
   - Abschnitt nach dem Format `### Uebergabe-Notiz` (unten) aus dem Sitzungskontext
     bauen und mit GENAU diesem Block anhaengen — nur die beiden `{…}`-Stellen fuellen;
     die Ueberschrift samt Zeitstempel schreibt die Shell (das Modell kennt die Uhrzeit
     nicht). Nie ueberschreiben (append-only); kein Write-Werkzeug (der Git-Bash-Pfad ist
     unter Windows kein gueltiger Werkzeug-Pfad). Den Block OHNE die Listen-Einrueckung
     ausfuehren — sonst erkennt die Shell die Endmarke nicht; die eindeutige Endmarke
     `DTB_NOTIZ_EOF` kann im Inhalt nicht vorkommen:

     ```bash
     G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/dev/null && pwd) || { echo SCHREIBFEHLER; exit 1; }
     N="$G/dtb-session-uebergabe.md"; TS=$(date '+%Y-%m-%d %H:%M')
     V=$(grep -c '^## Wechsel ' "$N" 2>/dev/null); V=${V:-0}
     [ -f "$N" ] || cat >> "$N" <<'DTB_NOTIZ_EOF'
     {Kopf nach Format — nur beim ersten Wechsel}
     DTB_NOTIZ_EOF
     printf '\n## Wechsel %s\n\n' "$TS" >> "$N"
     cat >> "$N" <<'DTB_NOTIZ_EOF'
     {Felder des Abschnitts ab „Orchestrator:" nach Format — letzte Zeile „Naechster Befehl: …"}
     DTB_NOTIZ_EOF
     H=$(grep -c '^## Wechsel ' "$N"); L=$(grep -v '^[[:space:]]*$' "$N" | tail -1)
     [ "$H" -eq $((V+1)) ] && case "$L" in "Naechster Befehl:"*) true;; *) false;; esac && echo "GESCHRIEBEN $N" || echo SCHREIBFEHLER
     ```

   - Keine Statuszeile zaehlt wie `SCHREIBFEHLER`
   - `GESCHRIEBEN` → Ausgabe `→ Uebergabe-Notiz: {N}` und
     `→ jetzt: /clear, dann /dtb:workflow-resume`. KEIN Hand-off-Block, nichts an den
     Orchestrator
   - `SCHREIBFEHLER` → `⚠ Uebergabe-Notiz nicht geschrieben — kein /clear`; KEINE
     /clear-Zeile (sonst geht der Sitzungskontext verloren)
3. **Ende** (Arbeit in diesem Worktree fertig zur Abnahme):
   - Zuerst, mit und ohne Notiz: die Lauf-Zeile mit dem Bash-Block aus `### Lauf-Zeile` (unten) holen. Sie kommt
     beim Erzeugen des Blocks (naechster Punkt) woertlich unter die Kopfzeile, nie selbst ausgefuellt. Wird der
     Aufruf abgelehnt, steht dort `Lauf: nicht erfasst (Aufruf abgelehnt)`. Auch ein kumulierter Block traegt nur
     diese eine, jetzt geholte Zeile
   - Hand-off-Block (Format: naechste Sektion) erzeugen und vollstaendig ausgeben.
     Die Notiz mit GENAU diesem Block lesen:

     ```bash
     G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/dev/null && pwd) || { echo NOTIZ-PFAD-FEHLT; exit 0; }
     N="$G/dtb-session-uebergabe.md"
     [ -f "$N" ] && cat "$N" || echo KEINE-NOTIZ
     ```

     **Mit Notiz** kumuliert er alle
     Abschnitte seit dem letzten Ende-Marker plus die aktuelle Session (= alles seit dem
     letzten Abschnitt oder Marker, den diese Session selbst geschrieben hat, sonst ab
     Session-Beginn — nichts doppelt melden): je Feld
     chronologisch aneinandergereiht (aelteste Session zuerst), Dubletten bleiben stehen —
     kein Ermessens-Zusammenlegen; `- keine` entfaellt, sobald das Feld Inhalt hat.
     **Ausnahme `Offene Punkte / Naechste Schritte`:** Momentaufnahme, nicht kumuliert —
     nur die Liste der aktuellen Session (sie fuehrt die noch offenen Punkte der
     Vorabschnitte fort, die ihr der Resume zeigte; Regel im Notiz-Format). Sonst stuenden
     erledigte Punkte als offen im Block.
     Felder ohne Block-Gegenstueck gehen nach `Offene Punkte / Naechste Schritte`: je
     Kandidat `- Lektion-Kandidat: …`, je noch offener Punkt aus `Uncommittet:`
     und der aktuellen Session `- Uncommittet: …` (Momentaufnahme-Regel im Notiz-Format); `Naechster Befehl:`
     entfaellt. Kopfzeile und Format bleiben unveraendert — die Empfangsseite merkt nichts
   - Danach, nur wenn die Notiz existiert, den Ende-Marker mit GENAU diesem Block
     anhaengen (Zeitstempel aus der Shell). Die Notiz bleibt als Beleg bis zum Abbau:

     ```bash
     G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/dev/null && pwd) || { echo SCHREIBFEHLER; exit 1; }
     N="$G/dtb-session-uebergabe.md"; TS=$(date '+%Y-%m-%d %H:%M')
     [ -f "$N" ] || { echo KEINE-NOTIZ; exit 0; }
     V=$(grep -c '^## Ende-Block erzeugt ' "$N")
     printf '\n## Ende-Block erzeugt %s\n' "$TS" >> "$N"
     [ "$(grep -c '^## Ende-Block erzeugt ' "$N")" -eq $((V+1)) ] && echo GESCHRIEBEN || echo SCHREIBFEHLER
     ```

     `SCHREIBFEHLER` → `⚠ Ende-Marker nicht geschrieben — Notiz gilt weiter als ungesendet`
     (der Block ist trotzdem gueltig; die Abbau-Warnung meldet sich dann zu Recht)
   - **Ohne Notiz:** Block nur aus dem Sitzungskontext; was `git status --short` zeigt, als
     `- Uncommittet: …` unter `Offene Punkte / Naechste Schritte`
   - Die Worktree-Session uebergibt den Block an die Orchestrator-Session. Transport in
     der Herdr-App: nach der Rueckweg-Anweisung aus dem Verlauf (Begruessungstext von
     `dtb:pane-start` bzw. Resume-Bericht) — den Block zuerst in die dort genannte
     Hand-off-Datei im Git-Verwaltungsordner schreiben, dann von dort an das
     Orchestrator-Terminal senden; die Kommandozeile steht nur dort, nie hier. Ohne
     Herdr-App oder ohne Adresse: manuell kopieren.
     Der Orchestrator checkpointet damit (Empfangsseite: Schritt 1)

Ausserhalb des Git-Verwaltungsordners wird weiterhin NICHTS geschrieben — der Block ist
Chat-Output; die Hand-off-Datei des Rueckwegs liegt wie die Notiz im
Git-Verwaltungsordner (nie committet, verschwindet mit dem Abbau).

---

## Worktree-Hand-off (Worktree → Orchestrator)

> Nicht zu verwechseln mit dem `## Handoff`-Block in WORKFLOW_STATUS.md (Uebergang
> Session→Folgesession, Teil 2/Schritt 4) — dieses Konzept hier ist die Uebergabe
> Worktree→Orchestrator. Grep-eindeutiges Token: `WORKTREE-HANDOFF`.

### Hand-off-Block (Format — die eine Quelle)

Der Block ist **status-neutral** (`DERIVED_STATE_RULES.md` §1.1): er enthaelt bewusst
KEINE `- [ ]`-Checkboxen (nichts, das eine Status-Ableitung mitzaehlen koennte) — nur
einfache Aufzaehlungen. Pflichtfelder sind die `HANDOFF`-Kopfzeile und `Erledigt:`;
alle uebrigen Felder duerfen mit `- keine` gefuellt sein.

```text
WORKTREE-HANDOFF (dtb) — Quelle: {feature-slug} @ {branch | detached HEAD ({short-sha})}, {YYYY-MM-DD HH:MM}
{Lauf-Zeile, woertlich aus ### Lauf-Zeile}

Erledigt:
- {was wurde umgesetzt, mit Datei-/Schritt-Bezug}

Entscheidungen:
- {getroffene Entscheidung + 1-Satz-Begruendung, oder "- keine"}

Dateien:
- {pfad} - {Kurzbeschreibung, oder "- keine"}

Offene Punkte / Naechste Schritte:
- {offener Punkt, oder "- keine"}

Uebersprungene globale Updates (Teil-Guards):
- {z.B. "INBOX #NN: Link/Status nachziehen", oder "- keine"}
```

**Branch-Angabe:** Steht der Worktree auf einem detached HEAD, `detached HEAD ({short-sha})`
eintragen, nie raten oder leer lassen.

Die Felder bilden 1:1 auf das Session-Log-Format ab (Teil 1): Erledigt → Implementiert,
Dateien → Dateien, Entscheidungen → Kontext, Offene Punkte → Naechste Schritte. Die Lauf-Zeile geht in
den Kontext; ohne sie ist der Block trotzdem vollstaendig.
Zeilen `Nicht ausfuehrbar: …` aus dem Verlauf (`dtb:implement`, Phase ohne Commit-Diff) woertlich
unter `Entscheidungen:` eintragen.
`skills/CLAUDE.md` (Orchestrator-Muster) verweist hierher — Format nur hier pflegen.

### Lauf-Zeile

> **Kopplungs-Hinweis:** Anker von `dtb:worker` (Pane-Auftrag, Auftrag des Subagenten, Report-Vorlage), geprueft im
> Register von `scripts/lint-skills.py`. Das Format erzeugt `skills/dtb-worker/laufzeile.py`; gelesen wird es in
> `handoff-empfang.md` (Punkt 3) und im Eval-Fall `checkpoint-ende` — Aenderung dort → beide mitziehen.

Die Zeile sagt, womit ein Lauf entstand: Basis-Commit, Kit-Stand, Rechner, Modell, Traeger, Startzeit. Die Werte
kommen aus dem Programm, nie aus dem Gedaechtnis. In EINEM selbstaendigen Bash-Block, `{worktree-pfad}` = Git-Root
dieses Worktrees:

```bash
W="{worktree-pfad}"
PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
[ -n "$PY" ] || { echo "Lauf: nicht erfasst (Python ab 3.7 fehlt)"; exit 0; }
PROG="$HOME/.claude/skills/dtb-worker/laufzeile.py"
[ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-worker/laufzeile.py"; }
[ -f "$PROG" ] || { echo "Lauf: nicht erfasst (laufzeile.py fehlt)"; exit 0; }
"$PY" -I "$PROG" zeile --worktree "$W" || echo "Lauf: nicht erfasst (Programm abgebrochen)"
```

- **Woertlich uebernehmen:** genau die Zeile, die mit `Lauf:` beginnt, auch `Lauf: nicht erfasst (…)`. Nie ergaenzen,
  nie ein `unbekannt` ersetzen. Zeilen mit `Hinweis:` nennen nur den Grund fuer ein `unbekannt` und bleiben draussen
- **Rechnername im Klartext:** Die Zeile gelangt ins Session-Log bzw. in den Worker-Report und damit ins Repo, in jedem
  Projekt, auch bei Kunden und in oeffentlichen Repos. Einen Ausschalter gibt es nicht (entschieden 2027-01-02)
- **Bericht, kein Nachweis:** Die Startdaten liegen im Git-Verwaltungsordner, dort darf auch der Worker schreiben
- **`(abweichend)`** hinter dem Kit-Stand: Die installierte `dtb-worker/SKILL.md` passt nicht zum Lock. Andere Dateien
  prueft die Zeile nicht

### Uebergabe-Notiz (Format — die eine Quelle)

Die Notiz traegt den Uebergang **Session → Folgesession im selben verlinkten Worktree**
(Kontext voll, `/clear`) — das Gegenstueck zu `## Handoff` in WORKFLOW_STATUS.md, das im
Worktree nur als veraltete Branch-Kopie existiert. Geschrieben wird sie ausschliesslich von der
Sende-Seite (Weiche in `## Sende-Seite` oben).

- **Pfad:** `$(git rev-parse --git-dir)/dtb-session-uebergabe.md` — der Git-Verwaltungsordner
  des Worktrees (`<haupt>/.git/worktrees/<name>/`) liegt ausserhalb des Arbeitsbaums: nie in
  `git status`, nie committet, keine Ignorier-Regel noetig, verschwindet mit dem Abbau
  (`git worktree remove`/`prune`)
- **Aufbau:** Kopf einmalig beim ersten Wechsel; je Wechsel ein Abschnitt; nach jedem
  Ende-Block ein Ende-Marker. **Append-only** — nie umschreiben, nie loeschen: die Zustellung
  des Blocks wird nicht bestaetigt, erst der Marker macht „ungesendet" pruefbar (letzte
  `## `-Ueberschrift ist kein Ende-Marker)
- **Status-neutral:** keine `- [ ]`-Checkboxen (wie der Block, `DERIVED_STATE_RULES.md` §1.1)
- **Felder:** die fuenf Block-Felder 1:1 (der Ende-Pfad kumuliert mechanisch), dazu
  `Uncommittet:` und `Lektion-Kandidaten:` (Verluste, die der Block nicht kennt) sowie
  `Naechster Befehl:` fuer die Folgesession
- **`Uncommittet:` ist eine Momentaufnahme:** gueltig ist nur der juengste Abschnitt (die
  Folgesession committet aeltere Punkte mit); im Ende-Block zaehlt davon nur, was
  `git status --short` jetzt noch zeigt. Beide Leser (Resume, Ende-Zweig) folgen dieser Regel
- **`Offene Punkte / Naechste Schritte` ist ebenfalls eine Momentaufnahme:** jeder Abschnitt
  fuehrt die VOLLSTAENDIGE aktuelle Liste — noch offene Punkte frueherer Abschnitte uebernehmen,
  erledigte weglassen (sie stehen unter `Erledigt:`). Gueltig ist der juengste Abschnitt, im
  Ende-Block die Liste der aktuellen Session. `Uebersprungene globale Updates` bleiben dagegen
  kumulativ — sie sind Auftraege an den Orchestrator und im Worktree nie erledigt
- **Orchestrator-Adresse:** Momentaufnahme je Abschnitt — fluechtig; die Leseseite prueft sie,
  bevor sie sie anzeigt

```text
# Session-Uebergabe (dtb) — {feature-slug} @ {branch | detached HEAD ({short-sha})}

Rolle: interaktive Arbeits-Session (ein Mensch arbeitet hier) — kein autonomer Worker
Schreibgrenzen: nur Code und Change-Ordner dieses Changes; zentrale Dateien (WORKFLOW_STATUS.md, INBOX.md, BACKLOG.md, Changelog) schreibt allein der Orchestrator — Teil-Guards ueberspringen sie mit einer ↷-Zeile
Rueckweg: am Ende der Arbeit /dtb:workflow-checkpoint → „Ende"; den WORKTREE-HANDOFF-Block woertlich und vollstaendig inkl. Kopfzeile erst in die Hand-off-Datei schreiben, dann an den Orchestrator senden

## Wechsel {YYYY-MM-DD HH:MM}

Orchestrator: {terminal-id | —}

Erledigt:
- {was wurde umgesetzt, mit Datei-/Schritt-Bezug}

Entscheidungen:
- {Entscheidung + 1-Satz-Begruendung, auch Plan-Abweichungen, oder "- keine"}

Dateien:
- {pfad} - {Kurzbeschreibung, oder "- keine"}

Offene Punkte / Naechste Schritte:
- {offener Punkt, oder "- keine"}

Uebersprungene globale Updates (Teil-Guards):
- {jede ↷-Zeile dieser Session als Auftrag, oder "- keine"}

Uncommittet:
- {was die Folgesession mitcommitten muss, z.B. SHA-Rueckschreibung in plan.md, oder "- keine"}

Lektion-Kandidaten:
- {Kandidat, der NICHT unter `## Lektion-Kandidaten` in plan.md/bug.md steht, oder "- keine"}

Naechster Befehl: {/dtb:… — der Wiedereinstieg der Folgesession}

## Ende-Block erzeugt {YYYY-MM-DD HH:MM}
```

> **Kopplungs-Hinweis (Format-Leser):** Gelesen wird die Notiz von `dtb:workflow-resume`
> (Schritt 2a) und `notiz_stand` in `skills/dtb-worker/abschluss.py`. Dateiname, Ueberschriften
> `## Wechsel` / `## Ende-Block erzeugt` und Feldnamen hier aendern → beide im selben Zug mitziehen. „Offen
> oder erzeugt" entscheidet ueberall die letzte `## `-Ueberschrift — Grep `"## Ende-Block erzeugt"\*)` ueber
> `skills/dtb-*/*.md`, Zielzahl 2 (hier und Resume Schritt 2a).
