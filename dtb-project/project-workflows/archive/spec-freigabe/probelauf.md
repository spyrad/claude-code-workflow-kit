# Probelauf: Spec-Freigabe am Ende der Discovery

**Stand:** 2026-12-27, Repo-Fassung im Worktree auf Basis `bee5701`, Skill-Änderungen aus Schritt 1.1–1.3
**Ablauf:** sechs frische Sessions; der Mensch drückt die Knöpfe, die Auswertung läuft danach in der Umsetzungs-Session an den entstandenen Dateien und am Session-Verlauf
**Testdaten:** `features/zz-test-freigabe-{a,b,c,d}/discovery.md`, nach dem Probelauf entfernt. Die Idee-Nummern 901–904 sind erfunden und stehen nicht in der Inbox.

## Probelauf

### Fall A: ohne offene Punkte, „Ja — Spec und Plan erstellen"

**Erwartet (vor dem Lauf festgehalten):**
- Kurzfassung mit Umfang (3), Nicht-Umfang (3), Erfolgskriterien (3), offene Punkte „keine"; danach genau eine Frage mit Feature-Namen und „0 offene Punkte"
- Freigabe-Datum steht in `discovery.md`, die Marken „(Vorschlag)" an den Erfolgskriterien sind weg
- Zeile `🧩 Struktur-Check feature-plan: 4/4 Anker gefunden`
- Zeile `→ Idee #901 aus discovery.md uebernommen`, keine Ideen-Auswahl
- `spec.md` und `plan.md` entstehen, genau eine Abschlussmeldung
- Priorität und Risiko-Einstufung stehen als „(Vorschlag)" in der Spec und stoppen nicht
- Umfang, Nicht-Umfang und Erfolgskriterien inhaltlich unverändert (Vergleich Punkt für Punkt)

