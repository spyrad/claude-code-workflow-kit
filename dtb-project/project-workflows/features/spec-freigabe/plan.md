# Implementierungsplan: Spec-Freigabe am Ende der Discovery

**Erstellt:** 2026-12-27
**Feature-Spec:** `features/spec-freigabe/spec.md`
**Geschaetzte Dauer:** 1,5–2 Sessions (dazu sechs kurze Probelauf-Starts)
**Status:** Reviewed (plan-review 2026-12-27: REVISE → 6 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Skills: Freigabe und Durchlauf, mit Probelauf | 1 Session | Geplant |
| Phase 2 | Kanon und Übersichten | halbe bis 1 Session | Geplant |

---

## Ist-Analyse

> Quelle: `discovery.md` (Pfade per Grep verifiziert, 2026-12-27, Stand `bee5701`).

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| skills/dtb-feature-discover/SKILL.md | Schritte 0–8; Schritt 6 = Vorlage (Anker für `feature-fast`), Schritt 7 = Inbox mit Teil-Guard, Schritt 8 = nur Verweis auf `/dtb:feature-plan`. `allowed-tools` ohne `AskUserQuestion`. Erfolgskriterien werden nicht erhoben |
| skills/dtb-feature-plan/SKILL.md | Punkt 1 übernimmt die Discovery, Punkt 2 zeigt trotzdem die Ideen-Auswahl; Punkt 8a führt `impl-plan` per Referenz aus (Struktur-Check, zwei Fehlerpfade, Ausgänge „Durchlauf"/„nur Spec"); Teil-Guard in Punkt 9 |
| skills/dtb-plan-review/SKILL.md | `after: [dtb:impl-plan, dtb:feature-fast, dtb:feature-plan]` |
| skills/CLAUDE.md | Zuordnung endet mit Zeile J, F-Tabelle mit F59, Summen „Code 20 · Modell 6 · Mensch 33"; F12 nennt die Übernahme der Idee-Referenz als Bedingung |
| CLAUDE.md | 15 288 B, Grenze 15 360 B; Lebenszyklus-Punkt „Work" nennt nur `feature-plan` als Weg zum Plan |
| README.md | Zeile 75: `/dtb:feature-discover` endet „before spec writing" |

---

## Phase 1: Skills

### Ziel
Die Discovery fragt am Ende einmal nach der Freigabe und führt nach dem Ja `feature-plan` per Referenz aus; ein Probelauf belegt das Verhalten.

### Schritte

#### Schritt 1.1: Discovery-Vorlage und Frontmatter
- **Zweck:** Freigabe und Erfolgskriterien dauerhaft ablegen; Werkzeuge und Kanten stimmen mit dem neuen Verhalten überein.
- **Dateien:** `skills/dtb-feature-discover/SKILL.md`
- **Input:** Schritt 6 (Vorlage), Frontmatter
- **Output:**
  - Vorlage: Kopfzeile `**Spec-Freigabe:** [offen | YYYY-MM-DD]` und Abschnitt `### Erfolgskriterien` nach `### Integrationspunkte`. Hinweis an der Vorlage: abgeleitete Kriterien tragen „(Vorschlag)"; beide Angaben sind status-neutral; im Fast-Track gilt das Datum der Sammelvorlage.
  - `allowed-tools` plus `AskUserQuestion`
  - `next` plus `dtb:plan-review`; `produces` plus `features/*/spec.md`, `features/*/plan.md`, `BACKLOG.md`; `consumes` plus `project-rules/lessons.md`, `project-rules/DERIVED_STATE_RULES.md`
  - `description` nennt die Freigabe und den Durchlauf
  - Die Überschrift `## Schritt 6: discovery.md speichern` bleibt unverändert

#### Schritt 1.2: Schritte „Spec-Freigabe", „Durchlauf" und „Abschluss"
- **Zweck:** Tor 1 und die Ausführung per Referenz.
- **Dateien:** `skills/dtb-feature-discover/SKILL.md`
- **Input:** `feature-plan` Punkt 8a als Muster, `implement` Ritual Punkt 11 für den Stopp bei verdichtetem Verlauf
- **Output:** Der heutige Schritt 8 wird ersetzt durch:
  - **`## Schritt 8: Spec-Freigabe`**
    - Kurzfassung im Chat: Umfang, Nicht-Umfang, Erfolgskriterien, offene Punkte (nummeriert oder „keine"), danach `AskUserQuestion`. Die Frage nennt Feature-Namen und Anzahl der offenen Punkte, denn der Mensch sieht eventuell nur den Dialog.
    - Ohne offene Punkte: `Ja — Spec und Plan erstellen (Vorschlag)` / `Ja — hier stoppen` / `Korrekturen`
    - Mit offenen Punkten (jeder Eintrag in `## Offene Punkte`, mit und ohne `[Fach]`; erledigte `[x]` zählen nicht): `Erst klären (Vorschlag)` / `Ja — trotzdem Spec und Plan erstellen` / `Korrekturen`. `Ja — hier stoppen` fehlt hier bewusst: Es würde das Freigabe-Datum ohne das ausdrückliche „trotzdem" setzen; wer aufhören will, wählt „Erst klären"
    - Wiedereinstieg (Ergänzung der Wiederaufnahme in Schritt 3): Marker `done`, `**Spec-Freigabe:** offen` und keine `spec.md` → direkt zu Schritt 8, ohne erneute Fragerunden. Discoveries ohne Freigabe-Zeile (Altbestand) verhalten sich wie bisher
    - Ausgänge: Ja (alle Formen) → Datum in `**Spec-Freigabe:**` schreiben, Marken „(Vorschlag)" entfernen. Korrekturen → `discovery.md` ändern, nur das Geänderte zeigen, erneut fragen. Erst klären → Freigabe bleibt `offen`; beantwortet der Mensch Punkte sofort, Antworten in `discovery.md` eintragen, geklärte Punkte entfernen und erneut fragen; sonst stoppen (Schritt 10). Jede andere oder unklare Antwort → keine Freigabe.
  - **`## Schritt 9: Durchlauf (feature-plan per Referenz)`** nur nach „Ja — Spec und Plan erstellen" bzw. „Ja — trotzdem":
    - Verlauf erkennbar verdichtet → nicht starten, Zeile `→ Freigabe gespeichert (Kontext verdichtet) — weiter in neuer Session: /dtb:feature-plan {slug}`, darunter die Wechsel-Zeile wie in `implement`
    - Struktur-Check vor der ersten Nutzung: installierte Kopie, sonst Projekt-Root; Anker `^## Template fuer spec\.md`, `^## Wichtig - Anweisungen fuer die Ausfuehrung`, `^## Technical-Leak-Lint` und `Spec-Freigabe:` (die Übernahme-Regel aus 1.3; fehlt sie, wäre die Freigabe wirkungslos); Zeile `🧩 Struktur-Check feature-plan: 4/4 Anker gefunden`; zwei getrennte Fehlerpfade wie in 8a, beide enden mit gültiger Discovery und `/dtb:feature-plan {slug}` als nächstem Schritt
    - Ausführen: alle Punkte von `## Wichtig - Anweisungen fuer die Ausfuehrung` **der feature-plan-Datei**, per Name, außer **Feature-Name / Slug ermitteln**. Der Struktur-Check für `impl-plan` (dort Punkt 8a) läuft dabei unverändert mit. Festhalten: Schritt- und Punktnummern im geladenen Text meinen immer `feature-plan`, nie die Schritte 9 und 10 der Discovery
    - Stopp bei neuer Lücke: Steht nach dem Speichern der Spec in ihrem `## Offene Punkte` ein Eintrag, der nicht wortgleich in `## Offene Punkte` von `discovery.md` steht („— keine —" und erledigte `[x]` zählen nicht) → Punkt 8a wie bei `nur-spec` überspringen, Zeile `⚠ {N} neue offene Punkte in der Spec — Plan nicht erstellt`, die Punkte nennen
  - **`## Schritt 10: Abschluss`**: nach einem Durchlauf nur die Bestätigung von `feature-plan` (genau eine Abschlussmeldung); sonst `Discovery abgeschlossen: …` mit Freigabe-Stand und nächstem Schritt: Freigabe mit Datum → `/dtb:feature-plan {slug}`; Freigabe `offen` → zuerst `/dtb:feature-discover {N}` (zurück zur Freigabe), danach `/dtb:feature-plan {slug}` mit dem Zusatz „(gilt als Zustimmung)"

#### Schritt 1.3: feature-plan und plan-review anpassen
- **Zweck:** Freigabe und Idee-Nummer wirken in beiden Wegen; Kopplung ist an beiden Enden sichtbar.
- **Dateien:** `skills/dtb-feature-plan/SKILL.md`, `skills/dtb-plan-review/SKILL.md`
- **Input:** Ausgänge aus 1.2
- **Output:**
  - Punkt 1: Trägt `discovery.md` ein Datum in `**Spec-Freigabe:**`, werden Umfang, Nicht-Umfang und Erfolgskriterien inhaltlich unverändert übernommen, die Einträge aus `## Offene Punkte` wörtlich samt Tag und Checkbox (sonst hielte der Stopp in Schritt 9 der Discovery einen umformulierten Punkt für neu); Zusätze kommen als Frage unter `## Offene Punkte`. Ausnahme: Priorität und Risiko-Einstufung (Wahrscheinlichkeit, Impact) erhebt die Discovery nicht — sie stehen als Wert mit Marke „(Vorschlag)" in der Spec, nie als offener Punkt. Vorrang vor dem Technical-Leak-Lint (Punkt 7): Trifft er einen freigegebenen Punkt, bleibt der Wortlaut stehen und bekommt den Marker `<!-- Lint-Override: freigegeben {Datum} -->`; der Lint-Abschnitt selbst bleibt unverändert. Fehlt die Zeile oder steht dort `offen`, gilt das bisherige Verhalten ohne Sperre.
  - Punkt 2: Enthält `discovery.md` `**Idee-Referenz:** Inbox #{N}`, entfällt die Auswahl; Anzeige-Zeile `→ Idee #{N} aus discovery.md uebernommen`. Ohne diese Zeile bleibt die Auswahl.
  - Je ein Wartungs-Hinweis an den vier Ankern (drei Abschnitte, Übernahme-Regel in Punkt 1): „von `dtb:feature-discover` per Referenz ausgefuehrt (Schritt 9)" (Phrase auf einer Zeile)
  - `plan-review`: `after` plus `dtb:feature-discover`
  - Teil-Guard (Punkt 9): „Schritt 9 UND 10 NICHT ausfuehren" wird zu „Punkt 9 und Punkt 10 dieses Skills (Inbox, Backlog) NICHT ausfuehren" — sonst lässt der Durchlauf im Worktree eventuell die gleich nummerierten Schritte der Discovery aus
  - Punktnummern 1–11 und `8a` bleiben

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Probelauf gegen die Repo-Fassung
- **Zweck:** Verhalten belegen, nicht nur Text prüfen.
- **Dateien:** `features/spec-freigabe/probelauf.md` (neu, Abschnitte `## Probelauf` und `## Nicht geprüft`), Wegwerf-Ordner `features/zz-test-freigabe-*` (danach entfernt)
- **Input:** vorbereitete `discovery.md` je Fall, Einstieg bei Schritt 8; gelesen wird `skills/dtb-feature-discover/SKILL.md` aus diesem Worktree, für `feature-plan` ebenfalls die Repo-Fassung. Der Mensch drückt die Knöpfe, je Nachricht ein Handgriff
- **Ablauf:** Jeder Start in einer frischen Session (sechs: A, B, B-Fortsetzung, C, C-Fortsetzung, D), nie in der Umsetzungs-Session: sie kennt die erwarteten Ergebnisse, und ein verdichteter Verlauf löst den Stopp in Schritt 9 aus. Kein Slash-Befehl, der lädt die alte installierte Kopie (Lektion 133). Wörtlicher Satz je Start:
  - A, B, C, D: „Lies {worktree}/skills/dtb-feature-discover/SKILL.md vollständig und führe ihn ab Schritt 8 für `{slug}` aus. Referenzierte Skills liest du ebenfalls aus {worktree}/skills/, nicht aus ~/.claude/."
  - B-Fortsetzung: derselbe Satz mit „ab der Wiederaufnahme in Schritt 3" statt „ab Schritt 8"
  - C-Fortsetzung: „Lies {worktree}/skills/dtb-feature-plan/SKILL.md vollständig und führe ihn für `{slug}` aus. Referenzierte Skills …" (Rest wie oben)
- **Output:** Protokoll je Fall mit Antwort, entstandenen Dateien und ausgegebenen Zeilen:
  - **A** ohne offene Punkte, mit `**Idee-Referenz:** Inbox #{N}`, ohne Angabe zu Priorität und Risiken; „Ja — Spec und Plan erstellen" → `spec.md` und `plan.md`, eine Abschlussmeldung, keine Ideen-Auswahl; Priorität und Risiko-Einstufung stehen als „(Vorschlag)" in der Spec und stoppen nicht; Umfang, Nicht-Umfang und Erfolgskriterien Punkt für Punkt mit der Discovery verglichen, Ergebnis je Punkt im Protokoll
  - **B** mit offener `[Fach]`-Frage, „Erst klären" → keine `spec.md`, Freigabe `offen`. Fortsetzung mit derselben Discovery, Einstieg bei der Wiederaufnahme in Schritt 3 statt bei Schritt 8: springt ohne Fragerunden zur Freigabe; „Ja — trotzdem" → `spec.md` und `plan.md`, der offene Punkt steht wörtlich in der Spec, keine ⚠-Zeile
  - **C** ohne offene Punkte, mit `**Idee-Referenz:** Inbox #{N}`; „Ja — hier stoppen", danach `feature-plan` einzeln → Freigabe mit Datum, keine Ideen-Auswahl
  - **D** Discovery mit einer Lücke, die erst die Spec aufdeckt; die Lücke steht vor dem Lauf konkret im Protokoll → `spec.md` ohne `plan.md`, ⚠-Zeile. Bleibt der Stopp aus, lautet das Ergebnis „nicht belegt", nie „bestanden"
  - Abschnitt `## Nicht geprüft`: Fehlerpfade des Struktur-Checks, Stopp bei verdichtetem Verlauf, Antwort „Korrekturen" (bleiben offen); Lauf über die installierten Skills, Inbox- und Backlog-Einträge im Haupt-Checkout (beide beim ersten echten Lauf nach Merge und `kit-sync` prüfen, in den Hand-off)
  - Wird der Skilltext nach dem Probelauf geändert (auch noch in Phase 2), den betroffenen Fall wiederholen und alle Automated-Kriterien der Phase 1 erneut ausführen

> **3x3-Block:** Nach Schritt 1.4 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] `feature-discover` mit Freigabe, Durchlauf und Abschluss
- [ ] `feature-plan` übernimmt Freigabe und Idee-Nummer
- [ ] Gegenkante in `plan-review`
- [ ] `probelauf.md` mit vier Fällen und Abschnitt „Nicht geprüft"

### Checkpoint-Kriterien

#### Automated
- [ ] Skill-Lint grün — `python scripts/lint-skills.py` → Schlusszeile mit `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Neue Schritte vorhanden — `grep -cE "^## Schritt (8: Spec-Freigabe|9: Durchlauf|10: Abschluss)" skills/dtb-feature-discover/SKILL.md` → `3`
- [ ] Vorlage ergänzt — `grep -cE "^(\*\*Spec-Freigabe:\*\* |### Erfolgskriterien$)" skills/dtb-feature-discover/SKILL.md` → `2`
- [ ] Knopf erlaubt — `grep -cE "^allowed-tools: .*AskUserQuestion" skills/dtb-feature-discover/SKILL.md` → `1`
- [ ] Anker für `feature-fast` unverändert — `grep -c "^## Schritt 6: discovery.md speichern" skills/dtb-feature-discover/SKILL.md; grep -c "^## Template fuer spec.md" skills/dtb-feature-plan/SKILL.md; grep -c "^## Template fuer plan.md" skills/dtb-impl-plan/SKILL.md` → je `1`
- [ ] Gegen-Hinweise an den vier Ankern — `grep -c "von .dtb:feature-discover. per Referenz ausgefuehrt" skills/dtb-feature-plan/SKILL.md` → `4`
- [ ] Übernahme-Regel als Anker auffindbar — `grep -cF 'Spec-Freigabe:' skills/dtb-feature-plan/SKILL.md` → mindestens `1`
- [ ] Idee-Übernahme als Anzeige-Zeile — `grep -cF 'aus discovery.md uebernommen' skills/dtb-feature-plan/SKILL.md` → mindestens `1`
- [ ] Weg ohne `discovery.md` unverändert — `grep -c "Falls nicht vorhanden: Ueberspringe diesen Schritt ohne Hinweis" skills/dtb-feature-plan/SKILL.md; grep -c "Offene Ideen in der Inbox:" skills/dtb-feature-plan/SKILL.md` → je `1`
- [ ] Punktnummern stabil — `grep -cE "^(8a|9|10|11)\. \*\*" skills/dtb-feature-plan/SKILL.md` → `4`
- [ ] Teil-Guard eindeutig — `grep -cF 'Punkt 9 und Punkt 10 dieses Skills (Inbox, Backlog)' skills/dtb-feature-plan/SKILL.md` → `1` (Phrase auf einer Zeile)
- [ ] `impl-plan` und `feature-fast` unberührt — `git diff --name-only $(git merge-base master HEAD) -- skills/dtb-impl-plan skills/dtb-feature-fast` → leer
- [ ] Protokoll vollständig — `grep -cE "^(## Probelauf|## Nicht gepr|### Fall [A-D])" dtb-project/project-workflows/features/spec-freigabe/probelauf.md` → `6`
- [ ] Wegwerf-Ordner entfernt — `ls dtb-project/project-workflows/features | grep -c "^zz-test-freigabe"` → `0`

#### Manual
- [ ] Die Kurzfassung in Fall A reicht dir, um ohne Blick in die Datei Ja oder Nein zu sagen

---

## Phase 2: Kanon und Übersichten

### Ziel
Autoren-Regeln und Übersichten beschreiben das erprobte Verhalten.

### Schritte

#### Schritt 2.1: Kanon in `skills/CLAUDE.md`
- **Zweck:** Autoren- und Pflege-Pflicht aus „Drei Klassen je Frage-Stelle".
- **Dateien:** `skills/CLAUDE.md` (nur die genannten Zeilen, wegen #242)
- **Input:** Zeile J, F12, F59, Summenzeile
- **Output:**
  - Zuordnung: neue Zeile K für `feature-discover` Schritt 8, Früher „— (neu)", Form **Knopf** ohne Commit-Folge als benannte Abweichung mit Grund (Freigabe des „Was", startet Spec und Plan); Einleitungssatz nennt K
  - F12: `Heute` = Stille Anzeige mit `discovery.md`, ohne sie Optionsfrage; `Bedingung` = erfuellt
  - Neue Zeile F60: `feature-discover` Schritt 8 — Spec-Freigabe (K), Knopf, Ziel Mensch, Grund „Urteil ueber das Was, erstes Tor"; der Satz zu den Ergänzungen nennt F60 mit Datum
  - Summen: Code 20 · Modell 6 · Mensch 34

#### Schritt 2.2: Übersichten und Verweis-Sweep
- **Zweck:** Kein Text beschreibt mehr den alten Übergang.
- **Dateien:** `README.md`, `CLAUDE.md`, `features/spec-freigabe/probelauf.md` (Abschnitt `## Verweis-Sweep` ergänzen)
- **Input:** Grep auf `feature-discover` und `feature-plan` über `skills/`, `agents/`, `output-styles/`, `CLAUDE.md`, `README.md`
- **Output:** README-Zeile nennt Freigabe, `spec.md` und `plan.md`; in `CLAUDE.md` nur der Punkt „Work", möglichst längengleich umformuliert; Tabelle Fundstelle → geändert / bleibt richtig in `probelauf.md`

> **3x3-Block:** Nach Schritt 2.2 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] Kanon, README und CLAUDE.md nachgezogen
- [ ] Verweis-Sweep in `probelauf.md`

### Checkpoint-Kriterien

#### Automated
- [ ] Kanon-Zeilen vorhanden — `grep -cE "^\| (K|F60) \| .feature-discover. Schritt 8" skills/CLAUDE.md` → `2`
- [ ] F12 erfüllt — `grep -E "^\| F12 " skills/CLAUDE.md | grep -c "| erfuellt |"` → `1`
- [ ] Summen stimmen — `grep -cF "**Summen:** Code 20 · Modell 6 · Mensch 34" skills/CLAUDE.md` → `1` und `grep -cE "^\| F[0-9]+ \|" skills/CLAUDE.md` → `60`
- [ ] Größe von `CLAUDE.md` — `wc -c < CLAUDE.md` → höchstens `15360`
- [ ] README nachgezogen — `grep -E "^\| ./dtb:feature-discover" README.md | grep -c "plan.md"` → `1`
- [ ] Verweis-Sweep vorhanden — `grep -c "^## Verweis-Sweep" dtb-project/project-workflows/features/spec-freigabe/probelauf.md` → `1`
- [ ] Zentrale Dateien unberührt — `git diff --name-only $(git merge-base master HEAD) -- dtb-project/project-workflows/INBOX.md dtb-project/project-workflows/BACKLOG.md` → leer
- [ ] Lint und sein Selbsttest grün — `python scripts/lint-skills.py && python -m unittest discover -s scripts/tests -p "test_lint_skills.py"` → Exit 0 (die übrigen Testmodule prüfen Python-Programme, die dieser Change nicht anfasst; `test_zweit_pruefer` ist auf diesem Rechner schon am Ausgangsstand rot, 2026-12-27: fremder Ordner `_avg_` im Temp-Ordner)

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Form der Freigabe | Textzeile / Knopf | Knopf | Muss sicher anhalten und hat mehrere Ausgänge; per Veto-Vorlage bestätigt 2026-12-27 |
| Erfolgskriterien | sechste Fragerunde / ableiten | ableiten, Marke „(Vorschlag)" | Keine längere Discovery; per Veto-Vorlage bestätigt 2026-12-27 |
| Ende des Durchlaufs | nach `plan.md` / nach `plan-review` | nach `plan.md` | Finding-Fragen liegen beim Menschen (F16), Kette ist #182; per Veto-Vorlage bestätigt 2026-12-27 |
| Kontext-Schwelle | Prozentwert / verdichteter Verlauf | verdichteter Verlauf | Füllung nicht zuverlässig messbar, gleiche Regel in `implement`; per Veto-Vorlage bestätigt 2026-12-27 |
| Ort der Übernahme-Regel | nur im Durchlauf / in `feature-plan` Punkt 1 | `feature-plan` Punkt 1 | Wirkt auch nach „Ja — hier stoppen" und einem Session-Wechsel |
| Stopp bei neuer Lücke | in `feature-plan` / nur im Durchlauf | nur im Durchlauf | Der Einzelaufruf von `feature-plan` behält sein Verhalten |
| Fehlende Freigabe bei `feature-plan` | Sperre / keine | keine | Der getippte Befehl ist wie bisher die Zustimmung |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Discovery-Vorlage und Frontmatter — `0c15d9d`
- [x] 1.2 Schritte Spec-Freigabe, Durchlauf, Abschluss — `0c15d9d`
- [x] 1.3 feature-plan und plan-review anpassen — `0c15d9d`
- [x] 1.4 Probelauf gegen die Repo-Fassung — `0c15d9d`
- [x] 2.1 Kanon in skills/CLAUDE.md — `ac916cb`
- [x] 2.2 Übersichten und Verweis-Sweep — `ac916cb`

---

## Umsetzung

Umsetzung mit `/dtb:implement spec-freigabe` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/spec-freigabe/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-27)

## Abnahme

- Datum: 2026-12-28
- Stand: `97477d0`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 1 manuelle Pruefungen, davon 0 nicht ausfuehrbar
- Akzeptiert, nicht gruen: Summen stimmen — `grep -cF "**Summen:** Code 20 · Modell 6 · Mensch 34" skills/CLAUDE.md` und `grep -cE "^\| F[0-9]+ \|" skills/CLAUDE.md` (0 und 62 statt 1 und 60, Summe jetzt 21/6/35 durch #243 und #180)
