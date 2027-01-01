# Review-Snapshot: discovery-buendeln
Scope: README.md, skills/CLAUDE.md, skills/dtb-feature-discover/SKILL.md, skills/dtb-feature-plan/SKILL.md, Change-Ordner (discovery, spec, probe-protokoll) aus 3 Commits · Geprueft bis: `8e11435` · Datum: 2027-01-01
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-feature-discover/SKILL.md:373–385 — Antworttabelle „die erste passende Zeile gilt": Kombinierte Antworten treffen eine zu fruehe Zeile. „ok, Ordner: x" gibt unter dem abgelehnten Namen frei; „1: JSON, sonst ok" bei offener Nr. 2 landet in der Zeile, die nur nachfragt und die Aenderung nicht speichert; „1: JSON, später" hoert nicht auf. Die Zeile „Antwort auf einen offenen Punkt" gibt mit Ja frei, ohne offene Entscheidungen ohne Vorschlag zu pruefen. Offen ist auch, ob das fruehere Ja nach der Nachfrage noch gilt.
Fix: Tabelle durch zwei feste Schritte ersetzen. Schritt 1: alles Inhaltliche einarbeiten, speichern und anzeigen (Aenderungen, Antworten auf offene Punkte samt Beleg, `Ordner: …`). Schritt 2: genau einen Ausgang bestimmen — „später" → Schritt 10; Ja und keine Entscheidung ohne Vorschlag offen und der Umfang aendert sich nicht ueber das Gesagte hinaus → Freigabe; Ja, aber eine Entscheidung offen → nur sie nachfragen, die Antwort darauf vervollstaendigt das Ja samt „hier stoppen"; sonst Antwortzeile wiederholen.
Decision: FIXED

### F2 — Safety & Quality — [S:Hoch × I:Mittel]
skills/dtb-feature-discover/SKILL.md:172 — Eine fertig beantwortete Discovery aus der Zeit vor der Freigabe-Zeile (vor 2026-12-28, noch ohne Spec) laeuft „normal weiter": Claude entwirft neu und ueberschreibt die Antworten des Menschen ohne Hinweis. Frueher fragte derselbe Weg sie neu ab. Die halbfertige Discovery eine Zeile darueber ist geschuetzt, die fertige nicht.
Fix: Beide Altbestand-Zeilen zusammenlegen: Marker ungleich `done` oder keine Freigabe-Zeile → vorhandene Abschnitte unveraendert und ohne Marke uebernehmen, nur Fehlendes ergaenzen, `**Spec-Freigabe:** offen` nachtragen, dann Schritt 6.
Decision: FIXED

### F3 — Plan Adherence — [S:Mittel × I:Hoch]
dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md:76–81 — Regel in Skill (Zeile 356) und Spec: Spuerbares Verhalten steht immer in der Kurzfassung. In den Proben stand ein Fehlerfall aus #238 (S7, Tab laesst sich nicht schliessen) in beiden Sitzungen nur in `discovery.md`, ein zweiter (S6, ungesendete Uebergabe) in einer. Gezaehlt wurde trotzdem „Fehlende Stellen: 0"; die Kurzfassung nennt nur die Zahl der weiteren Annahmen, nicht ihre Themen.
Fix: Option A (Empfehlung): Die Zaehlzeile nennt Themen, `{n} weitere Annahmen, u. a. zu {2 bis 3 Stichworte, Fehlerverhalten zuerst}, stehen markiert in {Pfad}`; „immer" in Spec und Skill entsprechend fassen (Details von Fehlerfaellen duerfen in der Datei stehen, ihr Thema nicht fehlen), im Protokoll den Massstab nennen. Option B: Skill unveraendert lassen und nur „immer" in Spec und Skill abschwaechen; Fehlerfaelle bleiben dann ohne Hinweis in der Datei.
Decision: FIXED

### F4 — Plan Adherence — [S:Mittel × I:Hoch]
dtb-project/project-workflows/features/discovery-buendeln/probe-protokoll.md:45–57 — Alle Belege gelten fuer die Fassung `5ce0d7d6`. Mit den Fixes aus diesem Review aendern sich Antworttabelle, Zustandstabelle und Kurzfassung. Kombinierte Antworten und eine fertige alte Discovery wurden nie geprobt.
Fix: Nach allen anderen Fixes die Laeufe A bis G mit dem Endtext wiederholen (12 Sitzungen, rechnerisch rund 25 USD ueber das Abo) und drei Faelle ergaenzen: „ok, Ordner: …", Aenderung plus „sonst ok" bei offener Entscheidung ohne Vorschlag, fertige alte Discovery ohne Freigabe-Zeile. Protokoll mit neuer Fassung nachfuehren.
Decision: FIXED

