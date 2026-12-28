# Feature: impl-review-weniger-rueckfragen

**Erstellt:** 2026-12-28
**Ziel:** `dtb:impl-review` stellt nach dem Report im Schnitt höchstens 3 Auswahlfragen je Lauf, ohne dass ein Finding ungesehen gefixt wird oder verloren geht.
**Prioritaet:** Mittel (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

`dtb:impl-review` stellt laut Idee #180 im Schnitt 4,2 Auswahlfragen je Lauf, mehr als jeder andere Schritt der Kette. Die meisten sind Bestätigungen: ob die Triage jetzt starten soll, und je schwerem Finding mit nur einer Fix-Option, ob der Fix angewendet werden soll. Diese Fragen entfallen oder werden gebündelt; echte Entscheidungen und die eine Frage zur Liste der leichten Findings bleiben beim Menschen.

---

## Scope / Abgrenzung

### Enthalten
- Messung vor dem Umbau (erste Phase): Verteilung der Auswahlfragen je Lauf auf ihre Quellen, dazu nach Sorte (Bestätigung / steht schon in Spec oder Plan / echte Entscheidung)
- Die Dreiwahl nach dem Report (Triage jetzt / später / nur speichern) entfällt immer; die Triage startet direkt, „Später" bleibt als Antwort in der Triage-Frage
- Schwere Findings mit nur einer Fix-Option kommen als Block mit einer Frage; einzeln durchgehen bleibt möglich
- Nach „Als Lektion erfassen" wird der Fix ohne Rückfrage angewendet und angezeigt
- Vergleich alt gegen neu durch Nachspielen von 3 gespeicherten Reviews

### Nicht enthalten
- Sammelliste ohne Frage anwenden — die eine Frage zur Liste der leichten Findings bleibt
- Änderung an Findings mit zwei Fix-Optionen — sie bleiben immer einzeln
- Nachmessen der Fragen an echten Läufen nach dem Umbau — eigene spätere Aufgabe, hält die Abnahme nicht auf

### Geklaerte Anforderungen

**Verhalten**
- Nach dem Report startet die Triage sofort mit zwei getrennten Fragen: erst der Block der schweren Findings, danach die Liste der leichten
- Der Block zeigt je Finding eine Zeile Problem und eine Zeile Lösung, vollständig im Fragetext des Dialogs (Text davor kann gekürzt ankommen)
- Im Block gibt es keine Vorschau der Code-Änderung; in jeder Einzelfrage bleibt sie
- Antworten beim Block: „Alle wie vorgeschlagen", „Einzeln durchgehen", „Später"
- „Später" lässt alle noch offenen Findings als `Decision: PENDING` gespeichert; der nächste Aufruf setzt dort fort

**Randfälle**
- Genau ein schweres Finding mit einer Fix-Option: kein Block, sondern direkt die Einzelfrage mit Vorschau der Code-Änderung
- Viele schwere Findings: höchstens 6 je Frage, der Rest in einer weiteren Frage (6 ist eine Schätzung für die Lesbarkeit des Dialogs)
- Ein Fix lässt sich nicht anwenden: dieses Finding bleibt `Decision: PENDING` und wird gemeldet, die übrigen laufen weiter
- Lektion zu einem Finding mit zwei Fix-Optionen oder zu einem Finding nur vom Zweit-Prüfer: hier bleibt die Rückfrage „Fix trotzdem anwenden?", weil der Fix sonst geraten wäre

**Einschränkungen**
- Messung mit einem eigenen kleinen Auswerte-Skript im Change-Ordner; das Messwerkzeug in `mega.dev` bleibt unverändert
- Ausgangswert wird auf diesem Rechner neu gemessen; vorher gegen nachher nur auf demselben Rechner vergleichen. Die 4,2 (24 Läufe) stammen vom Arbeitsrechner
- Kein Fix ohne vorher sichtbare Zeile oder Vorschau
- Findings nur vom Zweit-Prüfer werden nie ohne Zustimmung übernommen
- Kein Commit aus dem Review heraus; Triage-Fixes bleiben im Arbeitsbaum

**Integration**
- Das Format von `review.md` bleibt unverändert, vor allem die `Decision:`-Zeilen; `dtb:implement`, `dtb:workflow-next`, `dtb:pane-start` und `dtb:workflow-checkpoint` lesen sie und werden nicht geändert
- Der Rückfragen-Kanon in `skills/CLAUDE.md` wird im selben Zug nachgezogen

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Weniger genaues Hinsehen: ein falscher Fix geht im Block mit durch | Mittel (Vorschlag) | Mittel (Vorschlag) | Problem und Lösung je Finding im Fragetext, höchstens 6 je Frage, zwei Fix-Optionen bleiben einzeln, Fixes liegen am Sammel-Gate noch einmal vor |
| Das Nachspielen zeigt weniger als echte Läufe | Mittel (Vorschlag) | Niedrig (Vorschlag) | Nachmessen an echten Läufen als eigene spätere Aufgabe |
| Korrekturen aus der Abnahme der Nachbar-Changes treffen dieselben Dateien | Mittel (Vorschlag) | Niedrig (Vorschlag) | Vor der Übernahme gegen `master` abgleichen |

---

## Dependencies

### Erforderlich vor Start
- [x] `manual-gate-am-ende` (#243), `spec-freigabe` (#244) und `phasen-commit-stille-anzeige` sind auf `master` enthalten (noch nicht abgenommen; kein inhaltlicher Konflikt, #243 schließt #180 ausdrücklich aus)

### Referenz-Dokumente
- `features/impl-review-weniger-rueckfragen/discovery.md` - freigegebene Anforderungen
- `skills/dtb-impl-review/SKILL.md` - Gegenstand des Umbaus
- `skills/CLAUDE.md` - Rückfragen-Kanon und Klassen je Frage-Stelle
- `archive/frage-stellen-inventur/stellen-abgleich.md` - Herkunft der Einstufungen

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Vor dem Umbau liegt eine Auszählung vor: Auswahlfragen je Lauf nach Quelle und Sorte, aus den Sitzungen dieses Rechners
- [ ] Beim Nachspielen von 3 gespeicherten Reviews stellt der neue Ablauf im Schnitt höchstens 3 Auswahlfragen je Lauf
- [ ] Beim Nachspielen wird jedes Finding in genau einer Frage entschieden und ist vor seinem Fix sichtbar, keines geht verloren
- [ ] Findings mit zwei Fix-Optionen werden weiterhin einzeln gefragt, die Liste der leichten Findings weiterhin einmal
- [ ] „Später" lässt offene Findings gespeichert, ein erneuter Aufruf setzt bei ihnen fort

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** `/dtb:feature-plan`
