# Ablauf im Haupt-Checkout und ohne Git

> Teil von `dtb:workflow-checkpoint`, gelesen aus dem Ordner seiner `SKILL.md`.

---

## Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

Falls nicht vorhanden: Verwende Fallback-Pfade `dtb-project/project-workflows/` und `dtb-project/project-changelog/`.

---

## Teil 1: Session-Log

### Datei
- Pfad: `{config.paths.changelog}/YYYY-MM/YYYY-MM-DD.md`
- Falls Datei existiert: Neue Session anhaengen (mit `---` Trenner)
- Falls neu: Neue Datei erstellen

### Session-Nummer
- Zaehle vorhandene Sessions in der Datei
- Neue Session bekommt naechste Nummer
- Zeitstempel: Aktuelle Zeit (HH:MM Format)

### Format

```markdown
## Session {N} - {HH:MM}

### Implementiert
- Feature/Fix/Aenderung 1
- Feature/Fix/Aenderung 2
- Verlustpruefung: {D} dringend → {L…, #…} erfasst · {W} kann warten (Ideen ins Becken, Rest Befehle im Report) · {S} gefiltert

### Dateien
- `pfad/zur/datei.py` - Kurzbeschreibung der Aenderung

### Kontext
1-2 Saetze: Warum diese Aenderungen? Welches Problem wurde geloest?

### Naechste Schritte
- [ ] Offener Punkt 1 (seit YYYY-MM-DD)
- [ ] Offener Punkt 2 (seit YYYY-MM-DD)

### Aufgaben-Abgaenge
- erledigt: {Aufgabe} (seit YYYY-MM-DD)
- verworfen: {Aufgabe} (seit YYYY-MM-DD) — Grund: {Grund}
- aufgegangen in „{Ziel}": {Aufgabe} (seit YYYY-MM-DD)
```

### Richtlinien
- **Technisch**: Dateinamen, Funktionsnamen, konkrete Werte
- **Praezise**: Was genau wurde geaendert, nicht nur "Code optimiert"
- **Kontext**: Kurz erklaeren warum, nicht nur was
- **Deutsch**: Alle Texte auf Deutsch
- **Verlustpruefung (Pflicht, auch bei 0/0/0)**: letzter Bullet unter `### Implementiert` im festen
  Format oben (Quelle: Schritt 0, „Funde erfassen"). Pfeil-Slot: `→ {L…, #…} erfasst[ · {n} nicht erfasst
  ({Grund})]` oder `→ nichts erfasst ({nur Duplikate|>10 Funde|Rueckfall Pfad 1|Rueckfall Pfad 2|Schreibfehler|Abbruch})`
  — Gruende wie in der ⚠-Zeile der Bestaetigung; der Pfeil-Teil entfaellt nur ohne Eingang, nicht schon bei
  `{D}` = 0 (auch „Kann warten"-Ideen werden geschrieben); Pruefung uebersprungen → `Verlustpruefung uebersprungen — {Grund}` statt der Zaehl-Zeile
- **Naechste Schritte** uebernehmen die Punkte samt `(seit …)` aus der neuen Liste (ohne Kontext/`· behalten`/⏳, §9.1)
- **Aufgaben-Abgaenge** aus dem Vergleich (Schritt 1): einfache Aufzaehlung, KEINE Checkboxen; der Abschnitt entfaellt bei 0 Abgaengen

---

## Teil 2: WORKFLOW_STATUS.md aktualisieren

### Datei
- Pfad: `{config.paths.workflows}/WORKFLOW_STATUS.md`
- **IMMER UEBERSCHREIBEN** (nicht anhaengen)
- **Max 60-80 Zeilen** — keine Detail-Tabellen, nur 1-Zeilen-Zusammenfassungen mit Links; `## Offene Aufgaben` hat Vorrang (nie still kuerzen, Abbau nur ueber ⏳ §9.4)

### Aufbau: generierter Statusblock + manueller Kontextblock

Der Statusblock wird aus Artefakten GENERIERT (Regeln:
`{config.paths.rules}/DERIVED_STATE_RULES.md`, Fallback
`dtb-project/project-rules/DERIVED_STATE_RULES.md`). **Befuelle ausschliesslich die
`{Platzhalter}` — Struktur, Spaltennamen und feste Texte duerfen NICHT umformuliert
werden.** Keine freien Statusaussagen im generierten Block; Prosa gehoert in den
Session-Log oder den Kontextblock, abgeleiteter Status nie in den Kontextblock.

### Template

```markdown
# Workflow-Status: {config.project_name}

**Letztes Update:** YYYY-MM-DD
**Letzter Session-Log:** `{config.paths.changelog}/YYYY-MM/YYYY-MM-DD.md`

---

## Status (generiert aus Artefakten — nicht manuell editieren)

| Item | Status (abgeleitet) | Fortschritt | Naechster Schritt |
|------|---------------------|-------------|-------------------|
| {Feature/Bug/Task-Name} | {abgeleiteter Status} | {X/Y oder —} | {erster nicht abgehakter Schritt N.M oder /dtb:skill} |

{Pro Konflikt genau 1 Zeile: ⚠ {Item}: {Quelle} sagt "{Feld}", Artefakte zeigen "{abgeleitet}"}
{Falls keine aktiven Items: "Kein aktives Feature."}

---

## Kontext (manuell)

| Kennzahl | Wert |
|----------|------|
| **Blocker** | Keine / [Beschreibung] |
| **Notizen** | [optional, 1 Zeile] |

---

## Offene Aufgaben

- [ ] [Aufgabe 1] — Kontext: [kurz] (seit YYYY-MM-DD)
- [ ] [Aufgabe 2] — Kontext: [kurz] (seit YYYY-MM-DD[ · behalten YYYY-MM-DD — nur Altbestand])

---

## Abgeschlossene Meilensteine (kompakt)

| Datum | Meilenstein | Ergebnis | Details |
|-------|-------------|----------|---------|
| YYYY-MM-DD | [Meilenstein] | [Ergebnis] | `[Link zu Quelle]` |

---

## Pausierte Themen

### [Ticket-ID]: [Titel]
**Status:** [Warum pausiert]
**Details:** `[Link zu Planfile oder Testbericht]`

---

## Handoff

**Naechster Befehl:** `{konkret abgeleiteter Befehl, z.B. /dtb:implement NAME oder /dtb:impl-plan NAME}`
**Empfehlung:** Neue Session mit `/clear` starten, dann `/dtb:workflow-resume` (stellt Kontext her), danach obigen Befehl.
```

### Handoff generieren (Schritt 4)

