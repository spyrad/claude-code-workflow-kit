# Feature: Frage-Stellen-Inventur

**Erstellt:** 2026-12-04
**Ziel:** Jede Frage-Stelle der Workflow-Kette trägt im Kanon eine benannte Klasse — wer antwortet heute, wer soll künftig antworten und unter welcher Bedingung.
**Prioritaet:** Mittel
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Die Inventur zu INBOX #239 hat 41 Stellen gefunden, an denen die Kette von `dtb:idea` bis
`dtb:archive` auf eine Antwort des Menschen wartet, und jede in eine von drei Klassen eingestuft
(Code entscheidet / Modell urteilt / wartet auf den Menschen). Diese Einstufung liegt
bisher nur in einer Notiz. Der Change hebt sie als feste Regel in die Autoren-Richtlinien der
Skills und erfasst die drei Schritte der empfohlenen Reihenfolge, die noch keinen INBOX-Eintrag
haben. Damit wird Autonomie dort eingeführt, wo sie belegt sicher ist, und jeder spätere Umbau
einer Frage-Stelle hat eine Tabelle, die er mitpflegt.

---

## Scope / Abgrenzung

### Enthalten

- **Abschnitt „Drei Klassen je Frage-Stelle"** in `skills/CLAUDE.md`, bei den „Rueckfragen-Defaults
  (Veto-Form)" und nach deren Muster (Autoren-Doku und Prüfgrundlage, kein Laufzeit-Pfad). Inhalt:
  - die drei Prüffragen (Kann Code das Ergebnis prüfen? Ist der Schritt billig umkehrbar? Braucht
    er ein Urteil des Menschen über das „Was"?) und die drei Klassen
  - die Klasse heißt **„Modell urteilt"** — die Größe des Modells bleibt offen (die Inventur
    nennt sie „kleines Modell urteilt"); welches Modell urteilt, zeigt erst das Eval-Set (#231).
    Gemeint ist: ein Modell fällt genau ein eng begrenztes Urteil, das Testfälle vorher belegt
    haben, und der Mensch bestätigt nicht mehr
  - eine Tabelle mit einer Zeile je Frage-Stelle und den Angaben **Stelle** (Skill und
    Schritt-Name, keine Zeilennummer), **heute** (die Form, in der der Mensch heute antwortet:
    Freitext-Frage, Textzeile, Knopf, Sammelliste oder Handbefehl), **Ziel** (eine der drei
    Klassen), **Bedingung** (was erfüllt sein muss, bevor das Ziel gilt) und **Grund**
  - der Satz, dass das Ziel kein Verhalten ändert, solange die Bedingung nicht erfüllt ist
  - die Regel für Unsicheres: passt eine Stelle in keine Klasse eindeutig, gilt „wartet auf den
    Menschen"
  - die Liste der nicht untersuchten Skills (`feature-fast`, `task`, `bug-report`, `debug-plan`,
    `worker`, `pane-start`, `lesson-curate`) als „noch nicht eingestuft"
  - die **Autoren-Pflicht** (jede neue Frage-Stelle bekommt eine Klasse mit Grund) und die
    **Pflege-Pflicht** (wer eine Stelle umbaut oder streicht, zieht ihre Zeile mit)
  - der Hinweis, dass die Klasse ein Urteil ist und keine Messung, mit Datum und Stand der
    Inventur und dem Verweis auf deren Archiv-Ort
- **Stellen aus dem bestehenden Kanon vollständig abbilden:** Jede Stelle der Liste „Bewusst beim
  Menschen", die in der untersuchten Kette liegt, steht in der Tabelle. Der Mismatch-Dialog von
  `implement` (Plan weicht von der Realität ab) fehlt in der Inventur und wird ergänzt.
- **Widersprüche über die Bedingung auflösen:** Liegt ein Ziel quer zu einer heute gültigen Regel,
  nennt die Bedingung genau diese Regel. Bekannt sind: die Liste „Bewusst beim Menschen"
  (Kleinfall-Weiche), die Form-Auflage „kein Default löst einen Commit aus" (Commit-Message,
  „Committen & pushen"), „Kein autonomer Durchlauf" in `implement` (Manual-Gate) und die
  Kopplungsregel „Meldeform folgt Vergleichsschaerfe" (Dubletten-Urteile).
- **Veralteten Verweis berichtigen:** Der Kanon „Rueckfragen-Defaults" nennt als Quelle noch den
  Ordner der Erhebung unter `features/`; er liegt seit der Archivierung unter `archive/`.
- **Zeiger in der Haupt-`CLAUDE.md` des Kits:** Die Zeile zu den Rückfragen unter „Conventions
  When Editing Skills" bekommt einen Halbsatz, der auf den neuen Abschnitt verweist.
- **Drei Entwürfe für neue INBOX-Einträge** als eigene Datei im Change-Ordner, je mit Befund,
  Vorschlag, Nutzen, Abgrenzung und Herkunft (#239):
  1. `implement`: Commit-Message und Staging nur noch als stille Anzeige
  2. Manual-Gate gebündelt am Ende statt je Phase, samt der dafür nötigen Regel-Änderung (der Teil
     „prüfbare Kriterien zu den Automated-Kriterien" liegt bei #232)
  3. Spec-Freigabe als ein Ja am Ende der Discovery

### Nicht enthalten

- Kein Umbau einer Frage-Stelle: Keine Datei unter `skills/dtb-*/` ändert sich, kein Skill
  verhält sich anders, nichts wird verteilt.
- Keine Umsetzung der schon erfassten Schritte: #199 und #238 (Abschluss in Code), #180
  (`impl-review`), #232 (Automated-Kriterien), #231 und #99 (Eval-Set, Modell-Urteil).
- Keine Änderung der bestehenden Regeln: Abgrenzungskriterium „Ruecknahmekosten der Folge",
  Liste „Bewusst beim Menschen", Form-Auflage und Autonomie-Regel bleiben im Wortlaut.
- Kein Eintrag in `INBOX.md` aus dieser Session: Die Einträge und ihre Nummern vergibt der
  Orchestrator über den Hand-off.
- Keine neue Zählung und keine Einstufung der nicht untersuchten Skills.
- Keine Festlegung, welches Modell (klein oder groß) an den Stellen der Klasse „Modell urteilt"
  urteilt.
- Keine maschinelle Prüfung der Autoren-Pflicht (sie würde einen Skill ändern).
- Die Inventur-Notiz und das Zählskript bleiben unverändert im Change-Ordner (datierter Beleg)
  und wandern mit ihm ins Archiv.

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Ein Ziel wird als Erlaubnis gelesen, die Stelle schon jetzt zu automatisieren | Mittel | Hoch | Getrennte Angaben „heute" und „Ziel", Bedingung je Zeile, ausdrücklicher Satz „Ziel ändert kein Verhalten" |
| Die Tabelle veraltet, sobald #199, #238 und #180 Stellen umbauen | Hoch | Mittel | Pflege-Pflicht im Abschnitt; Stellen über Schritt-Namen statt Zeilennummern benannt |
| Die Einstufung beruht auf einer Stichprobe (ein Projekt, ein Monat) und wird für gemessen gehalten | Mittel | Mittel | Hinweis „Urteil, keine Messung" mit Datum und Stand; Unsicheres gilt als „wartet auf den Menschen" |
| `skills/CLAUDE.md` (684 Zeilen) wird durch die Tabelle unhandlich | Mittel | Niedrig | Eine Zeile je Stelle, gleichartige zusammengefasst; Belege und Zählweise bleiben in der Inventur |
| Die drei Entwürfe erreichen die INBOX nicht | Niedrig | Mittel | Eigene Datei im Change-Ordner, im Hand-off genannt; sie bleibt im Archiv auffindbar |
| Ein Entwurf doppelt eine bestehende Idee (#180, #232, Becken #220) | Mittel | Niedrig | Abgrenzung je Entwurf nach Stichwort-Abgleich über INBOX, Becken und Archiv |
| Die Inventur hat weitere Stellen übersehen (wie den Mismatch-Dialog) | Mittel | Mittel | Vollständigkeits-Abgleich der zwölf Skills gegen die Tabelle vor dem Schreiben |

---

## Dependencies

### Erforderlich vor Start
- [ ] — keine — (der Change setzt keinen der Nachbar-Changes voraus)

### Referenz-Dokumente
- `features/frage-stellen-inventur/discovery.md` - Anforderungen und Festlegungen der Discovery
- `features/frage-stellen-inventur/inventur.md` - 41 Frage-Stellen mit Klasse und Beleg, empfohlene Reihenfolge, Zählweise und Grenzen
- `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)" - bestehender Kanon (vier Formen, Zuordnung Z1–J, Liste „Bewusst beim Menschen")
- `archive/rueckfragen-erhebung/erhebung.md` - Vorläufer-Erhebung, Quelle der zitierten Altzahlen
- `INBOX.md` #239 - Idee mit Nachtrag zur Inventur; #199, #238, #180, #232, #231 als Nachbarn

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] `skills/CLAUDE.md` enthält den Abschnitt „Drei Klassen je Frage-Stelle" mit den drei Prüffragen, den drei Klassen und der Regel für Unsicheres
- [ ] Jede der 41 Stellen der Inventur und der Mismatch-Dialog haben eine Tabellenzeile mit Stelle, heute, Ziel, Bedingung und Grund
- [ ] Keine Tabellenzeile nennt eine Zeilennummer
- [ ] Die Summen je Ziel-Klasse stehen im Abschnitt und stimmen mit der Tabelle überein
- [ ] Jede Zeile, deren Ziel nicht „wartet auf den Menschen" ist, nennt eine Bedingung; liegt das Ziel quer zu einer heute gültigen Regel, nennt die Bedingung diese Regel
- [ ] Die nicht untersuchten Skills stehen als „noch nicht eingestuft" im Abschnitt
- [ ] Autoren-Pflicht, Pflege-Pflicht und der Hinweis „Urteil, keine Messung" (mit Datum, Stand und Archiv-Ort der Inventur) stehen im Abschnitt
- [ ] Der Quellen-Verweis des Kanons „Rueckfragen-Defaults" zeigt auf den Archiv-Ort der Erhebung
- [ ] Die Haupt-`CLAUDE.md` des Kits verweist in der Zeile zu den Rückfragen auf den neuen Abschnitt
- [ ] Im Change-Ordner liegen drei Entwürfe für INBOX-Einträge, je mit Befund, Vorschlag, Nutzen, Abgrenzung und Herkunft
- [ ] Keine Datei unter `skills/dtb-*/` und nicht `INBOX.md` ist geändert; das Skill-Lint läuft grün
- [ ] Der Mensch hat die Einstufung je Zeile gelesen und bestätigt

---

## Offene Punkte

- — keine — (die vier offenen Punkte der Discovery sind oben entschieden: „heute" nennt die Form der heutigen Antwort; weitere Widersprüche laufen über die Bedingung, der Mismatch-Dialog wird ergänzt; die Entwürfe liegen als eigene Datei im Change-Ordner; die Autoren-Pflicht bekommt keine maschinelle Prüfung)

---

**Erstellt mit:** `/dtb:feature-plan`
