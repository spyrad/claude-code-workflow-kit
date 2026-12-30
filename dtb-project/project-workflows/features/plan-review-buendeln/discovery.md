# Discovery: plan-review-buendeln
<!-- resume: done -->

**Erstellt:** 2026-12-29
**Idee-Referenz:** Inbox #276 — "`dtb:plan-review`: Empfehlungen bündeln statt einzeln durchgehen"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2026-12-29

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-plan-review/SKILL.md` | Schritt 5 (Finding-Runde) wird neu gefasst; Schritt 3d (Zweit-Prüfer), 6.1, 6.3, Output-Format und „Wichtig" werden angeglichen |
| `skills/CLAUDE.md` | Rückfragen-Kanon: Zeile Z7, F16, eine neue F-Zeile für die Einzelfragen, Summenzeile |

---

## Anforderungen

### Scope
**Enthalten:**
- Empfehlungen aus dem Plan-Review kommen gebündelt mit einer Frage statt einzeln
- Einzeln gefragt wird nur, wo der Mensch wirklich etwas entscheidet (fünf Fälle, siehe unten)
- Zu jeder Empfehlung steht der eigene Vorschlag von Claude in der Zeile, auch wenn er von der Empfehlung abweicht
- Der Rückfragen-Kanon wird im selben Zug nachgezogen
- Probe mit zwei echten Empfehlungs-Listen und Sonderfällen

**Nicht enthalten:**
- Annahme von Empfehlungen ohne den Menschen; das Ziel „Modell" in F16 und seine Bedingung Eval-Set bleiben stehen
- Das Eval-Set selbst (#231)
- Die Fragen der Rollen aus Runde 4 (F18), außer eine Empfehlung hängt an einer davon
- Die Frage „Anpassungen? (Ja/Nein)" bei SOUND (F17)
- Der Ablauf der Rollen-Subagenten, die Verdikte und die Regeln des Kopf-Statusfelds

### Gewuenschtes Verhalten
- Nach dem Report bildet Claude je Empfehlung einen Vorschlag: übernehmen, geändert übernehmen oder ablehnen
- Einzeln gefragt wird, wenn die Empfehlung
  - (a) Umfang, Nicht-Umfang oder Erfolgskriterien der Spec ändert,
  - (b) zwischen Rollen strittig ist oder Claude keinen klaren Vorschlag hat,
  - (c) aus einem WARN oder FAIL stammt und Claude rät, sie ganz oder teilweise abzulehnen,
  - (d) aus einem FAIL stammt,
  - (e) an einer Frage der Rollen aus Runde 4 hängt
- Zwei mögliche Wege allein sind kein Grund für eine Einzelfrage: Der gewählte Weg und die verworfene Alternative stehen in der Block-Zeile
- Zuerst kommen die Einzelfragen, danach der Block, weil eine Umfangs-Entscheidung Empfehlungen im Block hinfällig machen kann
- Block-Frage mit drei Antworten: „Alle wie vorgeschlagen", „Einzeln durchgehen", „Später"; Abweichungen je Nummer als Text („3 nein", „3 anders: …"), die übrigen werden dann übernommen
- Bei SOUND gilt nach „Ja" derselbe Ablauf

### Randfaelle
- Die Liste ist zu lang für einen Dialog: höchstens 1.800 Zeichen je Frage, der Rest in der nächsten; keine feste Höchstzahl
- „Später": Die Runde endet, das Kopf-Statusfeld wird `Entwurf (… Findings offen)`. Offene Empfehlungen werden nicht gespeichert, wie heute
- Empfehlung nur vom Zweit-Prüfer: eigene Gruppe am Ende des Blocks, vorbelegt auf „nicht übernehmen"
- Das Einarbeiten verlangt mehr, als die Zeile gezeigt hat: nicht einarbeiten, sondern einzeln fragen

### Einschraenkungen
- Keine Empfehlung wird eingearbeitet, die nicht vorher sichtbar war
- `Reviewed` gibt es weiterhin nur, wenn alle Anpassungen aus den WARNs im Plan stehen
- Alles für die Entscheidung Nötige steht im Fragetext, nicht davor im Chat

### Integrationspunkte
- `features/{slug}/plan.md` samt Kopf-Statusfeld: Format unverändert, `dtb:workflow-next`, `dtb:workflow-status` und `dtb:implement` lesen es wie bisher
- Vorbild ist die Triage in `dtb:impl-review` (#180)

### Erfolgskriterien
- An zwei echten Listen (14 und 21 Empfehlungen) stellt der neue Ablauf im Schnitt höchstens 3 Fragen
- Jede Empfehlung wird in genau einer Frage entschieden, keine geht verloren (Vorschlag)
- Änderungen am freigegebenen Umfang werden immer einzeln gefragt (Vorschlag)

### Ausgangslage (ausgezählt 2026-12-29)
- 10 Plan-Reviews vom 2026-11-28 bis 2026-12-28 in den Sitzungs-Protokollen dieses Rechners: alle REVISE, je 10 bis 21 Empfehlungen, zusammen 149
- In 5 der 10 Läufe fragte der Mensch selbst nach einer Sammel-Annahme
- Im Lauf zu #238 schlug Claude bei mehreren Empfehlungen eine geänderte Fassung vor. Diesen Nutzen der Einzelfragen muss der Block erhalten

---

## Abhaengigkeiten

- #238 (Branch `feature/abschluss-als-skript`) ändert ebenfalls `skills/CLAUDE.md` (Zeile F31, Summenzeile, Autonomie-Regel) und wird zuerst übernommen
- #180 (`archive/impl-review-weniger-rueckfragen/`) ist das Muster
- #259, Etappe 2: Ziel höchstens zwei planmäßige Rückfragen je Feature; dieser Change allein erreicht das nicht sicher

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-29)
