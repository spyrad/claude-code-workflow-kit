---
name: dtb:implement
description: >-
  Use when: "implementieren", "Plan umsetzen", "implement", "weiter umsetzen",
  "naechste Phase umsetzen", "Schritte umsetzen", "Feature starten",
  "naechstes Feature", "Feature abnehmen", "Sammel-Gate". Drives an
  implementation plan (features/<slug>/plan.md) phase by phase: green phases are
  checked, committed locally and get their SHA written back without asking; it
  stops only in defined cases. All manual checks are collected in one gate at the
  end, after impl-review. Without an argument it offers the features with open
  plan steps or an open gate; it is the one entry into implementation after plan-review.
disable-model-invocation: true
argument-hint: "[Feature-Name oder Slug] [phase N]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, AskUserQuestion
pipeline:
  stage: implementation
  after: [dtb:plan-review, dtb:impl-review]
  next: [dtb:impl-review]
  consumes: [features/*/plan.md, features/*/spec.md, features/*/review.md, project-rules/DERIVED_STATE_RULES.md, project-rules/lessons.md, workflow.config.yaml]
  produces: [features/*/plan.md]
---

# Plan umsetzen (Implementierungs-Treiber)

Du setzt einen Implementierungsplan phasenweise um. Am Ende jeder Phase laeuft das
**Phasen-Ende-Ritual** (maschinelle Pruefung, lokaler Commit), am Ende des Features einmal das
**Sammel-Gate** (Abnahme durch den Menschen). Die Commit-SHA in `## Progress` belegt die maschinell
gepruefte Phase, nicht bloss den Commit (Regeln: `project-rules/DERIVED_STATE_RULES.md` §2).

## Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

Falls nicht vorhanden: Verwende Fallback-Pfad `dtb-project/project-workflows/`.