`dtb:workflow-resume` liest den Block: Zeilen `**Naechster Befehl:**` / `**Empfehlung:**` nie umformulieren.
- **Naechster Befehl** aus dem abgeleiteten Stand: „Geplant" (0/Y) → `/dtb:implement {NAME}` bei `Reviewed`,
  `/dtb:plan-review {NAME}` bei `Entwurf` (Kopf-Statusfeld von `plan.md`, gelesen nach
  `DERIVED_STATE_RULES.md` §7.3); „In Arbeit"
  (erster offener `## Progress`-Schritt) → `/dtb:implement {NAME}`; „Fertig zum Testen" (Y/Y)
  nach dem Kernsatz Sammel-Gate (Schritt 2 Punkt 3), in dieser Reihenfolge: „Abgenommen" gesetzt (in
  diesem Lauf aus `## Abnahme` oder von Hand) → `/dtb:archive`; `Decision: PENDING` offen oder kein Review
  fuer den Endstand → `/dtb:impl-review {NAME}`; sonst → `/dtb:implement {NAME}` (Sammel-Gate). Das
  Gesamt-Verdikt in `review.md` entscheidet nichts; PLAN fehlt →
  `/dtb:impl-plan {NAME}`; kein aktives Item → `/dtb:workflow-next`
- **Fallback:** Ist kein naechster Befehl eindeutig ableitbar, KEINEN erfinden — schreibe
  `Naechster Befehl: — offen — (mit /dtb:workflow-next bestimmen)`
- **Becken-Erinnerung:** Zaehle die ungesichteten Zeilen in `INBOX-BEFUNDE.md` — ungesichtet =
  Sichtung-Spalte `leer` ODER `L1 …` ODER `Altbestand` (Definition im Becken-Kopf). Ab `idea_triage.becken_schwelle` (Default 10) genau EINE Zeile anhaengen:
  `**Becken:** {N} ungesichtet → /dtb:idea-triage`. Darunter oder ohne Datei → keine Zeile

---

## Ausfuehrung

### Schritt 0: Verlustpruefung (vorgeschaltet)

Zuerst laeuft `/dtb:no-loss-check`: Er meldet, was nur im Chat lebt. Nur hier beeinflusst ein Fund noch
diesen Checkpoint. Der Aufruf aus diesem Skill ist erlaubt.

**Weich, nie blockierend:**
- Skill nicht installiert → **eine** Hinweiszeile (`Verlustpruefung uebersprungen —
  dtb:no-loss-check nicht installiert (/dtb:kit-sync)`), danach unveraendert weiter mit Schritt 1
- Funde gemeldet → die Gruppe „Vor dem Checkpoint erledigen" und die **Ideen**-Funde aus „Kann warten"
  erfasst dieser Schritt selbst, ohne Rueckfrage (unten); der Rest bleibt kopierfertige
  Befehle im Report. **Der Checkpoint bricht nie ab.** Aus dtb:workflow-checkpoint aufgerufen entfaellt die Abschlussfrage immer — der Checkpoint erfasst selbst.
- Lief die Pruefung in dieser Sitzung bereits, laeuft sie hier **trotzdem erneut**; den Zweitlauf regelt
  `dtb:no-loss-check` (Randfall 3)

#### Funde erfassen (ohne Rueckfrage)

**Eingang:** die Funde mit einer `→ /dtb:lesson`- oder `→ /dtb:idea`-Zeile unter
`## Vor dem Checkpoint erledigen` **plus die Ideen-Funde aus `## Kann warten`**; Lektionen nur aus der
ersten Gruppe. Die `→`-Zeile liefert Typ und Freitext. Funde anderer Skills (`open-question`) gehoeren
**nie** zum Eingang: Sie bleiben Befehle im Report und zaehlen nur in `{D}` mit, nie in Mengenprobe,
Mengengrenze, Pfeil-Teil oder unter „erfasst". Ohne Eingang entfaellt dieser Block **still**.

> **Kopplung:** liest Gruppen-Ueberschriften und `→`-Zeile von `dtb:no-loss-check`, beides zusammen aendern.

**Struktur-Check (Kopplungs-Waechter):** Die Erfassungsregeln stehen in `dtb:lesson`, `dtb:idea` und
`dtb:idea-triage`, nie hier. Vor dem ersten Schreiben muss die Quelle existieren und ihre Anker tragen:

- **Quelle aufloesen — Repo zuerst, dann Installation:** `skills/dtb-{lesson,idea,idea-triage}/SKILL.md`
  relativ zum Projekt-Root (im Kit-Repo die Quelle), sonst `~/.claude/skills/dtb-{lesson,idea,idea-triage}/SKILL.md`.
  Nur Quellen, deren Typ im **Eingang** vorkommt, auch aus `## Kann warten`
- **Anker-Grep** auf die ganze Zeile (`tr -d '\r' | grep -x -F`), nie als Substring — Hinweise dort zitieren
  den Titel:

  | Quelle | Anker (woertlich) | Traegt |
  |--------|-------------------|--------|
  | `dtb:lesson` | `## Schritt 2: In 4 Felder strukturieren` | Feld-Ableitung |
  | `dtb:lesson` | `## Schritt 3: Duplikat-Check` | Duplikat-Bewertung Lektion |
  | `dtb:lesson` | `## Schritt 4: Append-only speichern` | Schreibmechanik `lessons.md` |
  | `dtb:idea` | `## Duplikat-Check` | Duplikat-Bewertung Idee |
  | `dtb:idea-triage` | `## Schreibmechanik INBOX-BEFUNDE.md` | Schreibmechanik Becken + Nummernkreis |

- Alle Anker gefunden → eine Statuszeile, weiter: `🧩 Struktur-Check: {n}/{n} Anker in {aufgeloeste Quelle(n)} gefunden`
- **Zwei getrennte Fehlerpfade** (fehlende Installation ist KEINE Drift), beide mit **Rueckfall je Quelle**:
  Funde des gefallenen Typs bleiben Befehle im Report, erfasst werden nur Typen mit gruener Quelle; faellt
  jede Quelle, weiter mit Schritt 1:

  1. Datei in beiden Quellen nicht gefunden → Installations-Problem:
     ```
     ⚠ Erfassungs-Quelle dtb:{lesson|idea|idea-triage} weder im Projekt (skills/) noch global
        (~/.claude/skills/) gefunden. → /dtb:kit-sync sync, Funde bleiben Befehle im Report.
     ```
  2. Datei vorhanden, Anker fehlt → Struktur-Drift:
     ```
     ⚠ Struktur-Check fehlgeschlagen: {Quelle} — Anker "{Anker}" nicht gefunden.
        dtb:{lesson|idea|idea-triage} wurde umgebaut; ich schreibe NICHT auf veralteter Basis. → diesen
        Block anpassen (die Kopplungs-Hinweise dort nennen diesen Leser). Funde bleiben Befehle.
     ```

