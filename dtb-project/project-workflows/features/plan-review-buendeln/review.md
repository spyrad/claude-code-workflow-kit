# Review-Snapshot: plan-review-buendeln
Scope: `skills/dtb-plan-review/SKILL.md`, `skills/CLAUDE.md`, `spec.md`, `discovery.md`, `probe-protokoll.md` (5 Dateien aus 3 Commits) · Geprueft bis: `45e39b6` · Datum: 2026-12-29
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | WARNING |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings

### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-plan-review/SKILL.md:569-572 — Wann ein WARN offen ist, hat zwei Lesarten: „behoben, wenn der Planstand ihn behebt" gegen „offen, sobald seine Empfehlung abgelehnt ist". In beiden Probeläufen mit 21 Empfehlungen endete der Plan deshalb auf `Reviewed`, obwohl ein Teil einer WARN-Empfehlung sichtbar abgelehnt war. 6.1 (Z. 610-612) verlangt bei Teilannahme `Entwurf`, „kein Ermessen".
Fix: Option A (Empfehlung): Streng nach 6.1, Zeile 572 wird „Offen ist ein WARN, sobald eine seiner Empfehlungen ganz oder teilweise abgelehnt (auch auf deinen Rat, auch als `nicht: {Teil}`) oder nicht eingearbeitet wurde; das geht der Regel darueber vor. Eine geaenderte Fassung ohne weggelassenen Teil und `entfällt durch Nr. {m}` zaehlen nicht als Ablehnung." Option B: Teilablehnung darf als behoben gelten, aber nur, wenn die Zeile in der Frage `WARN behoben durch Nr. {m}` gezeigt hat; sonst offen.
Decision: FIXED

### F2 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-plan-review/SKILL.md:451-455 — In der Umfangs-Regel greifen „im Zweifel Umfang" und „anderes Verhalten in einem Randfall ist kein Umfang" zugleich. In der Probe lief Nr. 5 der 21er-Liste, die einzige echte Umfangs-Änderung laut Soll, in einer von zwei Sitzungen im Block. Das verletzt das Erfolgskriterium „immer einzeln gefragt" (spec.md:88).
Fix: Satz 2 und 3 der Regel ersetzen: „Ja → Umfang. Ein anderes Verhalten in einem Randfall ist nur dann kein Umfang, wenn danach jeder Fall aus „Enthalten" weiter geliefert wird; faellt einer weg, ist es Umfang. Kein Umfang sind ausserdem ein praeziserer Wortlaut und Tests, Belege oder Absicherungen des Geplanten. Bleibt danach ein Zweifel → Umfang."
Decision: FIXED

### F3 — Plan Adherence — [S:Mittel × I:Hoch]
dtb-project/project-workflows/features/plan-review-buendeln/probe-protokoll.md:107,140,144 — Der Fall „verlangt mehr als gezeigt" ist nie geprobt, Lauf C steht trotzdem auf „alles eingetreten". Der genannte Blob `d3a54397c5dd` ist der Hash der Arbeitskopie und in Git nicht auffindbar (committet: `b994b673ad08`). Mit jeder Änderung am Skilltext gelten die Proben nicht mehr für den Endtext.
Fix: Nach den übrigen Fixes die acht Sitzungen (Läufe A bis E) mit dem Endtext wiederholen, C1 um „mehr als gezeigt" und D um einen Einspruch erweitern, den nur der Zweit-Prüfer abdeckt; Protokoll mit Ergebnis und Git-Blob nachführen.
Decision: FIXED (Runde 4 am 2026-12-30: alle fünf Läufe ok; die Umfangs-Regel aus F2 ist dafür nach Entscheid des Menschen enger gefasst, siehe probe-protokoll.md)

### F4 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-plan-review/SKILL.md:431-432,573-575 — Empfehlungen nur vom Zweit-Prüfer zählen an zwei Stellen falsch (nur bei eingeschaltetem Zweit-Prüfer, aus dem Text abgeleitet): In der Gegenprobe decken sie einen bestätigten Einspruch ab, der dann mit „Alle wie vorgeschlagen" unbehoben bleibt und trotzdem `Reviewed` ergibt. Bei „Später" halten sie den Plan auf `Entwurf`, obwohl 3d und 6.1 das ausschließen.
Fix: Gegenprobe: „… hat mindestens eine Empfehlung, die nicht nur vom Zweit-Pruefer stammt". Später: „REVISE → „Findings offen" (ausser offen sind nur noch Empfehlungen allein vom Zweit-Pruefer, siehe 6.1)".
Decision: FIXED

