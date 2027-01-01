# Discovery: discovery-buendeln
<!-- resume: done -->

**Erstellt:** 2027-01-01
**Idee-Referenz:** Inbox #301 — "`dtb:feature-discover`: Fragen bündeln statt Abschnitt für Abschnitt durchgehen"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-01

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-feature-discover/SKILL.md` | Schritte 1–8: Fragerunden, Scan-Liste, Name und Freigabe-Dialog werden zu einem Entwurf mit einer Antwort; Frontmatter |
| `skills/CLAUDE.md` | Rückfragen-Kanon: Zeilen 1, 14 und K, F7–F10, F48, F60, eine neue F-Zeile für die Vorabfrage, Summenzeile |
| `skills/dtb-feature-plan/SKILL.md` | Übernahme-Regel für freigegebene Discoverys: „beantwortet" wird zu „steht im freigegebenen Entwurf" |
| `README.md` | Tabellenzeile zu `/dtb:feature-discover` |
| `skills/dtb-feature-fast/SKILL.md` | hängt an `## Schritt 6` samt Vorlage — nur prüfen |
| `skills/dtb-impl-plan/SKILL.md` | liest das Format der Modul-Liste — nur prüfen |

---

## Anforderungen

### Scope
**Enthalten:**
- `dtb:feature-discover` erarbeitet alle Abschnitte selbst (Umfang, Nicht-Umfang, Verhalten, Randfälle, Einschränkungen, Integrationspunkte, Erfolgskriterien, Modul-Liste, Abhängigkeiten, Name) und zeigt sie als einen zusammenhängenden Entwurf im Chat
- Echte Entscheidungen stehen nummeriert und mit Vorschlag am Ende derselben Nachricht, offene Punkte ebenfalls
- Das „ok" auf diese Nachricht ist die Freigabe und startet Spec und Plan; der Freigabe-Dialog aus #244 entfällt
- Eine Vorabfrage, wenn die Antwort den ganzen Entwurf kippen würde
- Der Rückfragen-Kanon wird im selben Zug nachgezogen
- Proben: zwei alte Ideen nachgespielt, dazu Sonderfälle

**Nicht enthalten:**
- Plan-Review und Impl-Review
- Anzeige einer offenen Freigabe in anderen Sichten (Becken #269)
- Längengrenze für Fragetexte in anderen Skills (Becken #277)
- Interviews der Greenfield-Skills
- Nachmessen am nächsten echten Feature (gehört zum Abschluss von Etappe 2)

### Gewuenschtes Verhalten
- Normalfall: ein Halt. Höchstens drei: Vorabfrage, Entwurf, eine Korrekturrunde
- Die Frage „Fast-Track nehmen?" bleibt ein eigener Halt, nur bei klein wirkenden Ideen, und zählt extra
- Vorabfrage: eine Nachricht mit höchstens 3 Fragen; auch eine Sammelidee wird hier aufgeteilt
- Echte Entscheidung: mehrere Wege mit spürbar anderem Ergebnis, die weder Idee noch Repo klären. Alles andere legt Claude fest und markiert es mit „(Vorschlag)"; das Ok entfernt die Marken
- „ok" nimmt alle Vorschläge an
- Offene Punkte sperren die Freigabe nicht; die Nachricht sagt, dass sie offen in die Spec gehen
- Korrektur mit „sonst ok": gilt sofort als Freigabe, das Geänderte wird angezeigt
- Aufhören bleibt möglich: mit Freigabe, aber ohne Spec und Plan, oder ohne Freigabe

### Randfaelle
- Entscheidung ohne Vorschlag: braucht eine Antwort, vorher keine Freigabe; nachgefragt wird nur diese
- Korrektur ohne „ok", oder eine, die den Umfang über das Gesagte hinaus ändert: nur die geänderten Zeilen zeigen und erneut fragen
- Unklare Antwort: keine Freigabe, nachfragen
- Session endet vor der Antwort: Der Entwurf ist schon gespeichert, ein Neustart zeigt ihn erneut
- Alte, halb beantwortete Discovery: fehlende Abschnitte ergänzen, Beantwortetes unverändert lassen
- Name schon durch einen anderen Ordner belegt: echte Rückfrage wie bisher

### Einschraenkungen
- Nach dem Entwurf kommt kein Werkzeug-Aufruf mehr in derselben Runde, sonst kann der Text gekürzt ankommen
- Die Schritt-Nummern 0–10 und die Überschrift von Schritt 6 bleiben, weil andere Stellen sie zitieren
- Format von `discovery.md` bleibt unverändert
- Der Umfang wird vor der Modul-Liste entworfen, der Name vor dem ersten Speichern festgelegt (löst Becken #47)

### Integrationspunkte
- `dtb:feature-plan` wird nach der Freigabe wie bisher per Referenz ausgeführt
- `dtb:feature-fast` nutzt die Vorlage aus Schritt 6, `dtb:impl-plan` die Modul-Liste
- Vorbilder: Sammelvorlage in `dtb:feature-fast`, Block-Fragen in `dtb:impl-review` (#180) und `dtb:plan-review` (#276)

### Erfolgskriterien
- Im Normalfall hält die Discovery genau einmal an, höchstens dreimal
- Die Ideen #231 und #238, am damaligen Repo-Stand nachgespielt, kommen mit je höchstens 2 Halten zur Freigabe
- Jede Stelle, an der der Mensch damals vom Vorschlag abwich, erscheint im neuen Entwurf als Entscheidung oder als sichtbare Zeile
- Was Claude angenommen hat, ist vor der Freigabe als „(Vorschlag)" erkennbar
- Eine unklare Antwort oder eine unbeantwortete Entscheidung ohne Vorschlag führt nie zur Freigabe
- Nach dem Ok entstehen Spec und Plan im selben Lauf wie bisher

### Ausgangslage
- Heute bis zu 9 planmäßige Halte (`skills/dtb-feature-discover/SKILL.md`): Kleinfall-Weiche, Scan-Liste, fünf Fragerunden, Name, Freigabe
- Gezählt am 2027-01-01 (Inbox #301): #231 12 Fragen, #238 7, #180 etwa 7, #243 etwa 6
- Der Abschnitt `## Anforderungen` umfasst in vier Discoverys 3.483 bis 8.452 Zeichen; ein Dialog fasst etwa 1.800

---

## Abhaengigkeiten

- Keine anderen offenen Changes, kein weiterer Worktree (Stand 2027-01-01)
- Ersetzt die Form der Freigabe aus #244 (`archive/spec-freigabe/`); das Freigabe-Datum und seine Wirkung in `dtb:feature-plan` bleiben
- #259, Etappe 2: letzter Baustein; das Etappenziel rechnet für die Discovery mit einer Rückfrage

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2027-01-01)
