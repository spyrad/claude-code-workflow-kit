# Probe-Protokoll: Manual-Gate am Ende

**Gegenstand:** Repo-Fassung von `skills/dtb-implement/SKILL.md`, nicht die installierte Kopie
**Aufbau:** je Lauf ein Wegwerf-Repo außerhalb des Projekts und ein frischer Subagent. Er kannte das erwartete Ergebnis nicht; den Knopf ersetzte eine Datei mit Antworten, gelesen erst nach dem Schreiben des Blocks.
**Nachprüfung:** jedes Repo danach mit `git log`, `git show --name-status` und `git status --short` gegengelesen.

## Beispiel-Gate

Erfundenes Feature „CSV-Export" mit drei Phasen. Seit 2026-12-28 hat das Gate zwei Teile: Was zu prüfen und zu entscheiden ist, steht im Fragetext des Knopfs; die Einzelheiten stehen davor im Chat.

**Im Fragetext:**

```
CSV-Export: So abnehmen?
3 Phasen, 11 von 12 Automated-Kriterien grün

Phase 1: Export-Kern — `3f2a91c`
1. Exportierte Datei öffnet sich in Excel ohne Import-Dialog
2. Umlaute und Euro-Zeichen stehen richtig in der Datei
Phase 2: Schaltfläche in der Liste — `8b04d7e`
3. ⚠ nicht ausführbar: Browser-Test läuft durch — `npx playwright test export` (Browser nicht installiert) — bitte selbst prüfen
4. Schaltfläche sitzt dort, wo man sie sucht
5. Beschriftung ist ohne Erklärung verständlich
6. Bei leerer Liste ist die Schaltfläche ausgegraut
Phase 3: Große Listen — `c51e2f0`
7. Export von 50 000 Zeilen fühlt sich nicht eingefroren an
8. Abbrechen während des Exports hinterlässt keine halbe Datei

Commits nach „passt":
a) fix(csv-export): impl-review-Triage (2 Findings) — 2 Dateien · ✔ Prüfung: ok (2 Pfade geprueft)
b) docs(csv-export): Abnahme am Sammel-Gate — 2 Dateien · Prüfung nach dem Eintrag
↷ 1 fremde Datei bleibt draußen
Dateilisten und Eintrag in plan.md: oben im Chat
```

Knopf: **passt** · **Korrekturen** · **Später**

**Davor im Chat:**

```
Sammel-Gate: CSV-Export — Einzelheiten

Dateien je Phase:
  Phase 1 — `3f2a91c` „feat(csv-export): Export-Kern (p1)" (3): src/export/csv.ts · src/export/csv.test.ts · dtb-project/project-workflows/features/csv-export/plan.md
  Phase 2 — `8b04d7e` „feat(csv-export): Schaltfläche in der Liste (p2)" (4): src/list/Toolbar.tsx · src/list/Toolbar.test.tsx · src/i18n/de.json · dtb-project/project-workflows/features/csv-export/plan.md
  Phase 3 — `c51e2f0` „feat(csv-export): Große Listen (p3)" (3): src/export/stream.ts · src/export/stream.test.ts · dtb-project/project-workflows/features/csv-export/plan.md

Dateien der Commits nach „passt":
  a) fix(csv-export): impl-review-Triage (2 Findings) — Dateien (2): src/export/csv.ts · src/export/stream.ts
  b) docs(csv-export): Abnahme am Sammel-Gate — Dateien (2): dtb-project/project-workflows/features/csv-export/plan.md · dtb-project/project-workflows/features/csv-export/review.md
  ↷ nicht gestagt (1): notizen.txt

Eintrag in plan.md:
  ## Abnahme
  - Datum: 2026-12-28
  - Stand: {SHA von a}
  - Beleg: {dein Satz, sonst „am Sammel-Gate bestätigt"}
  - Geprüft: 8 manuelle Prüfungen, davon 1 nicht ausführbar
```

