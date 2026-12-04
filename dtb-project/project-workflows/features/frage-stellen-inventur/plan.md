# Implementierungsplan: Frage-Stellen-Inventur

**Erstellt:** 2026-12-04
**Feature-Spec:** `features/frage-stellen-inventur/spec.md`
**Geschaetzte Dauer:** ca. 2 h
**Status:** Entwurf <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Abschnitt „Drei Klassen je Frage-Stelle" in `skills/CLAUDE.md` | ca. 80 min | Geplant |
| Phase 2 | Verweise berichtigen und drei INBOX-Entwürfe ablegen | ca. 40 min | Geplant |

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
- **Output:** Arbeitsliste mit je Stelle: Nummer der Inventur, Skill, Schritt-Name (Überschrift oder benannter Punkt im Skill), Form heute (Freitext-Frage / Textzeile / Knopf / Sammelliste / Handbefehl), Ziel-Klasse, Vermerk „Stelle noch vorhanden: ja/nein". Dazu der Mismatch-Dialog als Zeile 42 und jede weitere Stelle, die ein Grep über die zwölf Skills (Muster der Inventur: Fragezeichen, `AskUserQuestion`, „Knopf", „Textzeile", „Sammelliste", „Bestätigung") zeigt und die in der Inventur fehlt. Jede Abweichung von den 41 Zeilen wird in der Arbeitsliste begründet.

#### Schritt 1.2: Gerüst des Abschnitts
- **Zweck:** Die Regel steht, bevor die Tabelle gefüllt wird.
- **Dateien:** `skills/CLAUDE.md` — neue Unterüberschrift `### Drei Klassen je Frage-Stelle (heute / Ziel)` am Ende von `## Rueckfragen-Defaults (Veto-Form)`, unmittelbar vor `## Zwei-Becken-Regel`
- **Input:** Spec (Scope „Enthalten"), Discovery
- **Output:** Absätze: Zweck in zwei Sätzen; die drei Prüffragen; die drei Klassen mit fester Schreibweise `Code`, `Modell`, `Mensch` (Klasse „Modell urteilt": Größe des Modells offen, die Inventur nennt sie „kleines Modell" — ein Satz dazu im Abschnitt); Bedeutung von „heute" und „Ziel"; der Satz „Ein Ziel ändert kein Verhalten, solange seine Bedingung nicht erfüllt ist"; Regel für Unsicheres; Autoren-Pflicht; Pflege-Pflicht; Hinweis „Urteil, keine Messung" mit Datum 2026-12-02, Stand `563e353` und Verweis auf `dtb-project/project-workflows/archive/frage-stellen-inventur/inventur.md`; Liste „noch nicht eingestuft". Jede Prüfphrase steht auf einer Zeile (Grep-Kriterien unten).

#### Schritt 1.3: Tabelle schreiben
- **Zweck:** Eine Zeile je Stelle, knapp.
- **Dateien:** `skills/CLAUDE.md` (im neuen Abschnitt)
- **Input:** Arbeitsliste aus 1.1
- **Output:** Tabelle `| # | Skill · Stelle | Heute | Ziel | Bedingung | Grund |`. `#` ist die Nummer der Inventur (Mismatch-Dialog und ergänzte Stellen fortlaufend ab 42). Spalte `Ziel` trägt genau einen der drei Klassen-Namen. Spalte `Bedingung` trägt `—`, wenn Ziel `Mensch` ist. `Grund` höchstens ein Halbsatz; Zählwerte nur als Verweis auf die Inventur. Darunter die Zeile `**Summen:** Code {n} · Modell {n} · Mensch {n}`.

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Bedingungen gegen den Kanon prüfen
- **Zweck:** Kein Ziel widerspricht still einer heute gültigen Regel.
- **Dateien:** `skills/CLAUDE.md` (nur die Spalte `Bedingung` der neuen Tabelle)
- **Input:** Absatz „Bewusst beim Menschen", Form-Auflage („keiner loest einen Commit aus"), `### Kopplungsregel: Meldeform folgt Vergleichsschaerfe`, „Kein autonomer Durchlauf" in `skills/dtb-implement/SKILL.md`, `## Autonomie-Regel (dtb:worker)`
- **Output:** Jede Zeile mit Ziel `Code` oder `Modell` nennt eine prüfbare Bedingung in Worten; liegt das Ziel quer zu einer der genannten Regeln, nennt die Bedingung diese Regel beim Namen. Für `Modell` steht mindestens „Eval-Set belegt das Urteil"; INBOX-Nummern nur als Zusatz, wo ein Eintrag existiert (#199, #238, #180, #232, #231).

#### Schritt 1.5: Selbstprüfung des neuen Texts
- **Zweck:** Der neue Abschnitt hält die Regeln ein, die er aufstellt (Lektion: eigenen neuen Text gegen die Fehlerklasse prüfen, die er beseitigt; Regeltext auf innere Widersprüche lesen).
- **Dateien:** `skills/CLAUDE.md` (Korrekturen im neuen Abschnitt)
- **Input:** fertiger Abschnitt, Arbeitsliste aus 1.1
- **Output:** Abgleich Zeile für Zeile gegen die Arbeitsliste (Stelle, heute, Ziel); Summenzeile nachgezählt und an einer Stichprobe der gezählten Zeilen geprüft; keine Zeilennummer im Abschnitt; die bestehenden Abschnitte der Datei sind im Wortlaut unverändert.

### Deliverables
- [ ] `features/frage-stellen-inventur/stellen-abgleich.md` (Arbeitsliste)
- [ ] Abschnitt `### Drei Klassen je Frage-Stelle (heute / Ziel)` in `skills/CLAUDE.md`

