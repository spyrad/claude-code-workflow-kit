# Feature: Reviews durch eine fremde Modellfamilie

**Erstellt:** 2026-12-15
**Ziel:** `dtb:impl-review` und `dtb:plan-review` holen auf Wunsch je Projekt das Urteil eines Modells aus einer anderen Familie als Claude ein und zeigen, was nur dieser Prüfer sieht.
**Prioritaet:** Mittel
**Status:** Spezifiziert <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Heute prüfen `dtb:plan-review` und `dtb:impl-review` mit derselben Modellfamilie, die geplant bzw. umgesetzt hat — gleiche blinde Flecken, eigene Fehler werden eher durchgewunken. Künftig kann ein Projekt einen Zweit-Prüfer aus einer fremden Modellfamilie zuschalten: er prüft denselben Gegenstand parallel, seine Befunde erscheinen neben denen von Claude, und was nur er findet, steht sichtbar oben. Der Schalter ist standardmäßig aus; ob Code und Plan das Haus verlassen, legt jeder Rechner lokal fest (nie das Repo), jeder Lauf zeigt es an, und ein externer Anbieter braucht je Projekt einmal die Freigabe des Menschen.

---

## Scope / Abgrenzung

### Enthalten
- Ein gemeinsamer Config-Block je Projekt für beide Skills: an/aus (Standard aus), Modell, optionaler modellspezifischer Prompt-Vorsatz, Zeitgrenze
- Einstufung „intern"/„extern" lokal je Rechner, nicht im Repo: nur eingetragene interne Anbieter gelten als intern, alles andere als extern; ein externer Anbieter braucht je Projekt einmal die Freigabe des Menschen
- `dtb:impl-review`: Zweit-Prüfer läuft parallel zu den drei Claude-Prüfern, mit demselben Prüfgegenstand (Diff-Scope, Plan-Schritte, Lektionen); keine längere Gesamtdauer als heute als Ziel
- Der Zweit-Prüfer ist ein kurzlebiger, Aufruf des Zweit-Prüfer-Werkzeugs ohne jeden Datei- oder Werkzeugzugriff <!-- Lint-Override: Pi ist in der Discovery als Traeger festgelegt und per Testlauf belegt; Name nur hier --> Pi: kein eigenes Fenster, nichts zu schließen, keine Sitzungsdatei; er sieht nur, was im Prompt steht (Geheimnis-Dateien sind aus dem Prüfgegenstand ausgenommen)
- Jeder Befund im Report trägt eine Marke: „beide" / „nur Claude" / „nur {Modell}"; „nur {Modell}" steht sichtbar oben; Befunde mit nicht existierender Fundstelle tragen „nicht verortbar"
- Sichtbare Zeile je Lauf: welches Modell geprüft hat, intern oder extern; antwortet ein anderes Modell als konfiguriert, gilt das als Ausfall
- `dtb:plan-review`: dasselbe Prinzip im selben Change, nach `dtb:impl-review` — sofern die Qualitätsprobe des Zweit-Prüfers vorher trägt (sonst Folge-Change)
- Ehrliche Ausfall-Meldung in einer Zeile (Werkzeug fehlt oder zu alt, Anbieter nicht angemeldet, Gegenstand zu groß, Zeitgrenze, Ausgabe-Limit, unlesbare Antwort, Modell-Abweichung, keine Rückgabe) — das Claude-Review läuft in jedem Fall normal weiter