### F5 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-feature-plan/SKILL.md:165–180 — Die Sperre greift nur, wenn neben `offen` auch eine Marke „(Vorschlag)" oder eine Entscheidungs-Zeile im Text steht. Nach einer Freigabe sind alle Marken weg: Sagt der Mensch „aendern" und dann „später", steht die Freigabe auf `offen`, `/dtb:feature-plan` laeuft aber ohne Sperre durch.
Fix: Option A (Empfehlung): Sperre allein an `**Spec-Freigabe:** offen` binden; fehlt die Zeile, bleibt es ohne Sperre. Wer eine alte offene Discovery hat, braucht dann einmal „ok" (weicht von Schritt 1.3 des Plans ab). Option B: Bedingung lassen wie im Plan beschlossen und die Luecke hinnehmen.
Decision: FIXED

### F6 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-feature-discover/SKILL.md:346 — Die Spec verlangt, dass die Nachricht sagt: Offene Punkte gehen offen in die Spec. Der Halbsatz fiel beim Umbau auf die Kurzfassung weg, dort steht nur `**Offen bleibt:** …`.
Fix: Zeile aendern in `**Offen bleibt (geht so in die Spec):** {offene Punkte}`.
Decision: FIXED

### F7 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-feature-fast/SKILL.md:84–86 — Der Fast-Track uebernimmt eine vorhandene `discovery.md`, ohne die Freigabe zu pruefen. Auf einem Entwurf ohne Freigabe entstehen so Spec und Plan, obwohl `feature-plan` dafuer gesperrt ist; die offenen Entscheidungen muessen dort nirgends auftauchen.
Fix: In Schritt 1 Punkt 4 ergaenzen: Steht in der vorhandenen `discovery.md` `**Spec-Freigabe:** offen` → nichts schreiben, auf `/dtb:feature-discover {N}` verweisen und enden.
Decision: FIXED

### F8 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-feature-plan/SKILL.md:176–178 — Nach „trotzdem fortfahren" entsteht auch `plan.md`, obwohl jede unbestaetigte Angabe ein offener Punkt ist. Im Probelauf G: ein Plan auf sieben offenen Fragen. `feature-discover` Schritt 9 (d) verhindert genau das im normalen Lauf.
Fix: Nach „trotzdem fortfahren" gilt die Stopp-Weiche „nur spec.md": Es entsteht nur die Spec, die letzte Zeile lautet `Naechster Schritt: offene Punkte klaeren, dann /dtb:impl-plan {slug}`. Spec dieses Changes nachziehen.
Decision: FIXED

### F9 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-feature-discover/SKILL.md:241 und 477 — Der Entwurf traegt `**Status:** Abgeschlossen`, bevor der Mensch ihn gesehen hat, und Schritt 10 meldet auch nach „später" „Discovery abgeschlossen". `dtb:workflow-status` (Zeilen 57 und 102) wertet das als bestandene Station.
Fix: Vorlage `**Status:** [Entwurf | Abgeschlossen]`; die Freigabe setzt `Abgeschlossen`, im Fast-Track gilt es sofort. Schritt 10 meldet bei offener Freigabe `Entwurf gespeichert: …`.
Decision: FIXED

### F10 — Plan Adherence — [S:Niedrig × I:Mittel]
dtb-project/project-workflows/features/discovery-buendeln/spec.md, probe-protokoll.md, skills/CLAUDE.md:151, CLAUDE.md:55, skills/dtb-feature-fast/SKILL.md:6, skills/dtb-impl-plan/SKILL.md:81 — Texte hinken dem Endstand hinterher: Spec (Zusammenfassung „zeigt sie in einer Nachricht", Entscheidungen „direkt ueber der Antwort", drittes Erfolgskriterium), Protokoll (zwei Zeilen der Nebenwirkungen, Lauf D „fünf Antworten" statt vier, Teilbelege zu E und F), vier Stellen beschreiben die Discovery noch als Interview oder mit Veto-Zeile. Der Folgebefund, dass `workflow-next`, `pane-start` und `workflow-status` jetzt in die neue Sperre fuehren, fehlt im Hand-off.
Fix: Die genannten Stellen auf den Endstand bringen (reine Textaenderung, kein Verhalten), Teilbelege aus den Mitschriften eintragen, im Hand-off Becken #269 um den Folgebefund ergaenzen.
Decision: FIXED