**Vorbereitung je Fund (per Referenz, die Regeln dort lesen):**
- Lektion → `## Schritt 2: In 4 Felder strukturieren` und `## Schritt 3: Duplikat-Check` aus
  `dtb:lesson`; Idee → `## Duplikat-Check` aus `dtb:idea`, verglichen gegen **beide** Dateien (`INBOX.md` UND `INBOX-BEFUNDE.md`)

**Mengengrenze vor dem Schreiben (L90):** Mehr als 10 Funde im Eingang → nichts erfassen, keine
Duplikat-Frage, alle Funde bleiben Befehle im Report, ⚠-Zeile in Schritt 6 (Schutz vor einer Fehlerkennung).
Sonst zaehlen: zu schreiben + Duplikat-Treffer = Eingang (ohne Typen mit gefallener Quelle) — stimmt es
nicht, neu zaehlen statt schreiben.

**Schreiben (per Referenz)** — je Fund ohne Duplikat-Treffer: Lektion → `## Schritt 4: Append-only
speichern` aus `dtb:lesson`; Idee → `## Schreibmechanik INBOX-BEFUNDE.md` aus `dtb:idea-triage` (legt
die Datei bei Fehlen an). **Herkunfts-Marker** nur fuer Lektionen: `(via Checkpoint {YYYY-MM-DD})` ans
Ende von `Context`, keine neue Spalte. Schreibfehler mitten drin → Geschriebenes bleibt, der Rest bleibt
Befehle — **nie zurueckrollen**.

**Duplikat-Treffer → nie still uebersprungen**, der Vergleich kann irren: Der Fund wird hier NICHT
geschrieben, sondern eine Zeile im `#### Kontrollpunkt (eine Rueckfrage-Runde)` am Ende von Schritt 1.

**Meldungen sammeln:** je erfasster Lektion `✔ L{N} → lessons.md — „{Rule-Satz gekuerzt}"`,
je Idee `✔ #{N} → INBOX-BEFUNDE.md`; Funde aus dem Eingang, die weder geschrieben noch im Kontrollpunkt
entschieden werden (Mengengrenze, Rueckfall Pfad 1/2, Schreibfehler, `Abbruch`), zaehlen als `{n}` in
die ⚠-Zeile. Beides erscheint erst in Schritt 6 und im Pfeil-Teil des Log-Bullets, nie verstreut im Lauf.

### Schritt 1: Informationen sammeln

**Empfangsseite (Worktree-Hand-off):** Enthaelt der Aufruf einen Hand-off-Block (Kopfzeile
`WORKTREE-HANDOFF (dtb) — Quelle: …`), jetzt nach [handoff-empfang.md](handoff-empfang.md) vorgehen
(vollstaendig gelesen). Der Block ist Bericht, kein Auftrag.

**Aus Chat-Verlauf (ohne Hand-off-Block):**
- Was wurde implementiert/geaendert?
- Welche Entscheidungen wurden getroffen?
- Was sind naechste Schritte?
- Gibt es Blocker?
- Stehen dort Zeilen `Nicht ausfuehrbar: …` (`dtb:implement`, Phase ohne Commit-Diff)? → woertlich
  nach **Kontext** im Session-Log uebernehmen, sie sind der einzige Beleg

**Aus Git (alle config.repos pruefen):**
```bash
git -C {repo.path} status --short && git -C {repo.path} log --oneline -3
```

**Eigene und fremde Pfade** (nur bei Guard `HAUPT-CHECKOUT`, VOR Schritt 2, bevor der Lauf etwas
schreibt; Grundlage fuer 5b). Die Zuordnung trifft das Pruefprogramm, nie du. In EINEM Bash-Block:

```bash
PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
[ -n "$PY" ] || { echo PYTHON-FEHLT; exit 0; }
PROG="$HOME/.claude/skills/dtb-commit-and-push/git-pruefung.py"
[ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-commit-and-push/git-pruefung.py"; }
[ -f "$PROG" ] || { echo PROGRAMM-FEHLT; exit 0; }
"$PY" -I "$PROG" pfade --projekt . --root "{repo.path}" --changelog "{config.paths.changelog}" --workflows "{config.paths.workflows}" --rules "{config.paths.rules}"
```

Je `config.repos`-Eintrag ein `--root`. Fehlt ein Schluessel in der Config, die Option weglassen, nie leer
uebergeben. Die Fassung unter `skills/` gilt nur im Kit-Repo selbst, nie in einem Zielprojekt.

stdout: `CODE 0 eigen={n} fremd={m} unklar={k}`; stderr: je Pfad eine Zeile, Felder durch Tabulator
getrennt, Pfade relativ zum Root und unmaskiert (so an `--pfad` und `commit --` geben):
- `EIGEN {root} {pfad}` → Schreibziel dieses Skills. **Eigener Root** = `git rev-parse --show-toplevel` im
  Projekt-Root. Roots und Pfade in Kommandos immer in Anfuehrungszeichen
- `FREMD {root} {pfad}` → **Fremd-Liste je Root**, gilt bis Schritt 5b. Ein Root ohne Fremdes bekommt
  keine Mitnehmen-Zeile