### F5 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-plan-review/SKILL.md:482,488-490 — Eine Einzelfrage ohne klaren Vorschlag trägt trotzdem den Knopf „Wie vorgeschlagen (Vorschlag)"; der Plan verlangt dort keine Marke. In der Auswahl „Warum einzeln" fehlt der Fall „verlangt mehr als gezeigt" aus 5.4.
Fix: Die Marke „(Vorschlag)" entfällt überall, wo es keinen klaren Vorschlag gibt; die Vorschlagszeile heißt dann `Kein klarer Vorschlag — Tendenz: {Weg}`, der erste Knopf `Übernehmen`. „Warum einzeln" bekommt `| verlangt mehr als gezeigt: {was}`.
Decision: FIXED

### F6 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-plan-review/SKILL.md:525,528,539 — „7 nein" ist zweideutig, wenn Zeile 7 „nicht übernehmen" lautet: Vorschlag ablehnen (also übernehmen) oder Empfehlung ablehnen. Die Eingabe `{n} übernehmen` steht nicht im Fragetext.
Fix: Neuer Punkt „`{n} nein` heisst immer: kommt nicht in den Plan. `{n} übernehmen` nimmt eine Zeile auf, die auf „nicht übernehmen" steht, auch in der Zweit-Pruefer-Gruppe." Kopf der Gruppe: `Nur vom Zweit-Prüfer — ohne Zutun nicht übernommen, „9 übernehmen" nimmt Nr. 9 dazu:`.
Decision: FIXED

### F7 — Plan Adherence — [S:Mittel × I:Mittel]
dtb-project/project-workflows/features/plan-review-buendeln/spec.md:23,42-47 · skills/CLAUDE.md:366 — Spec und Kanon beschreiben den Ablauf nicht wie der Skill. In der Spec fehlen die Nachträge der Gegenprobe, die einzelne Entscheidung als Einzelfrage und der Maßstab „Vorschlag ändert den Umfang". Z7 sagt „nur" drei Einzelfälle, F65 und der Skill nennen mehr.
Fix: Spec um diese drei Punkte samt „Geändert"-Zeile ergänzen; in Z7 die Sonderfälle mit Verweis auf F65 nennen und im Teil Entscheidungen „nur der Wortlaut der Empfehlung aendert den Umfang" ergänzen.
Decision: FIXED

### F8 — Scope Discipline — [S:Mittel × I:Mittel]
skills/dtb-plan-review/SKILL.md:634-637,576-578 — Schritt 6.2 bekam neue Regeln zum Kopf-Statusfeld (Kommentar bleibt, Datum, Bedeutung von `{N}`), obwohl die Spec dessen Regeln ausnimmt; die Zeile „Aufgefallen, nicht im Plan" steht ebenfalls in keiner Vorgabe. Bei REVISE allein durch einen Einspruch stünde im Kopf „0 WARNs behoben".
Fix: Die Regeln behalten und in der Spec als bewusste Ergänzung nennen; `{N}` zählt eine Dimension mit bestätigtem Einspruch einmal mit.
Decision: FIXED

### F9 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-plan-review/SKILL.md:559-561 — Die Zeile `spec.md nachziehen` steht fast immer zwischen zwei Dialogen, wo Text teils gekürzt ankommt. `dtb:impl-review` Schritt 9 wiederholt solche Zeilen am Ende, hier fehlt das.
Fix: Neuer Punkt in 5.5: „**Meldezeilen:** Am Ende der Runde alle Zeilen `⚠ Nr. {n} …` und `→ Nr. {n}: spec.md nachziehen: …` noch einmal gesammelt ausgeben."
Decision: FIXED

### F10 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-plan-review/SKILL.md:494-497 — Die Neuprüfung gegen den geänderten Plan läuft nicht zwischen den Einzelfragen. Macht eine Antwort die nächste Einzelfrage hinfällig, wird sie trotzdem gestellt.
Fix: Überschrift „Neupruefung vor jeder weiteren Frage"; die Zeile `{n}. entfällt durch Nr. {m}` steht im Block, bei Einzelfragen oben in der nächsten Frage, nach der letzten im Chat.
Decision: FIXED
