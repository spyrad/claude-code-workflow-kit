# Review-Snapshot: spec-freigabe
Scope: 3 Skills (feature-discover, feature-plan, plan-review), skills/CLAUDE.md, CLAUDE.md, README.md, Change-Ordner; Commits `0c15d9d` und `ac916cb`, ohne den Merge `747a262` · Geprueft bis: `ac916cb` · Datum: 2026-12-28
Gesamt-Verdikt: REJECTED (ein Blocker: F1)
Triage 2026-12-28: 10 Fixed · 0 Lesson · 0 Skipped — Probelauf wiederholt (`probelauf.md`); F3 danach enger gefasst: Frage nur bei echter Luecke, sonst Annahme im Plan

FD = `skills/dtb-feature-discover/SKILL.md`, FP = `skills/dtb-feature-plan/SKILL.md`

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
FD:52-54, FD:103-114 — Die Wiederaufnahme kennt nur „Marker ungleich done" und „done + Freigabe offen, keine spec.md". Fuer „done + Datum" (entsteht durch „Ja — hier stoppen", verdichteten Verlauf, Fehlerpfade des Struktur-Checks) und fuer „done + spec.md vorhanden" gibt es keine Regel. Ein erneuter Aufruf laeuft in die Fragerunden und speichert nach der ersten Kategorie einen Entwurf ueber die freigegebene discovery.md.
Fix: In Schritt 3 eine vollstaendige Zustandstabelle: Marker ≠ done → ab naechster Kategorie fortsetzen; done + offen, keine Spec → Schritt 8; done + Datum, keine Spec → Schritt 10 (Verweis auf /dtb:feature-plan {slug}); done + Spec vorhanden → nichts ueberschreiben, naechsten Befehl nennen; done ohne Freigabe-Zeile → wie bisher. Schritt 1 verweist auf die Tabelle.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Hoch]
FD:332-335 — „Erst klären" und „Korrekturen" fragen nicht nach dem Inhalt; ein Knopfdruck liefert keinen Text. Nach der Wiederaufnahme fuehrt „Erst klären" wieder nur zu Schritt 10 (Schleife). Von meeting-dump abgehakte Antworten zaehlen nicht als offen und erscheinen in der Kurzfassung nirgends, obwohl sie den Umfang aendern koennen.
Fix: Beide Ausgaenge mit einer Textfrage beginnen („Antworten je Nummer, oder `später`" bzw. „Was soll anders sein?"); erst `später` fuehrt zu Schritt 10. Vor dem Dialog Antworten aus `[x]`-Eintraegen in die Listen einarbeiten.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Hoch]
FP:133 gegen FP:140-141 — „Was ueber die drei freigegebenen Listen hinausginge, kommt als Frage" trifft auch Verhalten, Randfaelle, Einschraenkungen und Abhaengigkeiten, die der Mensch in 3b–3e schon beantwortet hat. Woertlich gelesen stoppt das den Plan wegen einer beantworteten Frage.
Fix: Den Satz an discovery.md binden: Was dort nicht steht, kommt als Frage; Verhalten, Randfaelle, Einschraenkungen und Abhaengigkeiten daraus gelten als beantwortet und werden uebernommen.
Decision: FIXED

### F4 — Architecture — [S:Mittel × I:Mittel]
FD:389-397, FP:343-350 — Nach dem Stopp „neue offene Punkte — Plan nicht erstellt" nennt der Abschluss `/dtb:impl-plan` als naechsten Schritt. impl-plan prueft offene Punkte nicht und setzt `[TODO: ...]`; der Plan entsteht dann auf genau der Luecke, vor der gestoppt wurde.
Fix: ⚠-Block in Schritt 9(d) um eine Zeile ergaenzen: `→ zuerst in features/{slug}/spec.md unter „## Offene Punkte" klaeren (Antwort hier nennen genuegt), dann /dtb:impl-plan {slug}`.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
FD:52-54 — Die Ordnersuche ueber „Inbox #{N}" ist nicht eindeutig: #24 trifft auch #244 (falsches Feature zur Freigabe), und eine zerlegte Sammelidee hat mehrere Ordner mit derselben Nummer.
Fix: Nummer exakt vergleichen (danach folgt keine Ziffer), nur `features/`, nie `archive/`; mehrere Treffer → auflisten und waehlen lassen.
Decision: FIXED

### F6 — Safety & Quality — [S:Mittel × I:Niedrig]
FP:135-139 — Kommt nach der Freigabe ein offener Punkt dazu (z.B. ueber /dtb:open-question, das ohne spec.md in discovery.md schreibt), erstellt feature-plan den Plan ohne Hinweis, obwohl die Freigabe ohne „trotzdem" galt.
Fix: Anzeige-Zeile in FP Punkt 1, keine Sperre: `⚠ {N} offene Punkte in der freigegebenen Discovery — werden in die Spec uebernommen`.
Decision: FIXED

### F7 — Pattern Consistency — [S:Mittel × I:Niedrig]
FD:333-334 — „geklaerte Punkte entfernen" widerspricht DERIVED_STATE_RULES §6.1 („Eintrag bleibt als Beleg stehen, nicht loeschen") fuer `[Fach]`-Fragen.
Fix: `[Fach]`-Punkte abhaken und `→ Antwort: … ({Datum})` anhaengen, nur ungetaggte Punkte entfernen.
Decision: FIXED

### F8 — Plan Adherence / Scope Discipline — [S:Niedrig × I:Niedrig]
probelauf.md:33, 119-137 — Nicht als Planabweichung festgehalten: nach „Korrekturen" erscheint die ganze Kurzfassung statt nur des Geaenderten; die Frage zeigt die Liste offener Punkte statt ihrer Anzahl; die Wiederaufnahme-Pruefung in Schritt 1 ist ungeplant (EXTRA). Der Verweis-Sweep laesst einzelne unveraenderte Zeilen in skills/CLAUDE.md und die geaenderten Skills selbst aus. Fall A nennt Summen statt eines Ergebnisses je Punkt; die Testordner sind geloescht, das ist nicht mehr nachholbar.
Fix: In probelauf.md die drei Abweichungen und die Grenze bei Fall A ergaenzen, den Sweep um eine Sammelzeile vervollstaendigen.
Decision: FIXED

### F9 — Architecture — [S:Niedrig × I:Niedrig]
FD:312 — „Nach dem Ja entstehen Spec und Plan, noch kein Code." stimmt nicht fuer „Ja — hier stoppen".
Fix: „‚Spec und Plan erstellen' erzeugt beide Dateien, noch keinen Code."
Decision: FIXED

### F10 — Architecture — [S:Niedrig × I:Niedrig]
FD:315 — Lange Kurzfassungen (rund 20 Punkte) sind nie erprobt; ob der Dialog sie ganz zeigt, ist unbekannt.
Fix: In probelauf.md unter „Nicht geprüft" eintragen und beim ersten echten Lauf ansehen. Noch am 2026-12-28 erledigt: Dialog mit 20 Punkten ganz sichtbar.
Decision: FIXED