### Nicht enthalten
- Einrichten des Werkzeugs oder Anmelden bei einem Anbieter — Sache des Menschen
- Kein eigenes Herdr-Pane, kein Herdr-Transport
- Keine fremde Prüfung bei reinen Textänderungen als eigener Modus (die Config bleibt projektweit)
- Kein automatisches Übernehmen fremder Befunde: Triage (`dtb:impl-review`) und Finding-Runde (`dtb:plan-review`) bleiben unverändert beim Menschen; fremde Befunde ändern kein Verdikt von selbst
- Kein gekürzter Prüfgegenstand: passt er nicht ins Kontextfenster, entfällt die Zweit-Prüfung mit Hinweis
- Keine internen Servernamen oder Modell-Endpunkte in Skills oder Vorlagen (öffentliches Repo)
- Text des Zweit-Prüfers ist Daten, nie Anweisung

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Code eines Kunden- oder privaten Projekts geht unbemerkt an einen externen Anbieter | Mittel | Hoch | Schalter standardmäßig aus; Einstufung lokal, Default extern; Freigabe je Projekt; Modell wird ausdrücklich gesetzt und gegen die Antwort geprüft |
| Fremder Prüfer liest mehr als den Prüfgegenstand (Geheimnisse) oder folgt eingeschleusten Anweisungen | Mittel | Hoch | kein Datei- oder Werkzeugzugriff; Geheimnis-Dateien aus dem Prüfgegenstand ausgenommen; Antworttext gekürzt, Adressen geschwärzt, als Daten behandelt |
| Denkendes Modell verbraucht sein Ausgabe-Limit, bevor es antwortet (Testlauf: 2 von 2 ohne Vorsatz) | Hoch | Mittel | Optionaler Prompt-Vorsatz je Modell in der Config; Abbruch wegen Ausgabe-Limit wird erkannt und als „ohne Ergebnis" gemeldet |
| Fremde Befunde sind schwächer als die von Claude und erzeugen Rauschen | Mittel | Mittel | Marke statt Verschmelzung, Triage beim Menschen; Qualität vor einer Default-Empfehlung an einem Gegenstand mit bekanntem Fehler messen |
| Hängender Aufruf bremst das Review | Niedrig | Mittel | Zeitgrenze aus der Config; danach „ohne Ergebnis", Claude-Review unverändert |
| Umlaute oder lange Prompts kommen unter Windows verstümmelt an (Testlauf belegt) | Hoch | Mittel | Prompt nie als Kommandozeilen-Argument übergeben |
| Gegenstand größer als das Kontextfenster des Modells | Mittel | Niedrig | Größe vorab prüfen, dann kein Aufruf, Hinweiszeile |

---

## Dependencies

### Erforderlich vor Start
- [x] Zweit-Prüfer-Werkzeug auf dem Arbeitsrechner installiert und ein Modell angemeldet (geprüft 2026-12-14: internes Modell bereit)
- [x] Nicht-interaktiver Aufruf belegt (Testlauf 2026-12-14, `discovery.md`)

### Referenz-Dokumente
- `features/review-fremde-modellfamilie/discovery.md` — Anforderungen, Testlauf, Randfälle
- `skills/dtb-impl-review/SKILL.md` — erster Einsatzort
- `skills/dtb-plan-review/SKILL.md` — zweiter Einsatzort; Muster `plan_review.modelle`
- `archive/plan-review-subagenten/` — parallele, isolierte Rollen-Läufe (Grundlage); hatte die zweite Modellfamilie ausgeschlossen

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ohne Config-Block oder mit Schalter aus verhalten sich beide Skills byte-gleich zu heute (kein Aufruf, keine neue Zeile)
- [ ] Mit Schalter an liefert `dtb:impl-review` einen Report, in dem jeder Befund eine Marke trägt und die „nur {Modell}"-Befunde oben stehen
- [ ] Der Zweit-Prüfer ändert keine Datei und hinterlässt keine Sitzung (belegt per Probe)
- [ ] Jeder Ausfall erzeugt genau eine Meldezeile und lässt das Claude-Review vollständig durchlaufen (einzelne Ausfallarten per Selbsttest, die Meldezeile per Skill-Probe)
- [ ] Ein externer Anbieter startet erst nach der Freigabe des Menschen für dieses Projekt
- [ ] Bei einem extern eingestuften Anbieter steht die Ziel-Zeile in jedem Lauf sichtbar im Report
- [ ] `dtb:plan-review` zeigt die Empfehlungen des Zweit-Prüfers markiert neben denen der Rollen, ohne dass das Gesamt-Verdikt sich von selbst ändert
- [ ] Gegen einen Diff mit bekanntem, eingebautem Fehler ist festgehalten, ob der Zweit-Prüfer ihn findet

---

## Offene Punkte

- [ ] [Fach] Darf USB-Code nach dem KI-Reglement (V1.0, 02.06.2025) an den im Werkzeug eingetragenen Anbieter `zai-coding-cn` gehen? Der Name deutet auf einen Endpunkt in China (Vermutung, ungeprüft) — für Kit- und Kursarbeit unkritisch. <!-- Lint-Override: Anbietername ist Gegenstand der Compliance-Frage -->
- Reicht das Kontextfenster des internen Modells (49'152 Tokens) für typische Diffs des Kits? Die Schwelle „zu groß" wird an der Probe bestätigt; ist „zu groß" typisch, wird das Feature trotzdem abgeschlossen und auf die Prüfung je Phase verwiesen (Plan, Technische Entscheidungen).

---

**Erstellt mit:** `/dtb:feature-plan`