Fehlt `DERIVED_STATE_RULES.md` im Projekt, genuegt dieser Skill: Was er zum Laufen braucht, steht hier;
die `§`-Verweise nennen nur die Quelle.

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
     hat (Altbestand, §1.4), ODER dessen Schritte alle abgehakt sind und dessen Sammel-Gate offen ist
     (Schritt 6, „Wann eine Abnahme gilt"). Aussen vor bleiben `archive/` (liegt ausserhalb) und Ordner mit
     explizitem Zustand nach `DERIVED_STATE_RULES.md` §1.2 (`**Status:** Abgenommen` oder
     `Pausiert` im Kopf von `spec.md`). Gruppen: offene Zeilen und 0 abgehakt → „Geplant",
     offene Zeilen und ≥1 abgehakt → „In Arbeit" (§1.1); Progress fehlt/0 Zeilen →
     „Progress fehlt" — deren Wahl fuehrt in die Nachruestung aus Schritt 2 Punkt 2; alle abgehakt,
     Gate offen → „Wartet auf Abnahme" — deren Wahl fuehrt ins Sammel-Gate (Schritt 2 Punkt 3)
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
     Wartet auf Abnahme:
       4. {Feature-Name} ({slug}) — {Y}/{Y}, Review {gelaufen | {n} Befunde offen | fehlt}

     Welches Feature? (Nummer oder Name)
     ```
   - **Genau ein Kandidat** → keine Liste, sondern Textzeile
     `→ {Feature-Name} ({slug}) — weiter = uebernehmen · oder anderen Namen nennen`
   - **Kein Kandidat** → melden und stoppen:
     ```
     Nichts umzusetzen — kein Plan mit offenen oder fehlenden Schritten, keine offene Abnahme.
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
   ihren `Dateien:`-Zeilen meldet, bei mehreren Repos in irgendeinem ihrer Git-Roots, oder die Suche aus
   Ritual Punkt 3 („Wiedereinstieg mit leerem Set") einen nicht bestaetigten Commit findet (sonst war es
   eine Phase ohne Commit).
   Sonst, wenn alle Checkboxen abgehakt sind:
   - `**Status:** Abgenommen` in `spec.md` → melden („Abgenommen — nichts umzusetzen"), Verweis auf
     `/dtb:archive`
   - Abnahme gilt (Schritt 6, „Wann eine Abnahme gilt") → melden („Am Sammel-Gate abgenommen — nichts
     umzusetzen"), Verweis auf `/dtb:workflow-checkpoint` (setzt „Abgenommen")
   - sonst ist das Sammel-Gate offen → **Schritt 6**, die Punkte 4 und 5 hier entfallen. Fehlt das Review
     fuer den Endstand, oeffnet das Gate trotzdem und warnt
4. **Kriterien-Check der anstehenden Phase (Alt-Plan-Fallback, §2 Regel 3):**
   - `### Checkpoint-Kriterien` vorhanden und in `#### Automated`/`#### Manual` geteilt → normal
   - Kriterien fehlen oder sind ungeteilt → **alle als Manual behandeln** (das Gate entfaellt
     nie, es wandert zum Menschen) + einmalig Nachruestung anbieten:
     `⚠ Phase {N} ohne (geteilte) Checkpoint-Kriterien — behandle alle als Manual. Nachruesten? (/dtb:impl-plan aktualisieren)`
   - Noch kein Schritt der Phase abgehakt und es gibt Kriterien `**Vor Phase {N}:**` → vor dem ersten
     Schritt vorlegen (Ritual Punkt 11, „vorgezogene Pruefung")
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
6. **Nach dem Block:** kurz zusammenfassen, die naechsten max. 3 Schritte nennen und **ohne
   Rueckfrage weiterarbeiten** — reine Anzeige; „Stopp" haelt den Lauf jederzeit an. Sind alle
   Schritte der Phase geflippt → keine Zusammenfassung, direkt ins Phasen-Ende-Ritual (Schritt 4)

**Mismatch-Handling (Plan ≠ Realitaet):** Wenn ein Schritt nicht wie geplant umsetzbar ist —
STOPPEN, nicht improvisieren:

```
Abweichung in Schritt {N.M}:
  Erwartet: {was der Plan sagt}
  Gefunden: {tatsaechliche Lage}
  Warum es zaehlt: {Konsequenz}

Optionen: (1) anpassen und fortfahren  (2) Schritt ueberspringen  (3) stoppen und neu planen (/dtb:impl-plan)
```

Als **Knopf** (`AskUserQuestion`, blockierend), der ganze Block im Fragetext — der Nutzer entscheidet:
- **(1)** Die Frage nennt die konkrete Anpassung (welche Datei oder welches Kriterium, wie geaendert),
  nie nur „anpassen". Nach dem Ja die Anpassung in der Phasen-Anzeige nennen und in den Body des Phasen-Commits schreiben
  (`Abweichung: {Schritt}: {was, warum}`). War das Kriterium selbst falsch, gilt es als vom Menschen
  akzeptiert (Pflichtzeile, ⚠-Zeile am Sammel-Gate), nie als gruen; der Plan bleibt unveraendert
- **(2)** Die Zeile abhaken und kennzeichnen: `- [x] N.M Kurzname (uebersprungen: {Grund})`; die Phase geht
  ohne den Schritt weiter, Kriterien, die nur er liefert, gelten als akzeptiert. In den Body des
  Phasen-Commits: `Uebersprungen: {N.M Kurzname} ({Grund})` und je Kriterium
  `Akzeptiert, nicht gruen: {Kriterium samt Pruefkommando} ({Ist} statt {Soll}), vom Menschen akzeptiert`.
  Phasen-Anzeige und Sammel-Gate zeigen ihn als ⚠-Zeile. Die SHA bekommt die Zeile trotzdem (Punkt 9),
  sonst saehe die Phase unvollendet aus
- **(3)** Umsetzung beenden, nichts committen, geschriebene Dateien liegen lassen und nennen:
  `⚠ Phase {N} gestoppt in Schritt {N.M} — uncommittet: {Pfade} · neu planen: /dtb:impl-plan {slug} · danach: /dtb:implement {slug} phase {N}`

**Widerspricht ein Kriterium seinem eigenen Schritt** (der Fix wuerde den Schritt verletzen), ist das
eine Abweichung, kein Fall fuer „Rot → fixen". Faellt eine Abweichung — auch Plan gegen vorhandene
Datei — schon beim Lesen auf, sie vor dem ersten Schritt der Phase vorlegen, nicht erst mittendrin.

**Wiedereinstieg (Kontextverlust, neue Session):** `## Progress` ist der Wiedereinstiegspunkt —
Plan laden, der erste nicht abgehakte Schritt ist der naechste. Bereits geflippte Schritte
gelten als erledigt (nur bei konkretem Verdacht nachpruefen).

## Schritt 4: Phasen-Ende-Ritual (Verifikations-Gate)

Sobald alle Schritte einer Phase geflippt sind, laeuft dieses Ritual — **immer vollstaendig,
nie still uebersprungen**. Es macht die SHA zum Beleg, dass die Phase **maschinell geprueft** ist.
Das Urteil des Menschen kommt gesammelt am Ende (Schritt 6). Der Aufruf von `/dtb:implement` gilt
als Freigabe fuer alle lokalen Phasen-Commits des Laufs; dieser Skill pusht nie.

**Reihenfolge:** Durchlauf 1 → 3 → 6 → 4 → 7 → 8 → 9 → 10 → 11 ohne Rueckfrage. Trifft ein Halt-Fall
aus Punkt 2 zu, steht Punkt 2 vor Punkt 4 (ausgenommen zwei, die erst nach dem
Commit kommen: Abweichung in Punkt 8, `**Vor Phase {M}:**` in Punkt 11). Leeres Set: 1 → 3 → 5 → 9 → 10 → 11 (im Halt-Fall Punkt 2
vor 5). Die Nummern bleiben, weil andere Stellen sie zitieren.

1. **Automated-Kriterien pruefen:** Jedes `#### Automated`-Kriterium der Phase tatsaechlich
   ausfuehren (Kommando, Grep, Datei-Check) und das Ergebnis zeigen, eingestuft nach Schritt 3
   Punkt 2. Rot → fixen, dann erneut pruefen — NICHT weiter, kein Commit. Mid-phase als
   nicht ausfuehrbar gemeldete Kriterien hier erneut versuchen; bleiben sie es, sind sie fuer das
   Sammel-Gate vorgemerkt (Pflichtzeile in Punkt 6) und werden nie als gruen gelistet. Die
   `#### Manual`-Kriterien der Phase sind ebenfalls vorgemerkt, nicht jetzt zu bestaetigen — kein
   eigener Speicher: Das Sammel-Gate liest sie aus dem Plan und laesst die Automated-Kriterien neu
   laufen. (Alt-Plan-Fallback aus Schritt 2: alle Kriterien sind Manual → dieser Punkt entfaellt,
   Halt-Fall in Punkt 2)
2. **Halt-Gate (nur in diesen Faellen):** Trifft keiner zu, entfaellt der Punkt ohne Anzeige.

   | Halt-Fall | Verhalten |
   |-----------|-----------|
   | Pruefung (Punkt 3) meldet `10` oder `13` | Halt-Gate, „passt" erst nach Klaerung |
   | Pruefung meldet `11`, `12`, `2`, `PROGRAMM-FEHLT` oder `PYTHON-FEHLT` | kein Gate, kein Commit, Stopp (Punkt 3) |
   | Pruefung meldet `0`, aber `(0 Pfade geprueft)` bei nicht leerem Set | kein Gate, kein Commit: `⛔ Phasen-Commit nicht moeglich: Pruefung hat die Pfade nicht erkannt`, Wiedereinstiegs-Zeile |
   | Datei-Set nur rekonstruiert (Punkt 3, Wiedereinstieg) | Halt-Gate, einmal fuer diese Phase |
   | Eine geaenderte Datei steht in den `Dateien:`-Zeilen der Phase, aber nicht im Set | Halt-Gate — ohne sie waere der Commit unvollstaendig und die SHA belegte Falsches. `Korrekturen` mit `mitstagen: {Pfad}` nimmt sie auf, „passt" laesst sie bewusst draussen |
   | Checkpoint-Kriterien fehlen oder sind ungeteilt, oder kein einziges Automated-Kriterium der Phase ist gruen | Halt-Gate je Phase: ohne maschinellen Beleg laeuft nichts durch |
   | Schon vorhandener Commit ohne Bestaetigung (Punkt 3) oder Commit weicht vom Geprueften ab (Punkt 8) | Halt-Gate fuer den vorhandenen Commit |
   | Kriterium `**Vor Phase {M}:**` unter `#### Manual` | eigene Vorlage vor Beginn von Phase {M}, ohne Commit-Block (Punkt 11) |

   Rot und Planabweichung haengen nicht an diesem Punkt: Rot haelt in Punkt 1, die Abweichung im
   Mismatch-Dialog (Schritt 3).

   Fuer das Halt-Gate stehen Datei-Set samt Pruefung (Punkt 3) und Message (Punkt 6) schon fest; beides
   wird mit demselben Knopf bestaetigt. Ohne Bestaetigung kein Commit. Das Gate hat zwei Teile.
   **Im Chat** die Einzelheiten:
   ```
   ⏸ Halt nach Phase {N} — {G} von {A} Automated-Kriterien gruen:
   - {gruenes Kriterium: Ergebnis}

   Commit nach „passt":
     {Message vollstaendig: Subject und Body}
     Dateien ({n}): {alle Pfade; neu, geloescht, umbenannt markiert}
     ↷ nicht gestagt ({m}): {bis 5 fremde Pfade}{ +N weitere}
     ✔ Pruefung: {kurzgrund}
   ```
   **Im Fragetext des Knopfs** alles, was der Mensch pruefen und entscheiden muss, mit Zeilenumbruechen.
   Text vor einem Werkzeugaufruf kommt bei ihm teils gekuerzt an, dann bestaetigte er etwas Ungesehenes:
   ```
   Phase {N}: {Halt-Fall in einem Satz}. Passt es so?

   Pruefungen:
   1. ⚠ nicht ausfuehrbar: {Automated-Kriterium samt Pruefkommando} ({Grund}) — bitte selbst pruefen
   2. {Manual-Kriterium laut Plan}

   {⚠ jede weitere ⚠-Zeile dieses Gates, mit Pfad bzw. Fundstelle}
   Commit: „{Subject}" — {n} Dateien · ✔ Pruefung: {kurzgrund}
   ↷ {m} fremde Dateien bleiben draussen
   Dateiliste und ganze Message: oben im Chat
   ```
   Keine Pruefung und keine ⚠-Zeile weglassen oder zusammenziehen; nicht zutreffende Zeilen entfallen.
   Nur die Dateiliste und der Body der Message duerfen allein im Chat stehen. Gibt es den Commit schon
   (Punkt 8), lautet die Commit-Zeile `Commit {SHA} „{Subject}" — {n} Dateien, schon vorhanden`.
   **Pruefungen** stehen hier nur, wenn der maschinelle Beleg fehlt (Kriterien fehlen,
   ungeteilt oder keines gruen). In den uebrigen Halt-Faellen steht statt der Liste
   `{k} manuelle Pruefungen fuer das Sammel-Gate vorgemerkt`. Das Sammel-Gate zeigt am Ende **alle**
   Pruefungen, auch hier schon bestaetigte — so muss sich der Skill nichts merken.
   Nicht ausfuehrbare Kriterien stehen in der Liste oben und nur, wenn es solche gibt; die Verschiebung ist reine Anzeige, `plan.md` bleibt
   unveraendert. Bei A = 0 (Alt-Plan) lautet die Kopfzeile im Chat
   `⏸ Halt nach Phase {N} — keine Automated-Kriterien, alles manuell`. Der Knopf deckt die
   ⚠-Zeilen mit ab — keine eigene Rueckfrage.

   **Commit-Block:**
   - `Dateien` nie kappen — das Ja gilt fuer jede. Bei vielen nach Ordner gruppieren, jeder Name
     bleibt sichtbar. Eine Umbenennung zaehlt als zwei Pfade (die Pruefung zaehlt sie als einen)
   - `↷ nicht gestagt` nennt die fremden Pfade, auffaellige zuerst (neu entstanden, im selben
     Ordner wie Phasen-Dateien oder in den `Dateien:`-Zeilen der Phase genannt — letztere mit ⚠ davor
     und nie in `+N weitere`; bei rekonstruiertem Set auch jede neu entstandene Datei mit ⚠); schon gestagte mit `(vorab gestagt)`. Keine fremden Pfade → Zeile
     entfaellt
   - Set nicht sicher vollstaendig (Punkt 3, Wiedereinstieg) → direkt unter
     `Commit nach „passt":` die Zeile `⚠ Datei-Set rekonstruiert — bitte pruefen`, und die ↷-Zeile listet alle Pfade ungekappt
   - Leeres Set → statt des Blocks `Kein Commit — Phase {N} ohne Diff`, darunter ggf. die ↷-Zeile;
     Message und Pruefung entfallen, die erste Option heisst dann **passt — weiter ohne Commit**

   Danach als **Knopf** (`AskUserQuestion`, blockierend — eine Freitext-Bestaetigung ohne
   Default wurde real uebersehen und liess den Lauf still versanden):
   **passt — Phasen-Commit** · **passt — Commit, dann Stopp** (Ritual vollstaendig, danach
   Punkt 11 als Stopp; entfaellt in der letzten Phase, dort folgt ohnehin der Abschluss) ·
   **Korrekturen** (unten) · **Abbrechen** (unten). Die Entscheidung
   bleibt beim Menschen — der Knopf ersetzt nur die Form, nie das Urteil. Danach folgt bis zum
   Commit keine weitere Frage.

   Solange ein Treffer „passt" sperrt, heisst die Kopfzeile des Commit-Blocks und im Fragetext die
   Commit-Zeile `Commit gesperrt, bis der Treffer geklaert ist:`.
   Bei `13` steht im Fragetext zusaetzlich der **Rueckweg-Satz**: `Liegt ein echter
   Schluessel schon in einem frueheren Commit: nicht pushen, Schluessel erneuern, die Historie bereinigt
   der Mensch.` Der Skill schreibt die Historie nie selbst um.

   **Korrekturen** — die Option nennt die Kurzbefehle, die gerade passen (der Mensch kennt sie sonst
   nicht); in jedem Fall das Halt-Gate mit dem neuen Stand erneut stellen, nie ungesehen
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
   geflippte Zeilen bleiben SHA-los. Genau eine Zeile ausgeben (**Wiedereinstiegs-Zeile**, auch bei jedem
   anderen Stopp im Ritual; scheitert nur eines von mehreren Repos, `ohne Phasen-Commit in {Repo}`):
   `⚠ Phase {N} ohne Phasen-Commit — uncommittet: {Pfade des Sets} · Wiedereinstieg: /dtb:implement {slug} phase {N}`.
   Der Wiedereinstieg fuehrt direkt ins Ritual (ab Punkt 1), nicht in Phase {N+1} (Schritt 2, Punkt 3)
3. **Datei-Set bilden und pruefen (ohne Rueckfrage, vor dem Commit):** `{root}` ist der Git-Root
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
     auf. Eigene Zeile in der Phasen-Anzeige (Punkt 10), in jedem Halt-Gate und am Sammel-Gate, den Commit macht der Mensch:
     `⚠ nicht per Phasen-Commit moeglich: {Pfad} (Versionierung aufheben) — danach getrennt committen`
   - **Fremd** = jeder andere Pfad dieser Ausgabe: nur anzeigen, nie mitcommitten. Gefragt wird nur,
     wenn er in den `Dateien:`-Zeilen der Phase steht (Halt-Fall in Punkt 2)
   - **Wiedereinstieg:** Ist das Touched-Set nicht sicher vollstaendig — die Phase wurde in einer
     frueheren Session begonnen (beim Einstieg sind schon Zeilen der Phase ohne SHA abgehakt), oder `/clear` bzw. eine Verdichtung fiel mitten in sie; eine Phase, die in
     dieser Session frisch beginnt, ist nie betroffen —, die Pfade aus den `Dateien:`-Zeilen der Phasen-Schritte zu den Kandidaten
     nehmen und das Halt-Gate mit der ⚠-Zeile „rekonstruiert" stellen (Punkt 2). Nie so tun, als sei es vollstaendig —
     sonst belegt die SHA Code, den der Commit nicht enthaelt
   - **Wiedereinstieg mit leerem Set:** Es kann schon einen Commit geben, den niemand bestaetigt hat
     (Abbruch nach einer Abweichung, Session-Ende vor Punkt 9). Suchen mit
     `git -C '{root}' log -1 --format=%h -G'^- \[x\] {N}\.' -- '{plan.md}'` — der letzte Commit, der
     Zeilen dieser Phase geflippt hat. Ein Treffer mit Subject `docs(session)` ist ein Checkpoint-Commit und
     zaehlt nicht. Treffer → statt „Kein Commit" das Halt-Gate aus Punkt 8 mit
     `⚠ Commit {SHA} nicht bestaetigt: {Dateien} — Abweichung nicht mehr messbar, bitte ansehen: git show {SHA}`;
     dahinter `Inhalt nicht auf Schluessel geprueft`, und verletzt er einen Planschritt, auch das dazuschreiben;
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
     | `0` | Zeile `✔ Pruefung: {kurzgrund}` in der Phasen-Anzeige bzw. im Commit-Block |
     | `10` Red-Flag · `13` Inhalts-Treffer | Zeile `⚠ Pruefung: {kurzgrund}` samt Fundstellen, nie der Wert. Der Knopf bietet dann nur **Korrekturen** und **Abbrechen**. Nach `bestaetigt: {Pfad}` die Pruefung wieder mit dem **vollen** Set aufrufen (ohne `--pfad` prueft das Programm den ganzen Root) und Fundstellen bestaetigter Pfade abziehen: bleibt keine uebrig, statt der `⚠ Pruefung`-Zeile `⚠ bestaetigt: {Fundstelle}` zeigen und „passt" wieder anbieten, sonst weiter gesperrt. Aendert sich die Datei danach, gilt die Bestaetigung nicht mehr |
     | `11` Merge/Rebase laeuft · `12` detached HEAD · `2` Aufruffehler · `PROGRAMM-FEHLT` · `PYTHON-FEHLT` | kein Gate, kein Commit: `⛔ Phasen-Commit nicht moeglich: {Grund}` (fehlendes Programm: `→ /dtb:kit-sync`), dann die Wiedereinstiegs-Zeile |

   - **Inhalt festhalten:** `git -C '{root}' hash-object --no-filters -- {Set ohne geloeschte Pfade und
     Submodule}` — je Pfad eine Kennung des geprueften Inhalts auf der Platte; Punkt 8 vergleicht
     dagegen

   > **Wartungs-Hinweis (Kopplung):** Programm, Aufloesungsblock und Codes gehoeren
   > `dtb:commit-and-push` (Mitnutzer: `dtb:workflow-checkpoint`, `dtb:worker`) — Aenderung dort →
   > hier mitziehen. Dieser Skill ruft nur `commit-check` auf, nie `push` oder `pr`.
4. **Stagen — erst nach der Pruefung, im Halt-Fall erst nach dem Ja:** `git -C '{root}' add -- '{Pfad}'` nur fuer die ungetrackten Dateien
   des Sets, NIE `git add -A` oder `git add .`. Geaenderte und geloeschte nimmt die Pfadangabe am
   Commit mit; eine schon gestagte Loeschung liesse `git add` scheitern
5. **Leeres Set?** Dann gibt es nichts zu committen (reine Doku-/Verifikations-Phase). Ohne Frage
   (im Halt-Fall nach dem Ja) melden: `Phase {N} ohne Commit-Diff — Zeilen bleiben SHA-los (§2 Regel 4)`,
   Ritual bei Punkt 9 fortsetzen. Nicht ausfuehrbare Kriterien nennt die Phasen-Anzeige (Punkt 10);
   verloren gehen sie nicht, das Sammel-Gate laesst alle Kriterien neu laufen
6. **Commit-Message bilden (ohne Rueckfrage, vor dem Commit):** Repo-Stil aus `git log --oneline -5`
   ableiten; Default Conventional Commits: `<type>({slug}): <Phasen-Titel> (p{N})` mit kurzem Body
   (1-3 Zeilen was und warum — keine Dateiliste, sie steht in der Phasen-Anzeige bzw. im Commit-Block).
   - **Pflichtzeile je nicht ausfuehrbarem Kriterium** im Body — auch nach einer Korrektur der Message:
     `Nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — nicht automatisch geprueft, vorgemerkt fuer das Sammel-Gate`
     Hat der Mensch das Kriterium schon akzeptiert (Mismatch-Dialog in Schritt 3 oder Liste im
     Halt-Gate), endet sie stattdessen auf `— nicht automatisch geprueft, vom Menschen akzeptiert`.
     Die Zeile ist Protokoll; was am Sammel-Gate steht, bestimmt dessen Neulauf
   - **Schlusszeilen**, die die Umgebung in jeder Commit-Message verlangt (z.B. `Co-Authored-By`),
     gehoeren schon hier hinein (und stehen im Halt-Gate) — nie erst beim Commit anhaengen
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
   - Hook-Fehler, Behebung aendert Dateien → Automated-Kriterien, Set und Pruefung neu. Alles gruen und
     kein Halt-Fall → neuer Commit ohne Rueckfrage; sonst Halt-Gate. Lief schon ein Halt-Gate, es
     erneut stellen (das erste Ja galt dem alten Stand). Aendert sie keine → neuer Commit mit demselben Set
   - sonst oder Ursache ausserhalb des Repos (Netz, Dienst, fehlendes Werkzeug) →
     `⚠ Commit gescheitert: {erste Fehlerzeile}`, keine SHA (mehrere Repos: Schritt 5, „Teilfehler"),
     Wiedereinstiegs-Zeile, Stopp ohne Abschluss. Am Sammel-Gate gelten stattdessen die
     beiden Zeilen aus Schritt 6 („nicht committet" fuer Block a), „nicht gesichert" fuer den Abschluss-Commit)

   **Restluecke:** Aendert eine andere Session eine Datei des Sets zwischen Pruefung und Commit,
   committet git ihren neuen Inhalt — es gibt kein Locking. Punkt 8 bemerkt es, verhindert es nicht.
8. **Commit abgleichen, dann Kurz-SHA lesen** — nur nach Commit-Exit 0, sonst wuerde die SHA des
   vorigen Commits zum Beleg. SHA aus `git -C '{root}' rev-parse --short HEAD`, dann zwei Vergleiche mit
   dem geprueften Stand:
   - **Pfade:** `git -C '{root}' -c core.quotepath=off show --name-only --no-renames --format= HEAD`
     gegen das Set
   - **Inhalt:** die Kennungen aus Punkt 3 mit demselben Befehl neu berechnen und vergleichen, dazu
     `git -C '{root}' diff --quiet HEAD -- {Set}` → Exit 0. Ein Hook, der beim Commit umformatiert,
     aendert den Inhalt bei Exit 0 still. Nie gegen Kennungen aus `ls-tree` vergleichen: Liegt eine
     Datei mit CRLF im Repo, weichen sie auch ohne Hook ab

   Beides gleich → weiter mit Punkt 9. **Abweichung** → immer Halt-Gate (Punkt 2), auch wenn alle
   Kriterien gruen sind, und noch keine SHA-Rueckschreibung: Den geaenderten Inhalt hat die Pruefung nie
   gesehen, und nachholen laesst sie sich nicht (`commit-check` liest den Arbeitsbaum, nach dem Commit
   meldet es `(0 Pfade geprueft)`). Automated-Kriterien erneut pruefen; statt des Commit-Blocks steht
   `⚠ Commit {SHA} weicht vom Geprueften ab: {Pfade} — {was sich geaendert hat, Ursache}`, darunter
   Subject und alle Dateien des Commits. Verletzt der neue Inhalt einen Schritt des Plans oder aendert ein
   Hook bei jedem Commit erneut (dann hilft keine Korrektur), das dazuschreiben. Die Optionen
   gelten dann fuer den schon vorhandenen Commit: **passt — so uebernehmen** (SHA eintragen, kein
   weiterer Commit; in der Phasen-Anzeige `✔ Pruefung: {kurzgrund} (vor dem Commit)`, beim Wiedereinstieg
   `⚠ Inhalt nicht auf Schluessel geprueft`, und
   `✔ Commit {SHA} uebernommen — {n} Dateien: {alle Pfade}`) · **Korrekturen** (umsetzen,
   NEUER Commit ueber das Ritual) · **Abbrechen** (Commit bleibt, Zeilen bleiben SHA-los; statt der
   ueblichen Wiedereinstiegs-Zeile
   `⚠ Commit {SHA} nicht bestaetigt — Wiedereinstieg: /dtb:implement {slug} phase {N}`).
   Zeigt `git status` nach so einem Hook einen Pfad des Sets als `MM`, obwohl der Arbeitsbaum HEAD
   entspricht (`git -C '{root}' diff --quiet HEAD -- '{Pfad}'`), liegt im Index noch die alte Fassung →
   sofort, noch vor dem Halt-Gate, `git -C '{root}' add -- '{Pfad}'`
9. **SHA-Rueckschreibung:** In JEDE waehrend der Phase geflippte Progress-Zeile die SHA
   nachtragen: `- [x] N.M Kurzname` → `` - [x] N.M Kurzname — `SHA` ``.
   Zeilen, die schon eine SHA tragen, ueberspringen (Resume-Sicherheit, kein Doppel-Suffix).
   Multi-Repo: Praefix-Format nach §2 Regel 5 (`` `repo-name@SHA` ``).
   Bei leerem Set (Punkt 5): Rueckschreibung entfaellt, Zeilen bleiben SHA-los.
   Die Rueckschreibung selbst liegt danach im Working Tree und landet regulaer im
   naechsten Phasen-Commit; nach der LETZTEN Phase im Abschluss-Commit des Sammel-Gates (Schritt 6)
10. **Phasen-Anzeige, dann Touched-Set zuruecksetzen:** Die Anzeige ist der Ersatz fuer das Gate je
    Phase — sie haelt nicht an, laesst aber nichts weg (nicht zutreffende Zeilen entfallen):
    ```
    ✔ Phase {N}: {G} von {A} Automated-Kriterien gruen
      - {gruenes Kriterium: Ergebnis}
    ✔ Pruefung: {kurzgrund}
    ✔ Commit {SHA} „{Subject}" — {n} Dateien: {alle Pfade; neu, geloescht, umbenannt markiert}
    ⚠ nicht von diesem Lauf angelegt: {Pfade}
    ⚠ nicht per Phasen-Commit moeglich: {Pfad} (Versionierung aufheben) — danach getrennt committen
    ↷ nicht gestagt ({m}): {bis 5 fremde Pfade}{ +N weitere}
    ⚠ nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — fuer das Sammel-Gate vorgemerkt
    ⚠ uebersprungen: {N.M Kurzname} ({Grund})
    ⚠ akzeptiert, nicht gruen: {Kriterium samt Pruefkommando} → {Ist} statt {Soll}
    {k} manuelle Pruefungen fuer das Sammel-Gate vorgemerkt
    ```
    - `{k}` zaehlt nur die `#### Manual`-Kriterien der Phase, auch `**Vor Phase {M}:**` (bei ungeteilten
      Kriterien alle); die ⚠-Zeilen stehen fuer sich
    - Kein Automated-Kriterium gruen → erste Zeile `⚠ Phase {N}: kein Automated-Kriterium gruen, vom
      Menschen bestaetigt` statt des ✔
    - Dateinamen nie kappen und nie durch eine Zahl ersetzen: Eine unerwartete Datei faellt nur am
      Namen auf. Bei vielen nach Ordner gruppieren
    - `nicht von diesem Lauf angelegt` = committete Dateien aus dem Change-Ordner, die nicht im
      Touched-Set stehen; ausgenommen `discovery.md`, `spec.md`, `plan.md`, `review.md`
    - Danach das Touched-Set leeren — das Ritual ist pro Phase in sich geschlossen
11. **Naechste Phase (ohne Rueckfrage):** Falls eine weitere Phase folgt, gilt eine zaehlbare
    Schwelle statt einer Frage:
    - **Zuerst: vorgezogene Pruefung.** Traegt irgendeine Phase unter `#### Manual` Kriterien der Form
      `- [ ] **Vor Phase {M}:** {Kriterium}` mit {M} = {N+1}, vor dem ersten Schritt von Phase {M}
      genau diese vorlegen und warten, vollstaendig im Fragetext (Grund: Punkt 2):
      ```
      Vor Phase {M}: Darauf baut die naechste Phase auf. Passt es so?
      1. {Kriterium}
      ```
      als Knopf **passt — weiter mit Phase {M}** · **Korrekturen** · **Stopp**; beim Einstieg in neuer
      Session davor eine Zeile mit Feature-Name und Stand. Stopp → Zeile „Stopp gewaehlt" unten. Korrekturen → umsetzen,
      eigener Commit nach den Regeln in Schritt 6 („Korrekturen"), dann erneut vorlegen. Kein Speicher:
      Ist in Phase {M} schon ein Schritt abgehakt, gilt die Pruefung als bestaetigt; sonst wird sie
      auch nach einem Neustart erneut vorgelegt. Greift zugleich die Schwelle, stellt sie die neue Session
    - **Unter der Schwelle → direkt weiter** mit Phase {N+1}, Anzeige-Zeile
      `→ weiter mit Phase {N+1}: {Phasen-Titel}` (jederzeit mit „Stopp" umkehrbar)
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
- **Ein Commit je Phase und eindeutigem Git-Root** mit nicht leerem Set, je Root eine Zeile in der
  Phasen-Anzeige. Im Halt-Fall ein Halt-Gate fuer alle Roots mit je einem Commit-Block, im Fragetext je Root eine Commit-Zeile. Zwei
  Eintraege koennen dasselbe `.git` teilen: Root je Eintrag mit
  `git -C '{repo.path}' rev-parse --show-toplevel` bestimmen und gleiche zusammenfassen
  (Laufwerksbuchstabe ohne Gross-/Kleinschreibung). Set, Pruefung, Message, Commit und Abgleich je
  Root, Kopfzeile je Block `Commit nach „passt" — {Repo-Name(n)}:`; ein Ordner, der selbst ein anderer
  Root ist, zaehlt nur dort. Hat ein
  Root einen Halt-Fall, haelt die ganze Phase an, bevor irgendein Root committet wird
- **Teilfehler:** Die Commits sind unabhaengig: scheitert ein Root, die uebrigen trotzdem committen, je
  Root eine Ergebniszeile. SHA nur in Zeilen eintragen, deren Roots **alle** committet sind; beruehrt
  ein Schritt auch den offenen Root, bleibt seine Zeile ohne SHA — sonst gaelte er als belegt und der
  Wiedereinstieg faende den Rest nicht mehr. Nach dem Wiedereinstieg traegt sie beide SHAs, die fruehere
  aus `git -C '{root}' log -1 --format=%h -- {Pfade des Schritts}`. Ist im schon committeten Root nur
  `plan.md` mit der SHA-Rueckschreibung geaendert, dort kein zweiter Phasen-Commit — sie geht mit dem
  naechsten mit. Den offenen Root mit Grund und
  Wiedereinstiegs-Zeile melden und stoppen — keine naechste Phase, kein Abschluss
- Die SHA-Zuordnung folgt §2 Regel 5 (Repo-Praefix)
- Bei genau einem Repo: alles still im Projekt-Repo, kein Praefix

**Nach der letzten Phase (alle Checkboxen geflippt):**
1. **Rest-Scan:** `## Progress` final auf offene `- [ ]`-Zeilen pruefen — Treffer einzeln
   listen und fragen (nachholen, ueberspringen mit Kennzeichnung wie im Mismatch-Dialog, oder pausieren),
   nie still verlieren — mit einer offenen Zeile oeffnet das Sammel-Gate nicht
2. Zusammenfassung ausgeben (Phasen, Commits, Kern-Dateien, Zahl der vorgemerkten Pruefungen), dann
   genau diese zwei Zeilen und **stoppen** — das Sammel-Gate oeffnet hier nie von selbst, sonst
   pruefte der Mensch einen Stand, den das Review noch aendert:
   ```
   → Naechster Schritt: /dtb:impl-review {slug}   (Review samt Fixes)
     danach: /dtb:implement {slug}   (Sammel-Gate mit {n} Pruefungen)
   ```
   `{n}` zaehlt alle Phasen: jedes Manual- und jedes nicht ausfuehrbare Kriterium.
   Greift dabei die Schwelle aus Ritual Punkt 11, darunter zusaetzlich deren `Wechsel:`-Zeile
3. Die letzte SHA-Rueckschreibung liegt uncommittet in `plan.md`; der Abschluss-Commit des
   Sammel-Gates nimmt sie mit
4. Der abgeleitete Status ist jetzt „Fertig zum Testen" — **„Abgenommen" vergibt NICHT dieser
   Skill**: Das Sammel-Gate liefert den Beleg, den Status setzt `/dtb:workflow-checkpoint`

## Schritt 6: Sammel-Gate

Eine Abnahme fuer das ganze Feature, am endgueltigen Stand: nach allen Phasen und nach
`/dtb:impl-review`. Der Lauf der letzten Phase oeffnet es nicht selbst, das tut ein erneuter Aufruf
von `/dtb:implement {slug}` (Schritt 2, Punkt 3).

**Kernsatz Sammel-Gate:** Sind alle Schritte abgehakt, gilt der Reihe nach: Abnahme gilt → `/dtb:workflow-checkpoint`; `Decision: PENDING` offen oder kein Review fuer den Endstand → `/dtb:impl-review`; sonst Sammel-Gate offen → `/dtb:implement`.

> **Wartungs-Hinweis (Kopplung):** Kernsatz und Bedingungen sind die operative Kopie von
> `DERIVED_STATE_RULES.md` §1.2 (dort die Liste der Spiegel). Aenderung hier → dort mitziehen.

**0. Nur der Commit fehlt?** Steht `## Abnahme` uncommittet in `plan.md` und treffen die Bedingungen 2 und
3 unter „Wann eine Abnahme gilt" zu, hat der Mensch schon entschieden: nur den Abschluss-Commit
nachholen (Pruefung, Commit, Abgleich), ohne Neulauf und ohne Frage. Sonst weiter mit 1.

**1. Kriterien neu laufen lassen.** Alle `#### Automated`-Kriterien **aller** Phasen, denn
Review-Fixes koennen sie gebrochen haben. Dieser Lauf allein bestimmt, was gruen, rot oder nicht
ausfuehrbar ist (Einstufung: Schritt 3 Punkt 2); die Pflichtzeilen in den Commits liefern nur den
frueheren Grund. Rot → fixen und erneut pruefen, dann erst das Gate; der Fix bekommt vorher einen eigenen
Commit nach den Regeln von „Korrekturen" (unten), sonst gehoerte er zu keinem Commit-Block. Zwei Ausnahmen:
- Der Mensch hat genau dieses Kriterium schon akzeptiert (Commit-Zeile endet auf „vom Menschen
  akzeptiert", oder Zeile `Akzeptiert, nicht gruen` in einem vorhandenen `## Abnahme`) → nicht erneut fragen, ⚠-Zeile am Gate
- Eine spaetere Phase hat es gewollt ueberholt, oder es laesst sich nicht fixen → Mismatch-Dialog
  (Schritt 3) mit **fixen** · **akzeptieren** · **stoppen**; „akzeptieren" →
  am Gate `⚠ akzeptiert, nicht gruen: {Kriterium samt Pruefkommando} → {Ist} statt {Soll} ({Grund})`, dazu die
  Zeile `Akzeptiert, nicht gruen` in `## Abnahme` (unten); so ueberlebt sie einen gescheiterten
  Abschluss-Commit und einen Verfall

**2. Review-Stand bestimmen.** Das Review gilt als **gelaufen**, wenn `features/{slug}/review.md`
existiert, im Kopf keinen `Teil-Scope:` traegt und die SHA hinter `Geprueft bis` die letzte Phase mit
SHA enthaelt: `git -C '{root}' merge-base --is-ancestor {SHA der Phase} {Geprueft-bis-SHA}` → Exit 0
(mehrere Repos: je Root mit dessen SHA aus `Geprueft bis` und der letzten Phase, die dort committet hat).
Massgeblich ist die **erste** SHA je Progress-Zeile, sonst entwertete jede Korrektur am Gate das
Review. **Offen** ist es bei Zeilen, die mit `Decision: PENDING` beginnen. Das Gesamt-Verdikt zaehlt
nie: `REJECTED` bleibt auch nach erledigter Triage stehen.

**3. Commit-Bloecke bilden** — Set, Pruefung und Abgleich wie im Ritual (Schritt 4 Punkte 3, 4, 7, 8),
Halt-Faelle der Pruefung gelten auch hier:
- **Review-Fixes**, falls uncommittet: Dateien aus den Findings mit `Decision: FIXED` und, soweit
  vorhanden, dem Verlauf,
  Message `fix({slug}): impl-review-Triage ({n} Findings)`, `{n}` = Zahl der `FIXED`
- **Abschluss-Commit**: nur `plan.md` (letzte SHAs, `## Abnahme`) und, falls geaendert oder neu,
  `review.md`; Message `docs({slug}): Abnahme am Sammel-Gate`. `plan.md` aendert sich erst mit dem
  „passt": Pruefung und Inhalts-Kennungen dieses Blocks laufen deshalb **nach** dem Eintrag, vor dem
  Commit; im Gate steht dafuer `Pruefung nach dem Eintrag`. Meldet sie dann etwas anderes als `0`, kein
  Commit, sondern „nicht gesichert" (unten). Ist nichts davon versioniert (ignoriertes `plan.md`),
  entfaellt der Commit: `Kein Abschluss-Commit — plan.md ist von Git ignoriert`
- Ohne Review-Fixes entfaellt a), der Abschluss-Commit steht dann ohne Buchstaben. Schlusszeilen der
  Umgebung stehen unter der jeweiligen Message
- alles andere steht in der ↷-Zeile. `mitstagen: {Pfad}` nimmt die Datei in Block a) auf (ohne Review-Fixes
  entsteht er dafuer, Message `fix({slug}): {was}`), `ohne: {Pfad}` nimmt sie heraus; danach das Gate erneut
  zeigen, committet wird erst mit „passt". Weicht ihr Inhalt von einem Planschritt ab, eine ⚠-Zeile. Unklar, ob eine Datei zu den
  Review-Fixes gehoert → ↷-Zeile mit ⚠, nie still aufnehmen
- **Gesperrt:** Bleibt eine geaenderte Datei der Phasen-Commits in der ↷-Zeile, waere die Abnahme sofort
  verfallen (Bedingung 3 unten). Dann entfaellt „passt", oben im Fragetext steht
  `⚠ Abnahme gesperrt: {Pfade} geaendert, aber in keinem Commit — mitstagen: {Pfad}, oder selbst sichern bzw. verwerfen`,
  und der Knopf bietet nur **Korrekturen** und **Später**; statt der Commit-Zeilen steht
  `Kein Commit, bis die Sperre geklaert ist`
- **Schon committete Review-Fixes** (vor einer Korrektur oder nach einem Teilfehler): Commits mit Subject
  `fix({slug}): impl-review-Triage` seit der letzten Phase stehen im Fragetext als Zeile
  `Schon committet: {SHA} „{Subject}" — {n} Dateien`, ihre Dateien im Chat

**4. Gate zeigen**, in zwei Teilen wie das Halt-Gate (Schritt 4 Punkt 2). **Im Chat** die Einzelheiten:
```
Sammel-Gate: {Feature-Name} — Einzelheiten

Dateien je Phase:
  Phase 1 — `{SHA}` „{Subject}" ({n}): {alle Pfade}
  Phase 2 — `{SHA}` „{Subject}" ({n}): {alle Pfade}

Dateien der Commits nach „passt":
  a) {Message} — Dateien ({n}): {alle Pfade}
  b) {Message} — Dateien ({n}): {alle Pfade}
  ↷ nicht gestagt ({m}): {bis 5 fremde Pfade}{ +N weitere}

Eintrag in plan.md:
  {Text von `## Abnahme` wie unten}
```
**Im Fragetext des Knopfs** alles, was der Mensch pruefen und entscheiden muss:
```
{Feature-Name}: So abnehmen?
{P} Phasen, {G} von {A} Automated-Kriterien gruen
{⚠ kein Review fuer den Endstand — /dtb:impl-review {slug}}
{⚠ {n} Befunde nicht entschieden — /dtb:impl-review {slug}}
{⚠ uebersprungen: {N.M Kurzname} ({Grund})}
{⚠ jede weitere ⚠-Zeile dieses Gates}

Phase 1: {Titel} — `{SHA}`
1. ⚠ nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — bitte selbst pruefen
2. {Manual-Kriterium laut Plan}
Phase 2: {Titel} — `{SHA}`
3. {Manual-Kriterium laut Plan}

Commits nach „passt":
a) {Subject} — {n} Dateien · ✔ Pruefung: {kurzgrund}
b) {Subject} — {n} Dateien · Pruefung nach dem Eintrag
↷ {m} fremde Dateien bleiben draussen
Dateilisten und Eintrag in plan.md: oben im Chat
```
- Keine Pruefung, keine ⚠-Zeile und keinen Commit im Fragetext weglassen oder zusammenziehen, auch nicht
  bei langen Listen. Die Dateilisten stehen im Chat, je Phase eine Zeile, nie gekappt (`git show --name-only`)
- Nummern laufen ueber alle Phasen durch, damit „Korrekturen 3" eindeutig ist; in jeder Phase die
  ⚠-Zeilen zuerst. **Jede** Pruefung steht genau einmal da, auch am Halt-Gate schon bestaetigte und
  solche mit `**Vor Phase {M}:**`
- Phase ohne Commit → `— ohne Commit-Diff` statt der SHA, ohne Zeile in der Dateiliste; traegt eine Phase
  nach einer Korrektur mehrere SHAs, stehen alle da
- Gibt es keine einzige Pruefung → das Gate kommt trotzdem, als Uebersicht der Phasen und Commits mit
  `Keine manuellen Pruefungen im Plan.`
- Die Review-Zeilen warnen, sie sperren nicht. Nur aus der Versionierung genommene Dateien (Schritt 4
  Punkt 3) bekommen auch hier ihre ⚠-Zeile
- Faellt hier ein Schluessel in einem schon vorhandenen Commit auf → Rueckweg-Satz aus Schritt 4 Punkt 2

Danach als **Knopf** (`AskUserQuestion`, blockierend): **passt** · **Korrekturen** · **Später**. Gibt es
Block a), sagt die Option „Korrekturen" dazu: `betrifft sie eine Datei aus a), wird a) vorher committet`.

**`passt`** (ein mitgeschickter Satz ist der Beleg, sonst `am Sammel-Gate bestaetigt`; keine
Nachfrage): erst Block a) committen, dann diesen Abschnitt ans Ende von `plan.md` schreiben, einen
vorhandenen `## Abnahme`-Abschnitt ersetzen, zuletzt den Abschluss-Commit:
```markdown
## Abnahme

- Datum: YYYY-MM-DD
- Stand: `{SHA}`
- Beleg: {1 Zeile}
- Geprueft: {n} manuelle Pruefungen, davon {m} nicht ausfuehrbar
- Akzeptiert, nicht gruen: {Kriterium samt Pruefkommando} ({Grund})
```
Die Zeile `Akzeptiert, nicht gruen` je akzeptiertem Kriterium, sonst entfaellt sie. `{n}` zaehlt alle
Nummern am Gate, auch die nummerierten ⚠-Zeilen.
`Stand` ist der letzte Commit **vor** dem Abschluss-Commit (`rev-parse --short HEAD`); gibt es
Block a), steht im Gate dafuer `{SHA von a}`, fuer den Beleg `{dein Satz, sonst „am Sammel-Gate
bestaetigt"}`. Bewusst keine
Checkboxen: `## Progress` bleibt die einzige Statusquelle. Danach je Commit
`✔ Commit {SHA} „{Subject}" — {n} Dateien: {alle Pfade}`, zuletzt:
`✔ Abgenommen am Sammel-Gate — Status „Abgenommen" setzt der naechste /dtb:workflow-checkpoint`.
Den Status selbst schreibt dieser Skill nie.
Scheitert Block a), weder den Abschnitt schreiben noch den Abschluss-Commit machen, genau eine Zeile:
`⚠ Review-Fixes nicht committet: {Grund} — Sammel-Gate bleibt offen: /dtb:implement {slug}`.

