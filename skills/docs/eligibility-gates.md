## Eligibility-Gates

A **schreibender Skill mit zwingender Eingabe** prüft am Eingang, ob sein kritisches Eingabe-Artefakt
existiert. Fehlt es, verweigert er konstruktiv statt auf falscher Basis weiterzuarbeiten, und verweist
auf den Skill, der das Artefakt erzeugt. Vorbild: die Test-zuerst-Weigerung von 10x-tdd.

### Einteilungsregel (welcher Skill bekommt ein Gate)

> Ein Skill bekommt ein **Hard-Gate**, wenn er eine **zwingende Eingabe** braucht (ohne die sein
> Output sinnlos/falsch wäre). Das Kriterium ist **NICHT** `produces` ≠ leer (mehrere Skills
> schreiben nur, ohne eigenes `produces`-Artefakt) und **NICHT** die Position in `consumes`
> (die Reihenfolge ist kein verlässlicher Indikator). Das kritische Artefakt wird **pro Skill
> explizit** benannt — nie positional aus `consumes` abgeleitet.

Read-only-Skills, Entry-Points (`consumes: []`) und Skills ohne zwingende Eingabe bekommen kein
Hard-Gate. Git-Gates (Git-Zustand statt Artefakt) und Soft-Gates (nur empfohlene Eingabe) sind
ein geplantes Folge-Feature — diese Konvention trägt sie bereits. Beispiel ohne Gate:
`commit-and-push` wirkt auf den **Git-Zustand** (kein zwingendes `features/`-Artefakt) und läuft
sogar ohne `workflow.config.yaml` — daher kein Hard-Gate.

### Fit-Check + Redirect (Mechanik)

1. **Fit-Check:** existiert das explizit benannte kritische Artefakt am **slug-spezifischen Pfad**
   `features/{slug}/<artefakt>` (z.B. `features/{slug}/spec.md`)? **Nicht** den `*`-Wildcard
   (`features/*/spec.md`) prüfen — der träfe ein fremdes Feature und erzeugte ein False Negative.
   Ja → Skill läuft normal. Nein → Gate greift.
2. **Redirect-Ableitung** (fehlendes Artefakt → erzeugender Skill), Reihenfolge:
   1. **Selbst-Ausschluss:** den aktuellen Skill aus den Erzeugern streichen (viele Skills führen
      ein Artefakt in `produces`, weil sie es nur *aktualisieren*, nicht erstellen).
   2. **`after`-Match bevorzugen:** bleibt mehr als ein Erzeuger, den nennen, der im `after` des
      aktuellen Skills steht (der Pipeline-Vorgänger/Ersteller) — als empfohlenes Erstziel voran.
   3. **verbleibende nennen:** weitere Erzeuger als Alternative anhängen; ist keiner ableitbar →
      ehrliche Meldung ohne erfundenes Ziel (nie raten).
3. **Meldeblock:** kurzer Block (Muster wie `feature-discover` Schritt 1), der (a) das fehlende
   Artefakt + den **geprüften Pfad** ausgibt, (b) den/die Redirect-Befehl(e) nennt, (c) eine
   **Escape-Hatch** anbietet (bewusster Fortfahren-Weg gegen Fehlalarm — der Nutzer muss ihn
   explizit wählen, kein stilles Durchrutschen).
4. **Nicht-Git-Projekt:** ein späterer Git-Zustand-Check (Folge-Feature) wird still übersprungen.

### Verbindliche Hard-Gate-Zuordnung (v1)

Frontmatter-verifiziert 2026-07-10 (`produces`-Rückwärtssuche per Grep belegt):

| Skill | Kritisches Artefakt | Redirect (nach Selbst-Ausschluss + `after`-Match) |
|-------|---------------------|----------------------------------------------------|
| `impl-plan` | `features/*/spec.md` | `feature-plan` (`workflow-checkpoint` nur Status-Updater) |
| `plan-review` | `features/*/plan.md` | `impl-plan` (Erzeuger; `feature-plan` fuehrt es per Referenz aus, `feature-fast` gebuendelt) |
| `implement` | `features/*/plan.md` | `impl-plan` (nach Selbst-Ausschluss; `after`-Match ueber `plan-review` hinweg — plan-review schreibt nur das Kopf-Statusfeld, erzeugt keinen Plan; zusaetzlich harte Archiv-Weigerung ohne Escape-Hatch) |
| `impl-review` | `features/*/plan.md` | `impl-plan` (nach Selbst-Ausschluss; zusaetzlich harte Archiv-Weigerung ohne Escape-Hatch) |
| `greenfield-roadmap` | `project-strategy/PRD-MVP.md` | `greenfield-prd` (`after`-Match; Pfad ist kein `features/`-Slug, sondern der feste Strategie-Pfad) |
| `debug-plan` | `features/*/bug.md` | `bug-report` (nach Selbst-Ausschluss; `debug-plan` nur Fix-Updater) |
| `feature-fast` | INBOX-Eintrag zur Idee (kein `features/`-Artefakt) | `idea` voran, `idea-review` als Alternative — **ohne Escape-Hatch** (begruendete Abweichung: die INBOX ist die einzige Erhebungsquelle des Fast-Track; ein Durchrutschen ohne Eintrag waere ein Ad-hoc-Einstieg, den die Spec explizit ausschliesst) |
| `archive` | archivierbare Kandidaten vorhanden | kein Redirect (`after: null`) → ehrliche Meldung „nichts zu archivieren" (nativ in Schritt 3) |
| `migrate-change-folders` | flache Alt-Dateien (`features/*.md`) | kein Redirect (`after: null`) → ehrliche Meldung „nichts zu migrieren" (nativ in Schritt 1) |
