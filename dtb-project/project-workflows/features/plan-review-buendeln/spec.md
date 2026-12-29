# Feature: plan-review-buendeln

**Erstellt:** 2026-12-29
**Ziel:** `dtb:plan-review` stellt nach dem Report höchstens ein Drittel so viele Fragen wie Empfehlungen, ohne dass eine Empfehlung ungesehen eingearbeitet wird oder verloren geht.
**Prioritaet:** Mittel
**Status:** Spezifiziert <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

`dtb:plan-review` geht heute jede Empfehlung einzeln durch, bei den letzten zehn Reviews waren das je 10 bis 21 Fragen. Fast alle Antworten waren „annehmen", in fünf Läufen bat der Mensch selbst um eine Sammel-Annahme. Künftig kommen die Empfehlungen gebündelt mit einer Frage; einzeln gefragt wird nur, wo der Mensch wirklich etwas entscheidet.

---

## Scope / Abgrenzung

### Enthalten
- Empfehlungen kommen gebündelt mit einer Frage statt einzeln
- Einzeln gefragt wird nur in drei Fällen, alle übrigen Entscheidungen kommen gesammelt in einem eigenen Block (siehe „Geklaerte Anforderungen")
- Zu jeder Empfehlung steht der eigene Vorschlag von Claude in der Zeile, auch wenn er von der Empfehlung abweicht
- Der Rückfragen-Kanon wird im selben Zug nachgezogen
- Probe mit zwei echten Empfehlungs-Listen und Sonderfällen

### Nicht enthalten
- Annahme von Empfehlungen ohne den Menschen; die Einstufung als künftige Modell-Entscheidung und ihre Bedingung Eval-Set bleiben stehen
- Das Eval-Set selbst (#231)
- Die Fragen der Rollen aus Runde 4, außer eine Empfehlung hängt an einer davon
- Die Frage „Anpassungen? (Ja/Nein)" bei SOUND
- Der Ablauf der Rollen-Subagenten, die Verdikte und die Regeln des Kopf-Statusfelds

### Geklaerte Anforderungen

**Verhalten**
- Vor der ersten Frage bildet Claude je Empfehlung einen Vorschlag: übernehmen, geändert übernehmen oder ablehnen
- Einzeln gefragt wird, wenn die Empfehlung
  - (a) den Umfang wirklich ändert: Etwas kommt zu „Enthalten" dazu oder fällt weg, oder ein Erfolgskriterium verlangt etwas anderes,
  - (b) keinen klaren Vorschlag von Claude hat,
  - (c) aus einem FAIL stammt
- In den Entscheidungs-Block kommt, was zwischen Rollen strittig ist, an einer Frage der Rollen aus Runde 4 hängt, einen Satz der Spec berührt, ohne den Umfang zu ändern, oder aus einem WARN stammt und nach Claudes Rat ganz oder teilweise abgelehnt wird. Die Zeile nennt Vorschlag, Alternative und Folge
- Alles andere kommt in den Handwerks-Block; zwei mögliche Wege allein sind kein Grund für den Entscheidungs-Block, gewählter Weg und verworfene Alternative stehen in der Zeile
- Reihenfolge: erst die Einzelfragen, dann der Entscheidungs-Block, dann der Handwerks-Block
- Antworten im Block: „Alle wie vorgeschlagen", „Einzeln durchgehen", „Später"; Abweichungen je Nummer als Text, die übrigen werden übernommen
- Bei SOUND gilt nach „Ja" derselbe Ablauf

**Randfälle**
- Liste zu lang für einen Dialog: höchstens 1.800 Zeichen je Frage, der Rest in der nächsten; keine feste Höchstzahl
- „Später": Die Runde endet, bei REVISE und RETHINK gilt der Plan weiter als Entwurf, bei SOUND bleibt er geprüft; offene Empfehlungen werden nicht gespeichert, wie heute
- Empfehlung nur vom Zweit-Prüfer: eigene Gruppe am Ende des Blocks, vorbelegt auf „nicht übernehmen"
- Einarbeiten verlangt mehr, als die Zeile gezeigt hat: nicht einarbeiten, sondern einzeln fragen

**Einschränkungen**
- Keine Empfehlung wird eingearbeitet, die nicht vorher sichtbar war
- `Reviewed` gibt es nur, wenn alle Anpassungen aus den WARNs im Plan stehen
- Alles für die Entscheidung Nötige steht im Fragetext, nicht davor im Chat

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Eine schlechte Empfehlung geht im Block mit durch | Mittel | Mittel | Claude prüft jede Empfehlung vorher und zeigt Änderungen in der Zeile; Umfangs-Änderungen kommen einzeln, Ablehnungen im Entscheidungs-Block mit Folge |
| Claude stuft eine Umfangs-Änderung falsch als Block-Fall ein | Mittel | Mittel | Vergleich mit der Spec als feste Regel, im Zweifel einzeln; eigener Testfall in der Probe |
| Zu viele Fragen bei langen Empfehlungen, das Ziel von einem Drittel wird verfehlt | Mittel | Niedrig | In der Probe höchstens 4 von 14 und 6 von 21; die Zeichengrenze je Dialog macht die Zahl von der Länge der Empfehlungen abhängig, deshalb Nachmessen an echten Läufen |
| Konflikt mit #238 im Kanon | Hoch | Niedrig | #238 wird zuerst übernommen, der Branch danach nachgezogen und die Summen werden neu gezählt |

---

## Dependencies

### Erforderlich vor Start
- [ ] #238 ist übernommen, bevor der Kanon nachgezogen wird (der Umbau des Skills kann vorher beginnen)

### Referenz-Dokumente
- `features/plan-review-buendeln/discovery.md` - freigegebene Anforderungen und Ausgangslage
- `skills/dtb-plan-review/SKILL.md` - Gegenstand des Umbaus
- `skills/CLAUDE.md` - Rückfragen-Kanon und Klassen je Frage-Stelle
- `archive/impl-review-weniger-rueckfragen/` - Muster aus #180 samt Probe-Aufbau

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] An zwei echten Listen (14 und 21 Empfehlungen) stellt der neue Ablauf je Liste höchstens ein Drittel so viele Fragen wie Empfehlungen, also höchstens 4 und 7
- [ ] Jede Empfehlung wird in genau einer Frage entschieden und ist vorher sichtbar, keine geht verloren
- [ ] Änderungen am freigegebenen Umfang werden immer einzeln gefragt
- [ ] Einzelne Nummern lassen sich im Block ablehnen oder ändern, die übrigen werden übernommen
- [ ] Nach „Später" bei REVISE oder RETHINK und nach einer abgelehnten WARN-Empfehlung gilt der Plan nicht als geprüft

---

## Offene Punkte

- — keine —

---

**Geändert:** 2026-12-29, Einzelfälle von fünf auf drei, dazu der Entscheidungs-Block (vom Menschen bestätigt nach der Auszählung in `probe-protokoll.md`); Ziel von „im Schnitt höchstens 3 Fragen" auf „höchstens ein Drittel" (vom Menschen bestätigt nach der Probe)

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-29)