**`Korrekturen`** (mit Nummer): umsetzen, dann eigener Commit `fix({slug}): {was} (p{N})` ueber das
Ritual (Punkte 1, 3, 4, 6 bis 9), aber mit engerem Set: nur die Dateien, die diese Korrektur geaendert hat.
`plan.md` und `review.md` bleiben fuer den naechsten Phasen- bzw. den Abschluss-Commit liegen, sonst enthielte
der Fix etwas anderes als das Gate angekuendigt hat. Widerspricht die Korrektur dem Plan, gilt die Vorgabe
des Menschen als Ja: `Abweichung: {Schritt}: {was}` in den Body. Statt der Phasen-Anzeige nur die
`✔ Commit`-Zeile. Beruehrt die Korrektur eine Datei aus Block a), Block a) zuerst committen (er stand schon im
Gate), sonst vermischen sich beide; davor die Zeile
`→ Review-Fixes zuerst committet, die Korrektur betrifft dieselbe Datei: {Pfade}`. Die SHA zusaetzlich an die Progress-Zeilen der betroffenen Phase:
`` — `{SHA alt}`, `{SHA neu}` ``. Dann das Gate von vorn, ab 1.

**`Später`**: nichts schreiben, nichts committen, genau eine Zeile
`⏸ Sammel-Gate offen — weiter: /dtb:implement {slug}`.

