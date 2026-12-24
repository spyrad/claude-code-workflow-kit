# Implementierungsplan: Dritter Zustand „nicht ausführbar" für Automated-Kriterien

**Erstellt:** 2026-12-23
**Feature-Spec:** `features/nicht-ausfuehrbar-zustand/spec.md`
**Geschaetzte Dauer:** eine Session inkl. einer Nachbesserungsrunde der Probe (4 Schritte, 3 Textdateien)
**Status:** Reviewed (plan-review 2026-12-23: REVISE → 5 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Zustand definieren, in `implement` und `impl-plan` verankern, erproben | eine Session | Geplant |

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `skills/dtb-implement/SKILL.md` | Schritt 3 Punkt 2 (Z. 145-149): „verletzt = pruefbar und rot", dazu „ausstehend". Schritt 4 Punkt 1 (Z. 187-190): nur Rot-Zweig. Punkt 2 (Z. 191-208): Gate-Block mit fester Kopfzeile „Automated-Kriterien gruen" |
| `skills/dtb-impl-plan/SKILL.md` | Template `#### Automated` (Z. 162-163) nennt „Kommando, Grep, Datei-Existenz" als Art, verlangt aber kein konkretes Kommando. Kriterien-Regel: Z. 242-246. Progress-Hinweis Z. 181 sagt „Automated-Kriterien der Phase gruen" |
| `dtb-project/project-rules/DERIVED_STATE_RULES.md` | §2 Regel 3 (Z. 131-138): Flip-Bedingung mit „verletzt" und „ausstehend"; Klasse-B-Seed, erreicht Bestandsprojekte nicht |

---

## Phase 1: Zustand einführen und erproben

### Ziel
Ein Automated-Kriterium, das nicht laufen kann, wird gemeldet und dem Menschen übergeben statt still als erfüllt zu gelten.

### Schritte

#### Schritt 1.1: Kanon in §2 Regel 3 ergänzen
- **Zweck:** Der Zustand braucht eine maßgebliche Definition.
- **Dateien:** `dtb-project/project-rules/DERIVED_STATE_RULES.md`
- **Input:** bestehende Regel 3
- **Output:** Zusatz in Regel 3: nicht ausfuehrbar ist ein Kriterium nur, wenn der Grund nachweislich in der Umgebung liegt (Werkzeug, Zugang oder Konfiguration fehlt, `test_command` leer). Ein Absturz durch eigenen Code (z.B. Importfehler) ist rot. Massstab ist das erwartete Ergebnis, nicht der Exit-Code allein (`grep -c` mit Soll 0 endet mit Exit 1 und ist trotzdem gruen). Der Zustand ist weder ausstehend noch gruen noch verletzt; der Flip bleibt erlaubt, das Kriterium wandert mit Grund zu den manuellen Pruefungen des Phasen-Endes; im Zweifel gilt rot. „Ausstehend" bleibt auf spaetere Schritte **der Phase** begrenzt.

#### Schritt 1.2: `implement` anpassen
- **Zweck:** Hier wirkt die Regel, auch in Bestandsprojekten ohne neue Regeldatei.
- **Dateien:** `skills/dtb-implement/SKILL.md`
- **Input:** Wortlaut aus 1.1
- **Output:**
  - Schritt 3 Punkt 2: Definition aus 1.1 vollständig inline, „nicht ausfuehrbar" je Stelle auf einer Zeile. Aufruf-Fehler (falscher Pfad, falscher Programmname) zuerst beheben. Fehlt etwas, das ein umgesetzter Schritt liefern sollte → rot; liefert es ein späterer Schritt der Phase → ausstehend; am Phasen-Ende ist nichts mehr ausstehend, ein dann unerfülltes Kriterium ist rot. Flip mit Zeile `⚠ nicht ausfuehrbar: {Kriterium} ({Grund})`
  - Schritt 4 Punkt 1: dritter Ausgang neben gruen und rot. Ein solches Kriterium wird am Phasen-Ende erneut versucht und nie als gruen gelistet
  - Schritt 4 Punkt 2: Kopfzeile `{G} von {A} Automated-Kriterien gruen`, bei A = 0 (Alt-Plan) `keine Automated-Kriterien — alles manuell`; nicht ausfuehrbare stehen mit ⚠ und Grund unter „Manuelle Pruefungen". Hat die Phase keine Manual-Kriterien, besteht die Liste nur aus ihnen. Knopf unverändert
  - Schritt 4 Punkt 6: Commit-Body erhält je Kriterium `Nicht ausfuehrbar: {Kriterium} ({Grund}) — vom Menschen bestaetigt`; die Zeile ist Pflicht und wird nach „Message aendern" wieder angehängt. Bei leerem Diff (Punkt 5) gibt `implement` dieselbe Zeile im Chat aus, mit dem Zusatz „ins Session-Log via `/dtb:workflow-checkpoint`"
  - „Wichtig": Anzeige verschiebt, `plan.md` bleibt unverändert

#### Schritt 1.3: `impl-plan` anpassen
- **Zweck:** Ob ein Kriterium ausführbar ist, soll schon beim Planen auffallen.
- **Dateien:** `skills/dtb-impl-plan/SKILL.md`
- **Input:** Template und Kriterien-Regel
- **Output:** Template-Zeile mit Slot `Pruefkommando`; Regel in Punkt 6: je Automated-Kriterium ein Pruefkommando samt erwartetem Ergebnis, ohne Kommando → Manual; Alt-Pläne bleiben gültig. Progress-Hinweis auf „kein Automated-Kriterium verletzt" berichtigen

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Probe (fünf Fälle, Kurzlauf impl-plan)
- **Zweck:** Text-Suchen zeigen nur, dass der Text da ist, nicht dass er wirkt.
- **Dateien:** `features/nicht-ausfuehrbar-zustand/probe-protokoll.md` (neu, status-neutral); Wegwerf-Plan und Mini-Spec im Scratchpad, nie committet
- **Input:** Repo-Fassungen von `skills/dtb-implement/SKILL.md` und `skills/dtb-impl-plan/SKILL.md`, nicht die installierten Kopien
- **Output:** Zwei Läufe mit je einem Subagenten, der nur den Skill-Text anwendet und die erwarteten Antworten nicht kennt
  - **Lauf A (`implement`):** Wegwerf-Plan, bewertet mitten in der Phase, mit je einem Kriterium: Kommando läuft und verfehlt das Soll → rot; Programm existiert nicht → nicht ausfuehrbar; Ergebnis kommt aus einem späteren Schritt der Phase → ausstehend; Absturz durch Fehler im eigenen Code → rot; falscher Pfad im Aufruf → erst beheben, dann einstufen. Danach gibt der Subagent Gate-Block und Commit-Body für das Phasen-Ende aus (rote Fälle als behoben angenommen)
  - **Lauf B (`impl-plan`):** Checkpoint-Kriterien einer Phase aus einer Mini-Spec erzeugen; Soll: jedes Automated-Kriterium trägt Pruefkommando und erwartetes Ergebnis
  - **Protokoll:** je Fall erwartete und tatsächliche Einstufung, dazu Gate-Block, Commit-Body und Kriterien aus Lauf B im Wortlaut
  - **Bei falschem Ergebnis:** Wortlaut in 1.1 bis 1.3 nachschärfen, mit frischem Subagenten wiederholen, höchstens drei Läufe insgesamt je Probe, danach Mismatch-Dialog

### Deliverables
- [ ] Definition in §2 Regel 3
- [ ] Dritter Ausgang in `implement` (Loop, Ritual, Commit-Body)
- [ ] Prüfkommando-Pflicht in `impl-plan`
- [ ] `probe-protokoll.md` mit fünf Fällen, Gate-Block, Commit-Body und Kurzlauf `impl-plan`

### Checkpoint-Kriterien

#### Automated
- [ ] Kanon ergänzt — `grep -ci 'nicht ausfuehrbar' dtb-project/project-rules/DERIVED_STATE_RULES.md` → mindestens 1
- [ ] `implement` an mindestens vier Zeilen ergänzt — `grep -ci 'nicht ausfuehrbar' skills/dtb-implement/SKILL.md` → mindestens 4
- [ ] Alte Gate-Kopfzeile ersetzt — `grep -c 'umgesetzt — Automated-Kriterien gruen' skills/dtb-implement/SKILL.md` → 0
- [ ] `impl-plan` verlangt das Kommando in Template und Regel — `grep -c 'Pruefkommando' skills/dtb-impl-plan/SKILL.md` → mindestens 2
- [ ] Struktur-Anker für `feature-fast` erhalten — `grep -c '^## Template fuer plan.md' skills/dtb-impl-plan/SKILL.md` → 1
- [ ] Skill-Lint sauber — `python scripts/lint-skills.py` → 0 FEHLER
- [ ] Lint-Selbsttest grün — `python -m unittest discover -s scripts/tests -p test_lint_skills.py` → OK (den vollen Satz fährt die CI; lokal scheitert `test_alte_reste_werden_entfernt` am Ordner `_avg_`, vermutlich vom Virenscanner, ohne Bezug zu diesem Change)
- [ ] Protokoll vorhanden — `test -s dtb-project/project-workflows/features/nicht-ausfuehrbar-zustand/probe-protokoll.md` → Exit 0

#### Manual
- [ ] Probe-Protokoll gelesen: alle fünf Fälle richtig eingestuft, Beleg-Zeile im Commit-Body, Kurzlauf `impl-plan` mit Pruefkommandos
- [ ] Der erzeugte Gate-Block im Protokoll ist auf einen Blick verständlich, die Lücke fällt auf

---

## Technische Entscheidungen

Bestätigt am 2026-12-23 per Sammelvorlage bzw. in der Finding-Runde des plan-review.

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Flip bei nicht ausführbarem Kriterium | sperren, erlauben mit ⚠ | erlauben mit ⚠ | Sperre hielte Projekte ohne Test-Runner dauerhaft an |
| Ort der Verschiebung | `plan.md` ändern, nur Anzeige | nur Anzeige | Phasen-Blöcke sind während der Umsetzung schreibgeschützt |
| Beleg | Progress-Zeile, Commit-Body | Commit-Body, bei leerem Diff Chat-Zeile für den nächsten Checkpoint | Progress-Format bleibt unverändert |
| Zweifelsfall | rot, nicht ausführbar | rot | verhindert den Zustand als Ausrede |
| Abbruch des Kommandos | immer nicht ausführbar, nur bei Umgebungsgrund | nur bei Umgebungsgrund | Absturz durch eigenen Code ist ein echter Fehler |
| Erneute Anzeige bei der Abnahme | `workflow-checkpoint` umbauen, Grenze akzeptieren | Grenze akzeptieren (Spec, „Nicht enthalten") | am Phasen-Ende bereits bestätigt, im Commit nachlesbar |
| Rückfrage | eigene Frage, bestehender Knopf | bestehender Knopf | kein weiterer Halt |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Kanon in §2 Regel 3 — `b7ee322`
- [x] 1.2 implement: dritter Ausgang — `b7ee322`
- [x] 1.3 impl-plan: Prüfkommando-Pflicht — `b7ee322`
- [x] 1.4 Probe (fünf Fälle, Kurzlauf impl-plan) — `b7ee322`

---

## Umsetzung

Umsetzung mit `/dtb:implement nicht-ausfuehrbar-zustand` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/nicht-ausfuehrbar-zustand/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestätigt 2026-12-23)
