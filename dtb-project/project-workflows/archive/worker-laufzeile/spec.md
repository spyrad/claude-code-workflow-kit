# Feature: Laufzeile in Worker-Report und Hand-off

**Erstellt:** 2027-01-02
**Ziel:** An jedem Worker-Ergebnis ist ablesbar, mit welchem Code-Stand, Kit-Stand, Rechner und Modell es entstand.
**Prioritaet:** Mittel
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Verhält sich ein Worker anders als erwartet, ist heute nicht zu sehen, ob ein anderer Kit-Stand, ein anderer Rechner
oder ein anderes Modell beteiligt war. Künftig trägt jedes Ergebnis eine Zeile mit diesen Angaben. Ein Programm
erzeugt sie, damit kein Wert geraten ist.

---

## Scope / Abgrenzung

### Enthalten
- Erfassen von Basis-Commit, Kit-Stand, Rechner, Träger und Startzeit beim Start eines Arbeitsplatzes
- Ausgabe einer fertigen Zeile am Ende, ergänzt um das verwendete Modell
- Die Zeile im Worker-Report, im Hand-off-Block und im Session-Log
- Alle drei Träger: `subagent`, `pane` (autonomer Tab), `interaktiv` (Tab mit Mensch)

### Nicht enthalten
- Auswertung oder Statistik über die Zeilen
- Kennzahl „Kit-Stand" im Status (Becken #66)
- Konvention für Maschinen-Bezeichnungen (Becken #63)
- Laufdaten der Evals (#231)
- Nachtragen in alte Reports und Logs

### Geklaerte Anforderungen
- **Format:**
  `Lauf: Basis {sha} · Kit {lock-commit}/{hash} · Host {name} · Modell {id} · Träger {träger} · Start {YYYY-MM-DD HH:MM}`
- **Rechnername im Klartext**, bestätigt 2027-01-02 in Kenntnis des öffentlichen Repos
- **Startzeit statt Freigabezeit**, weil nur sie ohne Zutun des Modells feststeht
- **Abweichung:** Passt der installierte Worker-Skill nicht zum vermerkten Kit-Stand, steht `(abweichend)` dahinter
- **Teilausfall:** Ein einzelner nicht lesbarer Wert wird `unbekannt`, der Rest der Zeile bleibt
- **Vollausfall:** `Lauf: nicht erfasst ({Grund})`
- **Modellwechsel:** alle Modelle der Session in ihrer Reihenfolge; nach `/clear` nur die der letzten Session
- **Empfang:** Der Checkpoint übernimmt die Zeile nur im festen Format, sonst vermerkt er im Session-Log
  `Lauf: ungueltig im Hand-off`. Fehlt sie, steht dort `Lauf: nicht uebermittelt`. Der Block gilt in beiden Fällen
  weiter als vollständig, ohne Rückfrage

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Claude Code ändert das Format der Sitzungsprotokolle | Mittel | Niedrig | Wert wird `unbekannt`, kein Abbruch; Selbsttest mit Musterprotokoll |
| Die Session formuliert die Zeile um oder ergänzt Werte | Niedrig | Mittel | Anweisung „wörtlich übernehmen", Eval-Fall prüft die Zeile |
| Rechnername gelangt über das Session-Log in ein öffentliches Repo | Hoch | Niedrig | bewusst entschieden; im Skill-Text genannt |
| Modell eines Subagenten wird dem falschen Lauf zugeordnet | Niedrig | Mittel | Zuordnung am Auftragskopf mit Slug; ohne Treffer `unbekannt` |
| Die Erfassung stört den Start eines Workers | Niedrig | Hoch | Ergebnis wird nur gemeldet, nie als Startbedingung gewertet |

---

## Dependencies

### Erforderlich vor Start
- [x] #219 und #230 sind im Standard-Branch

### Referenz-Dokumente
- `features/worker-laufzeile/discovery.md` - Anforderungen und betroffene Module
- `skills/docs/autonomie-regel.md` - Grenzen autonomer Läufe
- `skills/docs/mechanik-regeln.md` - Regeln für Bash-Blöcke und Kopplungen

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Der Worker-Report trägt die Zeile
- [ ] Der Hand-off-Block trägt die Zeile, bei autonomen Tabs und bei Tabs mit Mensch
- [ ] Der Checkpoint übernimmt sie wörtlich ins Session-Log
- [ ] Alle Werte stammen aus dem Programm, keiner vom Modell
- [ ] Ein Ausfall der Erfassung ändert am Ablauf des Workers nichts
- [ ] Lint und Selbsttests sind grün, unter Windows und Linux

---

## Offene Punkte

- Sieht ein Subagent in seiner Shell die Session-Kennung der startenden Session? Das Erkennen am Auftragskopf ist
  an einem fremden Subagenten geprobt, aber nicht aus einem Subagenten heraus. Klärt die Vorprobe in Phase 1, vor dem Programmieren

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2027-01-02)