**Wann eine Abnahme gilt.** Alle drei muessen zutreffen, sonst ist das Gate offen:
1. **Gesichert:** `## Abnahme` steht in der committeten Fassung (`git -C '{root}' show 'HEAD:{plan.md}'`).
   Ist `plan.md` ignoriert, zaehlt die Datei. `{Stand}` fuer 2. und 3. stammt aus derselben Fassung, nie aus
   einem uncommitteten neuen Abschnitt (nur Punkt 0 oben prueft genau diesen). Scheiterte der Abschluss-Commit →
   genau die Zeile `⚠ Abnahme nicht gesichert: {Grund} — weiter: /dtb:implement {slug}`; der naechste
   Aufruf holt nur diesen Commit nach (oben, 0.)
2. **Stand aufloesbar:** `git -C '{root}' cat-file -e '{Stand}^{commit}'` → Exit 0; ein leerer `{Stand}`
   gilt als nicht aufloesbar (`log` und `diff` meldeten damit faelschlich „nichts geaendert")
3. **Nichts danach geaendert:** kein spaeterer Commit mit Pfaden ausserhalb des Change-Ordners —
   `git -C '{root}' log --first-parent --no-merges --format='%h %s' {Stand}..HEAD -- . ':(exclude){Change-Ordner}'`,
   auf dem Branch `feature/{slug}` zaehlt jeder, sonst nur mit `({slug})` im Subject (dort ohne
   `--first-parent`) — und die Dateien der Phasen-Commits ausserhalb des Change-Ordners sind noch
   inhaltsgleich: `git -C '{root}' diff --quiet {Stand} -- {Dateien}` → Exit 0. Das erfasst committete und
   uncommittete Aenderungen, egal mit welchem Subject oder ueber welchen Merge sie kamen

Trifft 2. oder 3. nicht zu, ist die Abnahme **verfallen**: Gate erneut, oberste ⚠-Zeile im Fragetext
`⚠ Abnahme vom {Datum} verfallen: {Commits oder Dateien}`; ein neues `passt` ersetzt den Abschnitt.

**Mehrere Repos:** Block a) je Git-Root, der Abschluss-Commit nur im Root von `plan.md`. `Stand` traegt
dann je Root eine SHA mit Praefix (`` `repo-name@SHA` ``), die Bedingungen gelten je Root.

