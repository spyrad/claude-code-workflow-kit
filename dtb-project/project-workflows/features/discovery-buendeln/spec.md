# Feature: discovery-buendeln

**Erstellt:** 2027-01-01
**Ziel:** `dtb:feature-discover` zeigt einen zusammenhängenden Entwurf und braucht dafür im Normalfall eine einzige Antwort des Menschen.
**Prioritaet:** Hoch
**Status:** Spezifiziert <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Die Discovery fragt heute Abschnitt für Abschnitt und hält bis zu neunmal an, obwohl die Antworten meist „ok" oder „weiter" lauten. Künftig erarbeitet sie alle Abschnitte selbst, zeigt sie in einer Nachricht und stellt nur echte Entscheidungen zur Wahl. Das „ok" darauf ist die Freigabe. Damit bleibt das Ziel von Etappe 2 (höchstens 7 planmäßige Rückfragen je Feature) auch auf der Voll-Schiene erreichbar.

---

## Scope / Abgrenzung

### Enthalten
- `dtb:feature-discover` erarbeitet alle Abschnitte selbst, speichert sie in `discovery.md` und zeigt im Chat eine Kurzfassung von höchstens 2.000 Zeichen (geändert vor Phase 2, Entscheid 2027-01-01: Der volle Entwurf war zum Entscheiden zu lang)
- Echte Entscheidungen stehen nummeriert und mit Vorschlag am Ende derselben Nachricht, offene Punkte ebenfalls
- Das „ok" auf diese Nachricht ist die Freigabe und startet Spec und Plan; der Freigabe-Dialog aus #244 entfällt
- Eine Vorabfrage, wenn die Antwort den ganzen Entwurf kippen würde
- `dtb:feature-plan` verweist bei einem Entwurf ohne Freigabe zurück zur Discovery, mit dem Ausweg „trotzdem fortfahren" (Entscheid im plan-review 2027-01-01)
- Der Rückfragen-Kanon wird im selben Zug nachgezogen
- Proben: zwei alte Ideen nachgespielt, dazu Sonderfälle

### Nicht enthalten
- Plan-Review und Impl-Review
- Anzeige einer offenen Freigabe in anderen Sichten (Becken #269)
- Längengrenze für Fragetexte in anderen Skills (Becken #277)
- Interviews der Greenfield-Skills
- Nachmessen am nächsten echten Feature (gehört zum Abschluss von Etappe 2)

### Geklaerte Anforderungen
- **Halte:** Normalfall einer, höchstens drei (Vorabfrage, Entwurf, eine Korrekturrunde). Nicht gezählt werden die Frage „Fast-Track nehmen?" bei klein wirkenden Ideen, ein belegter Name, Nachfragen nach einer unklaren oder fehlenden Antwort und weitere Korrekturrunden, die der Mensch auslöst
- **Vorabfrage:** eine Nachricht mit höchstens 3 Fragen; auch eine Sammelidee wird hier aufgeteilt
- **Echte Entscheidung:** mehrere Wege mit spürbar anderem Ergebnis, die weder Idee noch Repo klären. Alles andere legt Claude fest und markiert es in `discovery.md` mit „(Vorschlag)"; das Ok entfernt die Marken. Was Umfang, spürbares Verhalten, Kosten, Außenwirkung oder Umkehrbarkeit betrifft, steht immer in der Kurzfassung
- **„ok"** nimmt alle Vorschläge an. Eine Entscheidung ohne Vorschlag braucht eine Antwort, nachgefragt wird nur diese
- **Offene Punkte** sperren die Freigabe nicht; die Nachricht sagt, dass sie offen in die Spec gehen
- **Korrekturen:** mit „sonst ok" sofort Freigabe, das Geänderte wird angezeigt. Ohne „ok", oder wenn die Korrektur den Umfang über das Gesagte hinaus ändert, nur die geänderten Zeilen zeigen und erneut fragen
- **Unklare Antwort:** keine Freigabe, nachfragen
- **Aufhören** bleibt möglich: mit Freigabe, aber ohne Spec und Plan, oder ohne Freigabe
- **Wiederaufnahme:** Der Entwurf ist gespeichert, bevor er gezeigt wird; ein Neustart zeigt ihn erneut. Alte, halb beantwortete Discoverys werden ergänzt, Beantwortetes bleibt
- **Reihenfolge:** Umfang vor Modul-Liste, Name vor dem ersten Speichern (löst Becken #47); belegter Name bleibt eine echte Rückfrage
- **Unverändert:** Schritt-Nummern, Überschrift von Schritt 6, Format von `discovery.md`, Übergabe an `dtb:feature-plan` nach einer Freigabe

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Der Mensch winkt einen langen Entwurf durch, eine falsche Annahme landet in der Spec | Mittel | Hoch | Annahmen tragen eine Marke, echte Entscheidungen stehen am Ende direkt über der Antwort |
| Claude stuft eine echte Entscheidung als Annahme ein | Mittel | Hoch | Feste Merkmale für „echte Entscheidung"; Gegenprobe an den damaligen Abweichungen aus #231 und #238 |
| Eine beiläufige Antwort gilt als Freigabe | Niedrig | Hoch | Nur ein ausdrückliches Ja zählt; Sonderfall in den Proben |
| Ohne Knopf wird die Frage übersehen | Niedrig | Mittel | Die Nachricht beendet die Runde, die Antwortzeile steht ganz unten |
| Andere Skills verlieren ihren Bezugspunkt | Niedrig | Mittel | Nummern, Überschrift und Format bleiben; mechanische Prüfung |

---

## Dependencies

### Erforderlich vor Start
- [x] Kein anderer offener Change berührt dieselben Dateien (Stand 2027-01-01)

### Referenz-Dokumente
- `features/discovery-buendeln/discovery.md` - Anforderungen und Ausgangslage
- `archive/spec-freigabe/` - heutige Freigabe (#244)
- `archive/plan-review-buendeln/` - Muster für Umbau und Proben (#276)

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Im Normalfall hält die Discovery genau einmal an, höchstens dreimal
- [ ] Die Ideen #231 und #238, am damaligen Repo-Stand nachgespielt, kommen mit je höchstens 2 Halten zur Freigabe
- [ ] Jede Stelle, an der der Mensch damals vom Vorschlag abwich, erscheint im neuen Entwurf als Entscheidung oder als sichtbare Zeile
- [ ] Was Claude angenommen hat, ist vor der Freigabe in `discovery.md` als „(Vorschlag)" erkennbar; die spürbaren Annahmen und die Zahl der übrigen stehen in der Kurzfassung
- [ ] Eine unklare Antwort oder eine unbeantwortete Entscheidung ohne Vorschlag führt nie zur Freigabe
- [ ] Nach dem Ok entstehen Spec und Plan im selben Lauf wie bisher

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2027-01-01)
