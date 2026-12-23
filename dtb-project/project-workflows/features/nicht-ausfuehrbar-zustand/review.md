# Review-Snapshot: nicht-ausfuehrbar-zustand
Scope: DERIVED_STATE_RULES.md, dtb-implement, dtb-impl-plan, probe-protokoll.md · Geprueft bis: `b7ee322` · Datum: 2026-12-23
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-implement/SKILL.md:152 — Kommando startet, scheitert aber nachweislich an der Umgebung (Netz, Dateisperre, Virenscanner): Einstufung mehrdeutig; als rot ohne Ausweg, weil „erst fixen" nicht geht.
Fix: Option A (Empfehlung): bleibt rot und fuehrt in den Mismatch-Dialog, der Mensch entscheidet. Option B: gilt als nicht ausfuehrbar, wenn der Grund belegt ist.
Decision: FIXED

### F2 — Pattern Consistency — [S:Mittel × I:Hoch]
skills/dtb-implement/SKILL.md:148 — „Aufruf korrigieren" ohne Grenze widerspricht „STOPPEN, nicht improvisieren"; ein engerer Testfilter waere ein anderes Kriterium.
Fix: Nur Pfad oder Programmname korrigieren, nie Pruefinhalt oder Soll; alles andere ist Mismatch.
Decision: FIXED

### F3 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-implement/SKILL.md:240 — „vom Menschen bestaetigt" liest sich wie eine bestandene Pruefung, belegt ist nur der Klick auf „passt".
Fix: In beiden Belegzeilen „nicht automatisch geprueft, vom Menschen akzeptiert" schreiben.
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-implement/SKILL.md:238 — Bei leerem Diff verweist die Chat-Zeile auf workflow-checkpoint, dort nimmt sie niemand entgegen.
Fix: Option A (Empfehlung): eine Zeile in workflow-checkpoint Schritt 3, die Belegzeilen ins Session-Log uebernimmt (vierte Datei). Option B: Grenze akzeptieren.
Decision: FIXED

### F5 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-impl-plan/SKILL.md:244 — „Kein Kommando → Manual" widerspricht „Manual nur fuer echte menschliche Urteile"; fehlende Werkzeuge fallen beim Planen nicht auf.
Fix: Manual fuer menschliche Urteile und Pruefungen ohne angebbares Kommando; Werkzeug muss im Projekt verfuegbar sein, sonst anderes Kommando waehlen.
Decision: FIXED

### F6 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-implement/SKILL.md:145 — Volle operative Kopie von §2 Regel 3 ohne Wartungs-Hinweis; Kanon und Kopie koennen auseinanderlaufen.
Fix: Wartungs-Hinweis mit Suchanker „nicht ausfuehrbar" unter Punkt 2.
Decision: FIXED

### F7 — Safety & Quality — [S:Mittel × I:Niedrig]
features/nicht-ausfuehrbar-zustand/probe-protokoll.md:64 — „5 von 5" gilt fuer eine Vorfassung; drei Stellen wurden danach geaendert.
Fix: Lauf A nach den Fixes mit dem Endtext wiederholen, Fall aus F1 ergaenzen, Protokoll nachtragen.
Decision: FIXED

### F8 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-implement/SKILL.md:240 — Gate zeigt „Kriterium samt Pruefkommando", die Belegzeilen nur das Kriterium.
Fix: In beiden Belegzeilen ebenfalls das Pruefkommando verlangen.
Decision: FIXED

### F9 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-implement/SKILL.md:158, :319 — „noch verletzt" fehlt gegenueber dem Kanon; „Wichtig" sagt „steht im Phasen-Commit" (falsch bei leerem Diff), die geplante Aussage „plan.md bleibt unveraendert" fehlt dort.
Fix: Drei kleine Wortlaut-Ergaenzungen.
Decision: FIXED

### F10 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-implement/SKILL.md:243, skills/dtb-impl-plan/SKILL.md:246 — Pflichtzeile steht mitten im Absatz und ist leicht zu ueberlesen; Zeilenumbruch gesprengt.
Fix: Eigener Unterpunkt in implement, impl-plan neu umbrechen.
Decision: FIXED