---

## Wichtig

- **Durchlauf nur bei Gruen, Abnahme nie ohne den Menschen:** Gruene Phasen laufen ohne Rueckfrage
  durch, jeder Halt-Fall (Ritual Punkt 2) haelt an, und das Sammel-Gate (Schritt 6) entfaellt nie —
  auch nicht bei „mach alles fertig". „Stopp" haelt den Lauf jederzeit an
- **Nur lokal:** Der Aufruf gibt die Phasen-Commits frei, nie einen Push. Pushen koennen
  `/dtb:commit-and-push` und, mit `auto_push: true`, der Checkpoint
- **Kein Beleg, kein Durchlauf:** Fehlen (geteilte) Kriterien → alle als Manual (Alt-Plan-Fallback),
  Halt-Gate je Phase
- **Nicht ausfuehrbar ist nie gruen:** Was nicht laufen konnte, geht mit Grund an den Menschen
  (Sammel-Gate) und steht im Phasen-Commit, bei leerem Diff im Chat (Schritt 3 Punkt 2, Ritual
  Punkte 1, 5, 6, Schritt 6). Verschoben wird nur die Anzeige, `plan.md` bleibt unveraendert
- **Nichts Ungeprueftes, nichts Verstecktes:** Committet wird genau der gepruefte Stand; weicht der
  Commit ab, haelt der Lauf an. Die Phasen-Anzeige nennt jede Datei beim Namen. Wo ein Gate steht,
  wird genau das committet, was es gezeigt hat
