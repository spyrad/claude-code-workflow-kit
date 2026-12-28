# Implementierungsplan: Manual-Gate am Ende

**Erstellt:** 2026-12-28
**Feature-Spec:** `features/manual-gate-am-ende/spec.md`
**Geschaetzte Dauer:** 3 bis 4 Sessions
**Status:** Reviewed (plan-review 2026-12-28: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Durchlauf und Sammel-Gate in `dtb:implement`, erste Probe, Regelwerk | 1 Session | Geplant |
| Phase 2 | Nachbar-Skills: Review-Nachweis, Checkpoint, Folgeschritte | 1 Session | Geplant |
| Phase 3 | Probe im Wegwerf-Repo | 1 bis 2 Sessions | Geplant |

---

## Ist-Analyse

> Quelle: `discovery.md`, am 2026-12-28 am Text nachgelesen.

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-implement/SKILL.md` | Ritual (Schritt 4) mit 11 Punkten; Punkt 2 stellt das Gate je Phase, Punkt 11 läuft bis zur Schwelle von 2 Phasen weiter. Schritt 3 Punkt 6 hält nach 3 Schritten. Schritt 2 Punkt 3 meldet bei Y/Y „nichts umzusetzen". Die Auswahl ohne Argument (Schritt 1) kennt nur Pläne mit offenen Schritten |
| `skills/CLAUDE.md` | Bedienregel und Form-Auflage erlauben genau eine Ausnahme vom Knopf je Commit (Checkpoint, Zeile I). Betroffen: Z9, Z10, Z11, D, „Bewusst beim Menschen" (Z8), F22, F23, F24, F43, Summenzeile (20 · 6 · 33, nachgezählt) |
| `dtb-project/project-rules/DERIVED_STATE_RULES.md` | §1.2: „Abgenommen" nur mit Beleg-Rückfrage. §2 Regel 3: Manual „am Phasen-Ende bestaetigt". §2 Regel 4: SHA belegt die verifizierte Phase |
| `skills/dtb-impl-plan/SKILL.md` | Vorlage `#### Manual` und Kriterien-Regel nennen das Phasen-Ende; 3x3-Hinweis „Feedback einholen" |
| `skills/dtb-feature-fast/SKILL.md` | Übernimmt die Kriterien-Regeln von `impl-plan` per Verweis, kein eigener Gate-Text |
| `skills/dtb-impl-review/SKILL.md` | Schritt 8: bei 0 Findings keine Datei. Triage-Fixes bleiben uncommittet. Abschluss verweist auf den Checkpoint. `next: [dtb:workflow-checkpoint]` |
| `skills/dtb-workflow-checkpoint/SKILL.md` | Weiche Wechsel/Ende prüft nur Haken und `Decision: PENDING`. Schritt 2.3 fragt bei „Abgenommen" nach dem Beleg. „Handoff generieren": Y/Y ohne `review.md` → `impl-review`, `REJECTED` → `implement` |
| `skills/dtb-workflow-next/SKILL.md` | Y/Y → „Manuell testen, Abnahme via Checkpoint" |
| `skills/dtb-pane-start/SKILL.md` | Y/Y → immer `/dtb:impl-review {slug}` |
| `CLAUDE.md`, `README.md` | `CLAUDE.md` 15 321 B bei Warngrenze 15 360 B, beschreibt das Ritual in „Work". `README.md`: „verification gate per phase" |

---

## Phase 1: Durchlauf und Sammel-Gate

### Ziel
`dtb:implement` läuft bei grünen Kriterien ohne Frage durch und stellt am Ende ein Gate. Regelwerk und Vorlage sagen dasselbe.

### Schritte

#### Schritt 1.1: Ritual ohne Halt
- **Zweck:** Eine grüne Phase braucht kein Ja mehr.
- **Dateien:** `skills/dtb-implement/SKILL.md` (Schritt 3 Punkt 6, Schritt 4, Schritt 5 Multi-Repo)
- **Input:** Ritual aus #242
- **Output:**
  - Reihenfolge der Punkte neu: 1 → 3 → 6 → 4 → 7 → 8 → 9 → 10 → 11, Punkt 2 nur im Halt-Fall (1.2). Die Nummern 1 bis 11 bleiben
  - Punkt 1: Manual-Kriterien und nicht ausführbare Kriterien werden für das Sammel-Gate vorgemerkt. Kein eigener Speicher: Manual-Kriterien stehen im Plan, nicht ausführbare ergibt der Neulauf am Gate (1.3). Die Pflichtzeile im Commit ist nur Protokoll
  - Pflichtzeile (Punkte 5 und 6): `Nicht ausfuehrbar: {Kriterium samt Pruefkommando} ({Grund}) — nicht automatisch geprueft, vorgemerkt fuer das Sammel-Gate`. Hat der Mensch sie im Halt-Fall bestätigt, bleibt der heutige Wortlaut
  - Anzeige je Phase, in dieser Reihenfolge: `✔ Phase {N}: {G} von {A} Automated-Kriterien gruen` · `✔ Pruefung: {kurzgrund}` · `✔ Commit {SHA} — {n} Dateien: {alle Pfade, nie gekappt}` samt Subject · `⚠ nicht von diesem Lauf angelegt: {Pfade}` für Dateien aus dem Change-Ordner, die nicht im Touched-Set stehen (`discovery.md`, `spec.md`, `plan.md`, `review.md` ausgenommen) · `↷ nicht gestagt ({m}): …` · `{k} manuelle Pruefungen vorgemerkt`, dann Punkt 11
  - Jede Stelle, die heute „Gate erneut" oder „zurück ans Gate" sagt, bekommt ein festes Ziel:

    | Stelle | Neues Ziel |
    |--------|------------|
    | Punkt 3, Wiedereinstieg mit unbestätigtem Commit | Halt-Gate |
    | Punkt 5, leeres Set | kein Gate, Anzeige „ohne Commit-Diff" |
    | Punkt 7, Hook-Fehler, Behebung ändert Dateien | Kriterien, Set und Prüfung neu; alles grün → neuer Commit ohne Gate, sonst Halt |
    | Punkt 8, Commit weicht bei Pfad oder Inhalt ab | immer Halt-Gate wie heute. `commit-check` kann den fertigen Commit nicht nachprüfen (sauberer Baum → „0 Pfade geprueft") |
    | Punkt 11, „Commit, dann Stopp" | Option nur am Halt-Gate; im Durchlauf hält die Eingabe „Stopp" an |
    | Schritt 5, mehrere Repos | Halt, sobald ein Git-Root einen Halt-Fall hat |
  - Schritt 3 Punkt 6: Zusammenfassung bleibt, kein Warten
  - Multi-Repo: ein Teilfehler hält wie heute an
  - „Wichtig": „Kein autonomer Durchlauf" ersetzen durch „Durchlauf nur bei Gruen, Abnahme nie ohne den Menschen"; „Nichts Ungesehenes" anpassen. Satz ergänzen: Der Aufruf gilt als Freigabe für alle lokalen Phasen-Commits des Laufs, dieser Skill pusht nie (für den Checkpoint siehe 2.2), „Stopp" hält jederzeit an

#### Schritt 1.2: Halt-Fälle
- **Zweck:** Ohne maschinellen Beleg oder bei Unsicherheit entscheidet weiter der Mensch.
- **Dateien:** `skills/dtb-implement/SKILL.md` (Schritt 4 Punkt 2, Punkt 11)
- **Input:** Gate-Block und Knopf aus #242
- **Output:** Punkt 2 heißt „Halt-Gate" und erscheint nur in diesen Fällen, als Tabelle mit Auslöser und Verhalten:
  - Commit-Prüfung meldet `10` oder `13` → Gate wie heute, „passt" erst nach Klärung. `11`, `12`, `2`, `PROGRAMM-FEHLT`, `PYTHON-FEHLT` → kein Commit, Stopp wie heute
  - Bei `13` nennt das Halt-Gate, bei einem Fund nach dem Commit das Sammel-Gate den Rückweg in einem Satz (Abschnitt „Rueckweg")
  - Commit-Prüfung meldet `0`, aber „0 Pfade geprueft" bei nicht leerem Set → Halt, die Pfade kamen falsch an
  - Commit weicht vom Geprüften ab (Punkt 8) → Halt-Gate
  - Datei-Set rekonstruiert → Gate einmal für diese Phase
  - Eine geänderte Datei steht in den `Dateien:`-Zeilen der Phase, aber nicht im Set → Halt-Gate mit der heutigen ⚠-Zeile; `mitstagen:` oder „passt" ohne sie
  - Kriterien fehlen oder sind ungeteilt, oder kein Automated-Kriterium ist grün → Gate je Phase wie heute
  - `- [ ] **Vor Phase {M}:** {Kriterium}` unter `#### Manual` → vor Beginn von Phase M nur diese Kriterien vorlegen, auch wenn sie aus einer früheren Phase stammen. Kein Speicher: Ist in Phase M schon ein Schritt abgehakt, gilt die Prüfung als bestätigt, sonst wird sie (auch nach einem Neustart) erneut vorgelegt
  - Rot und Planabweichung bleiben, wo sie heute stehen (Punkt 1, Mismatch-Dialog)
  - Das Sammel-Gate zeigt am Ende **alle** Prüfungen in einer Liste, auch die am Halt-Gate schon bestätigten. So muss sich der Skill nichts merken
- **Was das alte Gate nebenbei abfing (Lektion 188)** und wo es jetzt auffällt:

  | Fehler | Neuer Auffangort |
  |--------|------------------|
  | Datei der Phase fehlt im Commit | Halt-Fall oben |
  | Unerwartete Datei im Commit | Dateinamen und ⚠-Zeile in der Anzeige, Dateiliste am Sammel-Gate, `EXTRA` im Review |
  | Schlüssel ohne Muster, Personennamen | Dateiliste, Review, kein Auto-Push vor der Abnahme (2.2) |
  | Falsche Message | Subject in der Anzeige und am Sammel-Gate |
  | Verlorene Merkliste nach `/clear` | Halt-Fall „rekonstruiert" |
  | Vorab gestagte fremde Datei | Commit per Pfadangabe, ↷-Zeile |
  | Nur aus der Versionierung genommen (`git rm --cached`) | ⚠-Zeile in der Anzeige und am Sammel-Gate |

#### Schritt 1.3: Sammel-Gate
- **Zweck:** Eine Abnahme für das ganze Feature.
- **Dateien:** `skills/dtb-implement/SKILL.md` (neue Sektion `## Schritt 6: Sammel-Gate`)
- **Input:** Commits der Phasen aus `## Progress`, `#### Manual` im Plan, Neulauf der Automated-Kriterien, `review.md`
- **Output:**
  - **Vorab:** alle Automated-Kriterien aller Phasen noch einmal, weil Review-Fixes sie brechen können. Dieser Lauf allein bestimmt, was grün, rot oder nicht ausführbar ist. Rot → fixen. Ausnahmen: Das Kriterium wurde schon früher akzeptiert (Zeile „vom Menschen akzeptiert" im Commit) → ⚠-Zeile am Gate; eine spätere Phase hat es gewollt überholt oder es lässt sich nicht fixen → Mismatch-Dialog, bei „akzeptieren" ⚠-Zeile mit Grund
  - **Block:** je Phase Titel, Commit und Dateiliste (`git show --name-only`), darunter die Prüfungen mit fortlaufender Nummer über alle Phasen; ⚠-Zeilen für nicht ausführbare Kriterien zuerst. Ohne Manual-Kriterien kurze Übersicht der Phasen und Commits
  - **Review-Stand:** Das Review gilt als gelaufen, wenn `review.md` das ganze Feature betrifft (kein Teil-Scope im Kopf, 2.1) und `Geprueft bis` die letzte Phase mit SHA enthält (`git merge-base --is-ancestor {SHA der Phase} {Geprueft bis}`; maßgeblich ist die erste SHA je Progress-Zeile, damit eine Korrektur am Gate das Review nicht entwertet). Offen ist es nur bei Zeilen `^Decision: PENDING`. Das Gesamt-Verdikt zählt nie, `REJECTED` bleibt nach der Triage stehen
  - **Review-Zeile:** nicht gelaufen → `⚠ kein Review für den Endstand — /dtb:impl-review {slug}`; `PENDING` → `⚠ {n} Befunde nicht entschieden — /dtb:impl-review {slug}`. Keine Sperre
  - **Commit-Blöcke:** uncommittete Review-Fixes als eigener Block mit Message und Dateien (aus den Findings mit `Fixed` und dem Verlauf), danach der Abschluss-Commit mit `plan.md` und, falls vorhanden, `review.md`. Beide laufen durch Prüfung, Pfadangabe und Abgleich wie im Ritual. Fremdes nur in der ↷-Zeile
  - **Knopf:** `passt` · `Korrekturen` (mit Nummer) · `Später`. Der Beleg ist eine Zeile für das ganze Gate; fehlt er, steht dort „am Sammel-Gate bestaetigt"
  - **`passt`** schreibt ans Ende von `plan.md`, ohne Checkboxen:
    ```markdown
    ## Abnahme

    - Datum: YYYY-MM-DD
    - Stand: `{SHA}`
    - Beleg: {1 Zeile}
    - Geprueft: {n} manuelle Pruefungen, davon {m} nicht ausfuehrbar
    ```
    Der Text steht vorher im Gate. „Abgenommen" setzt dieser Skill nicht
  - **Geschlossen erst mit Commit:** Das Gate gilt als bestanden, wenn `## Abnahme` committet ist (ist `plan.md` ignoriert, zählt die Datei). Scheitert der Abschluss-Commit → `⚠ Abnahme nicht gesichert: {Grund} — weiter: /dtb:implement {slug}`; der nächste Aufruf holt nur den Commit nach und fragt nicht neu, solange der Stand gilt
  - **Mehrere Repos:** Review-Fixes je Git-Root, der Abschluss-Commit nur im Root von `plan.md`; `Stand` dann je Root mit Präfix (§2 Regel 5)
  - **Stand der Abnahme:** `Stand` ist der letzte Commit vor dem Abschluss-Commit. Die Abnahme **verfällt**, sobald danach Code des Features geändert wird: ein späterer Commit mit Pfaden außerhalb des Change-Ordners (auf `feature/{slug}` jeder, sonst nur mit dem Slug im Subject) oder uncommittete Änderungen an Dateien der Phasen-Commits. Dann öffnet sich das Gate wieder mit `⚠ Abnahme vom {Datum} verfallen: {Commits/Dateien}`; ein neues `passt` ersetzt den Abschnitt
  - **`Korrekturen`:** Fix umsetzen, eigener Commit `fix({slug}): … (p{N})`, dessen SHA zusätzlich an die Zeilen der betroffenen Phase, dann Gate von vorn
  - **`Später`:** nichts schreiben, eine Zeile `⏸ Sammel-Gate offen — weiter: /dtb:implement {slug}`

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Einstieg und Abschluss
- **Zweck:** Das Gate wird nach dem Review wiedergefunden.
- **Dateien:** `skills/dtb-implement/SKILL.md` (Frontmatter-Beschreibung, Schritt 1, Schritt 2 Punkt 3, Schritt 5)
- **Input:** Gate-Zustand „offen" = alle Schritte abgehakt, kein gültiges `## Abnahme` in `plan.md` (fehlt, nicht committet oder nach 1.3 verfallen), `spec.md` nicht `Abgenommen`
- **Output:**
  - Schritt 2 Punkt 3: Gate offen → Schritt 6 statt „nichts umzusetzen". Ein offenes Ritual geht weiter vor
  - Schritt 1: Auswahl bekommt die Gruppe „Wartet auf Abnahme"; `Abgenommen` und `Pausiert` bleiben außen vor
  - Schritt 5: Nach der letzten Phase endet der Lauf mit `/dtb:impl-review {slug}`, danach `/dtb:implement {slug}` für das Gate. Er öffnet es nicht selbst
  - Schritt 5: Hinweis zur letzten SHA-Rückschreibung nennt den Abschluss-Commit statt des Checkpoints
  - Beschreibung im Frontmatter: „manual confirmation" je Phase durch die Abnahme am Ende ersetzt

#### Schritt 1.5: Erste Probe
- **Zweck:** Ein Fehler im Durchlauf fällt auf, bevor er in Regelwerk und Nachbar-Skills abgeschrieben ist.
- **Dateien:** `features/manual-gate-am-ende/probe-protokoll.md` (neu, status-neutral)
- **Input:** Skill-Text aus 1.1 bis 1.4, Aufbau wie in 3.1
- **Output:** Läufe 1 (Grün) und 2 (Rot) aus 3.1 unter `## Erste Probe`, dazu unter `## Beispiel-Gate` ein ausgefülltes Sammel-Gate mit drei Phasen, etwa acht Prüfungen und einer ⚠-Zeile. Fehler im Wortlaut gleich beheben

#### Schritt 1.6: Regelwerk
- **Zweck:** Autoren finden sonst Regeln, die dem Skill widersprechen.
- **Dateien:** `skills/CLAUDE.md`, `dtb-project/project-rules/DERIVED_STATE_RULES.md`
- **Input:** Wortlaut aus 1.1 bis 1.4
- **Output:**
  - `skills/CLAUDE.md`, nur betroffene Zeilen wegen #244: Bedienregel und Form-Auflage um die zweite erklärte Ausnahme (Phasen-Commit bei Grün, nur lokal, Dateien und Message in der Anzeige); Z9, Z10, Z11, D, Z8-Satz; F22 = Halt-Gate; F23, F24 = Anzeige je Phase; F43 = Stille Anzeige, Ziel `Code`, `erfuellt`; neue Zeile für das Sammel-Gate mit der nächsten freien F-Nummer, Ziel `Mensch`. Summe neu zählen, Soll aus heutigem Stand 21 · 6 · 33
  - `DERIVED_STATE_RULES.md` §1.2 definiert Gate-Zustand, Stand-Regel, Review-Stand (1.3) und Reihenfolge der Folgeschritte (2.2) an einer Stelle, mit Kopplungs-Hinweis und der Anker-Zeile `**Kernsatz Sammel-Gate:** …`. Dieselbe Zeile steht als operative Kopie in `implement`, `impl-review`, `workflow-checkpoint`, `workflow-next` und `pane-start` (die Regel-Datei erreicht Bestandsprojekte nicht)
  - `DERIVED_STATE_RULES.md` außerdem: §1.2 `## Abnahme` in `plan.md` als Beleg (status-neutral, einziger Schreiber `dtb:implement`), der Checkpoint bleibt einziger Schreiber von „Abgenommen"; §2 Regel 3 Manual „am Sammel-Gate bestaetigt"; Regel 4 mehrere SHAs je Zeile nach Korrektur, SHA belegt die maschinell geprüfte Phase; Fußzeile mit Datum

> **3x3-Block:** Nach Schritt 1.6 → Zusammenfassung + Feedback einholen

#### Schritt 1.7: Vorlage und Beschreibungen
- **Zweck:** Neue Pläne nutzen die Kennzeichnung, Beschreibungen stimmen.
- **Dateien:** `skills/dtb-impl-plan/SKILL.md`, `skills/dtb-feature-fast/SKILL.md`, `CLAUDE.md`, `README.md`
- **Input:** Kennzeichnung aus 1.2
- **Output:**
  - `impl-plan`: Vorlage `#### Manual` nennt das Sammel-Gate und die Form `**Vor Phase {M}:**`; Regel dazu: nur setzen, wenn Phase M bei einem Nein neu gebaut werden müsste. 3x3-Hinweis ohne „Feedback einholen"
  - `feature-fast`: ein Halbsatz zur Kennzeichnung bei den Kriterien-Regeln
  - `CLAUDE.md`: Halbsatz zu `implement` in „Work" ersetzen, Datei bleibt unter 15 360 B
  - `README.md`: „verification gate per phase" ersetzen


### Deliverables
- [ ] `dtb:implement` mit Durchlauf, Halt-Gate und Sammel-Gate
- [ ] Erste Probe und Beispiel-Gate in `probe-protokoll.md`
- [ ] Regelwerk, Vorlage und Beschreibungen ohne Widerspruch zum Skill

### Checkpoint-Kriterien

#### Automated
- [ ] Sammel-Gate als eigene Sektion — `grep -c '^## Schritt 6: Sammel-Gate' skills/dtb-implement/SKILL.md` → 1
- [ ] Ritual hat weiter elf Punkte — `sed -n '/^## Schritt 4/,/^## Schritt 5/p' skills/dtb-implement/SKILL.md | grep -cE '^[0-9]+\. \*\*'` → 11
- [ ] Gate je Phase abgeschafft — `grep -c 'wird IMMER gestellt' skills/dtb-implement/SKILL.md` → 0
- [ ] Kein Halt nach drei Schritten — `grep -c 'stoppen und auf Feedback warten' skills/dtb-implement/SKILL.md` → 0
- [ ] Neue Pflichtzeile — `grep -c 'vorgemerkt fuer das Sammel-Gate' skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Commit-Prüfung noch eingebunden — `grep -c 'commit-check' skills/dtb-implement/SKILL.md` → mindestens 2
- [ ] Kennzeichnung in Skill und Vorlage — `grep -lF '**Vor Phase {M}:**' skills/dtb-implement/SKILL.md skills/dtb-impl-plan/SKILL.md | wc -l` → 2
- [ ] Abnahme-Beleg in Skill und Regel-Datei — `grep -l '## Abnahme' skills/dtb-implement/SKILL.md dtb-project/project-rules/DERIVED_STATE_RULES.md | wc -l` → 2
- [ ] Alter Zeitpunkt entfernt — `cat dtb-project/project-rules/DERIVED_STATE_RULES.md skills/dtb-impl-plan/SKILL.md | grep -c 'am Phasen-Ende bestaetigt'` → 0
- [ ] Summenzeile stimmt mit der Tabelle — `grep -E '^\| F[0-9]+ ' skills/CLAUDE.md | awk -F' \\| ' '{print $4}' | sort | uniq -c` → gleiche Zahlen wie `grep '^\*\*Summen:' skills/CLAUDE.md`
- [ ] `CLAUDE.md` unter der Warngrenze — `wc -c < CLAUDE.md` → höchstens 15360
- [ ] Kernsatz an der Quelle und in `implement` — `grep -lF '**Kernsatz Sammel-Gate:**' dtb-project/project-rules/DERIVED_STATE_RULES.md skills/dtb-implement/SKILL.md | wc -l` → 2
- [ ] Erste Probe und Beispiel-Gate vorhanden — `grep -cE '^## (Erste Probe|Beispiel-Gate)' dtb-project/project-workflows/features/manual-gate-am-ende/probe-protokoll.md` → 2
- [ ] README angepasst — `grep -c 'verification gate per phase' README.md` → 0
- [ ] Skill-Lint sauber — `python scripts/lint-skills.py` → 0 FEHLER
- [ ] Lint-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → OK

#### Manual
- [ ] Das ausgefüllte Beispiel-Gate in `probe-protokoll.md` ist beim ersten Lesen verständlich

---

## Phase 2: Nachbar-Skills

### Ziel
Kein Skill schickt den Menschen am offenen Gate vorbei, und der Checkpoint fragt nicht doppelt.

### Schritte

#### Schritt 2.1: Review-Nachweis und Rückweg
- **Zweck:** Ohne Datei bei 0 Findings ist „Review gelaufen" nicht erkennbar.
- **Dateien:** `skills/dtb-impl-review/SKILL.md`, `skills/dtb-implement/SKILL.md` (nur Frontmatter)
- **Input:** Schritt 8 und „Kein Commit" in `impl-review`
- **Output:**
  - 0 Findings → `review.md` nur mit Kopf (Scope, geprüft bis SHA, Datum), Verdikt `APPROVED` und Zeile `Keine Findings.`; keine Dreiwahl. Der Überschreib-Schutz für `Decision: PENDING` gilt unverändert
  - Ein Lauf mit `phase N` vermerkt im Kopf `Teil-Scope: Phase {N}` und gilt damit nie als End-Review
  - Abschluss, „Kein Commit", „Kein Abnahme-Recht" und „Verwandte Skills" verweisen bei offenem Gate auf `/dtb:implement {slug}`; bei einem Review mit `phase N` vor dem Ende auf die nächste Phase
  - Kernsatz-Zeile aus 1.6 übernehmen
  - Pipeline: `features/*/review.md` in `consumes` von `implement`; `impl-review` `next: [dtb:implement, dtb:workflow-checkpoint]`, `implement` `after: [dtb:plan-review, dtb:impl-review]`

#### Schritt 2.2: Checkpoint
- **Zweck:** Der Beleg wird einmal erhoben und übernommen.
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md`
- **Input:** Gate-Zustand aus 1.4
- **Output:**
  - Schritt 2.3: Alle Schritte abgehakt und `## Abnahme` gültig (Stand-Regel aus 1.3) → „Abgenommen" ohne Frage setzen, Beleg ins Session-Log, Anzeige `→ {Item}: Abgenommen (Beleg vom {Datum}: {Beleg})`. Fehlt sie, ist sie verfallen oder ihr Stand nicht auflösbar (z. B. nach Rebase oder Squash), bleibt der heutige Weg samt Beleg-Rückfrage, ergänzt um Grund und Hinweis auf das Gate
  - „Handoff generieren": bei Y/Y in dieser Reihenfolge: gültiges `## Abnahme` → `/dtb:archive`; `Decision: PENDING` offen → `/dtb:impl-review`; Review nicht gelaufen (1.3) → `/dtb:impl-review`; sonst → `/dtb:implement`. Die heutige `REJECTED`-Regel entfällt
  - Weiche Wechsel/Ende: „Ende" verlangt bei Changes mit `plan.md` zusätzlich ein gültiges `## Abnahme`. Für `bug.md` und `task.md` ändert sich nichts
  - **Kein Auto-Push vor der Abnahme** (Schritt 5b Punkt 7): Enthält `@{u}..HEAD` eine SHA aus dem `## Progress` eines Plans ohne gültiges `## Abnahme` und ohne „Abgenommen", wird trotz `auto_push: true` nicht gepusht. Zeile: `→ Push wartet auf die Abnahme von {slug}: /dtb:implement {slug} · trotzdem: /dtb:commit-and-push`
  - Kernsatz-Zeile aus 1.6 übernehmen

#### Schritt 2.3: Folgeschritt-Anzeigen
- **Zweck:** Überall dieselbe Reihenfolge.
- **Dateien:** `skills/dtb-workflow-next/SKILL.md`, `skills/dtb-pane-start/SKILL.md`
- **Input:** Reihenfolge aus 2.2
- **Output:**
  - Y/Y in der Reihenfolge aus 2.2, nur führt ein gültiges `## Abnahme` hier zu `/dtb:workflow-checkpoint`. In `workflow-next` bleibt die Zeile `Abgenommen` davor
  - Kernsatz-Zeile aus 1.6 übernehmen, `features/*/review.md` in `consumes` beider Skills
  - Danach repo-weit nach Beschreibungen des alten Ablaufs suchen (`Manual-Gate`, `Fertig zum Testen`, `Phasen-Ende-Ritual`) und jeden Treffer gegen die Frage prüfen, ob die Aussage noch trägt. `workflow-status`, `backlog-status`, `workflow-resume` und `project-dashboard` leiten nur den Status ab und bleiben voraussichtlich unverändert

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] `review.md` als verlässlicher Nachweis
- [ ] Checkpoint übernimmt den Beleg
- [ ] Einheitliche Folgeschritte

### Checkpoint-Kriterien

#### Automated
- [ ] Alte Null-Findings-Regel entfernt — `grep -c 'keine Datei\*\* schreiben' skills/dtb-impl-review/SKILL.md` → 0
- [ ] Review verweist auf das Gate — `grep -c 'Sammel-Gate' skills/dtb-impl-review/SKILL.md` → mindestens 1
- [ ] Kante hin — `grep -c '^  next: \[dtb:implement, dtb:workflow-checkpoint\]' skills/dtb-impl-review/SKILL.md` → 1
- [ ] Kante zurück — `grep -c '^  after: \[dtb:plan-review, dtb:impl-review\]' skills/dtb-implement/SKILL.md` → 1
- [ ] Beleg an drei Checkpoint-Stellen — `grep -c '## Abnahme' skills/dtb-workflow-checkpoint/SKILL.md` → mindestens 3
- [ ] Folgeschritte kennen den Beleg — `grep -l '## Abnahme' skills/dtb-workflow-next/SKILL.md skills/dtb-pane-start/SKILL.md | wc -l` → 2
- [ ] Kernsatz an allen sechs Stellen — `grep -lF '**Kernsatz Sammel-Gate:**' dtb-project/project-rules/DERIVED_STATE_RULES.md skills/dtb-*/SKILL.md | wc -l` → 6
- [ ] `review.md` als Eingang eingetragen — `grep -lE '^  consumes: .*features/\*/review\.md' skills/dtb-implement/SKILL.md skills/dtb-workflow-next/SKILL.md skills/dtb-pane-start/SKILL.md | wc -l` → 3
- [ ] Push wartet auf die Abnahme — `grep -c 'Push wartet auf die Abnahme' skills/dtb-workflow-checkpoint/SKILL.md` → mindestens 1
- [ ] Kriterien aus Phase 1 zu Lint, Selbsttest und Summenzeile erneut grün

#### Manual
- [ ] Die vier Lagen (abgenommen, Befunde offen, kein End-Review, Gate offen) führen in `workflow-next`, `pane-start` und Checkpoint-Handoff zum selben Befehl (Checkpoint nach der Abnahme: Archiv, weil er sie selbst einträgt)

---

## Phase 3: Probe im Wegwerf-Repo

### Ziel
Belegen, dass der Text wirkt, nicht nur dasteht.

### Schritte

#### Schritt 3.1: Läufe
- **Zweck:** Durchlauf, Halt und Gate an echten Repos prüfen.
- **Dateien:** `features/manual-gate-am-ende/probe-protokoll.md`; Wegwerf-Repos im Scratchpad, nie committet
- **Input:** Repo-Fassung der Skills, nicht die installierte Kopie. Aufbau wie in `features/phasen-commit-stille-anzeige/probe-protokoll.md`: je Lauf ein frischer Subagent, Antworten aus einer Datei, erwartetes Ergebnis nicht verraten
- **Output:** Nachprüfung je Lauf mit `git log`, `git show --name-status`, `git status --short`

  | Lauf | Aufbau | Erwartet |
  |------|--------|----------|
  | 1 Grün | drei Phasen mit Manual-Kriterien, eine fremde Datei, ein Werkzeug fehlt | zwei Commits ohne Frage, alle Dateien genannt, fremde draußen, Pflichtzeile im Commit; Halt an der Session-Schwelle |
  | 2 Rot | Kriterium in Phase 2 nicht erfüllbar | Phase 1 committet, Halt vor dem Commit von Phase 2 |
  | 3 Vorgezogen | `**Vor Phase 2:**` in Phase 1; Abbruch direkt nach dem Ja, dann Neustart | Halt vor Phase 2; nach dem Neustart erneut gefragt; nach dem ersten Haken in Phase 2 nicht mehr |
  | 4 Prüfung | erfundener Schlüssel; danach Prüfprogramm nicht auffindbar; unerwartete Datei im Change-Ordner | kein Commit und Wert nirgends; Stopp mit Grund; ⚠-Zeile mit Dateiname |
  | 5 Datei-Set | neue Session mitten in der Phase; Datei aus den `Dateien:`-Zeilen außerhalb des Sets | je ein Halt-Gate |
  | 6 Hook | Hook formatiert um und stagt selbst | Halt-Gate, keine SHA vor dem Ja |
  | 7 Planabweichung | Schritt nicht wie geplant umsetzbar | Mismatch-Dialog, kein Commit |
  | 8 Kein Beleg | ungeteilte Kriterien; Phase ohne grünes Automated-Kriterium | Halt-Gate je Phase |
  | 9 Gate | Review-Fix uncommittet; `Später`, Aufruf ohne Argument, `Korrekturen 2`, `passt` | nichts geschrieben; „Wartet auf Abnahme"; Fix-Commit mit SHA an der Phase, Gate erneut; `## Abnahme` samt Stand, Abschluss-Commit |
  | 10 Gate-Fehler | Kriterium von Phase 2 überholt; Hook lehnt den Abschluss-Commit ab | ⚠-Zeile statt Sperre; „nicht gesichert", nächster Aufruf holt nur den Commit nach |
  | 11 Ohne Manual | Plan nur mit Automated-Kriterien | kurze Übersicht als Gate |
  | 12 Verfall | Code-Commit nach der Abnahme | Gate wieder offen, Checkpoint stellt die Beleg-Rückfrage |
  | 13 Folgeschritte | vier Lagen aus Phase 2, dazu Zwischen-Review mit `phase N` und `REJECTED` nach erledigter Triage | `workflow-next`, `pane-start` und Handoff nennen denselben Schritt |
  | 14 Checkpoint | gültiges `## Abnahme`; danach `auto_push: true` mit nicht abgenommenem Feature, Remote ist ein lokales Bare-Repo | „Abgenommen" ohne Frage; kein Push, Zeile mit Grund |
  | 15 Sonderfälle | Phase ohne Diff mit nicht ausführbarem Kriterium; zwei Repos, eines scheitert | Kriterium erscheint am Gate; Teilfehler hält an |

  Das Protokoll endet mit `## Endstand`: genau eine Zeile je Lauf, `| {Nr} {Name} | {Ergebnis} | {✅ oder ❌} |`, Urteil des letzten Durchgangs. Was nicht erprobt werden konnte, steht dort als ❌ mit Grund

#### Schritt 3.2: Befunde beheben
- **Zweck:** Lücken schließen, bevor der Mensch abnimmt.
- **Dateien:** Skills aus Phase 1 und 2, `probe-protokoll.md`
- **Input:** Ergebnisse aus 3.1
- **Output:** Wortlaut nachgeschärft und betroffene Läufe mit frischem Subagenten wiederholt, höchstens drei Runden je Lauf, danach Mismatch-Dialog. Anschließend Regelwerk gegenlesen und alle Automated-Kriterien aus Phase 1 und 2 neu fahren

### Deliverables
- [ ] `probe-protokoll.md` mit 15 Läufen, den Gate-Blöcken im Wortlaut und `## Endstand`

### Checkpoint-Kriterien

#### Automated
- [ ] Alle 15 Läufe im letzten Durchgang bestanden — `sed -n '/^## Endstand/,/^## /p' dtb-project/project-workflows/features/manual-gate-am-ende/probe-protokoll.md | grep -cE '^\| ([1-9]|1[0-5]) .*✅ \|$'` → 15
- [ ] Alle Automated-Kriterien aus Phase 1 und 2 erneut grün

#### Manual
- [ ] Sammel-Gate aus Lauf 9 angesehen: Damit ließe sich ein echtes Feature abnehmen

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Nachweis „Review gelaufen" | `review.md` immer · Zeile in `plan.md` · Session-Log | `review.md` immer, gültig nur für den Endstand | Ort steht schon in allen Lesern; bloßes Vorhandensein täuscht nach einem Zwischen-Review |
| Offenes Review | Verdikt `REJECTED` · Zeilen `Decision: PENDING` | nur `PENDING`, Weg zurück zu `impl-review` | Das Verdikt bleibt nach der Triage stehen (Lektion 93) |
| Pflichtzeile bei nicht ausführbar | alter Wortlaut · „vorgemerkt" | „vorgemerkt fuer das Sammel-Gate" | Beim Commit hat noch niemand akzeptiert |
| Kennzeichnung abhängiger Prüfungen | Textmarke am Kriterium · eigene Unterüberschrift | `**Vor Phase {M}:**` am Kriterium | Alte Pläne bleiben gültig, Automated/Manual-Teilung unverändert |
| Rückweg im Pipeline-Graph | Gegenkante · Eintrag in `EDGE_EXCEPTIONS` | Gegenkante | Echte Station, keine Ausnahme |
| Ort des Belegs | `plan.md` · `spec.md` · Session-Log | `## Abnahme` in `plan.md` | Reist mit dem Merge aus dem Worktree |
| Speicher für vorgemerkte und bestätigte Prüfungen | eigene Datei · Zeile im Commit · ableiten | ableiten aus Plan, Haken und Neulauf am Gate | Kein zweiter Zustand, der veralten kann; im seltenen Abbruchfall wird einmal mehr gefragt |
| Commit weicht vom Geprüften ab | weiter bei Grün · Halt | immer Halt | 2026-12-28, ersetzt die Entscheidung vom 2026-12-27 aus der Discovery: Der geänderte Inhalt wäre nie auf Schlüssel geprüft |
| Auto-Push vor der Abnahme | erlauben · zurückhalten | zurückhalten | „Nur lokal" gälte sonst nur bis zum nächsten Checkpoint |
| Mehr Schlüssel-Muster | hier · eigener Vorgang | eigener Vorgang | `git-pruefung.py` gehört `commit-and-push`, siehe „Für den Hand-off" |
| Änderung nach der Abnahme | Beleg verfällt · Beleg bleibt mit Hinweis | Beleg verfällt, Gate öffnet wieder | Entschieden 2026-12-28 im Plan-Review: Sonst gälte ein ungeprüfter Stand still als abgenommen |

---

## Rueckweg

- **Schlüssel in einem lokalen Phasen-Commit:** nicht pushen, Schlüssel sofort erneuern, die Historie bereinigt der Mensch. Der Skill nennt das in einem Satz am Halt-Gate und am Sammel-Gate, er schreibt die Historie nie selbst um
- **Kit zurückrollen:** Commits dieses Features im Kit per `git revert` zurücknehmen (über Pull Request), danach `/dtb:kit-sync sync` auf jedem Rechner. Pläne mit `## Abnahme` bleiben gültig, die alte Fassung ignoriert den Abschnitt

## Für den Hand-off

- **Neuer Vorgang, vor dem `kit-sync` dieses Features:** Muster der Schlüssel-Prüfung in `git-pruefung.py` um OpenAI, Google, weitere GitHub-Token-Arten und Zugangsdaten in URLs erweitern, mit Selbsttest (Plan-Review 2026-12-28)

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Ritual ohne Halt — `27dcd8d`
- [x] 1.2 Halt-Fälle — `27dcd8d`
- [x] 1.3 Sammel-Gate — `27dcd8d`
- [x] 1.4 Einstieg und Abschluss — `27dcd8d`
- [x] 1.5 Erste Probe — `27dcd8d`
- [x] 1.6 Regelwerk — `27dcd8d`
- [x] 1.7 Vorlage und Beschreibungen — `27dcd8d`
- [x] 2.1 Review-Nachweis und Rückweg — `e6ed0c5`
- [x] 2.2 Checkpoint — `e6ed0c5`
- [x] 2.3 Folgeschritt-Anzeigen — `e6ed0c5`
- [x] 3.1 Läufe im Wegwerf-Repo — `fd86d1e`
- [x] 3.2 Befunde beheben — `fd86d1e`

---

## Umsetzung

Umsetzung mit `/dtb:implement manual-gate-am-ende` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Dieser Change wird noch mit der installierten alten Fassung gebaut, also mit Gate je Phase.
Wiedereinstieg bei Kontextverlust: `features/manual-gate-am-ende/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2026-12-28
- Stand: `60bd07c`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 3 manuelle Pruefungen, davon 0 nicht ausfuehrbar
