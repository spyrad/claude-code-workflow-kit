---
name: dtb:impl-plan
description: >-
  Use when: "Implementierungsplan", "impl plan", "Umsetzung planen",
  "Phasen planen". Creates a structured implementation plan (features/<slug>/plan.md)
  based on an existing feature specification (features/<slug>/spec.md).
disable-model-invocation: true
argument-hint: "[Feature-Name]"
allowed-tools: Read, Glob, Grep, Write
pipeline:
  stage: planning
  after: [dtb:feature-plan]
  next: [dtb:plan-review]
  consumes: [features/*/spec.md, features/*/discovery.md, project-rules/DERIVED_STATE_RULES.md, project-rules/lessons.md]
  produces: [features/*/plan.md]
---

# Implementierungsplan erstellen

Du bist ein Implementierungsplan-Manager. Deine Aufgabe ist es, basierend auf einer bestehenden Feature-Spec einen detaillierten Implementierungsplan zu erstellen.

## Schritt 0: Config laden

Lies `workflow.config.yaml` im Projekt-Root.

Falls nicht vorhanden: Verwende Fallback-Pfad `dtb-project/project-workflows/`.

## Lektionen als Prior lesen

> **Wartungs-Hinweis (Struktur-Anker):** Dieser Abschnitt wird von `dtb:feature-plan` per Referenz ausgefuehrt
> (Punkt 8a, Struktur-Check per Grep auf die Ueberschrift). Bei Umbenennung oder Umbau dort mitziehen.

Lies `{config.paths.rules}/lessons.md` (Fallback: `dtb-project/project-rules/lessons.md`).

- Fehlt die Datei oder ist sie leer (keine Datenzeile unter der `|---|`-Trennzeile) → diesen Schritt still ueberspringen (kein Abbruch)
- Sonst: filtere Eintraege, deren `Applies-to` `impl-plan` oder `alle` enthaelt
- Wende die passenden `Rule`-Aussagen bei der Planerstellung still an
- Gib **einen** kompakten Hinweis aus: `📚 {N} Lektion(en) beruecksichtigt`
- **Konflikt** (zwei nach dem Filter behaltene Lektionen mit gegensaetzlicher `Rule` — z.B. „immer X" vs. „nie X" zum selben Gegenstand):
  beide zeigen und den Widerspruch melden — nicht selbst aufloesen

## Eligibility-Gate (Fit-Check am Eingang)

Hard-Gate — Konvention: `skills/CLAUDE.md` → „Eligibility-Gates".

1. Ermittle den Slug (aus Argument/Chat; §4 in `{config.paths.rules}/DERIVED_STATE_RULES.md`).
   Ist der Slug unklar, zuerst den Feature-Namen erfragen, DANN pruefen (nicht auf gut Glück raten).
2. Pruefe, ob das **kritische Artefakt** `{config.paths.workflows}/features/{slug}/spec.md`
   existiert (Glob).
3. **Fehlt es → Gate greift.** Gib den Meldeblock aus und arbeite NICHT weiter, bis der Nutzer
   die Escape-Hatch bestaetigt:

```
⛔ impl-plan braucht eine Feature-Spec, die fehlt.
   Geprueft: features/{slug}/spec.md — nicht gefunden.
   → Erstelle sie zuerst: /dtb:feature-plan {Feature-Name}   (erzeugt von feature-plan)

   Fehlalarm? Falls die Spec existiert oder du bewusst ohne fortfahren willst:
   „trotzdem fortfahren" bestaetigen.
```

Bei Bestaetigung: normal fortfahren. Sonst: hier stoppen (kein Plan auf falscher Basis).

## Codebase-Research (Ist-Analyse)

> **Wartungs-Hinweis (Struktur-Anker):** Dieser Abschnitt wird von `dtb:feature-plan` per Referenz ausgefuehrt
> (Punkt 8a, Struktur-Check per Grep auf die Ueberschrift). Bei Umbenennung oder Umbau dort mitziehen.

Laeuft NACH dem Eligibility-Gate und VOR der Planung. Ziel: Plan-Schritte fussen auf realem Code
statt auf Annahmen (Spec→Ist-Abgleich). Laeuft **nur, wenn keine verwertbare Modul-Liste** aus
einer Discovery existiert — sonst wird sie uebernommen.

**1. Ausloese-Kriterium (eine Regel).** Eine Modul-Liste ist **verwertbar**, wenn ALLE gelten: `discovery.md` existiert ∧ Sektion `## Betroffene Module` vorhanden ∧ ≥1 Pfad-Zeile ∧ Stichproben-Verifikation bestanden.
- **Pfad-Zeile** = Zeile der Modul-Tabelle/-Liste direkt unter `## Betroffene Module`, deren erstes Token wie ein repo-relativer Pfad aussieht (Backticks optional; Tabellen- ODER Bullet-Form). **Ausschluss:** eingebettete Unter-Tabellen mit eigenem Label/Kopf (z.B. `**Datenquellen …**`) und punkt-getrennte Namespace-Bezeichner ohne Verzeichnisstruktur (z.B. HANA-Views `schema.paket/VIEW`) sind KEINE Pfad-Zeilen. Nicht am Format scheitern (Zielprojekte formatieren frei).
- **Stichproben-Verifikation** = ersten Pfad je Zeile per Glob pruefen. **≥1 Pfad fehlt → „veraltet" → nicht verwertbar → Scan.**

**2a. Verwertbar → uebernehmen, kein Scan.** Genau eine sichtbare Statuszeile (macht Skip von
vergessenem Schritt unterscheidbar, Muster wie 📚/🔎):
`📂 Ist-Analyse aus discovery.md uebernommen ({N} Module, Pfade verifiziert)`

**2b. Nicht verwertbar → Scan.** Schluesselwoerter aus der Spec → betroffene Module per Glob/Grep (read-only), Ergebnis zur Bestaetigung VOR der Planung zeigen (Tabellenform wie `feature-discover` Schritt 2: `Codebase-Scan: {N} …` + Tabelle `| # | Pfad | Relevanz |` mit Ist-Befund; darunter, nur hier, der Vorschlag mit Veto `→ weiter = Liste uebernehmen · oder Pfade nennen, die fehlen oder wegfallen`); „weiter" uebernimmt, genannte Pfade ergaenzen/streichen (neue per Glob verifizieren), dann planen.
- **0 Treffer → Dialog, nie stumm:** aktive Frage nach den Modulen. Ausgaenge: (1) Nutzer nennt Pfade → per Glob verifizieren → uebernehmen; (2) Neubau → `## Ist-Analyse`-Zeile „keine betroffenen Bestandsmodule (Neubau)".
- **Kappung bei 15:** nur die 15 relevantesten, Rest als Pflichtzeile „+ {M} weitere Treffer nicht gelistet" (nie still). **Priorisierung:** direkter Modul-Treffer (Schluesselwort im Pfad/Dateinamen) vor Streu-Treffer (nur im Inhalt/Doku/Tests). Viele Treffer = zu generisch → schaerfer nachscannen statt abkippen.

**3. Verankern.** Bestaetigte/uebernommene Liste kompakt als `## Ist-Analyse` ins `plan.md` (Tabelle) — pruefbares Material fuer `plan-review`-Grounding (2d).

> **Wartungs-Hinweis (Format-Kopplung):** Das Kriterium parst `## Betroffene Module` aus `discovery.md` (`dtb:feature-discover` Schritt 2). Format-Aenderung dort → Pfad-Zeilen-Erkennung hier mitdenken. Gegen-Hinweis steht in `feature-discover`.

## Aufgabe

1. **Feature-Name / Slug ermitteln:** Aus dem Argument oder Frage den Benutzer
2. **Feature-Spec lesen:** Lies `{config.paths.workflows}/features/{slug}/spec.md`
3. **Codebase-Research:** Ist-Analyse durchfuehren/uebernehmen (Abschnitt oben)
4. **Analysiere** Ziel, Scope, Dependencies und Success Criteria aus der Feature-Spec
5. **Erstelle** den Implementierungsplan nach dem Template
6. **Speichere** in `{config.paths.workflows}/features/{slug}/plan.md`

## Template fuer plan.md

> **Wartungs-Hinweis (Struktur-Anker):** Diese Sektion samt Template wird von
> `dtb:feature-fast` als Struktur-Anker referenziert (Grep auf `## Template fuer plan.md`).
> Bei Umbenennung oder Umbau den Struktur-Check dort mitziehen.
> Ausserdem wird sie von `dtb:feature-plan` per Referenz ausgefuehrt (Punkt 8a, gleicher Grep) —
> dort ebenfalls mitziehen.

Verwende folgende Struktur:

```markdown
# Implementierungsplan: [Feature-Name]

**Erstellt:** [Datum]
**Feature-Spec:** `features/{slug}/spec.md`
**Geschaetzte Dauer:** [Gesamt]
**Status:** Entwurf <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | [Name] | [Zeit] | Geplant |

---

## Ist-Analyse

> Ergebnis der Codebase-Research (Quelle: `discovery.md` oder Scan). Kompakt, keine Prosa. Bei Neubau: eine Zeile „keine betroffenen Bestandsmodule (Neubau)".

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| [Pfad] | [Was liegt dort vor] |

---

## Phase 1: [Name]

### Ziel
[Was soll erreicht werden?]

### Schritte

#### Schritt 1.1: [Name]
- **Zweck:** [Warum?]
- **Dateien:** [Welche Dateien werden geaendert/erstellt?]
- **Input:** [Was wird benoetigt?]
- **Output:** [Was wird erzeugt?]

#### Schritt 1.2: [Name]
...

#### Schritt 1.3: [Name]
...

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

### Deliverables
- [ ] [Output 1]

### Checkpoint-Kriterien

#### Automated
- [ ] [Mechanisch pruefbares Kriterium] — `[Pruefkommando]` → [erwartetes Ergebnis]

#### Manual
- [ ] [Menschliches Urteil, wird gebuendelt am Sammel-Gate nach der letzten Phase bestaetigt — Unterueberschrift weglassen, wenn nichts manuell zu pruefen ist]
- [ ] **Vor Phase {M}:** [nur wenn Phase M darauf aufbaut — `dtb:implement` haelt vor Phase M an]

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| [Thema] | [A, B] | [Offen/A/B] | [Warum?] |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [ ] 1.1 [Kurzname]
- [ ] 1.2 [Kurzname]
- [ ] 1.3 [Kurzname]
- [ ] 2.1 [Kurzname]

---

## Umsetzung

Umsetzung mit `/dtb:implement [Feature-Name]` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/{slug}/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`
```

---

## Wichtig - Anweisungen fuer die Ausfuehrung

> **Wartungs-Hinweis (Struktur-Anker):** Dieser Abschnitt wird von `dtb:feature-plan` per Referenz ausgefuehrt
> (Punkt 8a — alles ausser Slug-Ermittlung und eigener Bestaetigung; Struktur-Check per Grep auf
> die Ueberschrift). Bei Umbenennung oder Umbau dort mitziehen.

### Beim Ausfuehren des Commands:

1. **Feature-Name / Slug ermitteln:**
   - Frage den Benutzer nach dem Feature-Namen falls nicht klar
   - Leite den **kebab-case-Slug** ab (Regeln: `{config.paths.rules}/DERIVED_STATE_RULES.md` §4; z.B. "Chat History" → `features/chat-history/`)

2. **Feature-Spec lesen:**
   - Lies `{config.paths.workflows}/features/{slug}/spec.md`
   - Der Fehlt-Fall ist bereits durch das **Eligibility-Gate** (oben, nach „Lektionen als Prior lesen")
     abgedeckt — harte Weigerung + Redirect `feature-plan` + Escape-Hatch. Hier keine zweite,
     weichere Fehlermeldung: greift das Gate, wird dieser Schritt nie ohne Spec erreicht.

3. **Codebase-Research (Ist-Analyse) durchfuehren/uebernehmen:**
   - Fuehre den Abschnitt „## Codebase-Research (Ist-Analyse)" (oben, nach dem Eligibility-Gate) aus:
     verwertbare Modul-Liste aus `discovery.md` uebernehmen (Statuszeile 📂) ODER frischen Scan mit
     Bestaetigung fahren. Das Ergebnis fuellt spaeter die `## Ist-Analyse`-Sektion des Plans.

4. **Prüfe ob `features/{slug}/plan.md` bereits existiert:**
   - Falls JA: Frage "Implementierungsplan existiert bereits. Soll ich ueberschreiben oder aktualisieren?"
   - Falls NEIN: Erstelle neue Datei (Ordner existiert bereits durch die Spec)

5. **Analysiere die Feature-Spec:**
   - Identifiziere Ziel und Scope
   - Leite sinnvolle Phasen ab (Reihenfolge, Abhaengigkeiten) — gestuetzt auf die Ist-Analyse aus Schritt 3
   - Beruecksichtige Risiken und Dependencies aus der Feature-Spec

6. **Fuelle das Template:**
   - Nutze konkrete Informationen aus der Feature-Spec und dem Chat-Verlauf
   - Bei fehlenden Infos: Nutze Platzhalter `[TODO: ...]`
   - Jede Phase braucht ein klares Ziel, Schritte mit Dateibezug, und Checkpoint-Kriterien
   - **Checkpoint-Kriterien (Automated/Manual, Pflicht):** Jede Phase braucht MINDESTENS ein
     `#### Automated`-Kriterium — mechanisch pruefbar (Kommando, Grep, Datei-Existenz), keine
     Prosa-Kriterien („Code ist sauber" ist keins). Jedes Automated-Kriterium nennt sein
     Pruefkommando und das erwartete Ergebnis; das Werkzeug muss im Projekt verfuegbar sein,
     sonst ein anderes Kommando waehlen. `#### Manual` nur fuer echte menschliche Urteile
     (UX-Eindruck, fachliche Abnahme) und fuer Pruefungen, zu denen sich kein Kommando angeben
     laesst; gibt es keine, die Unterueberschrift weglassen. Der Mensch bestaetigt sie **einmal am Ende**
     (Sammel-Gate in `dtb:implement`), am fertigen Feature — so formulieren, dass sie dann noch pruefbar
     sind. Muesste eine spaetere Phase M bei einem Nein neu gebaut werden, das Kriterium mit
     `**Vor Phase {M}:**` beginnen ({M} = Nummer dieser Phase); sparsam, jede Marke haelt den Lauf an. Alt-Plaene ohne Pruefkommando
     bleiben gueltig.
     Nur gruene Automated-Kriterien lassen eine Phase ohne Rueckfrage durchlaufen; sie speisen die
     Flip-Bedingung (§2) und das Phasen-Ende-Ritual in `dtb:implement`
   - Technische Entscheidungen: Optionen auflisten, Entscheidung kann "Offen" sein
   - **3x3-Blockung:** Nummeriere Schritte fortlaufend pro Phase (1.1, 1.2, 1.3, 1.4 ...) und setze nach jedem 3. Schritt einen `> 3x3-Block`-Hinweis. Jeder Schritt soll ein konkretes, testbares Ergebnis liefern.
   - **Kopf-Statusfeld:** Immer mit `Entwurf` anlegen (die `**Status:**`-Zeile gehoert in die
     ersten 10 Zeilen — das ist ihr Definitionsfenster). Es ist ein **Review-Nachweis**, kein
     Umsetzungsstand, und wird ab hier ausschliesslich von `dtb:plan-review` gepflegt; die
     frueheren Zusatzwerte (Umsetzungs- und Abschluss-Stufe) sind abgeschafft — den
     Umsetzungsstand liefert allein `## Progress`.
     Kanon inkl. Wertematrix: `{config.paths.rules}/DERIVED_STATE_RULES.md` §7
   - **Progress-Sektion (Pflicht):** Erzeuge fuer JEDEN Schritt N.M genau eine Checkbox-Zeile `- [ ] N.M Kurzname` in `## Progress`. Format gemaess `project-rules/DERIVED_STATE_RULES.md`: 1 Zeile pro Schritt, keine Prosa; der SHA-Beleg kommt erst beim Phasen-Ende-Commit dazu (§2 Regel 4, Ritual in `dtb:implement`). Diese Sektion ist die Single Source of Truth fuer den Umsetzungsstand — es gibt KEIN separates Status-Artefakt (IMPL_STATUS_*.md ist abgeschafft).
   - **`## Ist-Analyse` fuellen:** Uebertrage die bestaetigte/uebernommene Modul-Liste aus Schritt 3 kompakt in die Sektion (Tabelle Pfad/Ist-Befund; bei Neubau die eine „keine betroffenen Bestandsmodule (Neubau)"-Zeile). Das ist Zusatz-Info, KEINE Status-Quelle (DERIVED_STATE_RULES.md bleibt unberuehrt).
   - **Max. 500 Zeilen** — laengere Plaene verschlechtern die AI-Verarbeitung. Bei sehr grossen Features: in mehrere Phasen-Dateien aufteilen oder Details in Schritten knapp halten.

7. **Speichere die Datei**

8. **Bestaetige:**
   ```
   Implementierungsplan gespeichert: {config.paths.workflows}/features/{slug}/plan.md

   Naechste Schritte:
   1. Plan reviewen: /dtb:plan-review [Feature-Name]
   2. Umsetzen: /dtb:implement [Feature-Name]
   ```

## Lektion-Kandidat erkennen (Vorschlager)

> **Wartungs-Hinweis (Struktur-Anker):** Dieser Abschnitt wird von `dtb:feature-plan` per Referenz ausgefuehrt
> (Punkt 8a, Struktur-Check per Grep auf die Ueberschrift). Bei Umbenennung oder Umbau dort mitziehen.

Wenn dir waehrend der Planung eine nicht-offensichtliche, wiederverwendbare Erkenntnis auffaellt
(Trigger-Frage: „Wuerde ich denselben Fehler nochmal machen, wenn das nur im Session-Log stuende?"),
merke sie vor — **keine Rueckfrage, kein Auto-Write in `lessons.md`**:
1. **Im Artefakt ablegen** (dauerhaft, ueberlebt Kompression, Session-Ende und Worktree): am Ende
   von `features/{slug}/plan.md` unter `## Lektion-Kandidaten` (Sektion anlegen, falls sie fehlt)
   eine Zeile `- „{knappe Regel}" (vorgemerkt YYYY-MM-DD)` — **ohne Checkbox**, status-neutral
   (zaehlt fuer keine Ableitung, `## Progress` bleibt allein massgeblich).
2. **Genau eine Zeile im Chat:**
```
💡 Lektion-Kandidat vorgemerkt: „{knappe Regel}" → wird beim Checkpoint erfasst
```
Erfasst wird beim naechsten `/dtb:workflow-checkpoint` im Haupt-Checkout: die Verlustpruefung
(`dtb:no-loss-check`) liest `## Lektion-Kandidaten` als Quelle, der Checkpoint erfasst ohne
Rueckfrage und zeigt die Regel in seiner Bestaetigung (Korrektur: `/dtb:lesson-curate`). Danach
steht die Regel in `lessons.md` und der Kandidat gilt als erfasst. Wer einen
Kandidaten endgueltig verwerfen will, loescht seine Zeile im Artefakt — sonst erscheint er in der
naechsten Session erneut. Sofort erfassen bleibt jederzeit moeglich: `/dtb:lesson "{knappe Regel}"`.
(Form-Kanon fuer Autoren: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", Zeilen Z16/C.)

## Verwandte Commands

- `/dtb:feature-plan` — Feature-Spec erstellen (standardmaessig samt `plan.md` — fuehrt diesen Skill per Referenz aus)
- `/dtb:plan-review` — Plan reviewen lassen
- `/dtb:implement` — Plan umsetzen (nach dem Review der einzige Einstieg in die Umsetzung)
- `/dtb:lesson` — Lektion festhalten (Prior-Quelle)
