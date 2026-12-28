# Discovery: impl-review-weniger-rueckfragen
<!-- resume: done -->

**Erstellt:** 2026-12-28
**Idee-Referenz:** Inbox #180 — "Kette straffen (4/4): Rückfragen in `dtb:impl-review` weiter senken"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2026-12-28

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-impl-review/SKILL.md` | Frage-Stellen: Schritt 1d (Weiter-Triage), Schritt 8 (Dreiwahl), Schritt 9 (Einzel-Findings, Lektion-Rückfrage, Sammelliste), Kurzbeschreibung |
| `skills/CLAUDE.md` | Form-Kanon Z13, Klassen-Zeilen F25–F29 samt Summenzeile |
| `skills/dtb-implement/SKILL.md` | Sammel-Gate zeigt und committet die Triage-Fixes — nur lesen |
| `dtb-project/project-workflows/archive/frage-stellen-inventur/stellen-abgleich.md` | Herkunft und Begründung von F25–F29 — Archiv, nur lesen |
| `dtb-project/project-workflows/archive/frage-stellen-inventur/inbox-entwuerfe.md` | Hinweis zu F25 und F29 — Archiv, nur lesen |
| `C:/Users/damia/Desktop/Projekte/mega.dev/scripts/chain-metrics.py` | Messwerkzeug, liegt außerhalb dieses Repos — nur lesen |

---

## Anforderungen

### Scope
**Enthalten:**
- Messung vor dem Umbau (erste Phase): Verteilung der Auswahlfragen je Lauf auf ihre Quellen, dazu nach Sorte (Bestätigung / steht schon in Spec oder Plan / echte Entscheidung)
- Die Dreiwahl nach dem Report (Triage jetzt / später / nur speichern) entfällt immer; die Triage startet direkt, „Später" bleibt als Antwort in der Triage-Frage (F25)
- Schwere Findings mit nur einer Fix-Option kommen als Block mit einer Frage; einzeln durchgehen bleibt möglich (F26)
- Nach „Als Lektion erfassen" wird der Fix ohne Rückfrage angewendet und angezeigt (F28)
- Vergleich alt gegen neu durch Nachspielen von 3 gespeicherten Reviews

**Nicht enthalten:**
- Sammelliste ohne Frage anwenden (F29) — die eine Frage zur Liste der leichten Findings bleibt
- Änderung an Findings mit zwei Fix-Optionen — sie bleiben immer einzeln (F27)
- Nachmessen der Fragen an echten Läufen nach dem Umbau — eigene spätere Aufgabe, hält die Abnahme nicht auf

### Gewuenschtes Verhalten
- Nach dem Report startet die Triage sofort mit zwei getrennten Fragen: erst der Block der schweren Findings, danach die Liste der leichten
- Der Block zeigt je Finding eine Zeile Problem und eine Zeile Lösung, vollständig im Fragetext des Dialogs (Text davor kann gekürzt ankommen)
- Die Vorschau der Code-Änderung gibt es nur noch bei „Einzeln durchgehen"
- Antworten beim Block: „Alle wie vorgeschlagen", „Einzeln durchgehen", „Später"
- „Später" lässt alle noch offenen Findings als `Decision: PENDING` gespeichert; der nächste Aufruf setzt dort fort (Muster: Schritt 1d)

### Randfaelle
- Genau ein schweres Finding mit einer Fix-Option: kein Block, sondern direkt die Einzelfrage mit Vorschau der Code-Änderung
- Viele schwere Findings: höchstens 6 je Frage, der Rest in einer weiteren Frage (6 ist eine Schätzung für die Lesbarkeit des Dialogs)
- Ein Fix lässt sich nicht anwenden: dieses Finding bleibt `Decision: PENDING` und wird gemeldet, die übrigen laufen weiter
- Lektion zu einem Finding mit zwei Fix-Optionen oder zu einem Finding nur vom Zweit-Prüfer: hier bleibt die Rückfrage „Fix trotzdem anwenden?", weil der Fix sonst geraten wäre

### Einschraenkungen
- Messung mit einem eigenen kleinen Auswerte-Skript im Change-Ordner; `mega.dev/scripts/chain-metrics.py` bleibt unverändert (es zählt nur `AskUserQuestion`-Aufrufe je Lauf, nicht ihre Quelle)
- Ausgangswert wird auf diesem Rechner neu gemessen (Stand 2026-12-28: 11 Sitzungen mit `dtb:impl-review`, seit 2026-11-30); vorher gegen nachher nur auf demselben Rechner vergleichen. Die 4,2 (24 Läufe) stammen vom Arbeitsrechner
- Kein Fix ohne vorher sichtbare Zeile oder Vorschau
- Findings nur vom Zweit-Prüfer werden nie ohne Zustimmung übernommen
- Kein Commit aus dem Review heraus; Triage-Fixes bleiben im Arbeitsbaum
- Keine fachlichen Vorgaben

### Integrationspunkte
- Format von `review.md` bleibt unverändert, vor allem die `Decision:`-Zeilen (`PENDING` / `FIXED` / `SKIPPED` / `LESSON`) — `dtb:implement`, `dtb:workflow-next`, `dtb:pane-start` und `dtb:workflow-checkpoint` lesen sie und werden nicht geändert
- `skills/CLAUDE.md` (Z13, F25–F29, Summenzeile) wird im selben Zug nachgezogen
- Keine externen Abhängigkeiten zur Laufzeit

### Erfolgskriterien
- Vor dem Umbau liegt eine Auszählung vor: Auswahlfragen je Lauf nach Quelle und Sorte, aus den Sitzungen dieses Rechners
- Beim Nachspielen von 3 gespeicherten Reviews stellt der neue Ablauf im Schnitt höchstens 3 Auswahlfragen je Lauf
- Beim Nachspielen erscheint jedes Finding vor seinem Fix sichtbar in genau einer Frage, keines geht verloren
- Findings mit zwei Fix-Optionen werden weiterhin einzeln gefragt, die Liste der leichten Findings weiterhin einmal
- „Später" lässt offene Findings gespeichert, ein erneuter Aufruf setzt bei ihnen fort

---

## Abhaengigkeiten

- `manual-gate-am-ende` (#243), `spec-freigabe` (#244) und `phasen-commit-stille-anzeige` ändern dieselben Dateien, sind auf `master` enthalten und noch nicht abgenommen (Status „Fertig zum Testen"). Kein inhaltlicher Konflikt: #243 schließt #180 ausdrücklich aus. Korrekturen aus ihrer Abnahme können `skills/CLAUDE.md` und `skills/dtb-impl-review/SKILL.md` berühren (Merge-Konflikt möglich)
- `skill-argument-ersetzung`: keine Überschneidung

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** `/dtb:feature-discover`