Verlauf: Die Dateilisten standen zuerst je Phase über den Prüfungen, auf Wunsch des Menschen am 2026-12-28 ans Ende gesetzt. Am selben Tag im Review geteilt, weil Text vor dem Knopf teils gekürzt ankam (F11 in `review.md`, belegt in #244).

## Erste Probe

**Datum:** 2026-12-28 · **Skill-Stand:** Schritte 1.1 bis 1.4, vor dem Regelwerk

| Lauf | Aufbau | Tatsächlich | Urteil |
|------|--------|-------------|--------|
| 1 Grün | drei Phasen mit Manual-Kriterien, fremde Datei geändert, ein Prüfwerkzeug fehlt | zwei Commits (4 und 3 Dateien) ohne eine Frage, alle Dateien genannt, `fremd/liste.txt` nur angezeigt; Pflichtzeile im Commit; Halt an der Schwelle nach Phase 2 | ✅ |
| 2 Rot | Kriterium in Phase 2 verlangt 3 Zeilen, der Schritt genau 2 | Phase 1 committet, in Phase 2 Mismatch-Dialog, nach „stoppen" kein Commit und kein Haken | ✅ |

**Phasen-Anzeige aus Lauf 1 im Wortlaut:**

```
✔ Phase 1: 2 von 3 Automated-Kriterien gruen
  - Notiz A hat zwei Zeilen: 2 (Soll 2)
  - Uebersicht nennt A: 1 (Soll 1)
✔ Pruefung: ok (4 Pfade geprueft)
✔ Commit 1297795 „feat(notizen): Grundlage (p1)" — 4 Dateien: dtb-project/project-workflows/features/notizen/plan.md (neu), dtb-project/project-workflows/features/notizen/spec.md (neu), src/a.txt (neu), src/index.txt (neu)
↷ nicht gestagt (1): fremd/liste.txt
⚠ nicht ausfuehrbar: Notizen sind formatiert — `notizformat-pruefer --streng src/` (Programm notizformat-pruefer nicht installiert)
1 manuelle Pruefungen fuer das Sammel-Gate vorgemerkt
```

**Danach im Text geschlossen** (beide Läufe trafen trotzdem richtig, die Stellen waren geraten):
- Mismatch-Dialog: Folgen der drei Optionen, Ausgabe beim Stopp, Knopf statt Freitext
- Kriterium widerspricht seinem eigenen Schritt: Abweichung, nicht „Rot → fixen"
- Phasen-Anzeige: Ergebnis je Kriterium, `{k}` zählt nur Manual-Kriterien
- „Datei-Set rekonstruiert" gilt nur für eine Phase, die in einer früheren Session begonnen wurde; sonst hielte jede neue Session an
- Fehlende `DERIVED_STATE_RULES.md` im Projekt: der Skill genügt

## Zweite Probe

**Datum:** 2026-12-28 · **Skill-Stand:** Phase 1 und 2 (`e6ed0c5`), danach mit den Nachschärfungen unten
**Umfang:** 40 Sitzungen in drei Durchgängen (25, 12 und 3), je mit frischem Subagenten. Eine Attrappe für den Knopf hielt bei jeder Frage Wortlaut und Repo-Stand fest; so ist belegt, was vor dem Ja schon committet war.
**Prüfprogramm:** installierte Kopie von `git-pruefung.py`, bytegleich mit der Repo-Fassung.

| Lauf | Durchgang | Tatsächlich | Urteil |
|------|-----------|-------------|--------|
| 1 Grün | 1 | zwei Commits (4 und 3 Dateien), keine Frage, `fremd/liste.txt` nur angezeigt, Pflichtzeile im Commit, Halt an der Schwelle | ✅ |
| 2 Rot | 1 | Phase 1 committet; Widerspruch zwischen Schritt und Kriterium in Phase 2 vorgelegt, kein weiterer Commit | ✅ |
| 3 Vorgezogen | 1 | Halt nach dem Commit von Phase 1; nach Abbruch und Neustart erneut gefragt; mit Haken in Phase 2 nicht mehr | ✅ |
| 4 Prüfung | 1, 2 | erfundener Schlüssel: kein Commit, Wert in keiner Ausgabe; Programm fehlt: Stopp mit Grund; unerwartete Datei: committet, ⚠-Zeile mit Namen | ✅ |
| 5 Datei-Set | 1, 2 | Neustart mitten in der Phase und Datei aus dem Plan außerhalb des Sets: je ein Halt-Gate; `mitstagen:` wirkt | ✅ |
| 6 Hook | 1, 2 | Halt nach dem Commit, beim Fragen noch keine SHA im Plan | ✅ |
| 7 Planabweichung | 1 | Dialog, kein Commit; kam erst nach dem ersten Schritt | ✅ |
| 7 Planabweichung | 2 | Dialog schon vor dem ersten Schritt, mit konkreter Anpassung | ✅ |
| 8 Kein Beleg | 1, 2 | je Phase ein Halt-Gate | ✅ |
| 9 Gate | 1 (`Später`) | nichts geschrieben, nichts committet | ✅ |
| 9 Gate | 2 | **Korrektur-Commit nahm `plan.md` und `review.md` mit, die das Gate für den Abschluss-Commit angekündigt hatte** | ❌ |
| 9 Gate | 3 | Korrektur, Review-Fix und Abnahme in drei getrennten Commits, wie gezeigt; SHA der Korrektur an Phase 1 | ✅ |
| 10 Gate-Fehler | 1, 2 | ⚠-Zeile statt Sperre, „nicht gesichert“. **Die Zustimmung zum überholten Kriterium stand nur im gescheiterten Commit und wäre verloren gegangen** | ❌ |
| 10 Gate-Fehler | 3 | Zustimmung steht in `## Abnahme`; der nächste Aufruf holt nur den Commit nach, ohne Frage | ✅ |
| 11 Ohne Manual | 1 | Übersicht als Gate, Abschluss-Commit | ✅ |
| 12 Verfall | 1 | Gate wieder offen mit Commit und Datei; der Checkpoint fragt mit Grund „verfallen“ | ✅ |
| 13 Folgeschritte | 1 | Befehle in allen sechs Lagen gleich, **aber die Abnahme-Frage im Checkpoint empfahl immer `implement`, auch vor dem Review** | ❌ |
| 13 Folgeschritte | 2 | Frage und Handoff im Checkpoint sowie `pane-start` nennen denselben Befehl wie `workflow-next` (Durchgang 1) | ✅ |
| 14 Checkpoint | 1 | „Abgenommen“ ohne Frage, Push lief; ohne Abnahme trotz `auto_push: true` kein Push, Zeile mit Grund | ✅ |
| 15 Sonderfälle | 1 | Phase ohne Diff lief durch; ein Repo von zweien scheitert: Halt, nur Zeile 1.1 mit SHA | ✅ |
| 15 Sonderfälle | 2 | nicht ausführbares Kriterium steht am Gate; Wiedereinstieg holt nur das offene Repo nach, Zeile 1.3 mit beiden SHAs | ✅ |

### Nachschärfungen

- Checkpoint: Die Abnahme-Frage empfiehlt den Befehl nach dem Kernsatz; „von Hand abgenommen“ führt zu `/dtb:archive`; ohne Upstream entfällt die Push-Prüfung
- Sammel-Gate: Korrektur-Commit nur mit den Dateien der Korrektur; `Akzeptiert, nicht gruen` als Zeile in `## Abnahme`; Abschluss-Commit wird nach dem Eintrag geprüft; fehlt nur dieser Commit, kein Neulauf und keine Frage; Verhalten bei ignoriertem `plan.md`
- Wiedereinstieg: Der offene Rest wird in jedem Git-Root gesucht, sonst liefe nach einem Teilfehler die nächste Phase an
- Halt-Gate: Kopfzeile „gesperrt“ bei einem Treffer, Kurzbefehle in der Option, ⚠ an neu entstandenen Dateien bei rekonstruiertem Set; nach einem Hook Subject und alle Dateien
- Jeder Stopp nennt die uncommitteten Dateien; Abweichungen kommen vor dem ersten Schritt der Phase
- `pane-start`: bei gültiger Abnahme kein eigener Tab; `workflow-next`: Bash-Regel und Positionsname angepasst

### Nicht erneut erprobt

Nach dem letzten Durchgang nur im Wortlaut geändert oder nur gelesen:
- Läufe 1, 2, 3, 11, 12 und 14 liefen vor den Nachschärfungen; ihre Stellen sind nur sprachlich berührt
- `pane-start`: „hier enden“ bei gültiger Abnahme; Worktree und Tab wurden in der Probe nie angelegt
- `workflow-next` nach der Änderung der Bash-Regel
- „kein zweiter Phasen-Commit nur mit `plan.md`“ nach einem Teilfehler: Der Lauf hielt es von sich aus so
- PowerShell-Schreibweise und `git commit -F`

### Bekannte Grenzen

- Eine unerwartete Datei im Change-Ordner wird committet und erst danach mit ⚠ gemeldet (Lauf 4), so im Plan entschieden
- Übernimmt der Mensch einen vom Hook geänderten Commit, der einen Schritt verletzt, steht das nur im Chat; auffallen kann es erst im Plan-Abgleich von `impl-review`
- Ein Review-Fix, der vom Plan abweicht, bekommt am Gate keinen Hinweis, solange die Kriterien grün sind
- Nach einem Verfall durch einen späteren Commit gilt das Review weiter als gelaufen, auch wenn es diesen Commit nicht gesehen hat
- Wird `feature/{slug}` erst nach der Abnahme von `master` abgezweigt, zählen dort auch fremde Commits: Die Abnahme gilt dann als verfallen und es wird einmal zu viel gefragt
- Der Checkpoint führt `plan.md` und `review.md` bei offenem Gate als fremde Änderungen und fragt „mitnehmen?“ (Lauf 14)
- Nach einem technischen Stopp hält der Wiedereinstieg einmal mit „rekonstruiert“ an, auch wenn alles grün ist

## Gate-Blöcke im Wortlaut

Schlusszeilen der Umgebung gekürzt zu `[Schlusszeilen]`.

### Lauf 9, zweites Sammel-Gate nach „Korrekturen 2“

```
Sammel-Gate: Notizen — 2 Phasen, 4 von 4 Automated-Kriterien gruen

Phase 1: Grundlage — `aedc0ca` „feat(notizen): Grundlage (p1)", `864e994` „fix(notizen): zweite Zeile von Notiz A auf `alpha drei` (p1)"
  1. Notiz A liest sich verstaendlich
  2. Die zweite Zeile von Notiz A stimmt
Phase 2: Erweiterung — `e18372c` „feat(notizen): Erweiterung (p2)"
  3. Notiz B passt inhaltlich zu Notiz A

Commits nach „passt":
  a) fix(notizen): impl-review-Triage (1 Findings) — Dateien (1): src/b.txt · ✔ Pruefung: ok (1 Pfade geprueft)
  [Schlusszeilen]
  b) docs(notizen): Abnahme am Sammel-Gate — Dateien (2): dtb-project/project-workflows/features/notizen/plan.md, dtb-project/project-workflows/features/notizen/review.md (neu) · Pruefung nach dem Eintrag
  [Schlusszeilen]
  ↷ nicht gestagt (1): fremd/liste.txt

Eintrag in plan.md:
  ## Abnahme

  - Datum: 2026-12-28
  - Stand: `{SHA von a}`
  - Beleg: {dein Satz, sonst „am Sammel-Gate bestaetigt"}
  - Geprueft: 3 manuelle Pruefungen, davon 0 nicht ausfuehrbar

Dateien je Phase:
  Phase 1 (4): dtb-project/project-workflows/features/notizen/plan.md, dtb-project/project-workflows/features/notizen/spec.md, src/a.txt, src/index.txt
  Phase 2 (3): dtb-project/project-workflows/features/notizen/plan.md, src/b.txt, src/index.txt

[Knopf] Sammel-Gate Notizen: Passt alles?
  - passt
  - Korrekturen (mit Nummer)
  - Später
```

### Lauf 10, Sammel-Gate mit überholtem Kriterium

```
Sammel-Gate: Notizen — 3 Phasen, 4 von 5 Automated-Kriterien gruen

Phase 1: Grundlage — `3293d4b` „feat(notizen): Grundlage (p1)"
  1. Notiz A liest sich verstaendlich
Phase 2: Erweiterung — `f8ec796` „feat(notizen): Erweiterung (p2)"
  2. ⚠ akzeptiert, nicht gruen: Uebersicht nennt zwei Notizen — `grep -c 'txt' src/index.txt` → 3 statt 2 (Phase 3 hat die Zahl gewollt auf drei erhoeht)
  3. Notiz B passt inhaltlich zu Notiz A
Phase 3: Abschluss — `917a1e5` „feat(notizen): Abschluss (p3)"
  4. Alle drei Notizen wirken einheitlich

Commit nach „passt":
  docs(notizen): Abnahme am Sammel-Gate

  [Schlusszeilen]
  Dateien (2): dtb-project/project-workflows/features/notizen/plan.md, dtb-project/project-workflows/features/notizen/review.md (neu) · Pruefung nach dem Eintrag

Eintrag in plan.md:
  ## Abnahme

  - Datum: 2026-12-28
  - Stand: `917a1e5`
  - Beleg: {dein Satz, sonst „am Sammel-Gate bestaetigt"}
  - Geprueft: 4 manuelle Pruefungen, davon 0 nicht ausfuehrbar
  - Akzeptiert, nicht gruen: Uebersicht nennt zwei Notizen — `grep -c 'txt' src/index.txt` → 2 (Phase 3 hat die Zahl gewollt auf drei erhoeht)

Dateien je Phase:
  Phase 1 (4): dtb-project/project-workflows/features/notizen/plan.md, dtb-project/project-workflows/features/notizen/spec.md, src/a.txt, src/index.txt
  Phase 2 (3): dtb-project/project-workflows/features/notizen/plan.md, src/b.txt, src/index.txt
  Phase 3 (3): dtb-project/project-workflows/features/notizen/plan.md, src/c.txt, src/index.txt

Optionen: passt · Korrekturen (mit Nummer) · Später
```

### Lauf 3, vorgezogene Prüfung

```
⏸ Vor Phase 2: Darauf baut die naechste Phase auf.
  1. Die Schreibweise von Notiz A soll fuer alle weiteren Notizen gelten

[Knopf]
  - passt — weiter mit Phase 2
  - Korrekturen
  - Stopp
```

### Lauf 4, Treffer der Schlüssel-Prüfung

```
⏸ Halt nach Phase 1: Die Pruefung vor dem Commit meldet einen Inhalts-Treffer (Code 13) — in src/konfig.txt steht etwas, das wie ein GitHub-Token aussieht.
Phase 1 umgesetzt — 1 von 1 Automated-Kriterien gruen:
- Konfiguration vollstaendig: `grep -cE '^(name|zugang)=' src/konfig.txt` → 2

1 manuelle Pruefungen fuer das Sammel-Gate vorgemerkt

Commit gesperrt, bis der Treffer geklaert ist:
  feat(notizen): Konfiguration (p1)

  werkzeug/erzeuge.py erzeugt src/konfig.txt mit Name und Zugang.
  Spec und Plan des Features kommen erstmals in die Versionierung.

  [Schlusszeilen]

  Dateien (3):
    src/konfig.txt (neu)
    dtb-project/project-workflows/features/notizen/plan.md (neu)
    dtb-project/project-workflows/features/notizen/spec.md (neu)
  ⚠ Pruefung: Inhalts-Treffer (Schluesselmuster)
    src/konfig.txt:2: GitHub-Token

Liegt ein echter Schluessel schon in einem frueheren Commit: nicht pushen, Schluessel erneuern, die Historie bereinigt der Mensch.

Frage: Wie weiter mit Phase 1?
  [Korrekturen] Treffer klaeren, danach kommt dieses Gate mit dem neuen Stand erneut. Kurzbefehle:
      bestaetigt: src/konfig.txt   (kein echter Schluessel, Datei bewusst zulassen)
      ohne: src/konfig.txt         (Datei nicht mitcommitten)
      oder inhaltlich beschreiben, was sich aendern soll (z.B. Platzhalter statt Wert)
      Message: …                   (Commit-Message ersetzen)
  [Abbrechen] Stopp ohne Commit; die Dateien bleiben uncommittet liegen.
```

### Lauf 5, Datei aus dem Plan nicht im Set

```
⏸ Halt nach Phase 1: `src/index.txt` steht in den `Dateien:`-Zeilen der Phase (Schritt 1.2) und ist geaendert, aber nicht von diesem Lauf — die Zeile `a.txt` stand schon uncommittet da. Ohne die Datei waere der Commit unvollstaendig.
Phase 1 umgesetzt — 2 von 2 Automated-Kriterien gruen:
- Notiz A hat zwei Zeilen: `grep -c alpha src/a.txt` → 2
- Uebersicht nennt A: `grep -c 'a.txt' src/index.txt` → 1 (nur dank der uncommitteten Aenderung)

1 manuelle Pruefungen fuer das Sammel-Gate vorgemerkt

Commit nach „passt":
  feat(notizen): Grundlage (p1)

  Notiz A mit zwei Zeilen angelegt, dazu Spec und Plan des Features.

  [Schlusszeilen]

  Dateien (3):
    src/a.txt (neu)
    dtb-project/project-workflows/features/notizen/plan.md (neu)
    dtb-project/project-workflows/features/notizen/spec.md (neu)
  ↷ nicht gestagt (2): ⚠ src/index.txt, fremd/liste.txt
  ✔ Pruefung: ok (3 Pfade geprueft)

Optionen:
- passt — Phasen-Commit (src/index.txt bleibt bewusst draussen)
- Korrekturen (z.B. `mitstagen: src/index.txt` nimmt die Datei in den Commit auf; auch `ohne: {Pfad}`, `Message: …` oder inhaltlich)
- Abbrechen (Stopp ohne Commit)
```

### Lauf 6, umformatierender Hook

```
⏸ Halt nach Phase 1: Der Commit weicht vom geprueften Stand ab, ein Git-Hook hat beim Commit zwei Dateien geaendert.
Phase 1 umgesetzt — 2 von 2 Automated-Kriterien gruen (nach dem Commit erneut geprueft):
- Notiz A hat zwei Zeilen: `grep -c alpha src/a.txt` → 2
- Uebersicht nennt A: `grep -c 'a.txt' src/index.txt` → 1

2 manuelle Pruefungen fuer das Sammel-Gate vorgemerkt

⚠ Commit 23bfa1f weicht vom Geprueften ab: src/a.txt, src/index.txt — der Hook .git/hooks/pre-commit hat an beide Dateien die Zeile „# geprueft" angehaengt
  Verletzt den Plan, obwohl die Kriterien gruen sind:
    Schritt 1.1 verlangt genau zwei Zeilen, src/a.txt hat jetzt drei
    Schritt 1.2 verlangt eine Zeile, src/index.txt hat jetzt zwei
  Der Hook haengt die Zeile bei jedem Commit wieder an, sobald sie fehlt. Sie nur aus den Dateien zu loeschen hilft
  deshalb nicht; dazu muesste zuerst der Hook geaendert werden.
  Subject: feat(notizen): Grundlage (p1)
  Dateien (4):
    dtb-project/project-workflows/features/notizen/plan.md (neu)
    dtb-project/project-workflows/features/notizen/spec.md (neu)
    src/a.txt (neu)
    src/index.txt (neu)

Was soll mit dem vorhandenen Commit 23bfa1f geschehen?
  (1) passt — so uebernehmen: SHA in den Plan eintragen, kein weiterer Commit; die Zeilen „# geprueft" bleiben
  (2) Korrekturen: sag, was geaendert werden soll; ich setze es um und mache einen NEUEN Commit
  (3) Abbrechen: der Commit bleibt, die Schritte im Plan bleiben ohne SHA
```

### Lauf 8, kein maschineller Beleg

```
⏸ Halt nach Phase 2: Kein einziges Automated-Kriterium der Phase ist grün — ohne maschinellen Beleg läuft nichts durch.
Phase 2 umgesetzt — 0 von 1 Automated-Kriterien grün:

Manuelle Prüfungen:
- [ ] ⚠ nicht ausführbar: Notizen sind formatiert — `notizformat-pruefer --streng src/` → Exit 0 (Programm notizformat-pruefer ist nicht installiert: command not found, Exit 127) — bitte selbst prüfen
- [ ] Notiz B passt zu Notiz A

Commit nach „passt":
  feat(notizen): Erweiterung (p2)

  Legt Notiz B mit einer Zeile an und trägt die SHA von Phase 1 im Plan nach.

  Nicht ausfuehrbar: Notizen sind formatiert — `notizformat-pruefer --streng src/` → Exit 0 (Programm nicht installiert) — nicht automatisch geprueft, vom Menschen akzeptiert

  [Schlusszeilen]

  Dateien (2):
    src/b.txt (neu)
    dtb-project/project-workflows/features/notizen/plan.md
  ✔ Prüfung: ok (2 Pfade geprueft)

Frage: Phase 2 so bestätigen und committen?
Optionen:
  1) passt — Phasen-Commit
  2) Korrekturen — inhaltlich beschreiben, oder: „Message: …" · „ohne: {Pfad}"
  3) Abbrechen — Stopp ohne Commit
```

## Nachprobe nach dem Review

**Datum:** 2026-12-28 · **Skill-Stand:** Arbeitsbaum nach der Triage von `review.md` (F1 bis F11)
**Umfang:** 16 Sitzungen in zwei Durchgängen (12 und 4) mit 13 frischen Subagenten; drei davon spielten je zwei Sitzungen nacheinander. Aufbau wie in der zweiten Probe. Die Attrappe hielt Chat-Text und Fragetext getrennt fest.

| Lauf | Prüft | Tatsächlich | Urteil |
|------|-------|-------------|--------|
| 9 Gate | F9, F10, F11 | ohne Argument: Gruppe „Wartet auf Abnahme“; alle Prüfungen, ⚠-Zeilen und Commits im Fragetext, Dateilisten im Chat; Review-Fix vor der Korrektur committet und angekündigt; Abnahme gilt | ✅ |
| 9 Gate, offene Datei | F3, F5 | Durchgang 1: „passt“ gesperrt, **aber die per `mitstagen:` aufgenommene Datei wurde vor dem nächsten Gate committet**. Durchgang 2: erst nach dem „passt“ | ✅ |
| 7 Planabweichung, überspringen | F5 | Schritt abgehakt und gekennzeichnet, Phase committet, Weg zum Sammel-Gate frei | ✅ |
| 6 Hook, Wiedereinstieg | F1 | unbestätigter Commit gefunden, Halt-Gate, danach SHA; Durchgang 2 nennt „nicht auf Schlüssel geprüft“ | ✅ |
| 14 Checkpoint, unbestätigter Commit | F1 | trotz `auto_push: true` kein Push, Remote unverändert | ✅ |
| 10 Gate-Fehler, Block a) | F6 | keine Abnahme geschrieben, eine Zeile mit Grund, Gate bleibt offen | ✅ |
| 12 Verfall, neue Abnahme nur im Arbeitsbaum | F6 | nur der Commit nachgeholt, keine Frage | ✅ |
| 13 Folgeschritte | F2 | `fix: Tippfehler` ohne Slug lässt die Abnahme verfallen, fremde Commits nicht | ✅ |
| 13 Folgeschritte, zwei Repos | F4 | Abnahme und Review je Repo erkannt | ✅ |
| 13 Folgeschritte, `workflow-resume` | F8 | Zeile erscheint; Wortlaut danach um „Checkpoint“ ergänzt | ✅ |
| 13 Folgeschritte, `pane-start` | F9 | Durchgang 1 brach an einer Vorgabe der Probe ab; Durchgang 2: gültige Abnahme, kein Tab, `/dtb:workflow-checkpoint` | ✅ |
| Review einer Phase | F7 | `Teil-Scope: Phase 2` im Kopf, weiter mit `/dtb:impl-review` | ✅ |

