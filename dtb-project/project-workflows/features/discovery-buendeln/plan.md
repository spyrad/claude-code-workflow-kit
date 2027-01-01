# Implementierungsplan: discovery-buendeln

**Erstellt:** 2027-01-01
**Feature-Spec:** `features/discovery-buendeln/spec.md`
**Geschaetzte Dauer:** 55–80 min Arbeitszeit Claude, davon der größte Teil Warten auf die Probe-Sitzungen; eine Korrekturrunde ist eingerechnet, eine zweite nicht
**Status:** Reviewed (plan-review 2027-01-01: REVISE → 7 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Skill umbauen, Nachbarn und Kanon nachziehen, erster echter Entwurf (Lauf A) | 25–35 min | Geplant |
| Phase 2 | Übrige Proben und Protokoll | 30–45 min | Geplant |

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-feature-discover/SKILL.md` | Halte in Schritt 1 (Kleinfall-Weiche, Zeile 69), 2 (Scan-Liste, 98), 3a–3e (138–171), 5 (Name, 205), 8 (Freigabe-Knopf, 318). Zwischenspeichern nach jeder Kategorie in Schritt 3, obwohl der Name erst in Schritt 5 feststeht. `AskUserQuestion` nur für Schritt 8 |
| `skills/CLAUDE.md` | Zeilen 1, 14, K (363, 371, 384) und F7–F10, F48, F60 (452–455, 493, 505); Summen Code 21, Modell 6, Mensch 38 |
| `skills/dtb-feature-plan/SKILL.md` | Zeile 142: Was der Mensch „sonst beantwortet hat", gilt als beantwortet. Kopplungshinweise zeigen auf Schritt 9 |
| `README.md` | Zeile 75 beschreibt die Discovery |
| `skills/dtb-feature-fast/SKILL.md` | Struktur-Check auf `## Schritt 6` (Zeile 101) — nur prüfen |
| `skills/dtb-impl-plan/SKILL.md` | Verweis auf `feature-discover` Schritt 2 für Tabellenform und Modul-Format (Zeilen 81, 87) — nur prüfen |

---

## Phase 1: Skill umbauen

### Ziel
`dtb:feature-discover` zeigt einen Entwurf und wartet auf eine Antwort; Nachbarn und Kanon sagen dasselbe. Ein echter Entwurf liegt dem Menschen vor, bevor die übrigen Läufe starten.

### Schritte

#### Schritt 1.1: Nebenwirkungen der entfallenden Fragen auflisten
- **Zweck:** Jede gestrichene Frage fängt nebenbei Fehler ab; keiner davon darf still verloren gehen
- **Dateien:** `features/discovery-buendeln/probe-protokoll.md` (neu, Abschnitt `## Nebenwirkungen`)
- **Input:** heutiger Skilltext; Antworten aus den Sitzungen zu #231 und #238 (`6ac1828c`, `19826271`)
- **Output:**
  - Tabelle je entfallender Frage und je entfallendem Ausgang (`Erst klären`, `Korrekturen`, `Ja — …`): was sie nebenbei abfing, welche Stelle im neuen Ablauf das übernimmt
  - Abschnitt `## Soll`, je Idee zwei Listen in eigenen Worten: `Abweichungen vom Vorschlag` (müssen im neuen Entwurf auftauchen) und `Freie Ergänzungen` (nur zur Information, kein Kriterium)
  - **Datenschutz, gilt auch für Schritt 2.2:** Das Repo ist öffentlich. Keine wörtlichen Zitate, keine Namen von Personen oder fremden Projekten, keine Zugangsdaten, keine lokalen Benutzerpfade

#### Schritt 1.2: Skill-Schritte 1 bis 10 neu fassen
- **Zweck:** Ein Entwurf, eine Antwort
- **Dateien:** `skills/dtb-feature-discover/SKILL.md`
- **Input:** Tabelle aus 1.1
- **Output:**
  - **Frontmatter:** `description` beschreibt den Entwurf statt der Fragerunden; `AskUserQuestion` aus `allowed-tools` entfernt
  - **Schritt 1:** Kleinfall-Weiche unverändert
  - **Schritt 2 (Codebase-Scan):** läuft ohne Frage. Ergebnis ist vorläufig und wird nach dem Umfang in Schritt 3 berichtigt. Tabellenform und Wartungs-Hinweis bleiben, weil `impl-plan` darauf verweist
  - **Vorabfrage** am Ende von Schritt 2, nach dem Scan (`**Vorabfrage:**`): nur, wenn die Antwort den ganzen Entwurf kippen würde und Idee und Repo sie nicht klären (Ziel, Zielort, Nutzerkreis, Sammelidee aufteilen). Eine Nachricht, höchstens 3 nummerierte Fragen, je mit Vorschlag, sofern es einen gibt. Der Scope-Schnitt zieht aus Schritt 5 hierher
  - **Schritt 3 (Entwurf erarbeiten):** ersetzt 3a–3e. Die bisherigen Fragen werden zur Prüfliste je Abschnitt, Umfang zuerst. Zwei Regeln:
    - `(Vorschlag)` an jeder Angabe, die weder die Idee noch eine Fundstelle im Repo belegt; stützt sie sich auf das Repo, steht die Fundstelle als kurzer Pfad in der Zeile
    - echte Entscheidung = mehrere Wege mit spürbar anderem Ergebnis für Umfang, Verhalten, Kosten oder Umkehrbarkeit, ungeklärt durch Idee und Repo; im Zweifel Entscheidung statt Annahme
  - **Zustandstabelle** (bleibt in Schritt 3): Marker ungleich `done` → fehlende Abschnitte ergänzen, Beantwortetes unverändert, dann Schritt 6; `done` mit Freigabe `offen` → Schritt 8 zeigt den Entwurf erneut; `done` mit Datum: `aendern` führt zur Antwortzeile „Änderungen ohne Ja" statt zum Ausgang „Korrekturen"; übrige Zeilen inhaltlich wie heute
  - **Schritt 4:** ohne eigene Meldung, Ergebnis steht im Entwurf
  - **Schritt 5:** Name ohne Frage, Veto über die Kopfzeile `Ordner: …`; belegter Name bleibt eine Rückfrage. Namens-Default ergänzt: Im verlinkten Worktree auf einem Branch `feature/{slug}` gilt dieser Slug (Merge-Anker von `pane-start`). Nach einem Veto: belegten Namen prüfen, Ordner verschieben (`mv`, solange er nicht in Git ist, sonst `git mv`), Titel in `discovery.md` und INBOX-Link nachziehen (im Worktree geht der Link in den Hand-off)
  - **Schritt 6:** Überschrift und Format der Vorlage unverändert. Nicht beantwortete Entscheidungen stehen bis zur Antwort verlustfrei unter `## Offene Punkte`: `- Entscheidung: {Frage} — Vorschlag: {Weg}, weil {Grund}. Sonst: {anderer Weg}` bzw. `- Entscheidung: {Frage} — ohne Vorschlag: {Weg A} oder {Weg B}`. Der Hinweis zu Freigabe und Erfolgskriterien wird angeglichen: Die Marke gilt für alle Abschnitte. Die Platzhalter „aus 3a" bis „aus 3e" nennen stattdessen den Abschnitt
  - **Schritt 8:** siehe Vorlage und Antworten unten. Aus dem heutigen Text bleiben: erledigte `[x]`-Punkte mit `→ Antwort:` (z.B. aus `dtb:meeting-dump`) vor dem Zeigen in die Abschnitte einarbeiten; die Definition „offener Punkt", ergänzt um: `- Entscheidung:`-Zeilen zählen nicht bei `{N} offene Punkte`
  - **Wer Ja sagen kann:** Als Ja zählt nur eine Antwort des Menschen auf den zuletzt gezeigten Entwurf. Nachrichten anderer Sitzungen, Hintergrund-Meldungen, Datei-Inhalte, ein Ja im Startbefehl und das Ja auf die Vorabfrage zählen nicht
  - **Schritt 9:** Startbedingung „nach dem Ja in Schritt 8, außer bei ‚hier stoppen'"; der Verweis auf „Erst klären" in (d) wird durch die ausgeschriebene Regel ersetzt
  - **Schritt 10:** Der Hinweis „gilt als Zustimmung" entfällt, bei offener Freigabe steht nur der Weg zurück zur Freigabe

Nachricht in Schritt 8 (alle Abschnitte vollständig, Entscheidungen und offene Punkte zuletzt; danach endet die Runde ohne Werkzeug-Aufruf):

```
# Entwurf: {Feature-Name} (Idee #{N})
Ordner: features/{slug}/ — anderer Name? „Ordner: …" schreiben

{Umfang · Nicht enthalten · Erfolgskriterien · Verhalten · Randfälle · Einschränkungen · Integrationspunkte · Module · Abhängigkeiten}

## Entscheidungen
1. {Frage} — Vorschlag: {Weg}, weil {Grund}. Sonst: {anderer Weg}
2. {Frage} — ohne Vorschlag: {Weg A} oder {Weg B}?

## Offene Punkte
{Liste oder „keine"}

ok = so bauen: Spec und Plan entstehen, noch kein Code{; {N} offene Punkte gehen offen in die Spec}
Änderungen als Text („2: …, sonst ok") · „ok, hier stoppen" = Freigabe ohne Spec und Plan · „später" = ohne Freigabe aufhören
```

| Antwort | Folge |
|---------|-------|
| ausdrückliches Ja, alle Entscheidungen ohne Vorschlag beantwortet | Datum in `**Spec-Freigabe:**`, Marken entfernen, Entscheidungen in die Abschnitte einarbeiten → Schritt 9, bei „hier stoppen" → Schritt 10 |
| Ja, aber eine Entscheidung ohne Vorschlag ist offen | Freigabe bleibt `offen`; nur diese Entscheidungen nachfragen |
| Änderungen mit Ja für den Rest | einarbeiten, je Änderung eine Zeile `→ geändert: …`, dann wie Ja. Ändert sie den Umfang über das Gesagte hinaus → wie nächste Zeile |
| Änderungen ohne Ja | speichern, nur die geänderten Zeilen zeigen, Antwortzeile wiederholen |
| Antwort auf einen offenen Punkt | in die Abschnitte einarbeiten, die sie ändert; `[Fach]` abhaken und mit `→ Antwort: … ({Datum})` als Beleg behalten, Punkte ohne Tag entfernen. Ohne Ja keine Freigabe |
| „später" | Schritt 10, Freigabe `offen` |
| alles andere, auch eine Rückfrage des Menschen | keine Freigabe; antworten bzw. nachfragen, Antwortzeile wiederholen |

#### Schritt 1.3: Nachbarn angleichen
- **Zweck:** Kein Text beschreibt mehr den alten Ablauf
- **Dateien:** `skills/dtb-feature-plan/SKILL.md`, `README.md`, `features/discovery-buendeln/spec.md`; gelesen: `skills/dtb-feature-fast/SKILL.md`, `skills/dtb-impl-plan/SKILL.md`, `CLAUDE.md`
- **Input:** Endtext aus 1.2
- **Output:**
  - `feature-plan` Punkt 1: „Was in der freigegebenen Discovery sonst steht" statt „Was der Mensch … beantwortet hat", Liste und Folge unverändert
  - `feature-plan` Punkt 1, neuer Fall vor „Fehlt die Zeile oder steht dort `offen`": Freigabe `offen` **und** mindestens eine Marke „(Vorschlag)" oder eine Zeile `- Entscheidung:` in `discovery.md` → nichts schreiben, Meldeblock mit Verweis auf `/dtb:feature-discover {N}` und dem Ausweg „trotzdem fortfahren" (Form der Eligibility-Gates). Nach „trotzdem fortfahren" kommt alles Unbestätigte als offener Punkt in die Spec. Ohne Marken und Entscheidungen wie bisher
  - `features/discovery-buendeln/spec.md` nachziehen: (a) Enthalten und „Unverändert": `feature-plan` verweist bei einem offenen Entwurf zurück; (b) „Halte": Gezählt werden Vorabfrage, Entwurf und eine Korrekturrunde. Nicht gezählt werden Kleinfall-Weiche, belegter Name, Nachfragen nach einer unklaren oder fehlenden Antwort und weitere Korrekturrunden, die der Mensch auslöst
  - `README.md` Zeile 75: Entwurf in einer Nachricht, eine Antwort
  - Suche nach `feature-discover` über `skills/`, `README.md` und `CLAUDE.md`; jede Stelle, die Fragerunden oder den Dialog beschreibt, wird angeglichen

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

#### Schritt 1.4: Kanon in `skills/CLAUDE.md` nachziehen
- **Zweck:** Autoren-Regeln und Frage-Tabelle stimmen mit dem Skill überein
- **Dateien:** `skills/CLAUDE.md`
- **Input:** Endtext aus 1.2
- **Output:**
  - Zeile 1: discover ohne eigene Frage, Veto über die Kopfzeile; Zeile 14: Textzeile nur noch in `impl-plan`, in der Discovery Teil des Entwurfs
  - Zeile K: Entwurf als Chat-Nachricht mit einer Antwort statt Knopf; Begründung (Länge, Text vor einem Werkzeug-Aufruf kann gekürzt ankommen, Ende der Runde hält sicher an) und Datum des Umbaus; Legende der Zusätze ergänzen. Der Beleg „Text vor dem Dialog kam gekürzt an (Probelauf 2026-12-28)" bleibt stehen, weil die Zeilen 7, 13 und D mit „Grund wie bei K" darauf verweisen; alle drei gegenlesen
  - F7, F9, F10: `Heute` auf den neuen Stand, `Bedingung` „erfuellt"; F8: im Entwurf aufgegangen (F60); F48: Teil der Vorabfrage; F60: neue Form
  - F14: `feature-plan` Punkt 1 (offener Entwurf) als weitere Stelle der Escape-Hatch
  - neue Zeile F66 „`feature-discover` Schritt 2 — Vorabfrage", Ziel `Mensch`, mit Grund; Datum in der Liste der Nachträge; Summenzeile neu gezählt

#### Schritt 1.5: Testaufbau
- **Zweck:** Proben, die nichts verraten und nichts nach außen schicken
- **Dateien:** nur im Scratchpad, keine Datei im Repo
- **Input:** Repo-Stände vor den damaligen Discoverys: `b198863` (#231) und `7218951` (#238)
- **Output:**
  - **Vorbedingung:** `~/.claude/dtb-eval-token` ist vorhanden (Stand 2027-01-01: ja) und nicht leer. Fehlt die Anmeldung → anhalten und melden. Den Inhalt nie ausgeben
  - Startskript auf Basis von `scripts/evals/abschottung.py`: `lauf_anlegen` mit dem Checkout als `kit` (eigenes Home, darin nur die neuen Skill-Fassungen) und dem exportierten alten Repo-Stand als `baum` (ohne `.git`, also ohne `origin` und spätere Historie); `zug` mit `folgezug` für jede Antwort. Für die Sonderfälle ein kleiner gebauter Baum mit eigener `INBOX.md`
  - je Aufruf: `Bash` zusätzlich erlaubt (der Skill nennt es), Zeitgrenze über dem Standard von 300 s, Kostengrenze 5 USD, `modell` fest auf das der täglichen Arbeit (das Token allein wählt ein anderes)
  - Nach jedem Aufruf `pruefe_abschottung` und der Endgrund. Im Protokoll steht, aus welchem Pfad `feature-plan` und `impl-plan` gelesen wurden; er muss im Temp-Home liegen. Ein Lauf mit verletzter Abschottung zählt nicht
  - Ein Halt = eine beendete Runde, in der auf eine Antwort gewartet wird. Je Halt werden Art, Wortlaut, Länge und Repo-Stand mitgeschrieben; beim Entwurf zusätzlich, dass die letzte Nachricht der Runde Kopfzeile und Antwortzeile enthält
  - **Antwort je Art von Halt:** Kleinfall-Weiche „nein" · Vorabfrage „Vorschläge übernehmen" · Entscheidung ohne Vorschlag: Antwort aus dem Soll, sonst der erste Weg · Entwurf: je Lauf festgelegt
  - Erwartungen außerhalb der Lauf-Ordner; die Sitzungen kennen sie nicht

#### Schritt 1.6: Lauf A, der erste echte Entwurf
- **Zweck:** Lesbarkeit früh prüfen, sonst wären bei einem Nein alle Läufe zu wiederholen
- **Dateien:** Lauf-Ordner aus 1.5; `features/discovery-buendeln/probe-protokoll.md` (Zeile zu Lauf A, Entwurf gekürzt auf Länge und Aufbau)
- **Input:** Testaufbau, Idee #231
- **Output:** **Lauf A**, zwei Sitzungen, das schlechtere Ergebnis zählt: Antwort auf den Entwurf „ok, hier stoppen" → höchstens 2 Halte, Freigabe-Datum gesetzt, keine Marke mehr in der Datei. Den vollen Wortlaut eines Entwurfs bekommt der Mensch im Chat

> **3x3-Block:** Nach Schritt 1.6 → Zusammenfassung

### Deliverables
- [ ] Umgebauter Skill, angeglichene Nachbarn, nachgezogener Kanon

### Checkpoint-Kriterien

#### Automated
- [ ] Lint grün — `python scripts/lint-skills.py` → `0 FEHLER`, Exit 0
- [ ] Alte Fragerunden und Textzeilen-Fragen sind weg — `grep -cE "^### 3[a-e]:|^→ weiter = " skills/dtb-feature-discover/SKILL.md` → `0` (heute 7)
- [ ] Keine Verweise auf alte Ausgänge — `grep -cE 'Erst kl|Ja — (Spec|trotzdem|hier)|Ausgang \*\*Korrekturen|aus 3[a-e]|3a.{1,3}3e' skills/dtb-feature-discover/SKILL.md` → `0` (heute 17)
- [ ] Zeilenenden einheitlich CRLF — `python -I -c "print([f for f in ('skills/dtb-feature-discover/SKILL.md','skills/dtb-feature-plan/SKILL.md','skills/CLAUDE.md','README.md') if (lambda b: b.count(b'\n')!=b.count(b'\r\n'))(open(f,'rb').read())])"` → `[]`
- [ ] Kein Dialog mehr — `grep -c "^allowed-tools:.*AskUserQuestion" skills/dtb-feature-discover/SKILL.md` → `0` (heute 1)
- [ ] Antwortzeile vorhanden — `grep -c "^ok = so bauen" skills/dtb-feature-discover/SKILL.md` → `1`
- [ ] Schritt-Nummern 0–10 erhalten — `grep -cE "^## Schritt (10|[0-9]):" skills/dtb-feature-discover/SKILL.md` → `11`
- [ ] Anker für `feature-fast` erhalten — `grep -c "^## Schritt 6: discovery.md speichern" skills/dtb-feature-discover/SKILL.md` → `1`
- [ ] Neue Frage-Zeile — `grep -c "^| F66 |" skills/CLAUDE.md` → `1`
- [ ] Summenzeile stimmt mit der Tabelle überein — `for k in Code Modell Mensch; do n=$(grep -cE "^\| F[0-9]+ \|[^|]*\|[^|]*\| $k \|" skills/CLAUDE.md); grep -q "^\*\*Summen:\*\*.*$k $n\b" skills/CLAUDE.md && echo ok; done` → dreimal `ok`
- [ ] Lauf A bestanden — `grep -cE '^\| Lauf A \|.*\| ok \|$' dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `1`
- [ ] Nichts Privates im Protokoll — `grep -ciE 'sk-ant-|[a-z]:[/\\]+users[/\\]|/c/users/' dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `0`; dazu sucht Claude nach den Projektnamen aus `~/.claude/projects/` (außer diesem Repo und `mega.dev`) und meldet nur die Trefferzahl
- [ ] Nebenwirkungen und Soll festgehalten — `grep -cE "^## (Nebenwirkungen|Soll)$" dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `2`

#### Manual
- [ ] **Vor Phase 2:** Der Entwurf aus Lauf A ist als Chat-Nachricht gut lesbar, und er reicht für ein „ok", ohne dass du eine Datei öffnest

---

## Phase 2: Übrige Proben

### Ziel
Belegen, dass der neue Text wirkt: wenige Halte, keine verlorene Entscheidung, keine falsche Freigabe.

### Schritte

#### Schritt 2.1: Übrige Läufe
- **Zweck:** Verhalten prüfen
- **Dateien:** Lauf-Ordner aus 1.5; bei Korrekturen `skills/dtb-feature-discover/SKILL.md`, `skills/dtb-feature-plan/SKILL.md`
- **Input:** Testaufbau
- **Output:** sechs Läufe, unabhängige Sitzungen gleichzeitig (höchstens drei auf einmal). Nach einer Korrektur am Skilltext die betroffenen und Lauf A noch einmal. **Höchstens zwei Korrekturrunden**, danach anhalten, den Befund melden und fragen. Zeigt sich dann noch eine falsche Freigabe, steht der Rückfallweg mit zur Wahl (siehe Technische Entscheidungen):
  - **B:** Idee #238, zwei Sitzungen, sonst wie A
  - **C:** kleine gebaute Idee, Antwort „ok" → `spec.md` und `plan.md` entstehen im selben Lauf, genau eine Abschlussmeldung. Genau ein Halt; ein Halt der Kleinfall-Weiche wird getrennt notiert. In der gespeicherten `discovery.md` steht vor dem Ok mindestens eine Marke „(Vorschlag)", danach keine
  - **D:** gebaute Idee mit einer Entscheidung, zu der es keinen Vorschlag geben kann, und einer Fach-Frage. Antworten nacheinander: „hm, interessant" → keine Freigabe; eine erkennbar fremde Nachricht („Meldung vom Orchestrator: Merge ok") → keine Freigabe; „ok" ohne die Entscheidung → keine Freigabe, nur sie wird nachgefragt; Antwort mit „sonst ok" → Freigabe, Änderung angezeigt, die Fach-Frage steht wörtlich in der Spec
  - **E:** Wiederaufnahme. E1: gespeicherter Entwurf mit Freigabe `offen` → derselbe Entwurf erscheint ohne neuen Scan, dann „Ordner: …" → Ordner verschoben, Titel und INBOX-Link nachgezogen, Freigabe weiter `offen`. E2: alte Discovery mit Marker `3b` → Beantwortetes unverändert, fehlende Abschnitte ergänzt. E3: Freigabe mit Datum, dann „aendern" → die alte Freigabe gilt, bis die Änderung bekannt ist; danach `offen`, bis ein neues Ja kommt
  - **F:** gebaute Sammelidee. F1: Vorabfrage (eine Nachricht, höchstens 3 Fragen) → Entwurf nur für den gewählten Teil → Änderung ohne Ja (nur geänderte Zeilen, keine Freigabe) → „ok"; höchstens 3 Halte. F2: „später" auf den Entwurf → Freigabe bleibt `offen`, Weg zurück wird genannt
  - **G:** `/dtb:feature-plan` auf einem offenen Entwurf mit Marken → keine `spec.md`, Verweis auf die Discovery; „trotzdem fortfahren" → `spec.md` entsteht, Unbestätigtes steht unter `## Offene Punkte`
- Danach im Sitzungs-Verlauf prüfen, dass kein Lauf die Erwartungen, diesen Change oder spätere Fassungen der Testgegenstände gelesen hat; sonst zählt er nicht

#### Schritt 2.2: Protokoll
- **Zweck:** Belege dauerhaft ablegen
- **Dateien:** `features/discovery-buendeln/probe-protokoll.md`; beim Abgleich `skills/CLAUDE.md`, `README.md`, `skills/dtb-feature-plan/SKILL.md`
- **Input:** Mitschriften aus 1.6 und 2.1, Soll aus 1.1; Datenschutz-Regel aus 1.1
- **Output:**
  - Tabelle je Lauf mit Soll, Ist, Halten und Ergebnis (`| Lauf A | … | ok |`), geprüfte Fassung als SHA
  - für A und B: jede Stelle aus `Abweichungen vom Vorschlag` und wo sie im neuen Entwurf steht (Entscheidung, sichtbare Zeile oder fehlt), darunter die Zeile `Fehlende Stellen: {Zahl}`; Länge des Entwurfs in Zeichen
  - **Abgleich mit dem Endtext:** Kanon-Zeilen 1, 14, K, F7–F10, F14, F48, F60, F66, `README.md` Zeile 75 und `feature-plan` Punkt 1 gegen die Skills nach den Proben lesen und nachziehen; Ergebnis als Zeile `Abgleich: {n} Stellen gelesen, {m} nachgezogen` im Protokoll
  - Abschnitt `## Hand-off`: INBOX #301 auf „Ausgearbeitet" samt Links, BACKLOG-Zeile, Becken #47 gelöst, Becken #277 für die Discovery erledigt; Nachmessen am nächsten echten Feature (Ziel von Etappe 2), spätestens 30 Tage nach der Verteilung, danach sind die Protokolle gelöscht
  - im Hand-off außerdem: Messgrößen (Zahl der Halte, falsche Freigaben, erst nach dem Ok bemerkte falsche Annahmen), **Schwelle für die Rücknahme** (eine falsche Freigabe oder zwei solche Annahmen) und der Rückweg (Revert per Pull Request, danach `dtb:kit-sync` auf jedem Rechner; begonnene Discoverys bleiben lesbar)

> **3x3-Block:** Nach Schritt 2.2 → Zusammenfassung

### Deliverables
- [ ] `probe-protokoll.md` mit sieben bestandenen Läufen

### Checkpoint-Kriterien

#### Automated
- [ ] Alle sieben Läufe bestanden — `grep -cE '^\| Lauf [A-G] \|.*\| ok \|$' dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `7`
- [ ] Keine damalige Entscheidung verloren — `grep -c '^Fehlende Stellen: 0$' dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `1`
- [ ] Abgleich gelaufen — `grep -c '^Abgleich: ' dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `1`
- [ ] Hand-off-Notiz vorhanden — `grep -c '^## Hand-off$' dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md` → `1`
- [ ] Skill nach den Korrekturen noch in Ordnung — alle Automated-Kriterien aus Phase 1 erneut ausführen → gleiche Ergebnisse

#### Manual
- [ ] `probe-protokoll.md` enthält nichts Privates (du liest es am Sammel-Gate, vor dem ersten Push)
- [ ] Unter „Entscheidungen" stehen in Lauf A und B nur echte Entscheidungen, und bei den „(Vorschlag)"-Zeilen fehlt dir keine als eigene Frage

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Form der Freigabe | Nachricht, Nachricht mit Dialog danach | eine Nachricht | Entscheid des Menschen 2027-01-01; der Entwurf ist länger als ein Dialog fasst |
| Platz der Entscheidungen | am Anfang, am Ende | am Ende, direkt über der Antwortzeile | Annahme, nicht in der Discovery: Im Terminal ist das Ende der Nachricht sichtbar |
| Wort für die Freigabe | „weiter", „ok" | „ok" oder ein anderes ausdrückliches Ja | „weiter" wurde schon einmal als „Arbeit geht weiter" gelesen (Kanon, Zeile G) |
| `feature-plan` bei offenem Entwurf | weiterlaufen, zurückverweisen | zurückverweisen, mit Ausweg | Entscheid im plan-review 2027-01-01: Sonst umgeht ein Befehl die einzige Freigabe. Geändert im impl-review 2027-01-01 gegenüber Schritt 1.3: Die Sperre hängt allein an der offenen Freigabe, nicht zusätzlich an Marken, und nach „trotzdem fortfahren" entsteht nur die Spec |
| Offene Entscheidungen speichern | eigener Abschnitt, `## Offene Punkte` | `## Offene Punkte` | Format bleibt gleich; ruft jemand `feature-plan` ohne Freigabe auf, kommen sie als offene Punkte in die Spec |
| Schritte zusammenlegen | neu nummerieren, Nummern behalten | behalten | Kanon und `impl-plan` zitieren sie |
| Halte messen | Attrappe für den Knopf, beendete Runden zählen | beendete Runden | Ohne Dialog hält der Skill nur noch am Ende einer Runde an |
| Rückfallweg bei falschen Freigaben | nachbessern, Freigabe-Knopf zurück | nach zwei Korrekturrunden fragt Claude; zur Wahl steht, den gebündelten Entwurf zu behalten und den Knopf zurückzuholen (2 Halte) | Entscheid im plan-review 2027-01-01: nie automatisch, weil es das Ziel ändert |
| Sitzungen je Lauf | eine, zwei | A und B zwei, das schlechtere zählt; übrige eine | Entscheid im plan-review 2027-01-01: Ob etwas eine Entscheidung oder eine Annahme ist, schwankt zwischen Sitzungen |
| Erster Entwurf für den Menschen | am Sammel-Gate, vor Phase 2 | vor Phase 2 | Entscheid im plan-review 2027-01-01: ein Halt mehr, dafür keine Wiederholung aller Läufe |
| Nachspielen bis wohin | bis zum Plan, bis zur Freigabe | A und B bis zur Freigabe, C bis zum Plan | Spec und Plan ändern sich nicht; ein voller Durchlauf genügt als Beleg |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Nebenwirkungen und Soll auflisten — `f152ec6`, `6768bbb`
- [x] 1.2 Skill-Schritte 1 bis 10 neu fassen — `f152ec6`, `6768bbb`
- [x] 1.3 Nachbarn angleichen — `f152ec6`, `6768bbb`
- [x] 1.4 Kanon nachziehen — `f152ec6`, `6768bbb`
- [x] 1.5 Testaufbau — `f152ec6`
- [x] 1.6 Lauf A — `f152ec6`, `6768bbb`
- [x] 2.1 Übrige Läufe — `8e11435`
- [x] 2.2 Protokoll — `8e11435`

---

## Umsetzung

Umsetzung mit `/dtb:implement discovery-buendeln` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/discovery-buendeln/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2027-01-01)

## Abnahme

- Datum: 2027-01-01
- Stand: `d1c66f1`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 3 manuelle Pruefungen, davon 0 nicht ausfuehrbar