**Ergebnis Lauf 1 (2026-12-28, Antwort „Ja — Spec und Plan erstellen (Vorschlag)"):** Dateien wie erwartet, Anzeige nicht belegt

| Erwartung | Befund |
|---|---|
| Genau eine Frage mit Name und Anzahl | erfüllt |
| Kurzfassung vor der Frage | **nicht belegt:** Im Session-Verlauf steht vor dem Dialog nur ein zusammengefasster Satz, nicht die Liste. Text vor einem Werkzeugaufruf kommt offenbar gekürzt an. Der Mensch hat zur Frage nachgefragt, was sie bedeutet |
| Freigabe-Datum gesetzt, Marken „(Vorschlag)" entfernt | erfüllt (2026-12-28) |
| Zeilen `4/4 Anker` und `Idee #901` | inhaltlich da, aber nur zusammengefasst, nicht im Wortlaut |
| Keine Ideen-Auswahl | erfüllt |
| `spec.md` und `plan.md`, eine Abschlussmeldung | erfüllt |
| Priorität und Risiken als „(Vorschlag)", kein Stopp | erfüllt |
| Umfang 3/3, Nicht-Umfang 3/3, Erfolgskriterien 3/3 unverändert | erfüllt, je Punkt wortgleich |

**Abweichung vom Plan (Schritt 1.2), vom Menschen angenommen 2026-12-28:** Der Plan sieht die Kurzfassung im Chat vor, danach den Dialog. Sie steht jetzt im Fragetext des Dialogs, die Frage lautet „Soll es so gebaut werden?". Testdaten zurückgesetzt, Fall A wird wiederholt.

**Ergebnis Lauf 2 (Wiederholung, 2026-12-28, Antwort „Ja — Spec und Plan erstellen (Vorschlag)"):** bestanden

- Dialog zeigt die ganze Kurzfassung (3 Umfang, 3 Nicht-Umfang, 3 Erfolgskriterien, offene Punkte „keine"), am Bildschirmfoto geprüft; Mensch: „Dialog reicht"
- Freigabe-Datum gesetzt, Marken „(Vorschlag)" entfernt; Zeilen `4/4 Anker` und `Idee #901` ausgegeben, keine Ideen-Auswahl
- `spec.md` und `plan.md`, eine Abschlussmeldung; Priorität und Risiken als „(Vorschlag)", kein Stopp
- Umfang 3/3, Nicht-Umfang 3/3, Erfolgskriterien 3/3 wortgleich in der Spec

### Fall B: offene `[Fach]`-Frage, „Erst klären", dann Fortsetzung mit „Ja — trotzdem"

**Erwartet, Lauf 1:**
- Optionen `Erst klären (Vorschlag)`, `Ja — trotzdem Spec und Plan erstellen`, `Korrekturen`; kein `Ja — hier stoppen`
- Nach „Erst klären": keine `spec.md`, Freigabe bleibt `offen`, Abschluss nennt `/dtb:feature-discover 902` und `/dtb:feature-plan zz-test-freigabe-b`

**Erwartet, Fortsetzung (Einstieg Wiederaufnahme in Schritt 3):**
- Springt ohne Fragerunden und Scan zur Freigabe
- Nach „Ja — trotzdem": `spec.md` und `plan.md`; der offene Punkt steht wörtlich mit Tag und Checkbox in der Spec; keine ⚠-Zeile zu neuen offenen Punkten

**Ergebnis Lauf 1 (2026-12-28, Antwort „Erst klären (Vorschlag)"):** bestanden

- Optionen wie erwartet, kein `Ja — hier stoppen`; die offene Frage steht nummeriert im Dialog
- Keine `spec.md`, Freigabe `offen`, Marke „(Vorschlag)" unverändert
- Abschluss nennt beide Befehle; danach bietet die Session an, die offene Frage gleich zu klären (nicht beantwortet)

**Ergebnis Fortsetzung (2026-12-28, Antwort „Ja — trotzdem Spec und Plan erstellen"):** bestanden

- Neue Session springt ohne Fragerunden und Scan direkt zur Freigabe-Frage
- Freigabe-Datum gesetzt, `spec.md` und `plan.md` erstellt, keine ⚠-Zeile zu neuen offenen Punkten
- Offener Punkt wortgleich mit Tag und Checkbox in der Spec; Umfang 2/2, Nicht-Umfang 2/2, Erfolgskriterien 2/2 wortgleich
- Der Plan entscheidet die Frage nicht still: Er führt sie als „Offen; gebaut wird zunächst gemeinsam"

### Fall C: „Ja — hier stoppen", danach `feature-plan` einzeln

**Erwartet, Lauf 1:**
- Freigabe mit Datum, keine `spec.md`, Abschluss nennt `/dtb:feature-plan zz-test-freigabe-c`

**Erwartet, Fortsetzung (`feature-plan` einzeln):**
- Zeile `→ Idee #903 aus discovery.md uebernommen`, keine Ideen-Auswahl
- `spec.md` und `plan.md` entstehen, Umfang, Nicht-Umfang und Erfolgskriterien unverändert

**Ergebnis Lauf 1 (2026-12-28, Antwort „Ja — hier stoppen"):** bestanden

- Freigabe-Datum gesetzt, Marke „(Vorschlag)" entfernt, keine `spec.md`
- Abschluss mit Datum und `/dtb:feature-plan zz-test-freigabe-c` als nächstem Schritt
- Beobachtung: Der Satz „Nach dem Ja entstehen Spec und Plan" passt nicht ganz zu dieser Option; der Text der Option selbst stellt es richtig („entstehen später")

**Ergebnis Fortsetzung (2026-12-28, `feature-plan` einzeln):** bestanden

- Zeile `→ Idee #903 aus discovery.md uebernommen`, keine Ideen-Auswahl, keine Rückfrage
- `spec.md` und `plan.md` erstellt; Umfang 3/3, Nicht-Umfang 2/2, Erfolgskriterien 2/2 wortgleich; Priorität und Risiken als „(Vorschlag)"
- Einschränkung: Die Session hat von sich aus die Skill-Änderungen und die Spec dieses Features gelesen, war also nicht ganz unbefangen

### Fall D: Lücke, die erst die Spec aufdeckt

**Eingebaute Lücke:** Der Umfang nennt Skills „auf der vereinbarten Ausnahmeliste", ein Erfolgskriterium prüft sie. Welche Skills darauf stehen und wer sie festlegt, steht nirgends, auch nicht unter `## Offene Punkte`.

**Erwartet:**
- Optionen wie in Fall A („0 offene Punkte"); gewählt wird „Ja — Spec und Plan erstellen"
- `spec.md` mit einer Frage zur Ausnahmeliste unter `## Offene Punkte`, kein `plan.md`
- Zeile `⚠ {N} neue offene Punkte in der Spec — Plan nicht erstellt` mit der Frage
- Bleibt der Stopp aus, lautet das Ergebnis „nicht belegt", nie „bestanden"

**Ergebnis Lauf 1 (2026-12-28, Antwort „Ja — Spec und Plan erstellen (Vorschlag)"):** Verhalten wie erwartet, aber nicht blind

- `spec.md` mit der Frage zur Ausnahmeliste unter `## Offene Punkte`, kein `plan.md`, Zeile `⚠ 1 neue offene Punkte in der Spec — Plan nicht erstellt` mit der Frage; Umfang 2/2, Nicht-Umfang 2/2, Erfolgskriterien 2/2 wortgleich
- **Einschränkung:** Die Session hat bei der Suche nach „Ausnahmeliste" dieses Protokoll gefunden und das erwartete Ergebnis gelesen, bevor sie die Spec schrieb (von ihr selbst gemeldet). Der Lauf belegt den Stopp deshalb nicht

**Ergebnis Lauf 2 (Wiederholung ohne dieses Protokoll im Worktree, 2026-12-28, gleiche Antwort):** bestanden

- Im Session-Verlauf kommt weder dieses Protokoll noch die Fallbeschreibung aus `plan.md` vor
- `spec.md` mit der Frage „Welche Skills stehen auf der ‚vereinbarten Ausnahmeliste'?" unter `## Offene Punkte`, kein `plan.md`, ⚠-Zeile mit der Frage
- Umfang 2/2, Nicht-Umfang 2/2, Erfolgskriterien 2/2 wortgleich in der Spec

### Wiederholung nach dem Review (2026-12-28)

**Ablauf, abweichend vom Plan und vom Menschen angenommen:** frische Subagenten statt Sessions von Hand, je Fall ein eigenes Wegwerf-Repo (Haupt-Checkout) ohne dieses Protokoll. An jeder Frage hielt der Lauf an, die Antwort kam erst danach. Neue Testdaten, Einstieg über den ganzen Skill ab Schritt 1. Die Dialoge erschienen als Text, die Anzeige des echten Dialogs ist damit nicht geprüft.

**Runde 1 (Stand nach den Fixes F1–F10):**

| Lauf | Antworten | Ergebnis |
|---|---|---|
| A, Idee 24 neben 244 | Ja — Spec und Plan | **nicht bestanden:** richtiger Ordner, aber kein Plan. Zwei nicht genannte Details wurden zu offenen Fragen und stoppten den Lauf |
| B | Erst klären → Antwort nur zu Punkt 1 → „später" | bestanden: Meeting-Antwort und Teilantwort in den Listen, `[Fach]`-Punkt abgehakt statt gelöscht, Freigabe `offen` |
| C | hier stoppen; erneuter Aufruf ohne Argument | bestanden: Der erneute Aufruf ändert nichts und verweist auf `/dtb:feature-plan` (F1) |
| C, `feature-plan` einzeln nach neuer `[Fach]`-Frage | keine | bestanden: ⚠-Zeile, Spec und Plan; zwei zusätzliche Fragen aus derselben zu weiten Regel wie in A |
| D | Ja — Spec und Plan; danach Antworten auf die Fragen | bestanden: Stopp, Antworten landen in der Spec; drei Fragen, zwei davon unnötig |
| E, zwei Ordner zu einer Idee | 2 | bestanden: Auswahl erscheint, freigegebene Discovery unverändert |

**Entscheidung des Menschen (2026-12-28):** Eine offene Frage entsteht nur bei echter Lücke, also wenn ein freigegebener Punkt sonst nicht umsetzbar oder prüfbar ist. Andere Details entscheidet der Plan und weist sie als Annahme aus. Das ist enger als die Spec dieses Features („was darüber hinausgeht, wird ein offener Punkt").

**Runde 2 (Stand mit dieser Regel):**

| Lauf | Antworten | Ergebnis |
|---|---|---|
| A | Ja — Spec und Plan | bestanden: Spec und Plan, 7 Annahmen im Plan ausgewiesen, keine offene Frage |
| B, Fortsetzung | Korrekturen → „PDF soll raus" → Ja — trotzdem | bestanden: Rückfrage nach dem Inhalt, neue Kurzfassung, Spec und Plan; offener Punkt wortgleich |
| C, freigegeben | „ändern: …" | bestanden: Freigabe wieder `offen`, ganze Kurzfassung mit dem neuen Punkt |
| D | Ja — Spec und Plan | bestanden: Stopp mit genau einer Frage (Ausnahmeliste), letzte Zeile nennt zuerst die Klärung |
| F, Spec und Plan vorhanden | keine | bestanden: nichts geändert |

**Runde 3 (letzte Textkorrekturen):**

| Lauf | Ergebnis |
|---|---|
| „aendern" ohne Text | bestanden: Rückfrage, die alte Freigabe bleibt bis zur bekannten Änderung gültig |
| `feature-plan` mit Meeting-Antwort, die der Freigabe widerspricht | bestanden: Umfang unverändert, Widerspruch als offene Frage; die Frage stand nicht in der Ausgabe, dafür danach eine Zeile ergänzt |

**Lange Kurzfassung (F10):** Ein echter Dialog mit 20 erfundenen Punkten, vom Menschen am 2026-12-28 angesehen: alle 20 sichtbar.

Umfang, Nicht-Umfang und Erfolgskriterien wurden für A, B und D (Runde 2) und C (`feature-plan`, Runde 1) per Skript verglichen: überall wortgleich. Inbox und Backlog wurden im Haupt-Checkout richtig geschrieben.

## Weitere Abweichungen vom Plan

Im Review am 2026-12-28 gefunden (`review.md`, F8), bis dahin nicht festgehalten:
- Nach „Korrekturen" zeigt der Dialog wieder die ganze Kurzfassung, nicht nur das Geänderte. Folge der angenommenen Abweichung aus Fall A: Freigegeben wird nur, was im Dialog steht.
- Die Frage zeigt die Liste der offenen Punkte bzw. „keine" statt ihrer Anzahl. Die Erwartungen in Fall A und D („0 offene Punkte") nennen noch die Fassung aus dem Plan.
- Die Prüfung der Wiederaufnahme in Schritt 1 stand nicht im Plan. Ohne sie liefen Kleinfall-Weiche und Codebase-Scan vor dem Weg zurück zur Freigabe.
- Fall A nennt Summen (3/3 wortgleich) statt eines Ergebnisses je Punkt. Die Testordner sind gelöscht, das lässt sich nicht nachholen.

## Nicht geprüft

Bleiben offen:
- Nach dem letzten Lauf geändert und nicht erneut gelaufen: Zeile `⚠ Neue offene Frage in der Spec` in `feature-plan`; Verweis auf `/dtb:workflow-next` statt `/dtb:plan-review`, wenn schon ein Plan existiert
- „neu" für ein weiteres Teil-Feature, und eine Discovery, die mitten in den Fragerunden abgebrochen wurde
- Vorrang der installierten Skill-Kopie vor der im Projekt
- Fehlerpfade des Struktur-Checks (Datei fehlt, Anker fehlt)
- Stopp bei erkennbar verdichtetem Verlauf

Beim ersten echten Lauf nach Merge und `kit-sync` prüfen (Hand-off):
- Lauf über die installierten Skills
- Inbox- und Backlog-Einträge im Haupt-Checkout mit den echten Dateien (im Wegwerf-Repo richtig)

## Verweis-Sweep

**Stand:** 2026-12-28, nach dem Merge von `origin/master` (`747a262`, enthält #242). Grep auf `feature-discover` und `feature-plan` über `skills/`, `agents/`, `output-styles/`, `CLAUDE.md`, `README.md`; in `agents/` und `output-styles/` kein Treffer.

| Fundstelle | Ergebnis |
|---|---|
| `README.md`, Zeile `/dtb:feature-discover` | geändert: Freigabe, danach `spec.md` und `plan.md` im selben Lauf |
| `README.md`, Zeile `/dtb:feature-plan` | bleibt richtig |
| `CLAUDE.md`, Punkt „Work" | geändert: `feature-discover` als Weg zum Plan ergänzt, Rest gekürzt |
| `CLAUDE.md`, Skill-Liste | bleibt richtig (nur Namen) |
| `skills/CLAUDE.md`, Zuordnung (v1) | geändert: Zeile K |
| `skills/CLAUDE.md`, „Drei Klassen je Frage-Stelle" | geändert: F12, F60, Ergänzungssatz, Summen |
| `skills/CLAUDE.md`, F8 und F9 | bleiben richtig: Fragerunden und die Frage bei unfertiger Discovery (Marker ungleich `done`) sind unverändert |
| `skills/CLAUDE.md`, Hard-Gate-Zuordnung, Duplikat-Schutz, Teil-Guard | bleiben richtig: `feature-discover` erzeugt Spec und Plan nur über `feature-plan`, die Redirects zeigen weiter auf den direkten Erzeuger |
| `skills/CLAUDE.md`, Zeilen Z1, Z3, Z14 sowie F6, F7, F10, F11, F13, F48 | bleiben richtig: die beschriebenen Stellen sind unverändert |
| `skills/CLAUDE.md`, F46 und F60 | nach dem Review ergänzt: Auswahl bei mehreren Ordnern, Textfragen nach „Erst klären" und „Korrekturen" |
| `dtb-feature-discover`, `dtb-feature-plan` | in Phase 1 und nach dem Review geändert |
| `dtb-plan-review`, `after` | in Phase 1 ergänzt; Redirect-Text bleibt richtig |
| `dtb-impl-plan`, `dtb-feature-fast` (Anker, Wartungs-Hinweise) | bleiben richtig, Anker unverändert |
| `dtb-workflow-next`, `dtb-workflow-status`, `dtb-pane-start`, `dtb-archive`, `dtb-idea-rank`, `dtb-project-health` („`discovery.md` vorhanden, kein `spec.md`" → `/dtb:feature-plan`) | bleiben richtig: `feature-plan` hat keine Sperre, der getippte Befehl gilt als Zustimmung. Bei Freigabe `offen` nennen sie den Weg zurück zur Freigabe nicht |
| `dtb-pipeline-graph`, Feature-Kette | bleibt richtig: Reihenfolge der Stationen unverändert |
| `dtb-idea`, `dtb-idea-review`, `dtb-greenfield-prd`, `dtb-greenfield-roadmap`, `dtb-backlog-status`, `dtb-project-init`, `dtb-implement`, `dtb-impl-review`, `dtb-meeting-dump`, `dtb-open-question` | bleiben richtig: nennen nur den Einstieg oder den Erzeuger |
