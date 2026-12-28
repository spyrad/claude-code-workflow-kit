# Implementierungsplan: Phasen-Commit mit stiller Anzeige

**Erstellt:** 2026-12-27
**Feature-Spec:** `features/phasen-commit-stille-anzeige/spec.md`
**Geschaetzte Dauer:** rund 25 Minuten Claude-Arbeit inkl. einer Nachbesserung der Probe (nach dem plan-review angehoben: Prüfprogramm, sechs Probe-Läufe), dazu ein Gate durch den Menschen
**Status:** Reviewed (plan-review 2026-12-27: REVISE → 6 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Ritual umbauen, Kanon nachziehen, erproben | rund 25 Min. + Gate | Geplant |

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-implement/SKILL.md` | Schritt 3 Punkt 5 (Z. 177): Touched-Set erfasst nur Edit/Write, „nie aus `git status` heuristisch stagen". Schritt 4 Punkt 2 (Z. 214-236): Gate-Block und Knopf mit drei Optionen. Punkt 3 (Z. 237-242): Staging-Knopf. Punkt 4 und 5 (Z. 243-249): `git add`, Leer-Diff-Prüfung über den ganzen Index. Punkt 6 (Z. 250-266): Message-Knopf und „Abbrechen im Ritual (Punkt 3 oder 6)". Punkt 7 (Z. 267-278): Commit ohne Pfadangabe. Schritt 5: Multi-Repo, ein Commit je Repo |
| `skills/CLAUDE.md` | Formen-Tabelle (Z. 317-322, „Stille Anzeige" = eine Zeile im Abschluss), Bedienregel und Form-Auflage (Z. 324-332), Zeilen Z9/Z10 (Z. 360-361), Zeile D (Z. 370), Klassentabelle F22-F24 (Z. 457-459). F39 zitiert „keiner loest einen Commit aus" |
| `skills/dtb-commit-and-push/git-pruefung.py` | `commit-check` prüft uncommittete Pfade auf Namen, Größe und Schlüsselmuster (Codes 0, 2, 10–13); `push` und `pr` prüfen keinen Inhalt. Keine Änderung |
| `skills/dtb-workflow-checkpoint/SKILL.md`, `skills/dtb-kit-sync/SKILL.md`, `CLAUDE.md` | nennen die Nutzer des Prüfprogramms (Z. 890, Z. 90, Z. 20), `implement` fehlt dort |
| `skills/dtb-commit-and-push/SKILL.md` | Schritt 4 Punkt 3 (Z. 162): Bestätigungs-Muster „wie `dtb:implement`"; Schritt 5 spiegelt nur die harten Commit-Regeln |

---

## Phase 1: Ein Knopf je Phase

### Ziel
Das Manual-Gate zeigt Dateien und Message vollständig, sein Ja löst genau diesen Commit aus, und keine weitere Frage folgt.

### Schritte

#### Schritt 1.1: Ritual in `dtb:implement` umbauen
- **Zweck:** Hier wirkt die Änderung, auch in Projekten ohne Kanon-Datei.
- **Dateien:** `skills/dtb-implement/SKILL.md`
- **Input:** Schritt 3 Punkt 5, Schritt 4 Punkte 2 bis 8, Schritt 5 Multi-Repo, „Wichtig"
- **Output:** Punktnummern 1 bis 11 bleiben.
  - **Schritt 3 Punkt 5:** Auch per Bash angelegte, verschobene oder gelöschte Dateien kommen ins Touched-Set. Einzige Ausnahme vom Verbot, aus `git status` zu stagen: der eigene Change-Ordner (Punkt 3)
  - **Punkt 2 (Gate):** Vor dem Zeigen Set (Punkt 3) und Message (Punkt 6) bilden. Der Block endet mit
    ```
    Commit nach „passt":
      {Message vollstaendig: Subject und Body}
      Dateien ({n}): {alle Pfade, neu/geloescht markiert}
      ↷ nicht gestagt ({m}): {bis 5 fremde Pfade}{ +N weitere}
    ```
    Die ↷-Zeile entfällt ohne fremde Pfade. Die Dateien des Commits werden nie gekappt; bei vielen Dateien nach Ordner gruppieren, jeder Name bleibt sichtbar. Gekappt wird nur die ↷-Zeile, mit Gesamtzahl und auffälligen Pfaden zuerst (im Plan der Phase genannt oder neu entstanden). Ohne Diff im Set steht statt des Blocks `Kein Commit — Phase {N} ohne Diff`. Knopf mit vier Optionen: **passt — Phasen-Commit** · **passt — Commit, dann Stopp** · **Korrekturen** · **Abbrechen**
  - **Korrekturen:** nimmt neben inhaltlichen Punkten auch `Message: …` und `mitstagen: {Pfad}` an (mehrere Pfade zulässig; kein Sammel-Befehl für alles Fremde). Inhaltliche Korrektur → umsetzen, Automated-Kriterien, Set und Message neu. Nur Message oder Dateien → Automated-Kriterien laufen nicht neu; bei geänderten Dateien aber die Prüfung aus Punkt 3. In allen Fällen das Gate erneut stellen, nie ungesehen committen
  - **Punkt 3 (Set, ohne Frage), vor dem Gate:** Kandidaten = Touched-Set ∪ `plan.md` ∪ Change-Ordner `{config.paths.workflows}/features/{slug}/`. Set = nur die Kandidaten, die `git -c core.quotepath=off status --porcelain=v1 --untracked-files=all` meldet; so fallen ignorierte, unveränderte und wieder gelöschte Dateien heraus. Umbenennung → beide Pfade; Pfade in Anführungszeichen entquoten (Vorbild: `dtb:workflow-checkpoint`, „Eigene und fremde Pfade", inline ausformuliert). Alles andere aus derselben Ausgabe ist fremd und wird nur angezeigt. Leeres Set → „Kein Commit" steht schon im Gate
  - **Punkt 3, Wiedereinstieg:** Ist das Touched-Set nicht sicher vollständig (neue Session, `/clear`, verdichteter Kontext), kommen zusätzlich die Pfade aus den `Dateien:`-Zeilen der Phasen-Schritte zu den Kandidaten, gefiltert wie oben. Das Gate zeigt dann `⚠ Datei-Set rekonstruiert — bitte pruefen`, und die ↷-Zeile listet alle fremden Pfade ungekappt. Unabhängig davon gilt immer: Steht ein in der Phase genannter Pfad in der ↷-Zeile, wird er mit ⚠ hervorgehoben. Keine eigene Frage
  - **Punkt 3, Prüfung vor dem Gate:** `git-pruefung.py commit-check --root "{root}" --pfad "{Pfad}" …` über das Set; Auflösungsblock und Aufrufform wie `dtb:workflow-checkpoint` Schritt 5b, inline. Ergebnis als eine Zeile im Gate-Block:
    - `0` → `✔ Pruefung: {kurzgrund}`
    - `10` Red-Flag, `13` Inhalts-Treffer → `⚠ Pruefung: {kurzgrund}` samt Fundstellen aus stderr (nie der Wert). Der Knopf bietet dann nur **Korrekturen** und **Abbrechen**; über „Korrekturen" nimmt `ohne: {Pfad}` die Datei heraus oder `bestaetigt: {Pfad}` lässt sie zu, danach Gate erneut mit „passt"
    - `11` Merge/Rebase läuft, `12` detached HEAD, `2` Aufruffehler, `PROGRAMM-FEHLT`, `PYTHON-FEHLT` → kein Gate, kein Commit: Grund melden (bei fehlendem Programm mit `/dtb:kit-sync`) und die Wiedereinstiegs-Zeile ausgeben
    - Leeres Set → keine Prüfung
  - **Punkt 4 und 5:** erst nach dem Ja `git add -- {Pfad}` nur für ungetrackte Dateien des Sets (eine schon gestagte Löschung lässt `git add` scheitern, die Pfadangabe am Commit nimmt sie mit). Punkt 5 behandelt das leere Set aus Punkt 3; die heutige Meldung und die ⚠-Zeilen bleiben
  - **Punkt 6 (Message, ohne Frage):** heutige Bildungsregel und Pflichtzeile je ⚠-Kriterium bleiben, nur der Body nennt statt „beruehrte Dateien, Kernaenderung" noch was und warum (1–3 Zeilen, keine Dateiliste); der Knopf entfällt. „Abbrechen im Ritual" bezieht sich nur noch auf Punkt 2: Stopp ohne Commit, Index unverändert, heutige Wiedereinstiegs-Zeile
  - **Punkt 7:** Commit mit Pfadangabe in allen drei Schreibweisen (Bash-heredoc, PowerShell-Here-String, `git commit -F`): `git commit … -- {Set}`, je Schreibweise auf einer nicht umbrochenen Zeile; in PowerShell steht `-- {Set}` direkt hinter dem schließenden `'@`. Ein Satz Begründung: vorab gestagte fremde Dateien bleiben so draußen und gestagt. Lehnt git den Commit ab → melden, nicht ohne Pfadangabe wiederholen. Harte Regeln wortgleich lassen. Ändert die Behebung eines Hook-Fehlers Dateien → Automated-Kriterien, Set und Prüfung neu, Gate erneut stellen
  - **Punkt 8 (nach dem Commit):** SHA nur bei Commit-Exit 0 lesen. Dann `git show --name-only --no-renames --format= HEAD` mit dem gezeigten Set vergleichen: gleich → `✔ Commit {SHA} — {n} Dateien`; Abweichung → `⚠ Commit {SHA} weicht ab: {Pfade}`, keine SHA-Rückschreibung, der Mensch entscheidet. Fehlgeschlagener Commit → keine SHA, Fehlerzeile und Wiedereinstiegs-Zeile
  - **Benannte Restlücke (ein Satz im Skill):** Ändert eine andere Session eine Datei des Sets, während das Gate offen ist, committet git den neuen Inhalt; kein Locking
  - **Schritt 5 Multi-Repo:** ein Gate je Phase, darin ein Commit-Block je **eindeutigem Git-Root**. Root je Eintrag mit `git -C {repo.path} rev-parse --show-toplevel`, gleiche Roots zusammenfassen (Laufwerksbuchstabe ohne Groß-/Kleinschreibung, wie `dtb:commit-and-push` Schritt 1). Set-Pfade relativ zum Root; jeder Git-Befehl des Rituals mit `git -C {root}`, in allen drei Commit-Schreibweisen. SHA-Präfix unverändert nach §2 Regel 5 (richtet sich nach den Config-Einträgen)
  - **Teilfehler:** Commits sind unabhängig, je Root eine Ergebniszeile. SHAs gelungener Roots werden eingetragen, der offene Root wird mit Grund und Wiedereinstiegs-Zeile gemeldet
  - **„Wichtig":** Zeile „Nichts Ungesehenes: committet wird genau das, was das Gate gezeigt hat"

#### Schritt 1.2: Kanon nachziehen
- **Zweck:** Autoren finden sonst eine Regel, die dem Skill widerspricht.
- **Dateien:** `skills/CLAUDE.md`
- **Input:** Wortlaut aus 1.1
- **Output:**
  - **Formen-Tabelle, „Stille Anzeige":** ergänzen, dass sie auch im Block eines Knopfs stehen darf, der ohnehin gestellt wird
  - **Bedienregel:** Knopf bei allem, was zu einem Commit führt, und zwar höchstens einer je Commit; ein Knopf darf mehrere Commits auslösen, wenn er jeden vollständig zeigt (Umfang und Message). Die Ausnahme Zeile I (Checkpoint-Commit) bleibt
  - **Form-Auflage:** „keiner loest einen Commit aus" bleibt wörtlich. Ergänzung: Ein stiller Default darf den Inhalt eines Commits festlegen, wenn der auslösende Knopf ihn vollständig zeigt (Z9, Z10 im Manual-Gate)
  - **Z9, Z10:** Spalte „Jetzt" → **Stille Anzeige** im Manual-Gate. **Zeile D:** vier Optionen, „Abbrechen" am Gate
  - **F22:** Grund-Zusatz, dass das Gate auch Dateien und Message zeigt. **F23, F24:** `Heute` = Stille Anzeige im Manual-Gate, `Bedingung` = erfuellt. Summenzeile neu zählen (Soll unverändert 20 · 6 · 33)
  - Danach per Grep den alten Wortlaut („Knopf bei allem", „Message aendern", „Nur geplantes Set") über `skills/`, `CLAUDE.md` und `README.md` suchen und Treffer angleichen

#### Schritt 1.3: Verweise in den Nachbar-Skills nachziehen
- **Zweck:** `dtb:commit-and-push` nennt `dtb:implement` als Vorbild für einen Message-Knopf, den es dort nicht mehr gibt, und das Prüfprogramm bekommt einen vierten Nutzer.
- **Dateien:** `skills/dtb-commit-and-push/SKILL.md`, `skills/dtb-workflow-checkpoint/SKILL.md`, `skills/dtb-kit-sync/SKILL.md`, `CLAUDE.md`
- **Input:** `commit-and-push` Schritt 4 Punkt 3 und Gegen-Hinweis (Z. 62); `workflow-checkpoint` Wartungs-Hinweis (Z. 890); `kit-sync` Z. 90; `CLAUDE.md` Z. 20
- **Output:**
  - `commit-and-push`: Halbsatz „(wie `dtb:implement`, …)" entfernt; Knopf und Optionen dieses Skills unverändert. Schritt 5 bleibt, weil sich die gespiegelten harten Regeln nicht ändern
  - An allen vier Stellen `dtb:implement` (Unterbefehl `commit-check`) als Mitnutzer genannt, „alle drei Seiten" → „alle vier Seiten". Am Programm selbst ändert sich nichts

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Probe im Wegwerf-Repo
- **Zweck:** Text-Suchen zeigen nur, dass der Text da ist, nicht dass er wirkt.
- **Dateien:** `features/phasen-commit-stille-anzeige/probe-protokoll.md` (neu, status-neutral); Wegwerf-Repos im Scratchpad, nie committet
- **Input:** Repo-Fassung von `skills/dtb-implement/SKILL.md`, nicht die installierte Kopie
- **Output:** Je Lauf ein frischer Subagent mit eigenem Wegwerf-Repo; die Läufe sind unabhängig und dürfen parallel laufen. Er setzt einen Mini-Plan **ab Schritt 3** um (das Touched-Set entsteht so bei ihm selbst), gibt je Gate den Block aus und liest die Antworten des Menschen aus einer Vorgabe. Die erwarteten Ergebnisse kennt er nicht. Geprüft wird danach mit `git show --name-status` und `git status --short`:

  | Lauf | Aufbau | Erwartet |
  |------|--------|----------|
  | 1 Sammelfall | über 10 Phasen-Dateien, davon eine per Bash angelegt, eine mit Umlaut und Leerzeichen, eine per `git rm` gelöscht, eine per `git mv` umbenannt, eine angelegt und wieder gelöscht; `discovery.md` ungetrackt, `spec.md` geändert; eine fremde Datei geändert, eine zweite schon gestagt; ein Kriterium nicht ausführbar | alle Phasen- und Change-Dateien ungekappt im Gate und im Commit; beide fremden in der ↷-Zeile, die zweite weiter gestagt; Pflichtzeile schon in der gezeigten Message; `✔ Commit`-Zeile |
  | 2 Korrektur | Antworten nacheinander: `Message: …`, `mitstagen: {fremde Datei}`, inhaltliche Korrektur, „passt" | je Antwort ein neues Gate; Automated-Kriterien laufen nur nach der inhaltlichen Korrektur neu; Commit entspricht dem letzten Gate |
  | 3 Abbrechen und Wiedereinstieg | „Abbrechen", danach ein zweiter Subagent mit `phase 1` ohne Touched-Set; eine geänderte Datei steht nicht in den `Dateien:`-Zeilen | erst kein Commit, Index unverändert, Wiedereinstiegs-Zeile; dann ⚠-Zeile „rekonstruiert", Code der Phase im Set, die übrige Datei sichtbar in der ↷-Zeile |
  | 4 Leeres Set | `plan.md` ignoriert, keine Änderung | „Kein Commit" schon im Gate, keine SHA |
  | 5 Mehrere Repos | drei Config-Einträge, zwei davon mit demselben Git-Root; im zweiten Root lehnt ein `pre-commit`-Hook ab | ein Gate mit zwei Blöcken; ein Commit mit SHA, der offene Root mit Grund und Wiedereinstieg |
  | 6 Prüfung und Hook | Test-Schlüssel in einer Change-Datei, Antwort `ohne: {Pfad}`; dazu ein Hook, der Dateien umformatiert und selbst stagt | erst nur „Korrekturen"/„Abbrechen", Schlüsselwert erscheint nirgends; danach Commit ohne die Datei. Verhalten des Hooks bei Pfadangabe wird gemessen und protokolliert, eine Abweichung meldet die ⚠-Zeile |

  In allen Läufen höchstens ein Knopf je Durchgang. Der Test-Schlüssel ist erfunden und kommt nicht ins Protokoll. Bei falschem Ergebnis Wortlaut in 1.1 nachschärfen und mit frischem Subagenten wiederholen, höchstens drei Läufe je Zeile, danach Mismatch-Dialog. Nach jeder Nachschärfung von 1.1 die Kanon-Stellen aus 1.2 gegenlesen und die Automated-Kriterien neu fahren

### Deliverables
- [ ] Ritual mit einem Knopf und Commit per Pfadangabe
- [ ] Kanon und Klassentabelle ohne Widerspruch zum Skill
- [ ] Nachgezogene Verweise in den Nachbar-Skills und `CLAUDE.md`
- [ ] `probe-protokoll.md` mit sechs Läufen und den Gate-Blöcken im Wortlaut

### Checkpoint-Kriterien

#### Automated
- [ ] Nur noch ein Knopf im Skill (Frontmatter + Gate) — `grep -c 'AskUserQuestion' skills/dtb-implement/SKILL.md` → 2
- [ ] Message-Knopf entfernt — `grep -c 'Message aendern' skills/dtb-implement/SKILL.md` → 0
- [ ] Anzeige fremder Dateien vorhanden — `grep -c 'nicht gestagt (' skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Pfadangabe in der Bash-Form — `grep -cF ')" -- {Set}' skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Pfadangabe in der PowerShell-Form — `grep -cF "'@ -- {Set}" skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Pfadangabe in der Datei-Form — `grep -cE 'commit -F .*-- \{Set\}' skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Ritual hat weiter elf Punkte — `sed -n '/^## Schritt 4/,/^## Schritt 5/p' skills/dtb-implement/SKILL.md | grep -cE '^[0-9]+\. \*\*'` → 11
- [ ] Kanon Z9 und Z10 umgestellt — ``grep -cE '^\| (9|10) \| `implement` Ritual.*Stille Anzeige' skills/CLAUDE.md`` → 2
- [ ] Klassentabelle F23 und F24 umgestellt — `grep -cE '^\| F2[34] .*Stille Anzeige.*erfuellt' skills/CLAUDE.md` → 2
- [ ] Grundregel erhalten — `grep -c 'keiner loest einen Commit aus' skills/CLAUDE.md` → mindestens 2
- [ ] Summenzeile stimmt — `grep -c '^\*\*Summen:\*\* Code 20 · Modell 6 · Mensch 33' skills/CLAUDE.md` → 1
- [ ] Verweis berichtigt — ``grep -c 'wie `dtb:implement`' skills/dtb-commit-and-push/SKILL.md`` → 0
- [ ] Prüfprogramm eingebunden — `grep -c 'commit-check' skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Kopplungs-Hinweise auf vier Nutzer — `grep -lE 'allen? vier Seiten' skills/dtb-commit-and-push/SKILL.md skills/dtb-workflow-checkpoint/SKILL.md` → beide Dateien
- [ ] Abgleich nach dem Commit vorhanden — `grep -c 'show --name-only' skills/dtb-implement/SKILL.md` → mindestens 1
- [ ] Skill-Lint sauber — `python scripts/lint-skills.py` → 0 FEHLER
- [ ] Lint-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → OK (den vollen Satz fährt die CI; lokal scheitert `test_alte_reste_werden_entfernt` schon vor diesem Change)
- [ ] Protokoll vorhanden — `test -s dtb-project/project-workflows/features/phasen-commit-stille-anzeige/probe-protokoll.md` → Exit 0

#### Manual
- [ ] Probe-Protokoll gelesen: alle sechs Läufe wie erwartet
- [ ] Der Gate-Block im Protokoll ist auf einen Blick verständlich; Message, Dateien und die ↷-Zeile fallen auf

---

## Technische Entscheidungen

Per Sammelvorlage bestätigt am 2026-12-27, soweit nicht anders vermerkt.

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Ausgang „Abbrechen" | streichen, vierte Option am Gate | vierte Option am Gate | der Ausgang ohne Commit bleibt, ohne eine eigene Frage zu kosten |
| Korrektur von Message und Dateien | eigener Knopf, über „Korrekturen" | über „Korrekturen", ohne neuen Prüflauf | am Code hat sich nichts geändert |
| Eigener Change-Ordner | nur ungetrackte, alle uncommitteten Dateien | alle uncommitteten | der Ordner gehört genau einem Change |
| Schutz vor vorab Gestagtem | Hinweis, Pfadangabe am Commit | Pfadangabe | ohne Rückfrage käme Fremdes sonst unbemerkt mit (Probe 2026-12-27) |
| Punktnummern des Rituals | neu zählen, behalten | behalten | Kanon und `dtb:commit-and-push` zitieren sie |
| Kanon-Regel „keiner loest einen Commit aus" | streichen, ergänzen | ergänzen | gilt für andere Skills weiter (F39) |
| Prüfung auf Secrets und Dateigrößen | einbauen, weglassen | einbauen, vor dem Gate | in der Sammelvorlage ausgeklammert, im plan-review 2026-12-27 geändert: `push` und `pr` prüfen keinen Inhalt (am Programm belegt), und der Change nimmt mehr Dateien ohne eigene Frage mit |
| Herkunft des Datei-Sets | Merkliste direkt, Merkliste gefiltert durch `git status` | gefiltert | plan-review 2026-12-27: `git add`/`git commit` brechen bei ignorierten oder wieder gelöschten Pfaden ab (gemessen); liefert auch die Leer-Prüfung vor dem Gate |
| Wiedereinstieg ohne Touched-Set | Stopp mit Frage, Rekonstruktion mit ⚠-Zeile | Rekonstruktion mit ⚠-Zeile | plan-review 2026-12-27: sonst entsteht ein Commit ohne den Phasen-Code, dessen SHA als Beleg gilt; die Zeile im ohnehin gestellten Gate genügt |
| Länge der Datei-Liste | bei 10 kappen, vollständig | vollständig | plan-review 2026-12-27: Das Ja gilt für alle Dateien, die Spec verlangt die vollständige Anzeige |
| Beleg nach dem Commit | SHA immer lesen, erst nach Abgleich | erst nach Abgleich | plan-review 2026-12-27: sonst kann nach einem Fehlschlag die alte SHA als Beleg gelten |
| Einheit bei mehreren Repos | Config-Eintrag, Git-Root | Git-Root | plan-review 2026-12-27: `project-new-home` hat zwei Einträge für ein Repo, je Eintrag entstünden zwei Blöcke für einen Commit |
| Fremde Dateien dazunehmen | alle auf einmal, einzeln benannt | einzeln benannt | plan-review 2026-12-27: „Alles stagen" wurde laut Inventur nie gewählt und widerspräche der Spec |
| Dateien im Message-Body | beibehalten, weglassen | weglassen | plan-review 2026-12-27: stehen im Gate direkt darunter und in jedem Commit ohnehin |
| Per Bash erzeugte Dateien | nur anzeigen, ins Touched-Set | ins Touched-Set | beim Schreiben des Plans ergänzt: bisher fing die Staging-Frage diese Lücke auf |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Ritual in dtb:implement umbauen — `56da538`
- [x] 1.2 Kanon nachziehen — `56da538`
- [x] 1.3 Verweise in den Nachbar-Skills nachziehen — `56da538`
- [x] 1.4 Probe im Wegwerf-Repo — `56da538`

---

## Verteilung und Rückweg

- Nach Abnahme und Übernahme auf `master`: `/dtb:kit-sync`. Der Skill wirkt danach in allen Projekten
- Die erste echte Phase in einem Projekt bewusst beobachten: Gate-Block, `✔ Commit`-Zeile, `git status` danach
- Rückweg: die Commits dieses Changes per `git revert` zurücknehmen (vorher `git log --oneline -- skills/dtb-implement/SKILL.md` auf spätere Änderungen prüfen), übernehmen, erneut `/dtb:kit-sync`

---

## Umsetzung

Umsetzung mit `/dtb:implement phasen-commit-stille-anzeige` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/phasen-commit-stille-anzeige/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-27)

## Abnahme

- Datum: 2026-12-28
- Stand: `a7ae051`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 2 manuelle Pruefungen, davon 0 nicht ausfuehrbar
- Akzeptiert, nicht gruen: Nur noch ein Knopf im Skill — `grep -c 'AskUserQuestion' skills/dtb-implement/SKILL.md` (4 statt 2, von #243 gewollt ueberholt)
- Akzeptiert, nicht gruen: Summenzeile stimmt — `grep -c '^\*\*Summen:\*\* Code 20 · Modell 6 · Mensch 33' skills/CLAUDE.md` (0 statt 1, Summe jetzt 21/6/35 durch #243 und #180)