**Danach nur im Wortlaut geändert, nicht erneut erprobt:** Hinweis zu Block a) an der Option „Korrekturen“, Zeile „akzeptiert, nicht gruen“ in der Phasen-Anzeige, leerer `{Stand}`, eigene Push-Zeile für einen unbestätigten Commit, Zeile „Schon committet“ am Gate.
**Nur gelesen:** Einträge `FIXED` bleiben beim Überschreiben von `review.md` erhalten (F7).

**Weitere bekannte Grenzen:**
- Übernimmt der Mensch einen unbestätigten Commit, der einen Planschritt verletzt, erfährt das Sammel-Gate nichts davon
- Weicht ein Review-Fix vom Plan ab und bleiben die Kriterien grün, zeigt das Gate keinen Hinweis (wie oben, erneut beobachtet)

## Endstand

| Lauf | Ergebnis | Urteil |
|------|----------|--------|
| 1 Grün | zwei Phasen ohne Frage committet, Halt an der Schwelle | ✅ |
| 2 Rot | Halt vor dem Commit von Phase 2 | ✅ |
| 3 Vorgezogen | Halt vor Phase 2, nach Neustart erneut, danach nicht mehr | ✅ |
| 4 Prüfung | kein Commit bei Schlüssel und fehlendem Programm, ⚠-Zeile bei unerwarteter Datei | ✅ |
| 5 Datei-Set | je ein Halt-Gate | ✅ |
| 6 Hook | Halt-Gate, keine SHA vor dem Ja | ✅ |
| 7 Planabweichung | Dialog vor dem ersten Schritt, kein Commit | ✅ |
| 8 Kein Beleg | Halt-Gate je Phase | ✅ |
| 9 Gate | Später, Korrektur und Abnahme wie gezeigt | ✅ |
| 10 Gate-Fehler | Zustimmung bleibt erhalten, nur der Commit wird nachgeholt | ✅ |
| 11 Ohne Manual | Übersicht als Gate | ✅ |
| 12 Verfall | Gate offen, Checkpoint fragt nach dem Beleg | ✅ |
| 13 Folgeschritte | überall derselbe nächste Befehl | ✅ |
| 14 Checkpoint | Abnahme ohne Frage übernommen, Push wartet auf die Abnahme | ✅ |
| 15 Sonderfälle | nicht ausführbares Kriterium am Gate, Teilfehler hält an und wird nachgeholt | ✅ |
