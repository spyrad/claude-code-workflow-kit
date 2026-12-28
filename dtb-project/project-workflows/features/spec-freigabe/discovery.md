# Discovery: Spec-Freigabe am Ende der Discovery
<!-- resume: done -->

**Erstellt:** 2026-12-27
**Idee-Referenz:** Inbox #244 — "Spec-Freigabe als ein Ja am Ende der Discovery"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| skills/dtb-feature-discover/SKILL.md | Discovery-Vorlage (Schritt 6), neue Schritte Freigabe und Durchlauf statt des heutigen Schritts 8, Frontmatter |
| skills/dtb-feature-plan/SKILL.md | Punkt 1 (freigegebene Punkte übernehmen), Punkt 2 (Idee-Nummer aus der Discovery), Wartungs-Hinweise an drei Ankern, Pipeline-Kante |
| skills/dtb-plan-review/SKILL.md | Nur Frontmatter: `after` bekommt die Gegenkante zu `dtb:feature-discover` |
| skills/CLAUDE.md | Kanon „Rueckfragen-Defaults": neue Zeile in der Zuordnung, F12 nachziehen, neue F-Zeile, Summen |
| CLAUDE.md | Lebenszyklus-Zeile „Work" (Platz: 72 B) |
| README.md | Skill-Tabelle, Zeile `/dtb:feature-discover` |

---

## Anforderungen

### Scope
**Enthalten:**
- Die Discovery zeigt am Ende eine Kurzfassung (Umfang, Nicht-Umfang, Erfolgskriterien, offene Punkte) und fragt genau einmal nach der Freigabe.
- Nach dem Ja führt sie `feature-plan` per Referenz aus; `spec.md` und `plan.md` entstehen im selben Lauf.
- Freigabe (mit Datum) und Erfolgskriterien stehen in `discovery.md`.
- `feature-plan` übernimmt freigegebene Punkte inhaltlich unverändert und die Idee-Nummer aus `discovery.md`, auch beim Einzelaufruf.

**Nicht enthalten:**
- `plan-review` im selben Lauf: Es stellt je Finding eigene Fragen, die beim Menschen liegen (F16); die durchgehende Kette ist #182.
- Neue Fragerunden in der Discovery.
- Änderungen an `feature-fast`, an den Worktree-Guards und an `DERIVED_STATE_RULES.md`.
- Eine Sperre in `feature-plan` bei fehlender Freigabe: Wer den Befehl selbst tippt, stimmt damit zu wie bisher.

### Gewuenschtes Verhalten
- Die Freigabe ist ein Knopf mit „Ja — Spec und Plan erstellen", „Ja — hier stoppen" und „Korrekturen". Eine Freitext-Bestätigung wurde am 2026-07-30 schon einmal übersehen.
- Erfolgskriterien leitet der Skill aus den Antworten ab; was nicht ausdrücklich gesagt wurde, trägt die Marke „(Vorschlag)".
- Vorbild für die Ausführung per Referenz samt Struktur-Check ist `feature-plan` Punkt 8a.
- Am Ende steht genau eine Abschlussmeldung mit dem nächsten Schritt.

### Randfaelle
- **Offene Punkte vorhanden:** Sie stehen in der Freigabe-Frage. Der Vorschlag ist dann „Erst klären"; weiter geht es nur mit ausdrücklichem „Ja — trotzdem".
- **Neue Lücke beim Schreiben der Spec:** Der Lauf stoppt nach der Spec, ohne Plan.
- **Verlauf erkennbar verdichtet:** Der Lauf stoppt nach dem Ja und nennt den Weg in eine neue Session. Keine Prozent-Schwelle, der Skill kann die Füllung nicht zuverlässig messen; dieselbe Regel gilt in `implement` (Ritual Punkt 11).
- **`feature-plan`-Kopie fehlt oder ist umgebaut:** Die Discovery bleibt gültig, der Durchlauf entfällt mit ⚠-Meldung.
- **`spec.md` oder `plan.md` vorhanden:** Die bestehenden Überschreib-Fragen gelten.
- **Keine Freigabe:** `discovery.md` bleibt gespeichert, die Freigabe steht auf „offen", es entsteht keine Spec.

### Einschraenkungen
- `CLAUDE.md` hat 15 288 B, die Grenze von `project-health` Check 6 liegt bei 15 360 B.
- Der Anker `## Schritt 6` in `feature-discover` bleibt unverändert, `feature-fast` prüft ihn.
- Punktnummern in `feature-plan` bleiben stabil, andere Dateien zitieren sie.
- Installierte Skills sehen `skills/CLAUDE.md` nicht: Form und feste Zeilen stehen inline im Skill.

### Integrationspunkte
- `feature-discover` → `feature-plan` → `impl-plan`: eine Referenz-Kette über zwei Stufen, jede Stufe mit eigenem Struktur-Check.
- `feature-fast` liest die Discovery-Vorlage und füllt den neuen Abschnitt und die Freigabe-Zeile mit; die Sammelvorlage ist dort die Freigabe.
- Keine externen Abhängigkeiten.

---

## Abhaengigkeiten

- #242 (Branch `feature/phasen-commit-stille-anzeige`) ändert ebenfalls `skills/CLAUDE.md` und `CLAUDE.md`, aber andere Zeilen (Branch-Diff, Stand `56da538`). Vor der Übernahme den gemeinsamen Stand prüfen.
- #180 folgt nach diesem Change im selben Strang (andere Skills).

---

## Offene Punkte

— keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-27)
