---
name: dtb:implement
description: >-
  Use when: "implementieren", "Plan umsetzen", "implement", "weiter umsetzen",
  "naechste Phase umsetzen", "Schritte umsetzen", "Feature starten",
  "naechstes Feature". Drives an implementation plan (features/<slug>/plan.md)
  phase by phase in the 3x3 rhythm and enforces the verification gate at each
  phase end: checkpoint criteria, manual confirmation, commit, SHA write-back
  into the flipped progress rows. Without an argument it offers the features with
  open plan steps; it is the one entry into implementation after plan-review.
disable-model-invocation: true
argument-hint: "[Feature-Name oder Slug] [phase N]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, AskUserQuestion
pipeline:
  stage: implementation
  after: [dtb:plan-review]
  next: [dtb:impl-review]
  consumes: [features/*/plan.md, features/*/spec.md, project-rules/DERIVED_STATE_RULES.md, project-rules/lessons.md, workflow.config.yaml]
  produces: [features/*/plan.md]
---

# Plan umsetzen (Implementierungs-Treiber)

Du setzt einen Implementierungsplan phasenweise um und erzwingst das **Verifikations-Gate**
am Phasen-Ende. Die Commit-SHA in `## Progress` ist ein Verifikations-Beleg, kein blosser
Commit-Beleg (Regeln: `project-rules/DERIVED_STATE_RULES.md` §2).

## Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

Falls nicht vorhanden: Verwende Fallback-Pfad `dtb-project/project-workflows/`.

## Lektionen als Prior lesen

Lies `{config.paths.rules}/lessons.md` (Fallback: `dtb-project/project-rules/lessons.md`).

- Fehlt die Datei oder ist sie leer (keine Datenzeile unter der `|---|`-Trennzeile) → diesen Schritt still ueberspringen (kein Abbruch)
- Sonst: filtere Eintraege, deren `Applies-to` `implement` oder `alle` enthaelt
- Wende die passenden `Rule`-Aussagen bei der Umsetzung still an
- Gib **einen** kompakten Hinweis aus: `📚 {N} Lektion(en) beruecksichtigt`
- **Konflikt** (zwei behaltene Lektionen mit gegensaetzlicher `Rule`): beide zeigen und den
  Widerspruch melden — nicht selbst aufloesen

## Schritt 1: Plan aufloesen

1. Ermittle den Slug aus dem Argument oder Chat-Kontext (Regeln:
   `{config.paths.rules}/DERIVED_STATE_RULES.md` §4). Optionales zweites Argument `phase N`
   merken. Ist das Argument nur `phase N`, gilt es als Phase, nicht als Slug — der Slug kommt
   dann aus dem Kontext. Unklar → **Auswahl** (unten), DANN pruefen (nicht raten).

   **Auswahl ohne Argument** (kein Slug aus Argument oder eindeutigem Kontext — ersetzt den
   frueheren Vorschritt `dtb:feature-start` fuer Features; mit Slug entfaellt sie):
   - Kandidaten: jeder Ordner `{config.paths.workflows}/features/*/` mit `plan.md`, dessen
     `## Progress` mindestens eine offene `- [ ]`-Zeile hat ODER fehlt bzw. 0 Checkbox-Zeilen
     hat (Altbestand, §1.4). Aussen vor bleiben `archive/` (liegt ausserhalb) und Ordner mit
     explizitem Zustand nach `DERIVED_STATE_RULES.md` §1.2 (`**Status:** Abgenommen` oder
     `Pausiert` im Kopf von `spec.md`). Gruppen: offene Zeilen und 0 abgehakt → „Geplant",
     offene Zeilen und ≥1 abgehakt → „In Arbeit" (§1.1); Progress fehlt/0 Zeilen →
     „Progress fehlt" — deren Wahl fuehrt in die Nachruestung aus Schritt 2 Punkt 2
   - In „Geplant" und „Progress fehlt" je Zeile der **Review-Stand** aus der
     `**Status:**`-Zeile in den ersten 10 Zeilen von `plan.md`, gelesen nach der
     Toleranz-Matrix `DERIVED_STATE_RULES.md` §7.3 (Altwerte → `Reviewed`; fehlend oder
     unbekannt → `Entwurf`, unbekannt zusaetzlich die Hinweiszeile von dort). Bei „In Arbeit"
     entfaellt er (Guard-Pflicht §7.3: nur bei 0/Y aussagekraeftig). Reine Anzeige, keine
     Sperre: ein ungepruefter Plan faellt auf, darf aber gestartet werden
   - Anzeige (leere Gruppe weglassen; Name aus der Titelzeile von `spec.md`, fehlt sie → Slug):
     ```
     # Umsetzung starten

     Geplant:
       1. {Feature-Name} ({slug}) — Plan: {Entwurf|Reviewed}
     In Arbeit:
       2. {Feature-Name} ({slug}) — {X}/{Y}
     Progress fehlt:
       3. {Feature-Name} ({slug}) — Plan: {Entwurf|Reviewed}

     Welches Feature? (Nummer oder Name)
     ```
   - **Genau ein Kandidat** → keine Liste, sondern Textzeile
     `→ {Feature-Name} ({slug}) — weiter = uebernehmen · oder anderen Namen nennen`
   - **Kein Kandidat** → melden und stoppen:
     ```
     Nichts umzusetzen — kein Plan mit offenen oder fehlenden Schritten.
       Plan fehlt: /dtb:impl-plan {Feature-Name} · Bug oder Aufgabe: /dtb:feature-start
     ```
   - Die Wahl durchlaeuft danach Archiv-Weigerung und Eligibility-Gate wie ein Argument
2. **Archiv-Weigerung:** Existiert `{config.paths.workflows}/archive/{slug}/` (und kein
   aktiver Ordner `features/{slug}/`) → harte Weigerung, KEINE Escape-Hatch:
   ```
   ⛔ Dieser Change ist archiviert (archive/{slug}/).
      Archivierte Plaene werden nicht wieder angefasst — starte einen neuen Change
      (/dtb:idea oder /dtb:feature-discover).
   ```

## Eligibility-Gate (Fit-Check am Eingang)

Hard-Gate — Konvention: `skills/CLAUDE.md` → „Eligibility-Gates".

Pruefe, ob das **kritische Artefakt** `{config.paths.workflows}/features/{slug}/plan.md`
existiert (Glob, slug-spezifisch — nicht der `*`-Wildcard). Fehlt es → Meldeblock ausgeben
und NICHT weiterarbeiten, bis der Nutzer die Escape-Hatch bestaetigt:

```
⛔ implement braucht einen Implementierungsplan, der fehlt.
   Geprueft: features/{slug}/plan.md — nicht gefunden.
   → Erstelle ihn zuerst: /dtb:impl-plan {Feature-Name}   (erzeugt von impl-plan)

   Fehlalarm (plan.md existiert doch) oder bewusst ohne fortfahren? „trotzdem fortfahren" bestaetigen.
```

Bei Bestaetigung: normal fortfahren. Sonst: hier stoppen (keine Umsetzung ohne Plan).

## Schritt 2: Plan laden & Einstieg bestimmen

1. **Lies den Plan vollstaendig** (`features/{slug}/plan.md`) und die Spec
   (`features/{slug}/spec.md`, falls vorhanden) als Kontext. Lies referenzierte Dateien
   der anstehenden Phase, bevor du sie aenderst.
2. **`## Progress` fehlt oder hat 0 Checkbox-Zeilen** (Altbestand) → Nachruestung anbieten
   (§1.4: eine Zeile pro Schritt N.M aus dem Plan ableiten, Nutzer bestaetigt) — kein Abbruch.
3. **Einstieg (abgeleitet, kein Sidecar):** Der erste nicht abgehakte Eintrag in `## Progress`
   ist der naechste Schritt; die aktuelle Phase ist die zugehoerige Phase N. Wurde `phase N`
   uebergeben → erster offener Schritt innerhalb dieser Phase.
   **Offenes Ritual geht vor** (abgebrochen oder nur in einem von mehreren Repos committet): Sind alle
   Schritte einer Phase geflippt und mindestens eine Zeile ohne SHA, direkt ins Phasen-Ende-Ritual —
   mit `phase N` immer. Ohne `phase N` nur fuer die letzte Phase mit geflippten Zeilen — nie fuer eine
   fruehere, sonst landete neuer Code unter ihrem Namen — und nur, wenn `git status` einen Pfad aus
   ihren `Dateien:`-Zeilen meldet (sonst war es eine Phase ohne Commit).
   Sonst, wenn alle Checkboxen abgehakt sind → melden („Fertig zum Testen — nichts umzusetzen") und auf
   `/dtb:workflow-checkpoint` verweisen.
4. **Kriterien-Check der anstehenden Phase (Alt-Plan-Fallback, §2 Regel 3):**
   - `### Checkpoint-Kriterien` vorhanden und in `#### Automated`/`#### Manual` geteilt → normal
   - Kriterien fehlen oder sind ungeteilt → **alle als Manual behandeln** (das Gate entfaellt
     nie, es wandert zum Menschen) + einmalig Nachruestung anbieten:
     `⚠ Phase {N} ohne (geteilte) Checkpoint-Kriterien — behandle alle als Manual. Nachruesten? (/dtb:impl-plan aktualisieren)`
5. **Status zeigen (kompakt):** Feature, **Ziel und Scope aus `spec.md`** (2-3 Zeilen: die
   Kopfzeile `**Ziel:**`, dazu der Kern der Executive Summary — fehlt `spec.md`, entfallen
   sie still, kein Abbruch), Fortschritt X/Y, aktuelle Phase + Ziel, naechste Schritte. Dann
   in den Umsetzungs-Loop. (Die Ziel-Zeilen ersetzen den Kontextblock des frueheren
   Vorschritts `dtb:feature-start`.)

## Schritt 3: Umsetzungs-Loop (3x3-Rhythmus)

> Kanonische Beschreibung des Rhythmus — andere Skills (`dtb:impl-plan`-Template) verweisen
> hierher statt ihn zu duplizieren.

1. **Implementiere max. 3 Schritte** aus dem Plan (in Plan-Reihenfolge; Phasengrenzen
   respektieren — der Block endet spaetestens am Phasen-Ende)
2. **Nach jedem umgesetzten Schritt — Flip-Bedingung pruefen (§2 Regel 3):**
   Kein Automated-Kriterium der Phase darf durch den Stand **verletzt** sein. Massstab ist das
   erwartete Ergebnis des Kriteriums, nicht der Exit-Code allein (`grep -c` mit Soll 0 endet mit
   Exit 1 und ist trotzdem gruen). Scheitert schon der Aufruf (falscher Pfad, falscher
   Programmname), zuerst den Aufruf korrigieren und die Korrektur im Ergebnis nennen — der Plan
   bleibt unveraendert. Erlaubt ist nur Pfad oder Programmname, nie Pruefinhalt oder Soll (auch
   kein engerer Filter); alles andere ist ein Mismatch (unten). Dann einstufen:
   - **gruen** — gelaufen, erwartetes Ergebnis erreicht
   - **verletzt (rot)** — gelaufen und Ergebnis verfehlt, bezogen auf die bereits umgesetzten
     Schritte; ebenso ein Absturz durch eigenen Code (z.B. Importfehler) und alles, was ein
     umgesetzter Schritt haette liefern sollen. Erst fixen, dann abhaken. Laeuft das Kommando
     an und scheitert nachweislich an der Umgebung (Netz, Dateisperre, Virenscanner), bleibt es
     rot → Mismatch-Dialog (unten) mit den Optionen **erneut versuchen** · **akzeptieren** ·
     **stoppen**. Akzeptiert der Mensch, laeuft das Kriterium ab da wie nicht ausfuehrbar weiter
     (⚠-Zeile mit Grund, manuelle Liste, Pflichtzeile im Commit), nie als gruen
   - **ausstehend** — liefert erst ein spaeterer Schritt **der Phase**; blockiert den Flip nicht.
     Am Phasen-Ende ist nichts mehr ausstehend: ein dann unerfuelltes Kriterium ist rot
   - **nicht ausfuehrbar** — das Kommando kann gar nicht laufen, der Grund liegt nachweislich in
     der Umgebung (Werkzeug, Zugangsdaten oder Konfiguration fehlen, `test_command` leer). Weder
     gruen noch ausstehend noch verletzt; der Flip bleibt erlaubt. Beim ersten Auftreten in der
     Phase genau eine Zeile zeigen, auch wenn ein anderes Kriterium den Flip sperrt:
     `⚠ nicht ausfuehrbar: {Kriterium} ({Grund})`. Im Zweifel gilt rot

   > **Wartungs-Hinweis (Kopplung):** Operative Kopie von `DERIVED_STATE_RULES.md` §2 Regel 3 —
   > die Regel-Datei ist ein Seed und erreicht Bestandsprojekte nicht. Aenderung an der Einstufung
   > hier → dort mitziehen, und umgekehrt (Suchanker: „nicht ausfuehrbar").
3. **Checkbox flippen — OHNE SHA:** genau eine Zeile `- [ ] N.M …` → `- [x] N.M …`
   (Edit). Die SHA kommt erst beim Phasen-Ende-Ritual (Schritt 4). Eine geflippte Zeile
   ohne SHA ist mid-phase ein gueltiger Zwischenzustand (§2 Regel 4)
4. **Nur `## Progress` mutieren:** Phasen-Bloecke des Plans (Ziel, Schritte, Deliverables,
   Kriterien) sind waehrend der Umsetzung read-only — Abweichungen gehoeren in den
   Mismatch-Block (unten), nicht still in den Plan editiert
5. **Beruehrte Dateien merken (Touched-Set):** Jede per Edit/Write geaenderte Datei zur
   Merkliste der Phase hinzufuegen (`plan.md` gehoert immer dazu), ebenso jede per Bash angelegte,
   verschobene oder geloeschte (Skript, `git mv`, `git rm`) — am Phasen-Ende fragt niemand mehr
   nach ihr. Das Set ist die Basis des Commits im Ritual — nie aus `git status` heuristisch
   stagen; einzige Ausnahme ist der eigene Change-Ordner (Ritual Punkt 3)
6. **Nach dem Block:** kurz zusammenfassen, die naechsten max. 3 Schritte beschreiben,
   **stoppen und auf Feedback warten**. Sind alle Schritte der Phase geflippt → direkt
   ins Phasen-Ende-Ritual (Schritt 4)

**Mismatch-Handling (Plan ≠ Realitaet):** Wenn ein Schritt nicht wie geplant umsetzbar ist —
STOPPEN, nicht improvisieren:

```
Abweichung in Schritt {N.M}:
  Erwartet: {was der Plan sagt}
  Gefunden: {tatsaechliche Lage}
  Warum es zaehlt: {Konsequenz}

Optionen: (1) anpassen und fortfahren  (2) Schritt ueberspringen  (3) stoppen und neu planen (/dtb:impl-plan)
```

Nutzer entscheidet. Bei (1): Anpassung im Block-Fazit dokumentieren (Session-Log via
`/dtb:workflow-checkpoint`). Bei (3): Umsetzung hier beenden.

**Wiedereinstieg (Kontextverlust, neue Session):** `## Progress` ist der Wiedereinstiegspunkt —
Plan laden, der erste nicht abgehakte Schritt ist der naechste. Bereits geflippte Schritte
gelten als erledigt (nur bei konkretem Verdacht nachpruefen).

## Schritt 4: Phasen-Ende-Ritual (Verifikations-Gate)

Sobald alle Schritte einer Phase geflippt sind, laeuft dieses Ritual — **immer vollstaendig,
nie still uebersprungen**. Es macht die SHA zum Verifikations-Beleg.

**Reihenfolge:** 1 → 3 → 6 → 2 (Gate) → 4 → 7 → 8 → 9 → 10 → 11; leeres Set: 1 → 3 → 2 → 5 → 9 → 10 → 11.
Die Nummern bleiben, weil andere Stellen sie zitieren.

1. **Automated-Kriterien pruefen:** Jedes `#### Automated`-Kriterium der Phase tatsaechlich
   ausfuehren (Kommando, Grep, Datei-Check) und das Ergebnis zeigen, eingestuft nach Schritt 3
   Punkt 2. Rot → fixen, dann erneut pruefen — NICHT weiter zu 2. Mid-phase als
   nicht ausfuehrbar gemeldete Kriterien hier erneut versuchen; bleiben sie es, wandern sie mit
   Grund in Punkt 2 und werden nie als gruen gelistet. (Alt-Plan-Fallback aus Schritt 2: alle
   Kriterien sind Manual → dieser Punkt entfaellt, alles wandert in Punkt 2)
2. **Manuelles Bestaetigungs-Gate:** Zuerst Datei-Set samt Pruefung (Punkt 3) und Message (Punkt 6)
   bilden — beides steht fest, bevor der Mensch gefragt wird, und wird mit demselben Knopf bestaetigt.
   Dann die `#### Manual`-Kriterien der Phase auflisten und auf
   explizite Bestaetigung des Nutzers warten. Genau EINE Bestaetigung pro Phase (schlank —
   nicht pro Schritt, keine Buendelung ueber Phasen). Ohne Bestaetigung kein Commit:
   ```
   Phase {N} umgesetzt — {G} von {A} Automated-Kriterien gruen:
   - {gruenes Kriterium: Ergebnis}

   Manuelle Pruefungen:
   - [ ] ⚠ nicht ausfuehrbar: {Automated-Kriterium samt Pruefkommando} ({Grund}) — bitte selbst pruefen
   - [ ] {Manual-Kriterium laut Plan}

   Commit nach „passt":
     {Message vollstaendig: Subject und Body}
     Dateien ({n}): {alle Pfade; neu, geloescht, umbenannt markiert}
     ↷ nicht gestagt ({m}): {bis 5 fremde Pfade}{ +N weitere}
     ✔ Pruefung: {kurzgrund}
   ```
   Die ⚠-Zeilen stehen oben und nur, wenn es solche Kriterien gibt (ohne Manual-Kriterien im
   Plan besteht die Liste nur aus ihnen); die Verschiebung ist reine Anzeige, `plan.md` bleibt
   unveraendert. Bei A = 0 (Alt-Plan) lautet die Kopfzeile
   `Phase {N} umgesetzt — keine Automated-Kriterien, alles manuell:`. Der Knopf deckt die
   ⚠-Zeilen mit ab — keine eigene Rueckfrage.

   **Commit-Block:**
   - `Dateien` nie kappen — das Ja gilt fuer jede. Bei vielen nach Ordner gruppieren, jeder Name
     bleibt sichtbar. Eine Umbenennung zaehlt als zwei Pfade (die Pruefung zaehlt sie als einen)
   - `↷ nicht gestagt` nennt die fremden Pfade, auffaellige zuerst (neu entstanden, im selben
     Ordner wie Phasen-Dateien oder in den `Dateien:`-Zeilen der Phase genannt — letztere mit ⚠ davor
     und nie in `+N weitere`); schon gestagte mit `(vorab gestagt)`. Keine fremden Pfade → Zeile
     entfaellt
   - Set nicht sicher vollstaendig (Punkt 3, Wiedereinstieg) → direkt unter der Kopfzeile
     des Blocks `⚠ Datei-Set rekonstruiert — bitte pruefen`, und die ↷-Zeile listet alle Pfade ungekappt
   - Leeres Set → statt des Blocks `Kein Commit — Phase {N} ohne Diff`, darunter ggf. die ↷-Zeile;
     Message und Pruefung entfallen, die erste Option heisst dann **passt — weiter ohne Commit**

   Danach als **Knopf** (`AskUserQuestion`, blockierend — eine Freitext-Bestaetigung ohne
   Default wurde real uebersehen und liess den Lauf still versanden):
   **passt — Phasen-Commit** · **passt — Commit, dann Stopp** (Ritual vollstaendig, danach
   Punkt 11 als Stopp: Wiedereinstiegs-Kommando ausgeben, `/dtb:impl-review {slug}` als
   Alternative nennen; entfaellt in der letzten Phase, dort folgt ohnehin der Abschluss) · **Korrekturen** (unten) · **Abbrechen** (unten). Die Entscheidung
   bleibt beim Menschen — der Knopf ersetzt nur die Form, nie das Urteil. Danach folgt bis zum
   Commit keine weitere Frage.

   **Korrekturen** — in jedem Fall das Gate mit dem neuen Stand erneut stellen, nie ungesehen
   committen; fruehere Korrekturen derselben Phase gelten weiter:
   - inhaltlich → umsetzen, Automated-Kriterien erneut pruefen, Set, Pruefung und Message neu bilden
   - `Message: …` → nur das Genannte ersetzen (nur ein Subject → der Body bleibt); fehlende
     Pflichtzeilen (Punkt 6) wieder anhaengen
   - `mitstagen: {Pfad}` (auch mehrere) → fremde Datei ins Set, Pruefung neu. Einen Sammel-Befehl
     fuer alles Fremde gibt es nicht
   - `ohne: {Pfad}` → Datei aus dem Set (auch aus dem Change-Ordner), Pruefung neu; sie steht danach
     in der ↷-Zeile
   - `bestaetigt: {Pfad}` → nur nach einem Treffer der Pruefung (Punkt 3): Datei bewusst zulassen

   Bei den letzten vier laufen die Automated-Kriterien nicht neu, am Ergebnis hat sich nichts geaendert.

   **Abbrechen im Ritual:** Stopp ohne Commit. Der Index bleibt unveraendert (kein Reset),
   geflippte Zeilen bleiben SHA-los. Genau eine Zeile ausgeben (**Wiedereinstiegs-Zeile**):
   `⚠ Phase {N} ohne Phasen-Commit — Wiedereinstieg: /dtb:implement {slug} phase {N}`.
   Der Wiedereinstieg fuehrt direkt ins Ritual (ab Punkt 1), nicht in Phase {N+1} (Schritt 2, Punkt 3)
3. **Datei-Set bilden und pruefen (ohne Rueckfrage, vor dem Gate):** `{root}` ist der Git-Root
   (`git rev-parse --show-toplevel`); alle Pfade relativ dazu, alle Git-Befehle ab hier mit
   `git -C '{root}'`. **Quoting:** `{root}` und jeder Pfad stehen immer in einfachen Anfuehrungszeichen;
   ein Apostroph im Pfad wird in Bash zu `'\''`, in PowerShell zu `''`.
   - **Kandidaten** = Touched-Set der Phase (Schritt 3, Punkt 5) ∪ `{plan.md}` ∪ alles im eigenen
     Change-Ordner `{config.paths.workflows}/features/{slug}/`
   - **Set** = die Kandidaten, die
     `git -C '{root}' -c core.quotepath=off status --porcelain=v1 --untracked-files=all` meldet.
     Ignorierte, unveraenderte und wieder geloeschte Dateien fallen so heraus (Status `AD`
     ebenso) — mit ihnen scheiterte der Commit. Umbenennung `alt -> neu` → beide Pfade. Pfade in
     `"…"` entquoten: Anfuehrungszeichen weg, `\"`, `\\`, `\t`, `\n` und Oktal-Escapes aufloesen
   - **Nur aus der Versionierung genommen** (`git rm --cached`: Status `D ` in Spalte 1, die Datei liegt
     aber noch auf der Platte): weder Set noch fremd — ein Commit per Pfadangabe nimmt sie still wieder
     auf. In jedem Gate und nach dem Commit noch einmal eine eigene Zeile, den Commit macht der Mensch:
     `⚠ nicht per Phasen-Commit moeglich: {Pfad} (Versionierung aufheben) — danach getrennt committen`
   - **Fremd** = jeder andere Pfad dieser Ausgabe: nur anzeigen, nie fragen, nie mitcommitten
   - **Wiedereinstieg:** Ist das Touched-Set nicht sicher vollstaendig (neue Session, `/clear`,
     verdichteter Verlauf), die Pfade aus den `Dateien:`-Zeilen der Phasen-Schritte zu den Kandidaten
     nehmen und im Gate die ⚠-Zeile „rekonstruiert" zeigen. Nie so tun, als sei es vollstaendig —
     sonst belegt die SHA Code, den der Commit nicht enthaelt
   - **Wiedereinstieg mit leerem Set:** Es kann schon einen Commit geben, den niemand bestaetigt hat
     (Abbruch nach einer Abweichung, Session-Ende vor Punkt 9). Suchen mit
     `git -C '{root}' log -1 --format=%h -G'^- \[x\] {N}\.' -- '{plan.md}'` — der letzte Commit, der
     Zeilen dieser Phase geflippt hat. Treffer → statt „Kein Commit" das Gate aus Punkt 8 mit
     `⚠ Commit {SHA} nicht bestaetigt: {Dateien} — Abweichung nicht mehr messbar, bitte ansehen: git show {SHA}`;
     nach dem Ja weiter mit Punkt 9, nicht 5. Kein Treffer → „Kein Commit"
   - **Pruefung** des Sets auf Schluessel, Secrets-Namen und Grossdateien (leeres Set → entfaellt).
     `push` prueft spaeter keinen Inhalt mehr, hier ist die einzige Barriere:
     ```bash
     PY=""; for c in python3 python; do P=$(command -v "$c") && "$P" -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null && { PY=$P; break; }; done
     [ -n "$PY" ] || { echo PYTHON-FEHLT; exit 0; }
     PROG="$HOME/.claude/skills/dtb-commit-and-push/git-pruefung.py"
     [ -f "$PROG" ] || { [ -f skills/dtb-kit-sync/SKILL.md ] && PROG="skills/dtb-commit-and-push/git-pruefung.py"; }
     [ -f "$PROG" ] || { echo PROGRAMM-FEHLT; exit 0; }
     "$PY" -I "$PROG" commit-check --root '{root}' --pfad '{Pfad 1}' --pfad '{Pfad 2}'
     ```
     Zuerst die installierte Kopie, die Fassung unter `skills/` nur im Kit-Repo selbst. stdout ist
     genau eine Zeile `CODE {n} {kurzgrund}`, Fundstellen stehen auf stderr:

     | Ausgabe | Verhalten |
     |---------|-----------|
     | `0` | Zeile `✔ Pruefung: {kurzgrund}` im Commit-Block |
     | `10` Red-Flag · `13` Inhalts-Treffer | Zeile `⚠ Pruefung: {kurzgrund}` samt Fundstellen, nie der Wert. Der Knopf bietet dann nur **Korrekturen** und **Abbrechen**. Nach `bestaetigt: {Pfad}` die Pruefung wieder mit dem **vollen** Set aufrufen (ohne `--pfad` prueft das Programm den ganzen Root) und Fundstellen bestaetigter Pfade abziehen: bleibt keine uebrig, statt der `⚠ Pruefung`-Zeile `⚠ bestaetigt: {Fundstelle}` zeigen und „passt" wieder anbieten, sonst weiter gesperrt. Aendert sich die Datei danach, gilt die Bestaetigung nicht mehr |
     | `11` Merge/Rebase laeuft · `12` detached HEAD · `2` Aufruffehler · `PROGRAMM-FEHLT` · `PYTHON-FEHLT` | kein Gate, kein Commit: `⛔ Phasen-Commit nicht moeglich: {Grund}` (fehlendes Programm: `→ /dtb:kit-sync`), dann die Wiedereinstiegs-Zeile |

   - **Inhalt festhalten:** `git -C '{root}' hash-object --no-filters -- {Set ohne geloeschte Pfade und
     Submodule}` — je Pfad eine Kennung des Inhalts auf der Platte, den das Gate zeigt; Punkt 8
     vergleicht dagegen

   > **Wartungs-Hinweis (Kopplung):** Programm, Aufloesungsblock und Codes gehoeren
   > `dtb:commit-and-push` (Mitnutzer: `dtb:workflow-checkpoint`, `dtb:worker`) — Aenderung dort →
   > hier mitziehen. Dieser Skill ruft nur `commit-check` auf, nie `push` oder `pr`.
4. **Stagen — erst nach dem Ja:** `git -C '{root}' add -- '{Pfad}'` nur fuer die ungetrackten Dateien
   des Sets, NIE `git add -A` oder `git add .`. Geaenderte und geloeschte nimmt die Pfadangabe am
   Commit mit; eine schon gestagte Loeschung liesse `git add` scheitern
5. **Leeres Set?** Dann gibt es nichts zu committen (reine Doku-/Verifikations-Phase). Nach dem Ja
   melden: `Phase {N} ohne Commit-Diff — Zeilen bleiben
   SHA-los (§2 Regel 4)`, Ritual bei Punkt 9 fortsetzen. Gab es ⚠-Zeilen in Punkt 2, sie hier
   im Chat ausgeben, je Kriterium
   `Nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — nicht automatisch geprueft, vom Menschen akzeptiert → ins Session-Log via /dtb:workflow-checkpoint`
6. **Commit-Message bilden (ohne Rueckfrage, vor dem Gate):** Repo-Stil aus `git log --oneline -5`
   ableiten; Default Conventional Commits: `<type>({slug}): <Phasen-Titel> (p{N})` mit kurzem Body
   (1-3 Zeilen was und warum — keine Dateiliste, sie steht im Commit-Block direkt darunter).
   - **Pflichtzeile bei ⚠-Zeilen in Punkt 2**, je Kriterium eine im Body — auch nach einer
     Korrektur der Message:
     `Nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — nicht automatisch geprueft, vom Menschen akzeptiert`
   - **Schlusszeilen**, die die Umgebung in jeder Commit-Message verlangt (z.B. `Co-Authored-By`),
     gehoeren schon hier hinein und stehen im Gate — nie erst beim Commit anhaengen
7. **Committen — Sicherheitsregeln hart:** NIE `--force`, `--no-verify`, `--amend` oder
   Signing-Bypass. Schlaegt ein Hook fehl → Ursache fixen und NEUEN Commit erstellen.
   **Immer mit Pfadangabe**, `{Set}` = jeder Pfad einzeln gequotet (Punkt 3): vorab
   gestagte fremde Dateien bleiben so draussen und gestagt. Shell-agnostisch, mehrzeilige Message
   (`EOF` und `'@` stehen auf Spalte 0):
   ```bash
   git -C '{root}' commit -m "$(cat <<'EOF'
   {Message}
   EOF
   )" -- {Set}
   ```
   In reinen PowerShell-Kontexten stattdessen Here-String:
   ```powershell
   git -C '{root}' commit -m @'
   {Message}
   '@ -- {Set}
   ```
   Dieselben harten Regeln sind in
   `dtb:commit-and-push` Schritt 5 dupliziert (kein Import-Mechanismus) — bei Aenderung
   hier dort mitziehen (Kopplungs-Hinweis steht dort).
   Die Git-Sperren im Settings-Seed setzen dieselben Verbote in Claude Code durch, soweit das
   Projekt sie traegt — sie ersetzen diese Regeln nicht. Trifft die Sperre den Befehl selbst:
   nie umformulieren (`git -c`, `sh -c`, Skript), sondern dem Menschen melden. Trifft sie nur die
   Commit-Nachricht: Nachricht im selben Bash-Aufruf in eine `mktemp`-Datei schreiben (ausserhalb
   des Repos, nie unter `.git/`) und so committen:
   `git -C '{root}' commit -F {datei} -- {Set}`

   **Commit gescheitert (Exit ≠ 0):** nie ohne Pfadangabe wiederholen.
   - Hook-Fehler, Behebung aendert Dateien → Automated-Kriterien, Set und Pruefung neu, Gate erneut
     stellen (das erste Ja galt dem alten Stand); aendert sie keine → neuer Commit mit demselben Set
   - sonst oder Ursache ausserhalb des Repos (Netz, Dienst, fehlendes Werkzeug) →
     `⚠ Commit gescheitert: {erste Fehlerzeile}`, keine SHA, Wiedereinstiegs-Zeile, Stopp ohne Abschluss

   **Restluecke:** Aendert eine andere Session eine Datei des Sets, waehrend das Gate offen ist,
   committet git ihren neuen Inhalt — es gibt kein Locking. Punkt 8 bemerkt es, verhindert es nicht.
8. **Commit abgleichen, dann Kurz-SHA lesen** — nur nach Commit-Exit 0, sonst wuerde die SHA des
   vorigen Commits zum Beleg. SHA aus `git -C '{root}' rev-parse --short HEAD`, dann zwei Vergleiche mit
   dem Stand des Gates:
   - **Pfade:** `git -C '{root}' -c core.quotepath=off show --name-only --no-renames --format= HEAD`
     gegen das Set
   - **Inhalt:** die Kennungen aus Punkt 3 mit demselben Befehl neu berechnen und vergleichen, dazu
     `git -C '{root}' diff --quiet HEAD -- {Set}` → Exit 0. Ein Hook, der beim Commit umformatiert,
     aendert den Inhalt bei Exit 0 still. Nie gegen Kennungen aus `ls-tree` vergleichen: Liegt eine
     Datei mit CRLF im Repo, weichen sie auch ohne Hook ab

   Beides gleich → `✔ Commit {SHA} — {n} Dateien`. **Abweichung** → noch keine SHA-Rueckschreibung,
   sondern zurueck ans Gate (Punkt 2): Automated-Kriterien erneut pruefen; statt des Commit-Blocks steht
   `⚠ Commit {SHA} weicht vom Gezeigten ab: {Pfade} — {was sich geaendert hat, Ursache}`. Die Optionen
   gelten dann fuer den schon vorhandenen Commit: **passt — so uebernehmen** (SHA eintragen, kein
   weiterer Commit, Zeile `✔ Commit {SHA} uebernommen — {n} Dateien`) · **Korrekturen** (umsetzen,
   NEUER Commit ueber das Ritual) · **Abbrechen** (Commit bleibt, Zeilen bleiben SHA-los; statt der
   ueblichen Wiedereinstiegs-Zeile
   `⚠ Commit {SHA} nicht bestaetigt — Wiedereinstieg: /dtb:implement {slug} phase {N}`).
   Zeigt `git status` nach so einem Hook einen Pfad des Sets als `MM`, obwohl der Arbeitsbaum HEAD
   entspricht (`git -C '{root}' diff --quiet HEAD -- '{Pfad}'`), liegt im Index noch die alte Fassung →
   sofort, noch vor dem Gate, `git -C '{root}' add -- '{Pfad}'`
9. **SHA-Rueckschreibung:** In JEDE waehrend der Phase geflippte Progress-Zeile die SHA
   nachtragen: `- [x] N.M Kurzname` → `` - [x] N.M Kurzname — `SHA` ``.
   Zeilen, die schon eine SHA tragen, ueberspringen (Resume-Sicherheit, kein Doppel-Suffix).
   Multi-Repo: Praefix-Format nach §2 Regel 5 (`` `repo-name@SHA` ``).
   Bei leerem Set (Punkt 5): Rueckschreibung entfaellt, Zeilen bleiben SHA-los.
   Die Rueckschreibung selbst liegt danach im Working Tree und landet regulaer im
   naechsten Phasen-Commit; nach der LETZTEN Phase im Session-/Checkpoint-Commit
   (Hinweis an den Nutzer ausgeben)
10. **Touched-Set zuruecksetzen** — das Ritual ist pro Phase in sich geschlossen
11. **Naechste Phase (ohne Rueckfrage):** Falls eine weitere Phase folgt, gilt eine zaehlbare
    Schwelle statt einer Frage:
    - **Unter der Schwelle → direkt weiter** mit Phase {N+1}, Anzeige-Zeile
      `→ weiter mit Phase {N+1}: {Phasen-Titel}` (die Wahl ist jederzeit umkehrbar — das Gate der
      naechsten Phase kommt ohnehin)
    - **Schwelle erreicht** — in dieser Session wurden bereits **2 Phasen** mit vollstaendig
      durchlaufenem Ritual abgeschlossen (mit oder ohne Commit — leere Doku-Phasen zaehlen mit),
      ODER der Verlauf wurde erkennbar verdichtet → nicht weitermachen, sondern
      `→ Schwelle erreicht ({2 Phasen in dieser Session | Kontext verdichtet}) — weiter in neuer
      Session: /dtb:implement {slug} phase {N+1}` ausgeben, direkt darunter die Zeile
      `  Wechsel: /dtb:workflow-checkpoint → /clear → /dtb:workflow-resume`, und stoppen.
      Die Zeile gilt im Haupt-Checkout und im verlinkten Worktree gleich (dort schreibt der
      Checkpoint `## Handoff`, hier nach „Wechsel" die Uebergabe-Notiz) — keine
      Worktree-Erkennung noetig
    - **Stopp gewaehlt** (Gate-Option `passt — Commit, dann Stopp`) → wie „Schwelle erreicht",
      Zeile `→ Stopp nach Phase {N} — weiter: /dtb:implement {slug} phase {N+1} · oder erst
      /dtb:impl-review {slug}`
    - **Nutzer-Stopp jederzeit:** „Stopp"/„Pause" als Eingabe → Wiedereinstiegs-Kommando wie
      oben; „Review" → `/dtb:impl-review {slug}` empfehlen
    (Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeile Z11.)

## Schritt 5: Multi-Repo & Abschluss

**Multi-Repo (`config.repos` mit mehr als einem Eintrag):**
- Automated-Kriterien laufen im Repo des jeweiligen Schritts (`git -C '{repo.path}' …`)
- **Ein Gate je Phase, darin ein Commit-Block je eindeutigem Git-Root** mit nicht leerem Set. Zwei
  Eintraege koennen dasselbe `.git` teilen: Root je Eintrag mit
  `git -C '{repo.path}' rev-parse --show-toplevel` bestimmen und gleiche zusammenfassen
  (Laufwerksbuchstabe ohne Gross-/Kleinschreibung). Set, Pruefung, Message, Commit und Abgleich je
  Root, Kopfzeile je Block `Commit nach „passt" — {Repo-Name(n)}:`; ein Ordner, der selbst ein anderer
  Root ist, zaehlt nur dort. Sperrt die Pruefung einen
  Root (Treffer oder „kein Gate"), gilt das fuer das ganze Gate
- **Teilfehler:** Die Commits sind unabhaengig: scheitert ein Root, die uebrigen trotzdem committen, je
  Root eine Ergebniszeile. SHA nur in Zeilen eintragen, deren Roots **alle** committet sind; beruehrt
  ein Schritt auch den offenen Root, bleibt seine Zeile ohne SHA — sonst gaelte er als belegt und der
  Wiedereinstieg faende den Rest nicht mehr. Nach dem Wiedereinstieg traegt sie beide SHAs, die fruehere
  aus `git -C '{root}' log -1 --format=%h -- {Pfade des Schritts}`. Den offenen Root mit Grund und
  Wiedereinstiegs-Zeile melden und stoppen — keine naechste Phase, kein Abschluss
- Die SHA-Zuordnung folgt §2 Regel 5 (Repo-Praefix)
- Bei genau einem Repo: alles still im Projekt-Repo, kein Praefix

**Nach der letzten Phase (alle Checkboxen geflippt):**
1. **Rest-Scan:** `## Progress` final auf offene `- [ ]`-Zeilen pruefen — Treffer einzeln
   listen und fragen (pausieren vs. bewusst offen lassen), nie still verlieren
2. Zusammenfassung ausgeben (Phasen, Kern-Dateien). **Feature-End-Review empfehlen:**
   `/dtb:impl-review {slug}` (Plan-Drift + Craft + Rules) VOR dem Checkpoint. Danach auf
   `/dtb:workflow-checkpoint` verweisen (Session-Log + Status-Sync; dort landet auch die
   letzte SHA-Rueckschreibung)
3. Der abgeleitete Status ist jetzt „Fertig zum Testen" — **„Abgenommen" vergibt NICHT
   dieser Skill**, sondern der Nutzer im Checkpoint (mit Beleg-Rueckfrage)

---

## Wichtig

- **Kein autonomer Durchlauf:** Das manuelle Gate (Ritual Punkt 2) wird IMMER gestellt —
  auch wenn der Nutzer „mach alle Phasen" sagt, stoppt jede Phase am Gate
- **Gate nie leer:** Fehlen (geteilte) Kriterien → alle als Manual (Alt-Plan-Fallback);
  das Ritual laeuft trotzdem
- **Nicht ausfuehrbar ist nie gruen:** Was nicht laufen konnte, geht mit Grund an den Menschen
  und steht danach im Phasen-Commit, bei leerem Diff im Chat (Schritt 3 Punkt 2, Ritual
  Punkte 1, 2, 5, 6). Verschoben wird nur die Anzeige, `plan.md` bleibt unveraendert
- **Nichts Ungesehenes:** Committet wird genau das, was das Gate gezeigt hat — Message, Dateien und
  Pruefergebnis; jede Aenderung danach fuehrt zurueck ans Gate
- **Nur `## Progress` mutieren** — Plan-Bloecke sind read-only (Abweichungen → Mismatch-Block)
- **Abgrenzung:** Routine-Commits ausserhalb des Phasen-Rituals sind nicht Aufgabe dieses
  Skills (INBOX #21 `dtb:commit-and-push`); der Feature-End-Review ist `/dtb:impl-review`
  (loest das alte code-review ab, INBOX #20 umgesetzt)
- **Kompakt & Deutsch:** Status-Ausgaben knapp halten; alle Texte auf Deutsch

## Verwandte Skills

- `/dtb:plan-review` — prueft den Plan; danach geht es direkt hierher (Vorgaenger in der Kette)
- `/dtb:impl-plan` — erzeugt den Plan mit Automated/Manual-Kriterien
- `/dtb:feature-start` — Einstieg fuer analysierte Bugs und offene Aufgaben (ohne `plan.md`); Features starten direkt hier
- `/dtb:impl-review` — Feature-End-Review: Plan-Drift + Craft + Rules (Nachfolger)
- `/dtb:workflow-checkpoint` — Session-Ende, Status-Sync, Abnahme mit Beleg-Rueckfrage
- `/dtb:lesson` — Lektion festhalten (Prior-Quelle)
