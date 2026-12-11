# Implementierungsplan: Frage-Stellen-Inventur

**Erstellt:** 2026-12-04
**Feature-Spec:** `features/frage-stellen-inventur/spec.md`
**Geschaetzte Dauer:** ca. 4 h
**Status:** Reviewed (plan-review 2026-12-04: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Abschnitt „Drei Klassen je Frage-Stelle" in `skills/CLAUDE.md` | ca. 170 min (davon Schritt 1.1 ca. 60 min) | Geplant |
| Phase 2 | Verweise berichtigen und drei INBOX-Entwürfe ablegen | ca. 75 min | Geplant |

---

## Ist-Analyse

> Ergebnis der Codebase-Research (Quelle: `discovery.md` oder Scan). Kompakt, keine Prosa. Bei Neubau: eine Zeile „keine betroffenen Bestandsmodule (Neubau)".

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| dtb-project/project-workflows/features/frage-stellen-inventur/inventur.md | 41 Stellen mit `Skill:Zeile`, Ziel-Klasse und Beleg (Stand Commit `563e353`); keine Angabe „heute"; Mismatch-Dialog fehlt. Bleibt unverändert |
| dtb-project/project-workflows/features/frage-stellen-inventur/auswahlfragen-zaehlen.py | Zählskript, nur lesend. Bleibt unverändert |
| skills/CLAUDE.md | 684 Zeilen. `## Rueckfragen-Defaults (Veto-Form)` mit `### Die vier Formen`, `### Feste Zeilen`, `### Verbindliche Zuordnung (v1)`, `### Laufzeit-Autarkie`; danach `## Zwei-Becken-Regel`. Quellen-Verweis im Einleitungsabsatz zeigt auf `features/rueckfragen-erhebung/erhebung.md` (veraltet, Datei liegt unter `archive/rueckfragen-erhebung/`). Absatz „Bewusst beim Menschen" nennt Z5, Z6, Z8, Z12, Überschreib-Fragen, Z17 |
| skills/dtb-idea/SKILL.md | Stellen 1–2. Nur lesen |
| skills/dtb-idea-review/SKILL.md | Stellen 3–5. Nur lesen |
| skills/dtb-feature-discover/SKILL.md | Stellen 6–11. Nur lesen |
| skills/dtb-feature-plan/SKILL.md | Stellen 11–13. Nur lesen |
| skills/dtb-impl-plan/SKILL.md | Stellen 13–15. Nur lesen |
| skills/dtb-plan-review/SKILL.md | Stellen 14, 16–18. Nur lesen |
| skills/dtb-implement/SKILL.md | Stellen 19–24, dazu `**Mismatch-Handling (Plan ≠ Realitaet):**` (Optionen 1/2/3) und „Kein autonomer Durchlauf". Nur lesen |
| skills/dtb-impl-review/SKILL.md | Stellen 25–29. Nur lesen |
| skills/dtb-workflow-checkpoint/SKILL.md | Stellen 30, 35–37. Nur lesen |
| skills/dtb-kit-sync/SKILL.md | Stellen 32–34. Nur lesen |
| skills/dtb-commit-and-push/SKILL.md | Stellen 38–40. Nur lesen |
| skills/dtb-archive/SKILL.md | Stelle 41. Nur lesen |
| skills/dtb-worker/SKILL.md | Stelle 31 (Merge-Folge der Worker-Schiene). Nur lesen |
| dtb-project/project-workflows/archive/rueckfragen-erhebung/ | `erhebung.md` vorhanden — Ziel des berichtigten Verweises |
| dtb-project/project-workflows/archive/rueckfragen-defaults/ | Vorläufer-Change. Nur lesen |
| dtb-project/project-workflows/INBOX.md | #199, #238, #180, #232, #231, #99 vorhanden. Wird in diesem Worktree NICHT beschrieben (Teil-Guard) |
| CLAUDE.md | Zeile „Rückfragen ohne Informationsgewinn …" unter „Conventions When Editing Skills" verweist auf den Kanon; Datei-Regel: keine Erläuterung, kein Datum |

Seit dem Stand der Inventur (`563e353`) ist keine Datei unter `skills/` geändert (`git diff --stat 563e353 HEAD -- skills/` leer, geprüft 2026-12-04).

---

## Phase 1: Abschnitt „Drei Klassen je Frage-Stelle"

### Ziel
`skills/CLAUDE.md` trägt die Einstufung als Regel: Prüffragen, Klassen, Tabelle mit „heute" und „Ziel (mit Bedingung)", Pflichten für Autoren.

### Schritte

#### Schritt 1.1: Stellen-Abgleich (nur lesend)
- **Zweck:** Jede Stelle bekommt einen Schritt-Namen statt einer Zeilennummer und ihre Form „heute"; übersehene Stellen fallen vor dem Schreiben auf (Lektion: vor dem Umbau einer Rückfrage nachsehen, wo sie wirklich gestellt wird).
- **Dateien:** liest die zwölf Skills der Kette und `skills/dtb-worker/SKILL.md`; schreibt die Arbeitsliste nach `features/frage-stellen-inventur/stellen-abgleich.md`
- **Input:** `inventur.md` (Tabelle mit 41 Zeilen), Kanon „Verbindliche Zuordnung (v1)" und Absatz „Bewusst beim Menschen"
- **Erste Handlung (Stand-Gegenprobe):** `git diff --name-only 563e353 master -- 'skills/dtb-*'` ist leer. Die Inventur beschreibt die Skills im Stand `563e353`; zeigt der Befehl Dateien (ein Nachbar-Change ist auf master gelandet), die Stellen dieser Skills im Abgleich gegen den neuen Wortlaut lesen und die Abweichung in der Arbeitsliste vermerken.
- **Was zählt als Frage-Stelle (Festlegung plan-review 2026-12-04):** jede Stelle, an der ein Skill anhält und auf eine Antwort oder Entscheidung des Menschen wartet — auch ohne Fragezeichen, also auch Stopp-Punkte und Fehlerpfade der Bauart „Optionen: (1) … (2) …", „Nutzer entscheidet", „zeigen und fragen" (die Inventur führt mit Nr. 38 und 40 schon zwei solche Stopps).
- **Suchbefehl (aus dem Projekt-Root, ein Befehl):**
  `grep -n -E '[?]|AskUserQuestion|Knopf|Textzeile|Sammelliste|[Bb]estaetig|Nutzer entscheidet|Optionen:|[(]Ja /|Rueckfrage|fragen|warte|stoppen' skills/dtb-{idea,idea-review,feature-discover,feature-plan,impl-plan,plan-review,implement,impl-review,workflow-checkpoint,kit-sync,commit-and-push,archive,worker}/SKILL.md`
  (Probelauf 2026-12-04: 258 Trefferzeilen.) **Positivprobe vor der Auswertung:** Der Befehl muss in `skills/dtb-kit-sync/SKILL.md` die Zeilen „Buendel 1 — unkritisch" und „Buendel 2 — einzeln bestaetigen" treffen, in `skills/dtb-implement/SKILL.md` die Zeilen „stoppen und auf Feedback warten", „Optionen: (1) anpassen und fortfahren" und „Nutzer entscheidet", in `skills/dtb-commit-and-push/SKILL.md` die Zeilen „non-fast-forward" und „kein Tracking-Branch". Fehlt ein Treffer, ist der Befehl verdächtig, nicht der Skill — erst dann gilt „kein weiterer Fund" als Befund.
- **Kanon-Gegenprobe:** Jede Zeile der „Verbindlichen Zuordnung (v1)" (Z1–J) und jeder Eintrag aus „Bewusst beim Menschen", dessen Skill zu den zwölf gehört, hat in der Arbeitsliste eine Zeile oder den Vermerk „stille Anzeige, keine Frage".
- **Regel für neu gefundene Stellen:** Jede Stelle, die in der Inventur fehlt, bekommt das Ziel `Mensch` (Regel für Unsicheres) und im Grund den Vermerk „ergänzt 2026-12-04, ohne Beleg" — kein neues Klassen-Urteil ohne Auszählung. **Stopp-Schwelle:** Finden Suchbefehl und Gegenprobe mehr als fünf weitere Stellen über die vier bekannten hinaus (Mismatch-Dialog, 3x3-Stopp, „non-fast-forward", „kein Tracking-Branch"), anhalten und den Menschen fragen (Mismatch-Block von `dtb:implement`), statt die Tabelle weiterzuschreiben.
- **Output:** Arbeitsliste als Tabelle mit denselben Spalten wie die spätere Kanon-Tabelle (`#` mit Präfix `F`, Skill · Stelle mit Schritt-Name, Heute, Ziel, Bedingung, Grund) plus zwei Arbeitsspalten, die nicht in den Kanon wandern: „Anker (wörtlich)" — der Suchtext, mit dem der Schritt-Name im Skill steht — und der Vermerk „Stelle noch vorhanden: ja/nein". `Heute` ist eine der Formen Freitext-Frage / Auswahlfrage (Frage mit festen Antworten im Text, z. B. „Alles archivieren? (Ja / Auswahl treffen / Abbrechen)") / Textzeile / Knopf / Sammelliste / Handbefehl — geschlossene Werteliste, keine Zelle enthält ein `|`; `Ziel` und der erste Entwurf von `Bedingung` und `Grund` kommen aus der Inventur (Spalten Klasse und Beleg) — die Arbeitsliste ist die vollständige Vorlage der Tabelle (plan-review 2026-12-04). Dazu der Mismatch-Dialog als `F42` und jede weitere Stelle, die Suchbefehl oder Kanon-Gegenprobe zeigen und die in der Inventur fehlt — bekannt sind bereits der 3x3-Stopp in `implement` sowie „non-fast-forward" und „kein Tracking-Branch" in `commit-and-push`. Jede Abweichung von den 41 Zeilen wird in der Arbeitsliste begründet, ebenso das Ergebnis der Kanon-Gegenprobe.

#### Schritt 1.2: Gerüst des Abschnitts
- **Zweck:** Die Regel steht, bevor die Tabelle gefüllt wird.
- **Dateien:** `skills/CLAUDE.md` — neue Unterüberschrift `### Drei Klassen je Frage-Stelle (heute / Ziel)` am Ende von `## Rueckfragen-Defaults (Veto-Form)`, unmittelbar vor `## Zwei-Becken-Regel`
- **Input:** Spec (Scope „Enthalten"), Discovery
- **Output:** Absätze: Zweck in zwei Sätzen; die drei Prüffragen; die drei Klassen mit fester Schreibweise `Code`, `Modell`, `Mensch` (Klasse „Modell urteilt": Größe des Modells offen, die Inventur nennt sie „kleines Modell" — ein Satz dazu im Abschnitt); Bedeutung von „heute" und „Ziel"; der Satz „Ein Ziel ändert kein Verhalten, solange seine Bedingung nicht erfüllt ist"; Regel für Unsicheres; Autoren-Pflicht; Pflege-Pflicht; Hinweis „Urteil, keine Messung" mit Datum 2026-12-02, Stand `563e353` und Verweis auf `dtb-project/project-workflows/archive/frage-stellen-inventur/inventur.md`; „noch nicht eingestuft" als **Restmenge** — „alle Skills außer den zwölf untersuchten gelten als noch nicht eingestuft", als Beispiele mit bekannter Frage-Stelle `feature-fast`, `task`, `bug-report`, `debug-plan`, `worker`, `pane-start`, `lesson-curate`, `idea-triage`, `workflow-resume`, `feature-start`; dazu der Halbsatz, dass `worker` nur mit der Merge-Folge (`F31`) in der Tabelle steht und sonst nicht untersucht ist (plan-review 2026-12-04). Jede Prüfphrase steht auf einer Zeile (Grep-Kriterien unten).
- **Schreibweise (plan-review 2026-12-04):** Der Abschnitt schreibt „ae/ue/oe/ss" wie die umgebende Sektion „Rueckfragen-Defaults" (dort z. B. „zulaessig", „Rueckfrage"), keine Umlaute — das gilt für Regeltext und Tabelle, also auch für die Spalten der Arbeitsliste, die in den Kanon wandern (z. B. „Buendelung am Ende geplant", „erfuellt").
- **Drei Klarstellungen (plan-review 2026-12-04):**
  - **Definition:** ein Satz, was eine Frage-Stelle ist — jede Stelle, an der ein Skill anhält und auf eine Antwort oder Entscheidung des Menschen wartet, auch ohne Fragezeichen (Stopp-Punkte, Fehlerpfade).
  - **Vorrang:** Für die Form „heute" gilt die „Verbindliche Zuordnung (v1)"; weicht die neue Tabelle ab, ist sie zu berichtigen. Wo eine Stelle dort einen Schlüssel hat (Z1–J), nennt die Spalte `Skill · Stelle` ihn.
  - **Lebenszyklus einer Zeile:** Wird eine Stelle umgebaut, bleibt ihre Zeile stehen. `Heute` bekommt den neuen Stand (z. B. „Stille Anzeige" oder „entfallen"), `Bedingung` wird „erfüllt". Gestrichen wird keine Zeile. Wer eine Zeile ergänzt oder ein Ziel ändert, zählt die Summenzeile neu.

#### Schritt 1.3: Bedingungen in der Arbeitsliste gegen den Kanon prüfen
- **Zweck:** Kein Ziel widerspricht still einer heute gültigen Regel — geprüft, bevor etwas in der Regel-Datei steht.
- **Dateien:** `features/frage-stellen-inventur/stellen-abgleich.md` (Spalten `Bedingung` und `Grund`)
- **Input:** Arbeitsliste aus 1.1; Absatz „Bewusst beim Menschen", Form-Auflage („keiner loest einen Commit aus"), `### Kopplungsregel: Meldeform folgt Vergleichsschaerfe`, „Kein autonomer Durchlauf" in `skills/dtb-implement/SKILL.md`, `## Autonomie-Regel (dtb:worker)`
- **Output:** Jede Zeile mit Ziel `Code` oder `Modell` nennt eine prüfbare Bedingung in Worten; liegt das Ziel quer zu einer der genannten Regeln, nennt die Bedingung diese Regel beim Namen. Für `Modell` steht mindestens „Eval-Set belegt das Urteil"; INBOX-Nummern nur als Zusatz, wo ein Eintrag existiert (#199, #238, #180, #232, #231). Spalte `Bedingung` trägt `—`, wenn Ziel `Mensch` ist — auch beim Manual-Gate (`F22`): dort nennt der `Grund` die geplante Form-Änderung, „Buendelung am Ende geplant, liegt quer zu ‚Kein autonomer Durchlauf' (Entwurf 2)". `Grund` höchstens ein Halbsatz; Zählwerte nur als Verweis auf die Inventur.

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen. **Die Arbeitsliste ist hier das Abnahme-Objekt:** Der Mensch liest sie und korrigiert Ziel, Bedingung und Grund, bevor die Tabelle in die Regel-Datei übertragen wird (plan-review 2026-12-04).

#### Schritt 1.4: Tabelle übertragen
- **Zweck:** Die bestätigte Arbeitsliste wird zur Tabelle im Kanon — reine Übertragung, kein neues Urteil.
- **Dateien:** `skills/CLAUDE.md` (im neuen Abschnitt)
- **Input:** bestätigte Arbeitsliste (nach dem 3x3-Feedback)
- **Output:** Tabelle `| # | Skill · Stelle | Heute | Ziel | Bedingung | Grund |`, inhaltsgleich mit der Arbeitsliste. `#` ist die Nummer der Inventur mit dem Präfix `F` (`F1`–`F41`; Mismatch-Dialog `F42`, ergänzte Stellen fortlaufend) — das Präfix trennt die Zeilen von den Schlüsseln Z1–J der „Verbindlichen Zuordnung". Spalte `Ziel` trägt genau einen der drei Klassen-Namen. Darunter die Zeile `**Summen:** Code {n} · Modell {n} · Mensch {n}`.

#### Schritt 1.5: Selbstprüfung des neuen Texts
- **Zweck:** Der neue Abschnitt hält die Regeln ein, die er aufstellt (Lektion: eigenen neuen Text gegen die Fehlerklasse prüfen, die er beseitigt; Regeltext auf innere Widersprüche lesen).
- **Dateien:** `skills/CLAUDE.md` (Korrekturen im neuen Abschnitt), `features/frage-stellen-inventur/stellen-abgleich.md` (Abschnitt `## Selbstpruefung`)
- **Input:** fertiger Abschnitt, bestätigte Arbeitsliste
- **Output:** Abgleich Zeile für Zeile gegen die Arbeitsliste (alle Spalten); Summenzeile nachgezählt und an einer Stichprobe der gezählten Zeilen geprüft; keine Zeilennummer im Abschnitt; die bestehenden Abschnitte der Datei sind im Wortlaut unverändert. **Anker-Probe:** je Zeile den Anker aus der Arbeitsliste per `grep -c -F` im genannten Skill suchen (mindestens ein Treffer; kein Treffer → Schritt-Name berichtigen). Das Ergebnis steht als Abschnitt `## Selbstpruefung` in `stellen-abgleich.md`: Trefferzahl je Zeile, nachgezählte Summen, geprüfte Stichprobe — auch wenn nichts zu berichtigen war (plan-review 2026-12-04).

### Deliverables
- [ ] `features/frage-stellen-inventur/stellen-abgleich.md` (Arbeitsliste)
- [ ] Abschnitt `### Drei Klassen je Frage-Stelle (heute / Ziel)` in `skills/CLAUDE.md`

### Checkpoint-Kriterien

Die Befehle laufen aus dem Projekt-Root. `ABSCHNITT` steht für
`sed -n '/^### Drei Klassen je Frage-Stelle/,/^## Zwei-Becken-Regel/p' skills/CLAUDE.md`.

#### Automated
- [ ] `grep -c '^### Drei Klassen je Frage-Stelle' skills/CLAUDE.md` ergibt `1`
- [ ] `ABSCHNITT | grep -c -E '^[|] F[0-9]+ [|]'` ergibt `N` (mindestens `42`), und `grep -c -E '^[|] F[0-9]+ [|]' dtb-project/project-workflows/features/frage-stellen-inventur/stellen-abgleich.md` ergibt dasselbe `N`
- [ ] `ABSCHNITT | grep -oE '^[|] F[0-9]+' | grep -oE '[0-9]+' | sort -n | diff - <(seq 1 N)` ist leer (Kennungen `F1` bis `FN` lückenlos, kein Doppel)
- [ ] `ABSCHNITT | grep -c -E '[a-z-]+:[0-9]+'` ergibt `0` (keine Zeilennummer im Abschnitt)
- [ ] `ABSCHNITT | grep -c -E '[|] (Code|Modell) [|] *(—|–|-)? *[|]'` ergibt `0` (kein Ziel `Code` oder `Modell` ohne Bedingung — auch kein leeres Feld und kein kurzer Strich)
- [ ] `ABSCHNITT | grep -E '^[|] F[0-9]+ [|]' | grep -c -v -E '^[|] F[0-9]+ [|] [^|]+ [|] (Freitext-Frage|Auswahlfrage|Textzeile|Knopf|Sammelliste|Handbefehl|Stille Anzeige|entfallen) [|] (Code|Modell|Mensch) [|]'` ergibt `0` (Spalten `Heute` und `Ziel` tragen nur erlaubte Werte; keine Zelle enthält ein `|`)
- [ ] Die drei Zahlen aus `ABSCHNITT | grep -c '[|] Code [|]'`, `… '[|] Modell [|]'`, `… '[|] Mensch [|]'` stehen in dieser Reihenfolge in der Zeile, die `ABSCHNITT | grep '^[*][*]Summen:'` zeigt, und ihre Summe ergibt `N`
- [ ] `ABSCHNITT | grep -c 'noch nicht eingestuft'` ergibt mindestens `1`
- [ ] `ABSCHNITT | grep -c 'Urteil, keine Messung'` ergibt mindestens `1`
- [ ] `ABSCHNITT | grep -c 'archive/frage-stellen-inventur/inventur.md'` ergibt mindestens `1`
- [ ] `git diff --name-only $(git merge-base master HEAD) -- 'skills/dtb-*' dtb-project/project-workflows/INBOX.md` ist leer (ohne `..HEAD` — vergleicht den Arbeitsbaum, sieht also auch die noch nicht committete Phase)
- [ ] `git status --porcelain -- 'skills/dtb-*' dtb-project/project-workflows/INBOX.md` ist leer (fängt auch neue, ungetrackte Dateien)
- [ ] `git diff --numstat $(git merge-base master HEAD) -- skills/CLAUDE.md | cut -f2` ergibt `0` (keine gelöschte Zeile — die bestehenden Abschnitte sind im Wortlaut unverändert)
- [ ] `ABSCHNITT | wc -c` ergibt höchstens `12000` (Byte-Budget des Abschnitts; darüber die Spalte `Grund` kürzen)
- [ ] `ABSCHNITT | grep -c '[äöüÄÖÜß]'` ergibt `0` (Schreibweise ae/ue wie die umgebende Sektion)
- [ ] `grep -c '^## Selbstpruefung' dtb-project/project-workflows/features/frage-stellen-inventur/stellen-abgleich.md` ergibt `1`
- [ ] `python scripts/lint-skills.py` meldet `0 FEHLER`

#### Manual
- [ ] Der Mensch hat den Regeltext des Abschnitts gelesen und bestätigt: Definition, Prüffragen, Klassen, Regel für Unsicheres, der Satz „Ein Ziel ändert kein Verhalten …", Vorrang, Lebenszyklus, Autoren- und Pflege-Pflicht
- [ ] Der Mensch hat in der Arbeitsliste Ziel und Bedingung aller Zeilen mit Ziel `Code` oder `Modell` gelesen und bestätigt, dazu jede Zeile, deren Bedingung oder Grund eine bestehende Regel nennt (Skill, Schritt-Name und Form „heute" deckt die mechanische Prüfung in 1.5)

---

## Phase 2: Verweise berichtigen und INBOX-Entwürfe ablegen

### Ziel
Der Kanon zeigt auf gültige Orte, die Haupt-`CLAUDE.md` kennt den neuen Abschnitt, und die drei Lücken der Reihenfolge liegen als fertige Entwürfe für den Orchestrator bereit.

### Schritte

#### Schritt 2.1: Veralteten Quellen-Verweis berichtigen
- **Zweck:** Der Einleitungsabsatz von `## Rueckfragen-Defaults (Veto-Form)` zeigt auf den Archiv-Ort der Erhebung.
- **Dateien:** `skills/CLAUDE.md` (eine Zeile)
- **Input:** `dtb-project/project-workflows/archive/rueckfragen-erhebung/erhebung.md` (vorhanden)
- **Output:** `features/rueckfragen-erhebung/erhebung.md` → `archive/rueckfragen-erhebung/erhebung.md`; sonst kein Wort des Absatzes geändert.

#### Schritt 2.2: Zeiger in der Haupt-CLAUDE.md
- **Zweck:** Wer die Konventionen liest, findet die Einstufung.
- **Dateien:** `CLAUDE.md` (Zeile „Rückfragen ohne Informationsgewinn …")
- **Input:** Überschrift des neuen Abschnitts
- **Output:** ein Halbsatz mit Verweis auf `skills/CLAUDE.md` → „Drei Klassen je Frage-Stelle"; keine Erläuterung, kein Datum (Regel der Datei).

#### Schritt 2.3: Drei INBOX-Entwürfe
- **Zweck:** Die Schritte 2, 4 (Rest) und 6 der empfohlenen Reihenfolge werden erfassbar, ohne dass dieser Worktree `INBOX.md` beschreibt.
- **Dateien:** `features/frage-stellen-inventur/inbox-entwuerfe.md` (neu)
- **Input:** `inventur.md` („Empfohlene Reihenfolge", „Befund zur Spec-Freigabe", Stellen 22–24), `INBOX.md`, `INBOX-BEFUNDE.md`, Ordnernamen in `archive/` (Stichwort-Abgleich, nur lesend)
- **Output:** drei Abschnitte `## Entwurf 1: …` bis `## Entwurf 3: …` im Stil der INBOX-Einträge (fetter Titel, Befund mit Fundstelle, Vorschlag, Nutzen, Abgrenzung, Herkunft „#239, Inventur 2026-12-02", Aufwand). Keine Nummern — die vergibt der Orchestrator. Je Entwurf die Abgrenzung zu den Treffern des Stichwort-Abgleichs (mindestens #180, #232, #199, Becken #220, wo zutreffend). Kopfzeile der Datei: „Eintrag durch den Orchestrator über den Hand-off". Jeder Entwurf trägt eine Zeile `Pflegt Tabellenzeile(n): F…` (welche Zeilen der Kanon-Tabelle die Umsetzung nachziehen muss). Am Ende der Datei ein Abschnitt `## Nachbar-Ideen und ihre Tabellenzeilen`: je bestehender Idee (#199, #238, #180, #232, #231) die betroffenen `F`-Zeilen — nur als Auskunft für den Orchestrator, die INBOX-Einträge selbst bleiben unverändert (plan-review 2026-12-04).

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] Berichtigter Verweis in `skills/CLAUDE.md`
- [ ] Zeiger in `CLAUDE.md`
- [ ] `features/frage-stellen-inventur/inbox-entwuerfe.md`

### Checkpoint-Kriterien

#### Automated
- [ ] `grep -c 'features/rueckfragen-erhebung/erhebung.md' skills/CLAUDE.md` ergibt `0`
- [ ] `grep -c 'archive/rueckfragen-erhebung/erhebung.md' skills/CLAUDE.md` ergibt mindestens `1`
- [ ] `grep -c 'Drei Klassen je Frage-Stelle' CLAUDE.md` ergibt `1`
- [ ] `grep -c '^## Entwurf [1-3]: ' dtb-project/project-workflows/features/frage-stellen-inventur/inbox-entwuerfe.md` ergibt `3`
- [ ] `grep -c 'Pflegt Tabellenzeile(n): F' dtb-project/project-workflows/features/frage-stellen-inventur/inbox-entwuerfe.md` ergibt `3`
- [ ] `grep -c '^## Nachbar-Ideen und ihre Tabellenzeilen' dtb-project/project-workflows/features/frage-stellen-inventur/inbox-entwuerfe.md` ergibt `1`
- [ ] `git diff --name-only $(git merge-base master HEAD) -- 'skills/dtb-*' dtb-project/project-workflows/INBOX.md` ist leer (ohne `..HEAD` — vergleicht den Arbeitsbaum, sieht also auch die noch nicht committete Phase)
- [ ] `git status --porcelain -- 'skills/dtb-*' dtb-project/project-workflows/INBOX.md` ist leer (fängt auch neue, ungetrackte Dateien)
- [ ] `git diff --numstat $(git merge-base master HEAD) -- skills/CLAUDE.md | cut -f2` ergibt `1` (genau eine gelöschte Zeile: der berichtigte Verweis aus 2.1)
- [ ] `git diff --numstat $(git merge-base master HEAD) -- CLAUDE.md | cut -f1,2` ergibt `1` und `1` (eine Zeile ersetzt)
- [ ] `git diff --name-only 563e353 master -- 'skills/dtb-*'` ist leer — sonst vor dem Phasen-Ende die Tabellenzeilen der gezeigten Skills neu abgleichen (Abweichung über den Mismatch-Block melden)
- [ ] `python scripts/lint-skills.py` meldet `0 FEHLER` und `python -m unittest discover -s scripts/tests` läuft grün

#### Manual
- [ ] Der Mensch hat die drei Entwürfe gelesen: Wortlaut und Abgrenzung passen

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Ort des Abschnitts | A: `###` am Ende von „Rueckfragen-Defaults" · B: eigene `##`-Sektion | A | Discovery: „bei den Rueckfragen-Defaults und nach deren Muster"; Skills verweisen auf die `##`-Überschrift, die unverändert bleibt |
| Angabe „heute" | A: Form der heutigen Antwort (geschlossene Werteliste: Freitext-Frage, Auswahlfrage, Textzeile, Knopf, Sammelliste, Handbefehl; nach einem Umbau zusätzlich Stille Anzeige, entfallen) · B: Klasse heute | A | An allen Stellen der Tabelle antwortet heute der Mensch; unterscheidend ist nur die Form (Kanon „Die vier Formen", dazu Freitext-Frage und Handbefehl) |
| Nummerierung der Zeilen | A: Nummern der Inventur behalten, mit Präfix `F` · B: neu zählen | A | Rückverfolgung zum Beleg; neue Stellen fortlaufend ab `F42`; das Präfix verhindert Verwechslung mit Z5, Z6, Z14 (plan-review 2026-12-04) |
| Bedingung | A: in Worten, INBOX-Nummer nur als Zusatz · B: nur INBOX-Nummer | A | Die drei neuen Einträge haben noch keine Nummer; Nummern veralten mit der Archivierung |
| Verweis auf die Inventur | A: Archiv-Ort · B: `features/`-Ort | A | Discovery; der Pfad stimmt erst nach `/dtb:archive`, bis dahin liegt die Datei unter `features/` — bewusst in Kauf genommen |
| Manual-Gate (Nr. 22) und „Kein autonomer Durchlauf" | A: Bedingung `—`, Hinweis im Grund · B: auch `Mensch`-Zeilen tragen eine Bedingung | A (plan-review 2026-12-04) | Regel „Mensch = `—`" bleibt einfach und prüfbar. Abweichung vom Spec-Wortlaut: Die Spec führt diese Regel unter „über die Bedingung auflösen"; da das Ziel `Mensch` bleibt, steht der Widerspruch im Grund |
| Ablage der INBOX-Entwürfe | A: eigene Datei · B: Abschnitt in `spec.md` | A | Spec bleibt bei Was/Warum; der Hand-off nennt eine Datei |
| Arbeitsliste aus 1.1 | A: vollständige Vorlage der Tabelle als Datei im Change-Ordner · B: nur Abweichungsliste, Tabelle direkt in den Kanon | A (plan-review 2026-12-04) | Der Mensch liest und korrigiert die Einstufung, bevor etwas in der Regel-Datei steht, und liest sie nur einmal; übersteht Kontextverlust; Prüfgrundlage für 1.5. Die Zwischendatei wandert mit ins Archiv |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (Automated-Kriterien der Phase gruen); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Stellen-Abgleich — `919003e`
- [x] 1.2 Gerüst des Abschnitts — `919003e`
- [x] 1.3 Bedingungen gegen den Kanon prüfen — `919003e`
- [x] 1.4 Tabelle übertragen — `919003e`
- [x] 1.5 Selbstprüfung des neuen Texts — `919003e`
- [x] 2.1 Quellen-Verweis berichtigen — `362a705`
- [x] 2.2 Zeiger in der Haupt-CLAUDE.md — `362a705`
- [x] 2.3 Drei INBOX-Entwürfe — `362a705`

---

## Umsetzung

Umsetzung mit `/dtb:implement Frage-Stellen-Inventur` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/frage-stellen-inventur/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

**In den Hand-off aufnehmen (Worktree, plan-review 2026-12-04):**
- `features/frage-stellen-inventur/inbox-entwuerfe.md` → drei neue Einträge in `INBOX.md` (Nummern vergibt der Orchestrator)
- Nach `/dtb:archive` prüfen, dass `dtb-project/project-workflows/archive/frage-stellen-inventur/inventur.md` existiert — der Kanon verweist dorthin, bis dahin ist der Verweis tot
- Abschnitt „Nachbar-Ideen und ihre Tabellenzeilen" aus `inbox-entwuerfe.md`: ob die Zeilen-Kennungen in #199, #238, #180, #232, #231 nachgetragen werden, entscheidet der Mensch beim Orchestrator

---

## Lektion-Kandidaten

- „Verweist eine Regel-Datei auf einen Beleg im Change-Ordner, gleich den Archiv-Ort eintragen — ein `features/`-Pfad veraltet mit `/dtb:archive` (Fund: Kanon ‚Rueckfragen-Defaults' zeigt noch auf `features/rueckfragen-erhebung/`)" (vorgemerkt 2026-12-04)

---

**Erstellt mit:** `/dtb:impl-plan`