### Checkpoint-Kriterien

Die Befehle laufen aus dem Projekt-Root. `ABSCHNITT` steht für
`sed -n '/^### Drei Klassen je Frage-Stelle/,/^## Zwei-Becken-Regel/p' skills/CLAUDE.md`.

#### Automated
- [ ] `grep -c '^### Drei Klassen je Frage-Stelle' skills/CLAUDE.md` ergibt `1`
- [ ] `ABSCHNITT | grep -c -E '^[|] [0-9]+ [|]'` ergibt die Zeilenzahl der Arbeitsliste (mindestens `42`)
- [ ] `ABSCHNITT | grep -c -E '[a-z-]+:[0-9]+'` ergibt `0` (keine Zeilennummer im Abschnitt)
- [ ] `ABSCHNITT | grep -c -E '[|] (Code|Modell) [|] — [|]'` ergibt `0` (kein Ziel ohne Bedingung)
- [ ] Die drei Zahlen aus `ABSCHNITT | grep -c '[|] Code [|]'`, `… '[|] Modell [|]'`, `… '[|] Mensch [|]'` stehen in dieser Reihenfolge in der Zeile, die `ABSCHNITT | grep '^[*][*]Summen:'` zeigt
- [ ] `ABSCHNITT | grep -c -E 'noch nicht eingestuft|Urteil, keine Messung|archive/frage-stellen-inventur/inventur.md'` ergibt mindestens `3`
- [ ] `git diff --name-only $(git merge-base master HEAD)..HEAD -- 'skills/dtb-*'` ist leer
- [ ] `python scripts/lint-skills.py` meldet `0 FEHLER`

#### Manual
- [ ] Der Mensch hat die Tabelle gelesen: Stelle, heute, Ziel und Bedingung stimmen je Zeile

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
- **Output:** drei Abschnitte `## Entwurf 1: …` bis `## Entwurf 3: …` im Stil der INBOX-Einträge (fetter Titel, Befund mit Fundstelle, Vorschlag, Nutzen, Abgrenzung, Herkunft „#239, Inventur 2026-12-02", Aufwand). Keine Nummern — die vergibt der Orchestrator. Je Entwurf die Abgrenzung zu den Treffern des Stichwort-Abgleichs (mindestens #180, #232, #199, Becken #220, wo zutreffend). Kopfzeile der Datei: „Eintrag durch den Orchestrator über den Hand-off".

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
- [ ] `git diff --name-only $(git merge-base master HEAD)..HEAD -- dtb-project/project-workflows/INBOX.md 'skills/dtb-*'` ist leer
- [ ] `python scripts/lint-skills.py` meldet `0 FEHLER` und `python -m unittest discover -s scripts/tests` läuft grün

#### Manual
- [ ] Der Mensch hat die drei Entwürfe gelesen: Wortlaut und Abgrenzung passen

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Ort des Abschnitts | A: `###` am Ende von „Rueckfragen-Defaults" · B: eigene `##`-Sektion | A | Discovery: „bei den Rueckfragen-Defaults und nach deren Muster"; Skills verweisen auf die `##`-Überschrift, die unverändert bleibt |
| Angabe „heute" | A: Form der heutigen Antwort · B: Klasse heute | A | An allen Stellen der Tabelle antwortet heute der Mensch; unterscheidend ist nur die Form (Kanon „Die vier Formen", dazu Freitext-Frage und Handbefehl) |
| Nummerierung der Zeilen | A: Nummern der Inventur behalten · B: neu zählen | A | Rückverfolgung zum Beleg; neue Stellen fortlaufend ab 42 |
| Bedingung | A: in Worten, INBOX-Nummer nur als Zusatz · B: nur INBOX-Nummer | A | Die drei neuen Einträge haben noch keine Nummer; Nummern veralten mit der Archivierung |
| Verweis auf die Inventur | A: Archiv-Ort · B: `features/`-Ort | A | Discovery; der Pfad stimmt erst nach `/dtb:archive`, bis dahin liegt die Datei unter `features/` — bewusst in Kauf genommen |
| Ablage der INBOX-Entwürfe | A: eigene Datei · B: Abschnitt in `spec.md` | A | Spec bleibt bei Was/Warum; der Hand-off nennt eine Datei |
| Arbeitsliste aus 1.1 | A: als Datei im Change-Ordner · B: nur im Gespräch | A | Übersteht Kontextverlust; Prüfgrundlage für 1.5 und das Review |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (Automated-Kriterien der Phase gruen); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [ ] 1.1 Stellen-Abgleich
- [ ] 1.2 Gerüst des Abschnitts
- [ ] 1.3 Tabelle schreiben
- [ ] 1.4 Bedingungen gegen den Kanon prüfen
- [ ] 1.5 Selbstprüfung des neuen Texts
- [ ] 2.1 Quellen-Verweis berichtigen
- [ ] 2.2 Zeiger in der Haupt-CLAUDE.md
- [ ] 2.3 Drei INBOX-Entwürfe

---

## Umsetzung

Umsetzung mit `/dtb:implement Frage-Stellen-Inventur` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/frage-stellen-inventur/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

## Lektion-Kandidaten

- „Verweist eine Regel-Datei auf einen Beleg im Change-Ordner, gleich den Archiv-Ort eintragen — ein `features/`-Pfad veraltet mit `/dtb:archive` (Fund: Kanon ‚Rueckfragen-Defaults' zeigt noch auf `features/rueckfragen-erhebung/`)" (vorgemerkt 2026-12-04)

---

**Erstellt mit:** `/dtb:impl-plan`