- `UNKLAR {root} {Name}` → in keinen Commit, Schritt 6: `⚠ nicht committet, Dateiname mit Steuerzeichen: {Name}`
- `ROOT-FEHLER {root} {grund}` → Schritt 6: `⚠ {Root}: {grund}`; kein Commit und kein Push nur in diesem Root
- **Zaehlprobe:** Weicht die Zahl der gelesenen Zeilen je Art von der CODE-Zeile ab → keine Mitnehmen-Frage,
  kein Mitnehmen-Commit, `spec.md`/`task.md` gelten als fremd (`↷`-Zeile mit Grund „nicht sicher gelesen"), Schritt 6:
  `⚠ Aenderungen nicht sicher gelesen ({gelesen} statt {gemeldet})`
- `PROGRAMM-FEHLT`, `PYTHON-FEHLT` oder Code 2 mit `invalid choice` auf stderr (altes Programm) → keine
  Mitnehmen-Frage, kein Commit, kein Push; Log und Status werden trotzdem geschrieben. Schritt 6:
  `⚠ Pruefprogramm fehlt → /dtb:kit-sync sync` und `→ Weiter mit: /dtb:commit-and-push`
- jeder andere Code → ebenso, statt der ⚠-Zeile `⚠ {Grund aus stderr}`; gar keine `CODE`-Zeile →
  `⚠ keine Meldung des Pruefprogramms`

**`spec.md`/`task.md`** meldet das Programm nie als `EIGEN`. Eigen sind sie nur, wenn Schritt 2 ihr
`**Status:**`-Feld schreibt UND sie hier NICHT unter `FREMD` standen. Standen sie dort, bleiben sie fremd:
Sie laufen ueber die Mitnehmen-Frage, und bei `nein` bleibt auch ihre Status-Synchronisation uncommittet
(eine `↷`-Zeile in Schritt 6) — sonst ginge ein fremder Spec-Entwurf still mit. Skill-Dateien sind immer
fremd: Nacharbeit an Skills bekommt einen eigenen Commit, nie den `docs(session)`-Commit.

**Aufgaben-Vergleich (§9 — hier, VOR Teil 1: der Log braucht die Abgaenge):** Jeder Punkt der bisherigen Liste wird weitergetragen oder bekommt genau einen Abgangsvermerk in `### Aufgaben-Abgaenge`.
- **Basis:** `## Offene Aufgaben` der `WORKFLOW_STATUS.md` auf der Platte, gelesen VOR dem Ueberschreiben. Datei/Sektion fehlt oder leer → kein Vergleich, alle Punkte gelten als neu
- **Zuordnung nach Sinn, nicht Wortlaut:** umformuliert = derselbe Punkt, `seit` wandert woertlich mit;
  unsicher → Frage „ist X = Y?" in den Kontrollpunkt (unten), nie raten. Naechste Schritte aus dem Chat ohne alten Punkt = neu, `seit` = heute
- **Abgang:** Session belegt die Erledigung → `erledigt`; Hinweis auf Abgang ohne Beleg → Frage in den Kontrollpunkt; ohne
  Session-Signal still weitertragen — nie still streichen. `verworfen` nur mit Grund; zusammengelegt/
  aufgeteilt/ersetzt (1:1 nur bei ausdruecklich genannter Abloesung — dann Vorrang vor „neu") → `aufgegangen in „{Ziel}"`,
  das Ziel erbt das **aelteste** `seit`
- **Uebergang:** Punkt ohne `seit` → Datum des ersten Auftretens im Session-Log als `(seit ≤YYYY-MM-DD)`,
  nichts gefunden → heute mit `≤`

**⏳ Alter (§9.4) — auf der NEUEN Liste:** Schwelle `status.alter_schwelle_tage`
(Default 7 bei fehlendem Key); faellig = heute − juengeres Datum von `seit`/`behalten` ≥ Schwelle → ⏳ am
Zeilenende. **Keine Frage, kein neuer `· behalten`-Stempel**, vorhandene woertlich weitertragen: ⏳ bleibt
stehen, bis der Punkt ueber ein Session-Signal abgeht (erledigt/verworfen mit Grund → Abgangsvermerk).
Punkte mit offener Zuordnung bekommen ⏳ nach der Antwort, falls sie dann faellig sind. `{K}` = ⏳-Zeilen
der neuen Liste, **gezaehlt nach dem Kontrollpunkt**, fuer die Bestaetigung (Schritt 6).

> **Kopplung:** Kopie von `DERIVED_STATE_RULES.md` §9, zusammen aendern (Anker: `Aufgaben-Abgaenge`).

#### Kontrollpunkt (eine Rueckfrage-Runde)

Was der Lauf nicht allein entscheiden darf, in EINER Nachricht: moegliche Duplikate unter den
Verlustfunden (Schritt 0), unsichere Zuordnungen und Abgaenge ohne Beleg aus dem Aufgaben-Vergleich, dazu je
Root mit fremden Aenderungen die Frage „mitnehmen?" (Schritt 5b). Verlustfunde ohne Treffer und ⏳ fragen
nicht. **Ohne solche Frage → keine Runde**, weiter mit Schritt 2. **Nicht hierher gehoeren:** fehlende
Pflichtfelder eines Hand-off-Blocks (Empfangsseite Punkt 1 — vor allem anderen) und die Abnahme-Frage (Schritt 2).

**Mengenprobe vor dem Zeigen (L90):** Nummern = Duplikat-Treffer + Zuordnungs- + Abgangsfragen + Mitnehmen-Zeilen (je Root mit Fremdem eine), sonst neu zaehlen.

**Format** — fortlaufend nummeriert, Kurzfassung je Zeile (nie der volle Wortlaut der vier Felder
einer Lektion), Bestandstext auf ~120 Zeichen gekuerzt:

```
# Kontrollpunkt — {F} Frage(n)

1  Lektion „{Rule-Satz gekuerzt}" — dasselbe wie L{N} „{Bestand gekuerzt}"{ +N weitere}?
2  Idee „{Idee-Satz gekuerzt}" — dasselbe wie #{N} ({Status}) „{Bestand gekuerzt}"{ +N weitere}?
3  „{neuer Punkt}" = „{alter Punkt}" (seit YYYY-MM-DD)?
4  „{alter Punkt}" erledigt? — Hinweis: {Session-Signal}
5  Fremde Aenderungen in {Root} ({n} Dateien: {bis 5 Pfade}{ +N weitere}) — als eigenen Commit „{Message}" mitnehmen?

Eine Antwort, z. B. „1 ja · 2 nein · 3 ja · 4 verwerfen: doppelt · 5 ja":
  {Nr} ja | {Nr} nein · {Nr} verwerfen: {Grund} (nur Abgangs-Zeilen) · {Nr} ja, Message: {Text} (nur Mitnehmen-Zeilen)
```

**Message der Mitnehmen-Zeile:** Stil aus `git -C {Root} log --oneline -5` (Sprache,
Conventional-Commits-Praefix), Titel imperativ, knapp, ohne Punkt — abgeleitet aus den fremden Pfaden und dem
Chat-Verlauf. Ohne das Wort „push" und ohne Git-Schalter (z.B. `--amend`): Die Git-Sperren pruefen auch die
Nachricht. `{Root}` als Ordnername, bei nur einem Root genuegt `.`.

**Antwortregeln** — jede Zeile wird mit `ja`/`nein` beantwortet:
- **Duplikat-Zeile:** `ja` → nicht erfassen, Meldung `übersprungen — ähnlich {Fundstelle}`; `nein` →
  erfassen wie in Schritt 0 („Schreiben", per Referenz)
- **Zuordnungs-Zeile:** `ja` → derselbe Punkt, `seit` wandert woertlich mit; `nein` → alter Punkt
  weiter, neuer Punkt neu (`seit` heute)
- **Abgangs-Zeile:** `ja` → Abgangsvermerk `erledigt`; `nein` → still weitertragen;
  `verwerfen: {Grund}` → Abgangsvermerk `verworfen` (§9.3)
- **Mitnehmen-Zeile:** `ja` → zweiter, eigener Commit dieser fremden Pfade mit der gezeigten Message
  (Schritt 5b); `ja, Message: {Text}` → derselbe Commit mit `{Text}` als Message; `nein` → die
  fremden Aenderungen bleiben unangetastet (vorab Gestagtes bleibt gestaged)
- **`Abbruch`** (ganze Antwort — keine unklare) → Duplikat-Funde nicht erfassen, sie bleiben Befehle
  (⚠-Zeile in Schritt 6); Zuordnungs-, Abgangs- und Mitnehmen-Zeilen wie `nein`
- **Verb und Nummer muessen zusammenpassen:** `verwerfen` auf einer Duplikat-, Zuordnungs- oder
  Mitnehmen-Zeile gilt als unklar, ebenso `Message:` auf jeder anderen als einer Mitnehmen-Zeile
- **Ohne Angabe oder unklar → genau eine Fallback-Rueckfrage** nur zu diesen Nummern
  (`{Nr} ja / {Nr} nein?`) — nie still entscheiden. Bleibt sie unklar → wie `nein`: eine sichtbare Dublette
  ist spaeter korrigierbar, ein still verlorener Fund nicht
- Nur das Geaenderte kurz rueckbestaetigen, nicht den ganzen Kontrollpunkt erneut zeigen

**Danach schreiben:**
1. **Duplikat-Zeilen mit `nein`** per Referenz wie Schritt 0 („Schreiben"); ihre Meldungen und die
   `übersprungen`-Zeilen gehen in den Erfassungs-Block (Schritt 6)
2. **Zuordnungen und Abgaenge** in die neue Liste: Abgaenge nach `### Aufgaben-Abgaenge` (Schritt 3), die
   Liste nach `## Offene Aufgaben` (Schritt 4)
3. **Mitnehmen-Zeilen:** Entscheid je Root merken (`ja` + Message oder `nein`), ausgefuehrt erst in Schritt 5b

### Schritt 2: Status ableiten & Anzeige-Felder synchronisieren

Der Status wird NICHT abgefragt, sondern ABGELEITET (Regel-Datei lesen, siehe Teil 2):

1. **Leite den Status aller aktiven Items ab:** `features/*/plan.md` `## Progress`-Checkboxen zaehlen
   (0/Y = Geplant, X/Y = In Arbeit, Y/Y = Fertig zum Testen); Bugs/Tasks ueber die
   Checkliste in `bug.md`/`task.md` (Regel-Datei §1.5). Pruefe dabei, ob Checkboxen dieser Session
   abgehakt wurden — falls nicht, erinnere daran (Flip-Bedingung §2, Loop in `dtb:implement`)
2. **Synchronisiere die Anzeige-Felder** mit dem abgeleiteten Status (Regel-Datei §1.3):
   - Status-Spalte in BACKLOG.md (Abschnitte "Aktive Features"/"Aufgaben")
   - **Spalte `#` in BACKLOG.md** (INBOX-Nummer der Idee, abgeleitete Anzeige — alle Tabellen
     mit Datei-Spalte: die vier Standardtabellen, ggf. Alt-Abschnitt "Bugs"):
     - **Spalte fehlt** in einer Tabelle (Bestandsprojekt) → Kopf um `| # |` und Trennzeile um
       `|---|` ergaenzen, jeder Datenzeile eine erste Zelle voranstellen (Wert wie unten)
     - **Einzelne Zeile im Altformat** unter einem Kopf mit `#` (weniger Zellen als der Kopf) → ebenso
       eine erste Zelle voranstellen und den Wert ableiten — der Feature-Name ist nie eine Nummer
     - **Kein Wert** = Zelle fehlt, ist leer oder traegt `—` → bei jedem Lauf neu ableiten.
       Der Ordner ist `features/<slug>/` bzw. `archive/<slug>/` aus der Datei-Spalte der Zeile;
       traegt die Datei-Spalte keinen solchen Pfad (`-`, flache Altdatei wie `FEATURE_*.md`)
       → `—`, keinen Slug aus Altnamen raten. Quellen — Treffer aus BEIDEN zusammennehmen:
       1. `INBOX.md`: Zeilen, deren Change-Link (`→ features/<slug>/…`) auf diesen Ordner zeigt
       2. `archive/ARCHIVE_LOG.md`: `Idee`-Eintraege `#{N}` mit Link auf `features/<slug>/…`
          bzw. `archive/<slug>/…` (Altlinks auf flache Dateien zaehlen nicht)
       Ein oder mehrere Treffer (Teil-Routing) → die kleinste Nummer; kein Treffer → `—`.
       Nackte Zahl (`107`, nicht `#107`)
     - **Eine eingetragene Zahl wird NIE ueberschrieben**, weder mit einer anderen Zahl noch mit `—`: Die
       Quelle kann verschwinden (`dtb:archive` verschiebt INBOX-Zeilen), die Nummer bleibt richtig

     > **Kopplung:** Kopie von `DERIVED_STATE_RULES.md` §3, zusammen aendern (Anker: „Spalte `#` in BACKLOG.md").
   - `**Status:**`-Zeile in `features/<slug>/spec.md` bzw. `task.md`
   - Datum in "Letzte Aktualisierung"
   - **Falls `dtb-project/project-strategy/ROADMAP.md` existiert**: Statusspalte nach Regel-Datei §5
     synchronisieren (Change-ID = Slug → Ordner-Zustand: `archive/<slug>/` = `done`,
     `features/<slug>/` = `in-progress`, sonst gesetzter Doc-Status). Existiert die Datei
     nicht → still ueberspringen (kein Hinweis)
3. **Nur explizite Zustaende erfragen** (Regel-Datei §1.2 — nicht ableitbar).

   **Zuerst: Abnahme vom Sammel-Gate uebernehmen, ohne Frage.** Fuer jedes Item mit `plan.md`, das
   vollstaendig abgehakt und noch nicht `Abgenommen` ist:

   **Kernsatz Sammel-Gate:** Sind alle Schritte abgehakt, gilt der Reihe nach: Abnahme gilt → `/dtb:workflow-checkpoint`; `Decision: PENDING` offen oder kein Review fuer den Endstand → `/dtb:impl-review`; sonst Sammel-Gate offen → `/dtb:implement`.
   - `{root}` ist der Git-Root (`git rev-parse --show-toplevel`), alle Pfade relativ dazu. **Mehrere Repos:**
     `Stand` und `Geprueft bis` tragen je Root eine SHA mit Praefix (`repo-name@SHA`, Root ueber
     `config.repos`) — Praefix abtrennen, jede Bedingung im zugehoerigen Root pruefen, alle muessen zutreffen.
     Den Abschnitt `## Abnahme` gibt es nur im Root von `plan.md`; je Root zaehlen dessen eigene Phasen-Commits
   - **Abnahme gilt**, wenn alle drei zutreffen: `## Abnahme` steht in `git -C '{root}' show 'HEAD:{plan.md}'`,
     `{Stand}` stammt von dort (ist `plan.md` ignoriert: beides aus der Datei);
     `git -C '{root}' cat-file -e '{Stand}^{commit}'` → Exit 0 (leerer `{Stand}` → gilt nicht); danach wurde nichts geaendert —
     `git -C '{root}' log --no-merges --format='%h %s' {Stand}..HEAD -- . ':(exclude){Change-Ordner}'` nennt
     keinen Commit des Changes (auf `feature/{slug}` mit `--first-parent`, dort zaehlt jeder; sonst nur die
     mit `({slug})` im Subject), und die Dateien der Phasen-Commits ausserhalb des Change-Ordners sind
     inhaltsgleich: `git -C '{root}' diff --quiet {Stand} -- {Dateien}` → Exit 0 (`{Dateien}` aus
     `git -C '{root}' show --name-only --format= {SHA}` je Phasen-Commit). Sonst fehlt sie oder ist verfallen
   - **Review fuer den Endstand**, wenn `review.md` existiert, keinen `Teil-Scope:` im Kopf traegt und
     `git -C '{root}' merge-base --is-ancestor {SHA der letzten Phase} {Geprueft-bis-SHA}` → Exit 0 (erste
     SHA je Progress-Zeile, letzte Phase mit SHA in diesem Root). Das Gesamt-Verdikt zaehlt nie

   Gilt die Abnahme → `**Status:** Abgenommen` in `spec.md` und BACKLOG.md setzen, Beleg in den Session-Log
   (`Abnahme {Item}: {Beleg} (Sammel-Gate {Datum})`) und in der Bestaetigung (Schritt 6) die Zeile
   `→ {Item}: Abgenommen (Beleg vom {Datum}: {Beleg})`. Keine Rueckfrage.

   > **Kopplung:** Kopie von `DERIVED_STATE_RULES.md` §1.2 (dort alle Spiegel), zusammen aendern (Anker:
   > „Kernsatz Sammel-Gate"). Kurzform fuer den Worktree: `worktree.md`, Punkt 1.

   **Fuer alle uebrigen** frage NUR, wenn ein Item vollstaendig abgehakt ist oder der Chat-Verlauf es
   nahelegt. Bei einem Feature mit offenem Gate steht der Grund in der ersten Zeile darunter:

```
{Item-Name} ist fertig umgesetzt (alle Schritte abgehakt).
{Nur mit plan.md: Sammel-Gate offen ({keine Abnahme | Abnahme vom {Datum} verfallen: {Grund} | nicht committet | Stand nicht aufloesbar}) — empfohlen: {Befehl laut Kernsatz: /dtb:impl-review {slug} | /dtb:implement {slug}}}
  1. Fertig zum Testen (Standard — keine Aktion noetig)
  2. Abgenommen (getestet & freigegeben — Beleg-Rueckfrage folgt)
  3. Abgeschlossen → /dtb:archive
  4. Pausiert (mit Grund)
```

   **Beleg-Rueckfrage bei „Abgenommen":** „Abgenommen"
   wird NICHT auf blossen Zuruf gesetzt. Bei Wahl 2:
   1. Lies die `#### Manual`-Checkpoint-Kriterien aus `features/{slug}/plan.md` und liste
      die offenen (Alt-Plan ohne geteilte Kriterien → alle Kriterien listen):
      ```
      Abnahme {Item-Name} — diese manuellen Pruefungen belegen die Abnahme:
        - [ ] {Manual-Kriterium}
      Bestaetigt? Kurzer Beleg (1 Zeile, z.B. "im Zielprojekt X durchgespielt"):
      ```
   2. Antwort des Nutzers als 1-Zeilen-Beleg in den Session-Log uebernehmen
      (Abschnitt „Implementiert" oder „Kontext": `Abnahme {Item}: {Beleg}`)
   3. **Keine/ausweichende Antwort → Status bleibt „Fertig zum Testen"** (kein stilles
      Durchwinken); hat der Plan gar keine Kriterien, genuegt der Freitext-Beleg

4. **Falls kein aktives Item betroffen ist**, ueberspringe diesen Schritt ohne Nachfrage.

### Schritt 3: Session-Log schreiben

### Schritt 4: WORKFLOW_STATUS.md aktualisieren
- Halte die 60-80 Zeilen-Grenze ein

### Schritt 4b: Dashboard aktualisieren

1. **Schalter:** `dashboard.bei_checkpoint` aus `workflow.config.yaml` lesen — fehlt der Key oder
   der Block, gilt `true`. Bei `false` → Schritt still ueberspringen (keine Zeile in Schritt 6)
   - **Seite vorhanden?** `dtb-project/project-dashboard.html` muss schon existieren (`test -f`). Fehlt sie →
     Schritt still ueberspringen, keine Zeile in Schritt 6; der Checkpoint legt sie nie selbst an, das tut
     nur `/dtb:project-dashboard`
   - Beides erfuellt → [dashboard.md](dashboard.md) vollstaendig lesen und mit Punkt 2
     dort weitermachen

### Schritt 5: Archiv-Hinweis pruefen

Zaehle in INBOX.md (Status `Verworfen` + `Ausgearbeitet` nur mit gueltigem Change-Link — §8, „Change fehlt" zaehlt nicht) und BACKLOG.md (Abschnitt "Abgeschlossen") die archivierbaren Eintraege.

- Falls >5 archivierbare Eintraege: Hinweis in die Bestaetigung aufnehmen
- Falls <=5: Keinen Hinweis zeigen

### Schritt 5b: Sichern (Commit und Push)

Committet ohne Rueckfrage die eigenen Pfade mit fester Message, Fremdes nur nach `ja` im Kontrollpunkt als
eigenen Commit; Push nur per Opt-in am Repo-Eintrag. Jeder Folgeschritt haengt am Erfolg des vorigen; alle Zeilen sammeln sich fuer Schritt 6.

1. **Nur bei Guard `HAUPT-CHECKOUT`.** `DURCHLASS-NOGIT` → Schritt entfaellt still
2. **Pruefprogramm** wie in Schritt 1 („Eigene und fremde Pfade") aufloesen: die ersten fuenf Zeilen jenes
   Blocks stehen bewusst in jedem Bash-Block erneut (eigene Shell). Meldete Schritt 1, dass es fehlt oder
   scheitert → weiter mit 5c (zaehlt dort als gestoppter Commit), nie ein Commit ohne Pruefung.

   > **Kopplung:** Programm und Codes gehoeren `dtb:commit-and-push`. Den Unterbefehl `pr` ruft dieser Skill nie auf.

   **Aufruf und Ausgabe:** `"$PY" -I "$PROG" {unterbefehl} --root "{root}" …`; stdout ist genau eine
   Zeile `CODE {n} {kurzgrund}`. Der Kurzgrund ist der Text jeder ⚠-Zeile unten — nie selbst
   umformulieren, keine Deutung der git-Ausgabe. `commit-check`: `0` ok, sonst Stopp. `push`: `0` gepusht,
   `30` nichts zu pushen, sonst Stopp. Betroffene Pfade stehen auf stderr
3. **Je Root mit `ja` im Kontrollpunkt zuerst der Mitnehmen-Commit:**
   1. `commit-check --root "{root}" --pfad "{fremder Pfad}" …` (alle Pfade der Fremd-Liste, relativ zum
      Root) → Code ≠ 0: `⚠ Mitnehmen ({Root}): {kurzgrund}`, nichts stagen, nichts committen
   2. Sonst untracked fremde Pfade gezielt `git -C {root} add -- {pfad}`, dann
      `git -C {root} commit -q -m "{Message}" -- {fremde Pfade}` mit der Message aus dem Kontrollpunkt
4. **Eigene Pfade bestimmen:** den `pfade`-Block aus Schritt 1 erneut ausfuehren (jetzt ist geschrieben) und
   die `EIGEN`-Zeilen nehmen, dazu die eigenen `spec.md`/`task.md` mit dem Pfad aus ihrer `FREMD`-Zeile dieses
   Laufs (keine Zeile = unveraendert oder ignoriert). Sonst gilt fuer Fremdes weiter die Liste aus Schritt 1.
   `UNKLAR` und Fehler wie dort; weicht die Zahl der Zeilen ab → kein Checkpoint-Commit, ⚠-Zeile wie dort, weiter mit Punkt 7. Keine →
   `↷ nichts zu committen (eigene Pfade ignoriert oder unveraendert)`, weiter mit Punkt 7
5. **`commit-check --root "{root}" --pfad "{eigener Pfad}" …`** → Code ≠ 0:
   `⚠ {kurzgrund}` + Hinweis, kein Checkpoint-Commit
6. **Dann der Checkpoint-Commit:** untracked eigene Pfade (neuer Session-Log, neuer Monatsordner)
   gezielt `git -C {root} add -- {pfad}`, dann `git -C {root} commit -q -m "{Message}" -- {eigene Pfade}`.
   Immer per Pfadangabe, nie `add -A`: vorab gestagte fremde Dateien bleiben draussen
   und gestaged. Message: `docs(session): Checkpoint {YYYY-MM-DD} S{N} - {Kurzthema}` (Session-Nummer
   aus Teil 1, Kurzthema aus dem Log-Eintrag)

   **Message einzeilig per `-m`** (beide Commits), nie per Datei oder heredoc. Vor dem
   Einsetzen in `"…"` aus Kurzthema bzw. Mitnehmen-Message `"` durch `'` ersetzen und
   `` ` ``, `$` und `\` entfernen. Auch das Kurzthema ohne das Wort „push" und ohne Git-Schalter.

   **6a. Fehlschlag (beide Commits):** Commit-Exit ≠ 0 (z.B. ein `pre-commit`-Hook) →
   `⚠ Commit gescheitert ({Root}): {erste Fehlerzeile}`. Kein Wiederholungsversuch, nie
   `--no-verify`, `--amend` oder `--force`, kein Rollback; der Push fuer diesen Root entfaellt. Die beiden
   Commits sind unabhaengig: scheitert einer, laeuft der andere trotzdem
7. **Kein Auto-Push vor der Abnahme** (nur bei `auto_push: true`; ohne Upstream entfaellt die Pruefung, dort
   stoppt das Programm selbst): Zuerst je Root pruefen, ob `git -C {root} log --format=%H '@{u}..HEAD'`
   eine SHA (Vergleich per Anfang) aus dem `## Progress` eines Plans enthaelt, dessen Abnahme nicht gilt (Schritt 2 Punkt 3) und
   dessen `spec.md` nicht `Abgenommen` traegt. Traegt so ein Plan abgehakte Zeilen ohne SHA, zaehlt auch ein
   nicht bestaetigter Commit als Treffer: einer, der Zeilen dieser Phase abgehakt hat
   (`git -C {root} log --format='%H %s' -G'^- \[x\] {N}\.' '@{u}..HEAD' -- '{plan.md}'`, ohne Subject
   `docs(session)`), in einem Root ohne `plan.md` jeder mit `({slug})` im Subject. Treffer → kein Push fuer diesen Root; Schritt 6 zeigt
   `→ Push wartet auf die Abnahme von {slug}: /dtb:implement {slug} · trotzdem: /dtb:commit-and-push`,
   bei einem nicht bestaetigten Commit stattdessen
   `→ Push wartet: Commit {SHA} von {slug} ist nicht bestaetigt — /dtb:implement {slug}`.
   **Push nur per Opt-in:** `auto_push: true` am zugeordneten `config.repos`-Eintrag (Root =
   `git -C "{repo.path}" rev-parse --show-toplevel`, auch ohne offene Aenderungen; kein Eintrag, Schluessel fehlt/`false` → kein Push,
   Schritt 6 zeigt `→ Push: /dtb:commit-and-push`). **`pull_request: true` am selben Eintrag schlaegt
   `auto_push`:** kein Push, dieselbe Zeile. Sonst je Root, in dem kein Commit gestoppt (⚠ aus
   Punkt 3.1/4/5) oder gescheitert (6a) ist:
   `push --root "{root}"`, dazu `--deploy-on-push`, wenn `deploy_on_push: true` am Eintrag steht —
   nie `--ohne-sichtbarkeit` oder `--bestaetigt`.
   `CODE 0` → Berichtszeile `✔ Push {kurzgrund}`; `CODE 30` → `↷ Push: nichts zu pushen`; jeder
   andere Code → `⚠ Push ({Root}): {kurzgrund}`. Das Programm pusht selbst — nie ein
   eigener `git push`, nie `pull`/`rebase` als Ausweg
8. **Kurz-SHA je Commit** (`git -C {root} rev-parse --short HEAD` direkt nach dem jeweiligen Commit)
   und Dateizahl fuer Schritt 6 merken

### Schritt 5c: Abbau uebernommener Arbeitsplaetze

Baut einen Arbeitsplatz ab (Tab, Worktree, Zweig), dessen Arbeit uebernommen und dessen Hand-off gerade ins
Log gegangen ist. Das deckt das Ja zur Diff-Abnahme in `dtb:worker`: nie eine Frage, kein Commit.

1. **Nur bei Guard `HAUPT-CHECKOUT`.** `{root}` = eigener Root aus Schritt 1; weitere Repos aus
   `config.repos` prueft der Schritt nicht. In EINEM Bash-Block:
   ```bash
   PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
   [ -n "$PY" ] || { echo PYTHON-FEHLT; exit 0; }
   PROG="$HOME/.claude/skills/dtb-worker/abschluss.py"
   [ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-worker/abschluss.py"; }
   [ -f "$PROG" ] || { echo PROGRAMM-FEHLT; exit 0; }
   "$PY" -I "$PROG" stand --root "{root}"
   ```
   - `PYTHON-FEHLT`, `PROGRAMM-FEHLT` oder `CODE 0 abbaubereit: keiner` → der Schritt entfaellt still
   - `CODE 0 abbaubereit: {slug}, …` → weiter mit Punkt 2 in [abbau.md](abbau.md)
   - anderer Code → Zeile `⚠ Abbau nicht geprueft: {kurzgrund}`; gar keine `CODE`-Zeile →
     `⚠ Abbau nicht geprueft: keine Meldung des Programms`. In beiden Faellen kein Abbau

### Schritt 6: Bestaetigung

```
Workflow-Checkpoint dokumentiert:

Session-Log: {config.paths.changelog}/YYYY-MM/YYYY-MM-DD.md (Session N)
Status: {config.paths.workflows}/WORKFLOW_STATUS.md
{Falls Feature-Update: "Feature-Update: {Feature-Name} → {neuer Status}"}
{Je uebernommener Abnahme: "→ {Item}: Abgenommen (Beleg vom {Datum}: {Beleg})"}
{Falls Schritt 4b gelaufen: "Dashboard: dtb-project/project-dashboard.html" + Hinweiszeilen des Laufs | Falls ausgefallen: die ⚠-Zeile aus Schritt 4b | bei_checkpoint: false oder Seite fehlt → keine Zeile}

{Erfassungs-Block — nur mit mindestens einer ✔- oder übersprungen-Zeile, sonst entfaellt er samt Ueberschrift:}
Erfasst:
✔ L{N} → lessons.md — „{Rule-Satz gekuerzt}"
✔ #{N} → INBOX-BEFUNDE.md
übersprungen — ähnlich {L{N}|#{N}}
{Falls ≥ 1 Lektion erfasst: "Falsch erfasst? → /dtb:lesson-curate"}

{Falls {n} ≥ 1: "⚠ {n} Fund(e) nicht erfasst ({>10 Funde|Rueckfall Pfad 1|Rueckfall Pfad 2|Schreibfehler|Abbruch}) — Befehle im Report der Verlustpruefung"}
{Falls {K} ≥ 1: "⏳ {K} offene Aufgabe(n) ≥ {Schwelle} Tage — erledigt/verworfen per Ansage in einer Session"}

Naechster Schritt: [Konkret]
Blocker: [Keine / Beschreibung]
{Falls >5 archivierbare Eintraege: "Aufraumen: {N} Eintraege koennten archiviert werden → /dtb:archive"}

Fuer naechste Session: /dtb:workflow-resume

{Sicherungs-Block aus Schritt 5b — nur bei Guard HAUPT-CHECKOUT, Zeilen in dieser Reihenfolge:}
✔ Commit {short-sha} — mitgenommen: {n} Dateien ({Root})
✔ Commit {short-sha} — {n} Dateien ({Root})
↷ Status-Sync {features/<slug>/spec.md|task.md} nicht committet (fremde Aenderung, „nein" im Kontrollpunkt)
↷ nichts zu committen (eigene Pfade ignoriert oder unveraendert)
⚠ {Mitnehmen ({Root}): }{kurzgrund} | ⚠ Commit gescheitert ({Root}): {erste Fehlerzeile} | ⚠ Pruefprogramm fehlt → /dtb:kit-sync sync
{Je uebriger ⚠-Zeile aus Schritt 1, „Eigene und fremde Pfade", eine Zeile}
✔ Push {alt}..{neu} ({n} Commits) → {remote}/{branch} | ↷ Push: nichts zu pushen | ⚠ Push ({Root}): {kurzgrund}
{Ohne Push-Opt-in oder bei `pull_request: true`: "→ Push: /dtb:commit-and-push"}
{Mit Push-Opt-in, aber nicht abgenommenen Phasen-Commits: "→ Push wartet auf die Abnahme von {slug}: /dtb:implement {slug} · trotzdem: /dtb:commit-and-push"}
{Nach jeder ⚠-Zeile dieses Blocks, einmal am Ende: "→ Weiter mit: /dtb:commit-and-push"}

{Abbau-Block aus Schritt 5c — nur mit mindestens einer Zeile:}
✔ Abbau {slug}: {kurzgrund} | ⚠ Abbau {slug}: {kurzgrund} → dtb:worker „Abschluss", Lauf 2
→ Abbau möglich: {slug} (auf Zuruf: dtb:worker „Abschluss", Lauf 2)
⚠ Abbau nicht geprueft: {kurzgrund}
```

**Sicherungs-Block:** Ergebnis von Schritt 5b, deshalb keine Frage. Nur Zeilen, die zutreffen; die
Alternativen einer Zeile (`|`) schliessen sich aus. Je `↷ Status-Sync`-Zeile eine Datei (`spec.md`/`task.md`,
Schritt 1). Bei mehreren Roots je Root die eigenen Zeilen.

**Erfassungs-Block:** Meldungen aus Schritt 0 und dem Kontrollpunkt. Ein Duplikat erscheint nur nach `ja` im Kontrollpunkt als `übersprungen`, ohne
Erfassungs-Befehl.

**Kein Commit-Nachlauf:** Nach der Bestaetigung endet der Skill. Frage NICHT, ob committet oder
gepusht werden soll, und biete es nicht an. Ein Stopp oder fehlender Push fuehrt per Textzeile zu
`/dtb:commit-and-push`, nie per Frage.