- **Nur `## Progress` mutieren** — Plan-Bloecke sind read-only (Abweichungen → Mismatch-Block)
- **Abgrenzung:** Routine-Commits ausserhalb des Phasen-Rituals sind nicht Aufgabe dieses
  Skills (INBOX #21 `dtb:commit-and-push`); der Feature-End-Review ist `/dtb:impl-review`
  (loest das alte code-review ab, INBOX #20 umgesetzt)
- **Kompakt & Deutsch:** Status-Ausgaben knapp halten; alle Texte auf Deutsch

## Verwandte Skills

- `/dtb:plan-review` — prueft den Plan; danach geht es direkt hierher (Vorgaenger in der Kette)
- `/dtb:impl-plan` — erzeugt den Plan mit Automated/Manual-Kriterien
- `/dtb:feature-start` — Einstieg fuer analysierte Bugs und offene Aufgaben (ohne `plan.md`); Features starten direkt hier
- `/dtb:impl-review` — Feature-End-Review: Plan-Drift + Craft + Rules (nach der letzten Phase, vor dem Sammel-Gate)
- `/dtb:workflow-checkpoint` — Session-Ende, Status-Sync, setzt „Abgenommen" aus `## Abnahme`
- `/dtb:lesson` — Lektion festhalten (Prior-Quelle)
