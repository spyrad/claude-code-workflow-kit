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
   uebergeben → erster offener Schritt innerhalb dieser Phase; sind dort alle Schritte geflippt,
   aber SHA-los mit vorhandenem Diff (abgebrochenes Ritual) → direkt ins Phasen-Ende-Ritual.
   Alle Checkboxen abgehakt → melden („Fertig zum Testen — nichts umzusetzen") und auf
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
   Merkliste der Phase hinzufuegen (`plan.md` gehoert immer dazu). Das Set ist die Basis
   des expliziten Stagings im Ritual — nie aus `git status` heuristisch stagen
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

1. **Automated-Kriterien pruefen:** Jedes `#### Automated`-Kriterium der Phase tatsaechlich
   ausfuehren (Kommando, Grep, Datei-Check) und das Ergebnis zeigen, eingestuft nach Schritt 3
   Punkt 2. Rot → fixen, dann erneut pruefen — NICHT weiter zu 2. Mid-phase als
   nicht ausfuehrbar gemeldete Kriterien hier erneut versuchen; bleiben sie es, wandern sie mit
   Grund in Punkt 2 und werden nie als gruen gelistet. (Alt-Plan-Fallback aus Schritt 2: alle
   Kriterien sind Manual → dieser Punkt entfaellt, alles wandert in Punkt 2)
2. **Manuelles Bestaetigungs-Gate:** Die `#### Manual`-Kriterien der Phase auflisten und auf
   explizite Bestaetigung des Nutzers warten. Genau EINE Bestaetigung pro Phase (schlank —
   nicht pro Schritt, keine Buendelung ueber Phasen). Ohne Bestaetigung kein Commit:
   ```
   Phase {N} umgesetzt — {G} von {A} Automated-Kriterien gruen:
   - {gruenes Kriterium: Ergebnis}

   Manuelle Pruefungen:
   - [ ] ⚠ nicht ausfuehrbar: {Automated-Kriterium samt Pruefkommando} ({Grund}) — bitte selbst pruefen
   - [ ] {Manual-Kriterium laut Plan}
   ```
   Die ⚠-Zeilen stehen oben und nur, wenn es solche Kriterien gibt (ohne Manual-Kriterien im
   Plan besteht die Liste nur aus ihnen); die Verschiebung ist reine Anzeige, `plan.md` bleibt
   unveraendert. Bei A = 0 (Alt-Plan) lautet die Kopfzeile
   `Phase {N} umgesetzt — keine Automated-Kriterien, alles manuell:`. Der Knopf deckt die
   ⚠-Zeilen mit ab — keine eigene Rueckfrage.
   Danach als **Knopf** (`AskUserQuestion`, blockierend — eine Freitext-Bestaetigung ohne
   Default wurde real uebersehen und liess den Lauf still versanden):
   **passt — Phasen-Commit** · **passt — Commit, dann Stopp** (Ritual vollstaendig, danach
   Punkt 11 als Stopp: Wiedereinstiegs-Kommando ausgeben, `/dtb:impl-review {slug}` als
   Alternative nennen) · **Korrekturen** (Nutzer beschreibt sie; umsetzen, Automated-
   Kriterien erneut pruefen, Gate erneut stellen). Die Entscheidung bleibt beim Menschen —
   der Knopf ersetzt nur die Form, nie das Urteil
3. **Staging-Set berechnen:** Touched-Set der Phase (Schritt 3, Punkt 5) ∪ `{plan.md}`.
   Dann `git status --short`: dirty paths AUSSERHALB des Sets → die fremden Pfade auflisten
   und als **Knopf** (`AskUserQuestion`, erste Option = Vorschlag) fragen:
   **Nur geplantes Set stagen (Vorschlag)** · **Alles stagen** (Nutzer verantwortet den
   breiteren Scope) · **Abbrechen** (siehe „Abbrechen im Ritual" unten). Nie still
   mitbuendeln. Keine fremden Pfade → keine Frage
4. **Explizit stagen:** `git add` mit den Pfaden des gewaehlten Sets — NIE `git add -A`
   oder `git add .`
5. **Leerer Diff?** `git diff --cached --quiet` → Exit 0 heisst: nichts zu committen
   (reine Doku-/Verifikations-Phase). Melden: `Phase {N} ohne Commit-Diff — Zeilen bleiben
   SHA-los (§2 Regel 4)`, Ritual bei Punkt 9 fortsetzen. Gab es ⚠-Zeilen in Punkt 2, sie hier
   im Chat ausgeben, je Kriterium
   `Nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — nicht automatisch geprueft, vom Menschen akzeptiert → ins Session-Log via /dtb:workflow-checkpoint`
6. **Commit-Message vorschlagen:** Repo-Stil aus `git log --oneline -5` ableiten; Default
   Conventional Commits: `<type>({slug}): <Phasen-Titel> (p{N})` mit kurzem Body
   (beruehrte Dateien, Kernaenderung).
   - **Pflichtzeile bei ⚠-Zeilen in Punkt 2**, je Kriterium eine im Body — auch nach
     „Message aendern" wieder anhaengen, falls sie fehlt:
     `Nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — nicht automatisch geprueft, vom Menschen akzeptiert`

   Message vollstaendig im Chat zeigen, dann als **Knopf**
   (`AskUserQuestion`): **Commit mit dieser Message (Vorschlag)** · **Message aendern**
   (Nutzer nennt Subject/Body → geaenderte Message vollstaendig zeigen und den Knopf erneut
   stellen — nie ungesehen committen) · **Abbrechen** (siehe unten)

   **Abbrechen im Ritual (Punkt 3 oder 6):** Stopp ohne Commit. Gestagter Index bleibt
   unveraendert (kein Reset), geflippte Zeilen bleiben SHA-los. Genau eine Zeile ausgeben:
   `⚠ Phase {N} ohne Phasen-Commit — Wiedereinstieg: /dtb:implement {slug} phase {N}`.
   Beim Wiedereinstieg mit `phase {N}` gilt: alle Schritte der Phase geflippt, keine SHA,
   aber Diff/Index vorhanden → direkt ins Ritual (ab Punkt 1), nicht in Phase {N+1}
7. **Committen — Sicherheitsregeln hart:** NIE `--force`, `--no-verify`, `--amend` oder
   Signing-Bypass. Schlaegt ein Hook fehl → Ursache fixen und NEUEN Commit erstellen.
   Shell-agnostisch: mehrzeilige Message per Bash-heredoc (`git commit -m "$(cat <<'EOF' …"`);
   in reinen PowerShell-Kontexten stattdessen Here-String (`git commit -m @'…'@`,
   schliessendes `'@` auf Spalte 0). Dieselben harten Regeln sind in
   `dtb:commit-and-push` Schritt 5 dupliziert (kein Import-Mechanismus) — bei Aenderung
   hier dort mitziehen (Kopplungs-Hinweis steht dort).
   Die Git-Sperren im Settings-Seed setzen dieselben Verbote in Claude Code durch, soweit das
   Projekt sie traegt — sie ersetzen diese Regeln nicht. Trifft die Sperre den Befehl selbst:
   nie umformulieren (`git -c`, `sh -c`, Skript), sondern dem Menschen melden. Trifft sie nur die
   Commit-Nachricht: Nachricht im selben Bash-Aufruf in eine `mktemp`-Datei schreiben (ausserhalb
   des Repos, nie unter `.git/`) und `git commit -F` nutzen (bei Multi-Repo mit `-C {repo.path}`).
8. **Kurz-SHA lesen:** `git rev-parse --short HEAD`
9. **SHA-Rueckschreibung:** In JEDE waehrend der Phase geflippte Progress-Zeile die SHA
   nachtragen: `- [x] N.M Kurzname` → `` - [x] N.M Kurzname — `SHA` ``.
   Zeilen, die schon eine SHA tragen, ueberspringen (Resume-Sicherheit, kein Doppel-Suffix).
   Multi-Repo: Praefix-Format nach §2 Regel 5 (`` `repo-name@SHA` ``).
   Bei leerem Diff (Punkt 5): Rueckschreibung entfaellt, Zeilen bleiben SHA-los.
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
- Automated-Kriterien und Commits laufen im Repo des jeweiligen Schritts
  (`git -C {repo.path} …`); das Ritual laeuft pro beteiligtem Repo (je ein Commit),
  die SHA-Zuordnung folgt §2 Regel 5 (Repo-Praefix)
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
