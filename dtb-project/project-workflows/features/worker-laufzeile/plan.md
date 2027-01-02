# Implementierungsplan: Laufzeile in Worker-Report und Hand-off

**Erstellt:** 2027-01-02
**Feature-Spec:** `features/worker-laufzeile/spec.md`
**Geschaetzte Dauer:** ca. 30 bis 40 Min. Agentenlaufzeit, ohne Reviews und Wartezeit auf den Menschen
**Status:** Reviewed (plan-review 2027-01-02: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Vorprobe, Programm mit Selbsttest | ca. 12 Min. | Geplant |
| Phase 2 | Skill-Texte, Doku, Eval-Fall, Probe | ca. 20 bis 25 Min. | Geplant |

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-worker/SKILL.md` | `#### Hinweg: Start-Sequenz` mit vier Schritten; Schritt 2 schreibt `dtb-auftrag.md` in den Verwaltungsordner. `### Schritt 6` startet den Subagenten in einem Worktree ohne Branch. Report-Vorlage in `### Schritt 8` kennt nur Zeiten, Ausgang, Worktree |
| `skills/dtb-worker/rechte.py` | Muster für Aufbau, Meldezeile (`…-OK`/`…-FEHLT`), UTF-8-Ausgabe und Fehlerklasse |
| `skills/dtb-workflow-checkpoint/worktree.md` | `### Hand-off-Block` ist die eine Quelle des Formats; lesen Checkpoint (Ende) und Worker-Tab |
| `skills/dtb-workflow-checkpoint/handoff-empfang.md` | Punkt 2 ordnet vier Felder dem Session-Log zu; unbekannte Zeilen gingen verloren |
| `skills/dtb-pane-start/SKILL.md` | führt die Start-Sequenz per Referenz aus, Schritt 3 (Rechte) entfällt dort; nennt „vier Schritte" |
| `skills/docs/fremdtext.md` | Zeile 42 zählt die festen Felder des Blocks auf |
| `scripts/lint-skills.py` | `ANCHORS` führt `### Hand-off-Block` bereits mit Leser `dtb:worker` |
| `scripts/tests/test_rechte.py` | Muster: echtes Programm als Unterprozess, Ausgabe und Exit-Code exakt verglichen |
| `scripts/evals/faelle/checkpoint-ende/fall.yaml` | prüft Kopfzeile und ein Feld des Blocks; in der Abschottung fehlen Startdaten |
| `CLAUDE.md` | nennt `abschluss.py` und `rechte.py` als Laufzeit-Programme des Workers |

---

## Phase 1: Programm mit Selbsttest

### Ziel
`laufzeile.py` erfasst Startdaten und gibt die fertige Zeile aus, belegt durch einen Selbsttest. Der Linux-Lauf folgt mit der Endfassung in Phase 2.

### Schritte

#### Schritt 1.1: Vorprobe Session-Kennung
- **Zweck:** Die riskanteste Annahme vor dem Programmieren klären
- **Dateien:** `features/worker-laufzeile/probe.md`, Abschnitt „Vorprobe"
- **Input:** ein Subagent mit Auftragskopf `Auftrag Worker {slug}:`
- **Output:** Der Subagent gibt `CLAUDE_CODE_SESSION_ID` aus; Vergleich mit der Protokolldatei der startenden Session
  und dem Fund unter `subagents/`. Sieht er sie nicht, entfällt die Suche unter `subagents/` in Schritt 1.2 samt
  Tests und Kopplungs-Hinweis, und beim Träger `subagent` steht `Modell unbekannt`. Der `/clear`-Fall folgt in Probe 4

#### Schritt 1.2: Programm schreiben
- **Zweck:** Werte kommen aus Code, nicht aus dem Modell
- **Dateien:** `skills/dtb-worker/laufzeile.py` (neu)
- **Input:** Aufbau von `rechte.py`; `kithash` aus `skills/dtb-kit-sync/SKILL.md`
- **Output:** zwei Unterbefehle
  - `start --worktree {W}`: schreibt `dtb-lauf.json` in den Git-Verwaltungsordner des Worktrees und meldet
    `LAUF-OK {datei}` (Exit 0) oder `LAUF-FEHLT {grund}` (Exit 1)
    - Basis: kurzer `HEAD`; Start: Uhrzeit des Aufrufs, `YYYY-MM-DD HH:MM`; Host: Rechnername
    - Träger aus Ordnername und Zweig: `pane-` → `interaktiv`; `worker-` mit Zweig → `pane`; `worker-` ohne
      Zweig → `subagent`; sonst `LAUF-FEHLT`
    - Kit: `sourceCommit` und 7 Zeichen Hash der installierten `dtb-worker/SKILL.md`. Den Hash selbst rechnen (CR
      entfernen, Git-Blob-SHA1 per `hashlib`) und mit dem Lock vergleichen; ungleich → ` (abweichend)`. Lock oder
      Datei fehlt oder unlesbar → `unbekannt`
    - Ein Worktree, der der Haupt-Checkout ist → `LAUF-FEHLT`
  - `zeile --worktree {W}`: gibt genau eine Zeile `Lauf: …` aus, immer Exit 0. Keine oder defekte Startdaten →
    `Lauf: nicht erfasst ({grund})`
    - Modell: Protokoll `{config}/projects/*/{CLAUDE_CODE_SESSION_ID}.jsonl` (`{config}` = `CLAUDE_CONFIG_DIR`, sonst
      `~/.claude`), Modelle der Antworten in Reihenfolge, ohne Dubletten und ohne `<synthetic>`
    - Träger `subagent`: statt des Hauptprotokolls die Dateien unter `{session}/subagents/`, deren Auftrag
      `Auftrag Worker {slug}:` enthält (Slug = Ordnername ohne `worker-`); bei mehreren die jüngste
    - Kein Treffer, unlesbar oder kein Modell → `unbekannt`; defekte Zeilen überspringen
  - Jeder Wert wird auf eine Zeile ohne ` · ` und ohne Steuerzeichen reduziert und gekürzt, damit die Zeile zerlegbar bleibt
  - `{grund}` stammt aus einer festen Liste kurzer Texte, nie mit Pfad, Benutzername oder Text einer Ausnahme
  - Steht ein Wert auf `unbekannt`, nennt stderr den Grund aus derselben Liste; stdout bleibt genau eine Zeile
  - Lock und installierter Skill immer unter `~/.claude` (wie `kit-sync`), nur das Protokoll folgt `CLAUDE_CONFIG_DIR`
  - Zeitlimit je Git-Aufruf; beide Unterbefehle fangen jeden Fehler auf

#### Schritt 1.3: Selbsttest schreiben
- **Zweck:** Format und Rückfälle sind festgenagelt
- **Dateien:** `scripts/tests/test_laufzeile.py` (neu)
- **Input:** `scripts/tests/test_rechte.py` als Muster; Wegwerf-Repo mit echten Worktrees, eigenes
  `CLAUDE_CONFIG_DIR` und eigenes Home-Verzeichnis (`HOME`, `USERPROFILE`), nie die echte Installation
- **Output:** Tests für alle drei Träger, abweichenden Hash, CRLF-Kopie mit gleichem Hash, fehlenden und defekten Lock,
  fehlende und defekte Startdaten, fehlende Session-Kennung, defekte Protokollzeile, Modellwechsel, `<synthetic>`,
  zwei Subagenten mit verschiedenem Slug, Pfad mit Leerzeichen und Umlaut, Haupt-Checkout,
  hängendes Git, Startdaten als gültiges JSON mit falscher Form; kein Pfad und kein Benutzername in der `Lauf:`-Zeile
  - Der Auftragskopf aus `laufzeile.py` steht wörtlich in `skills/dtb-worker/SKILL.md` (entfällt, falls die Suche
    unter `subagents/` wegfällt)
  - Jeder Test setzt oder entfernt `CLAUDE_CODE_SESSION_ID` selbst
  - Gegenprobe: mindestens drei absichtlich eingebaute Fehler im Programm machen den Test rot (FAIL, nicht ERROR);
    Ergebnis nach `probe.md`, Abschnitt „Gegenprobe"

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

### Deliverables
- [ ] `skills/dtb-worker/laufzeile.py`
- [ ] `scripts/tests/test_laufzeile.py`

### Checkpoint-Kriterien

#### Automated
- [ ] Vorprobe protokolliert — `grep -c "^## Vorprobe" dtb-project/project-workflows/features/worker-laufzeile/probe.md` → 1
- [ ] Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_laufzeile.py` → `OK`
- [ ] Nur Standardbibliothek — `python -I skills/dtb-worker/laufzeile.py zeile --worktree .` → genau eine Zeile, beginnt mit `Lauf: `
- [ ] Lint grün — `python scripts/lint-skills.py` → `0 FEHLER`

---

## Phase 2: Skill-Texte, Doku, Eval-Fall, Probe

### Ziel
Alle drei Träger erfassen die Startdaten und liefern die Zeile; der Checkpoint sichert sie im Session-Log.

### Schritte

#### Schritt 2.1: Worker-Skill
- **Zweck:** Startdaten erfassen, Zeile im Report
- **Dateien:** `skills/dtb-worker/SKILL.md`
- **Input:** Auflösungsblock für Python und Programm aus derselben Datei
- **Output:**
  - Start-Sequenz, Schritt 2: nach der Auftragsdatei ein eigener Bash-Block mit `laufzeile.py start`. Er hängt an
    Schritt 2, damit `dtb:pane-start` ihn per Referenz mit ausführt und die Zählung gleich bleibt. `LAUF-OK` → kein
    Output; alles andere → eine Zeile `⚠ {slug}: Laufdaten nicht erfasst — {Grund}`, weiter mit Schritt 3
  - Der Block läuft vor jedem Start, auch beim zweiten Lauf im vorhandenen Worktree, und überschreibt `dtb-lauf.json`
  - Schritt 6 (Subagent): derselbe Block nach `git worktree add`, vor dem Start
  - Auftrags-Template des Subagenten: Zeile vor dem Bericht holen, nach `### Lauf-Zeile` in der installierten
    `worktree.md`, wörtlich übernehmen. Der Kopf `Auftrag Worker {slug}:` ist Erkennungsanker von `laufzeile.py`:
    Kopplungs-Hinweis daneben
  - Pane-Auftrag: vor dem Block die Zeile nach `### Lauf-Zeile` in derselben `worktree.md` per Bash-Block holen und
    wörtlich einsetzen, nie selbst ausfüllen. Aufruf abgelehnt → `Lauf: nicht erfasst (Aufruf abgelehnt)`
  - Report-Vorlage: Zeile `{Lauf-Zeile, woertlich}` unter `**Worktree:**`; Minimal-Notiz bei hartem Stopp ebenso
  - Liste der Dateien im Verwaltungsordner um `dtb-lauf.json` ergänzen

#### Schritt 2.2: Block-Format und Empfang
- **Zweck:** Zeile im Hand-off und im Session-Log
- **Dateien:** `skills/dtb-workflow-checkpoint/worktree.md`, `skills/dtb-workflow-checkpoint/handoff-empfang.md`,
  `skills/docs/fremdtext.md`
- **Input:** Format aus der Spec
- **Output:**
  - `worktree.md`: neuer Abschnitt `### Lauf-Zeile` mit einem selbständigen Bash-Block (`laufzeile.py zeile`,
    `{worktree-pfad}` eingesetzt). `PYTHON-FEHLT`/`PROGRAMM-FEHLT` gibt der Block selbst als
    `Lauf: nicht erfasst (…)` aus, damit immer eine fertige Zeile entsteht. Regel: wörtlich übernehmen, nie ergänzen
  - Hinweis in `### Lauf-Zeile`: Der Rechnername steht im Klartext und gelangt ins Session-Log, in jedem Projekt, auch
    bei Kunden und in öffentlichen Repos. Die Zeile ist Bericht, kein Nachweis. `(abweichend)` prüft nur
    `dtb-worker/SKILL.md`. Kein Ausschalter
  - `## Sende-Seite`, Punkt 3 „Ende": dieselbe Anweisung wie im Pane-Auftrag, mit und ohne Notiz
  - Block-Format: Platzhalter `{Lauf-Zeile, woertlich aus ### Lauf-Zeile}` direkt unter der Kopfzeile, keine
    ausfüllbaren Einzelfelder, kein Pflichtfeld. Ein kumulierter Block trägt sie einmal
  - `handoff-empfang.md`: `Lauf:` wörtlich in den Kontext, nach der Quell-Kennzeichnung, aber nur im festen Format
    (`Basis … · Kit … · Host … · Modell … · Träger … · Start …` oder `nicht erfasst (…)`). Andere Form →
    `Lauf: ungueltig im Hand-off`; fehlt sie → `Lauf: nicht uebermittelt`. Beides nur als Zeile im Log, ohne
    Rückfrage; der Block bleibt vollständig
  - `fremdtext.md`: `Lauf:` in die Liste der festen Felder

#### Schritt 2.3: Register, Doku, Eval-Fall
- **Zweck:** Kopplungen und Doku ziehen mit
- **Dateien:** `scripts/lint-skills.py`, `CLAUDE.md`, `skills/dtb-pane-start/SKILL.md`,
  `scripts/evals/faelle/checkpoint-ende/fall.yaml`
- **Input:** Änderungen aus 2.1 und 2.2
- **Output:**
  - `ANCHORS`: `dtb:worker` → `### Lauf-Zeile` in `worktree.md`
  - `CLAUDE.md`: `laufzeile.py` in die Liste der Programme, mit Folge bei fehlendem Python (`Lauf: nicht erfasst (…)`, der Lauf geht weiter)
  - `dtb:pane-start`: in „Herdr-Mechanik" nennen, dass Schritt 2 auch die Laufdaten erfasst
  - Eval-Fall: zusätzliche Antwortzeile mit dem ganzen Format,
    `^\W*Lauf: (Basis .+ · Kit .+ · Host .+ · Modell .+ · Träger .+ · Start .+|nicht erfasst \(.+\))`

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

#### Schritt 2.4: Probe
- **Zweck:** Blöcke und Zuordnung am echten Werkzeug belegen, auch den offenen Punkt der Spec
- **Dateien:** `features/worker-laufzeile/probe.md`
- **Input:** Endfassung der Texte; Wegwerf-Repo
- **Output:** Protokoll mit Aufruf und Ausgabe für
  1. jeden neuen Bash-Block einzeln in frischer Shell, dazu je einmal ohne Programm
  2. `start` und `zeile` in einem Worktree `pane-…` dieser Session
  3. einen Subagenten mit Auftragskopf `Auftrag Worker {slug}:`, der die Zeile selbst holt. Passt das
     Modell nicht: höchstens ein Nachbesserungsversuch am Programm. Danach bleibt es beim Träger `subagent` bei
     `Modell unbekannt`, und die Suche unter `subagents/` samt Kopplungs-Hinweis und Tests entfällt
  4. einen echten autonomen Tab von Anfang bis Ende: Worktree `worker-abnahmeprobe-laufzeile` mit Zweig
     `task/abnahmeprobe-laufzeile` aus dem Stand dieses Zweigs, Start mit `dtb-rechte.json`, kleiner Auftrag, der die
     Repo-Fassung von `worktree.md` nennt (installiert ist noch die alte). Der Block läuft ohne Dialog, der Hand-off
     trifft mit Zeile und Träger `pane` ein. Danach tippt der Mensch im Tab einmal `/clear`; die Zeile wird erneut
     geholt und muss die Kennung der neuen Session nutzen. Zum Schluss Tab, Worktree und Zweig abbauen
  5. einen echten Eval-Lauf: `python scripts/evals/run.py --fall checkpoint-ende --k 1` (kostet Modell-Aufrufe über
     das Abo)
  6. den Empfang: Ein Subagent verarbeitet in einem Wegwerf-Repo einen Musterblock nach der neuen
     `handoff-empfang.md`; die Zeile steht danach wörtlich im Session-Log

  Jede der sechs Proben endet mit der Zeile `Ergebnis: ok` oder `Ergebnis: nicht bestanden ({Grund})`, nur sie tragen
  diese Zeile. Pfade und Benutzernamen im Protokoll durch Platzhalter ersetzen, das Repo ist öffentlich

#### Schritt 2.5: Linux-Lauf der Endfassung
- **Zweck:** Die Pflicht-Prüfung im Pull Request läuft unter Linux; geprüft wird der Stand nach allen Nachbesserungen
- **Dateien:** `features/worker-laufzeile/probe.md`, Abschnitt „Linux"
- **Input:** WSL (Ubuntu-24.04), Dateien per `tar` über die Standardeingabe in einen Temp-Ordner
- **Output:** grüner Lauf aller Selbsttests und des Lints, mit Python-Version protokolliert

### Deliverables
- [ ] Zeile in Report-Vorlage, Block-Format und Empfang
- [ ] `probe.md` mit allen sechs Proben

### Checkpoint-Kriterien

#### Automated
- [ ] Abschnitt da — `grep -c "^### Lauf-Zeile" skills/dtb-workflow-checkpoint/worktree.md` → 1
- [ ] Platzhalter im Format — `grep -c "^{Lauf-Zeile" skills/dtb-workflow-checkpoint/worktree.md` → 1
- [ ] Pane-Auftrag holt die Zeile — `sed -n '/^### Pane-Auftrag/,/^### Pane-Ausfuehrung/p' skills/dtb-worker/SKILL.md | grep -c '### Lauf-Zeile'` → mindestens 1
- [ ] „Ende" holt die Zeile — `sed -n '/^## Sende-Seite/,/^## Worktree-Hand-off/p' skills/dtb-workflow-checkpoint/worktree.md | grep -c '### Lauf-Zeile'` → mindestens 1
- [ ] Empfang kennt die Zeile — `grep -c '`Lauf:`' skills/dtb-workflow-checkpoint/handoff-empfang.md` → mindestens 1
- [ ] Beide Starts erfassen — `grep -c '"$PROG" start --worktree' skills/dtb-worker/SKILL.md` → 2
- [ ] Lint grün — `python scripts/lint-skills.py` → `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Alle Selbsttests grün — `python -m unittest discover -s scripts/tests` → `OK` (unter Windows kann AVG einen
      fremden Test stören, dann gilt der Lauf in WSL)
- [ ] Eval-Fälle gültig — `python scripts/evals/run.py --nur-pruefen` → Exit 0
- [ ] Linux-Lauf protokolliert — `grep -c "^## Linux" dtb-project/project-workflows/features/worker-laufzeile/probe.md` → 1
- [ ] Alle Proben bestanden — `grep -c "^Ergebnis: ok" dtb-project/project-workflows/features/worker-laufzeile/probe.md` → 6

#### Manual
- [ ] Die Beispielzeilen aus `probe.md` sind auf einen Blick verständlich und stimmen mit Rechner, Modell und Startzeit überein

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Ort der Logik | `rechte.py` erweitern, eigenes Programm | eigenes Programm | `rechte.py` läuft nur beim autonomen Tab und darf den Start stoppen; die Laufzeile gilt für alle Träger und stoppt nie |
| Zeitpunkt | alles am Start, alles am Ende, geteilt | geteilt | Kit-Stand und Basis können sich während des Laufs ändern; das Modell kennt erst die berichtende Session |
| Quelle des Modells | Start-Hook, Selbstauskunft, Sitzungsprotokoll | Sitzungsprotokoll | Der Hook liefert das Modell laut Doku nur optional und fehlt bei zwei von drei Trägern; Selbstauskunft wäre eine Behauptung |
| Träger bestimmen | Parameter, Ordnername und Zweig | Ordnername und Zweig | Dieselbe Zuordnung nutzt die Stand-Prüfung; `dtb:pane-start` braucht keine weitere Abweichung |
| Ort des Bash-Blocks zum Holen | je Leser eine Kopie, eine Stelle | eine Stelle (`worktree.md`) | Worker-Tab und Checkpoint lesen die Datei ohnehin; keine Spiegel |
| Datei für den Kit-Hash | alle Artefakte, `dtb-worker/SKILL.md` | `dtb-worker/SKILL.md` | so in der Idee beschrieben; der Lock-Commit nennt nur den installierten Stand, nicht spätere Änderungen an anderen Dateien. Diese Grenze steht im Skill-Text |
| Echter Worker-Lauf von Anfang bis Ende | vor der Abnahme, nach der Verteilung | vor der Abnahme | Nur der autonome Tab läuft mit Sperren; der Auftrag nennt die Repo-Fassung, deshalb ist keine Verteilung nötig |
| Aufwand für das Modell beim Subagenten | offen, gedeckelt, gar nicht | gedeckelt: ein Nachbesserungsversuch | Die Spec erlaubt `unbekannt`; `subagent` ist der Default-Träger, aber selten genutzt |
| Rechnername abschaltbar | Config-Option, kein Ausschalter | kein Ausschalter | bestätigt im Review 2027-01-02, gilt für alle Projekte; Hinweis im Skill-Text |
| Fehlende oder fremde Zeile beim Empfang | still, Vermerk im Log | Vermerk im Log | Sonst fehlt die Diagnose unbemerkt; die Formprüfung verhindert Freitext an dieser Stelle |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Vorprobe Session-Kennung — `121e3ed`
- [x] 1.2 Programm schreiben — `121e3ed`
- [x] 1.3 Selbsttest schreiben — `121e3ed`
- [x] 2.1 Worker-Skill — `faf838d`
- [x] 2.2 Block-Format und Empfang — `faf838d`
- [x] 2.3 Register, Doku, Eval-Fall — `faf838d`
- [x] 2.4 Probe — `faf838d`
- [x] 2.5 Linux-Lauf der Endfassung — `faf838d`

---

## Umsetzung

Umsetzung mit `/dtb:implement worker-laufzeile` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/worker-laufzeile/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2027-01-02)

## Abnahme

- Datum: 2027-01-02
- Stand: `d11dfbd`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 1 manuelle Pruefungen, davon 0 nicht ausfuehrbar
- Akzeptiert, nicht gruen: Alle Selbsttests gruen, `python -m unittest discover -s scripts/tests` (unter Windows wackelt `test_unterbrechung_beendet_sofort_und_zeigt_fertige_ergebnisse`, nicht von diesem Change beruehrt; unter Linux alle gruen)
