# Feature: Spec-Freigabe am Ende der Discovery

**Erstellt:** 2026-12-27
**Ziel:** Ein ausdrückliches Ja zum „Was" am Ende der Discovery, danach entstehen Spec und Plan ohne weiteren Befehl.
**Prioritaet:** Mittel
**Status:** Fertig zum Testen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Heute stimmt der Mensch der Spec nur indirekt zu, indem er nach der Discovery den nächsten Befehl tippt. Künftig zeigt die Discovery am Ende Umfang, Nicht-Umfang und Erfolgskriterien und fragt einmal nach der Freigabe; nach dem Ja entstehen Spec und Plan im selben Lauf. Das ist Tor 1 des Kit-Umbaus auf zwei Tore (#259, Etappe 2): Die Zustimmung fällt dort, wo der Mensch den Inhalt gerade vor Augen hat.

---

## Scope / Abgrenzung

### Enthalten
- Freigabe-Frage am Ende der Discovery mit Kurzfassung: Umfang, Nicht-Umfang, Erfolgskriterien, offene Punkte
- Drei Antworten: „Ja — Spec und Plan erstellen", „Ja — hier stoppen", „Korrekturen"
- Durchlauf nach dem Ja: `feature-plan` wird per Referenz ausgeführt und erzeugt `spec.md` und `plan.md`
- Dauerhafter Beleg in `discovery.md`: Freigabe mit Datum und Abschnitt mit den Erfolgskriterien
- `feature-plan` übernimmt freigegebene Punkte inhaltlich unverändert; was darüber hinausgeht, wird ein offener Punkt
- `feature-plan` übernimmt die Idee-Nummer aus der Discovery statt eine Ideen-Auswahl zu zeigen, auch beim Einzelaufruf
- Nachgezogene Autoren-Regeln und Übersichten

### Nicht enthalten
- `plan-review` im selben Lauf (eigene Fragen je Finding; durchgehende Kette: #182)
- Zusätzliche Fragerunden in der Discovery
- Sperre in `feature-plan`, wenn eine Freigabe fehlt
- Änderungen an `feature-fast`, an den Worktree-Guards und an den Statusregeln
- Messung der Kontextfüllung in Prozent

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Die Spec weicht von der Freigabe ab und fällt erst spät auf (`plan-review` prüft den Plan gegen die Spec, nicht die Spec gegen die Discovery) | Mittel | Hoch | Freigegebene Punkte unverändert übernehmen; Zusätze werden offene Punkte und stoppen den Durchlauf vor dem Plan |
| Der Mensch gibt abgeleitete Erfolgskriterien ungelesen frei | Mittel | Mittel | Abgeleitetes trägt die Marke „(Vorschlag)" |
| Voller Kontext nach langer Discovery verschlechtert Spec und Plan | Mittel | Mittel | Stopp nach dem Ja, wenn der Verlauf verdichtet wurde; dazu die Antwort „Ja — hier stoppen" |
| `feature-plan` wird umgebaut und die Referenz läuft ins Leere | Niedrig | Mittel | Struktur-Check vor der ersten Nutzung, Gegen-Hinweise an den Ankern |
| Konflikt mit dem parallelen Change #242 | Niedrig | Niedrig | Nur eigene Zeilen anfassen, gemeinsamen Stand vor der Übernahme prüfen |

---

## Dependencies

### Erforderlich vor Start
- Keine. #242 muss nicht vorher übernommen sein.

### Referenz-Dokumente
- `features/spec-freigabe/discovery.md` - Anforderungen und Randfälle
- `archive/frage-stellen-inventur/inventur.md` - Befund zur Spec-Freigabe
- `archive/plan-in-einem-befehl/plan.md` - Vorbild für die Ausführung per Referenz

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Die Discovery stellt am Ende genau eine Freigabe-Frage und zeigt dabei Umfang, Nicht-Umfang, Erfolgskriterien und offene Punkte
- [ ] Nach „Ja — Spec und Plan erstellen" entstehen `spec.md` und `plan.md` im selben Lauf, ohne weiteren Befehl und ohne Ideen-Auswahl
- [ ] Ohne Ja entsteht keine `spec.md`; `discovery.md` bleibt gespeichert und zeigt die Freigabe als offen
- [ ] Bei offenen Punkten ist „Erst klären" der Vorschlag, und nur ein ausdrückliches „Ja — trotzdem" führt weiter
- [ ] Entsteht beim Schreiben der Spec eine neue Lücke, endet der Lauf nach der Spec ohne Plan
- [ ] Die Freigabe steht mit Datum in `discovery.md` und ist nach einem Session-Wechsel noch lesbar
- [ ] `/dtb:feature-plan` bleibt einzeln aufrufbar und verhält sich ohne `discovery.md` wie bisher
- [ ] `/dtb:feature-fast` findet weiterhin alle drei Template-Anker

---

## Offene Punkte

— keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-27)
