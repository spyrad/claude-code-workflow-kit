# Discovery: Manual-Gate am Ende
<!-- resume: done -->

**Erstellt:** 2026-12-27
**Idee-Referenz:** Inbox #243 — "`dtb:implement`: Manual-Gate gebündelt am Ende des Features statt je Phase"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-implement/SKILL.md` | Hauptstelle: Phasen-Ende-Ritual (Schritt 4), 3x3-Halt (Schritt 3 Punkt 6), Wiedereinstieg (Schritt 2 Punkt 3), Abschluss (Schritt 5), „Kein autonomer Durchlauf" |
| `skills/CLAUDE.md` | Kanon: Bedienregel, Form-Auflage, Zeile D, Z8 in „Bewusst beim Menschen", F22, F43, Autonomie-Regel |
| `dtb-project/project-rules/DERIVED_STATE_RULES.md` | §2 Regeln 3 und 4: Manual „am Phasen-Ende bestaetigt", SHA „belegt die verifizierte Phase" |
| `skills/dtb-impl-plan/SKILL.md` | Plan-Template `#### Manual`, Kennzeichnung für Kriterien, auf denen eine spätere Phase aufbaut |
| `skills/dtb-feature-fast/SKILL.md` | übernimmt die Kriterien-Regeln von `impl-plan` |
| `skills/dtb-workflow-checkpoint/SKILL.md` | Beleg-Rückfrage bei „Abgenommen" (Schritt 2.3), „Nächster Befehl" im Handoff, Weiche Wechsel/Ende im Worktree |
| `skills/dtb-impl-review/SKILL.md` | nimmt SHAs aus `## Progress` als Prüfumfang; Abschluss verweist auf das Sammel-Gate; Pipeline-Kanten |
| `skills/dtb-workflow-next/SKILL.md` | nächster Schritt bei „Fertig zum Testen" |
| `skills/dtb-pane-start/SKILL.md` | Startbefehl bei vollständig abgehaktem `plan.md` (heute immer `/dtb:impl-review`) |
| `CLAUDE.md` | Beschreibung des Phasen-Ende-Rituals (nur 39 B Reserve bis zur Warngrenze) |

---

## Anforderungen

### Scope
**Enthalten:**
- Phasen laufen ohne Rückfrage durch, solange die Automated-Kriterien grün sind
- Jede Phase bekommt weiter ihren eigenen Commit, künftig ohne vorheriges Ja
- Ein Sammel-Gate am Ende mit den Manual-Kriterien aller Phasen, gegliedert je Phase und Commit
- Halt bei Rot, bei Abweichung vom Plan, an der Session-Schwelle und bei Manual-Kriterien, auf denen eine spätere Phase aufbaut
- Der Halt nach je 3 Schritten innerhalb einer Phase wird zur reinen Anzeige
- Das Sammel-Gate hält das Ergebnis je Kriterium fest; der Checkpoint übernimmt es bei „Abgenommen", statt erneut zu fragen
- Kanon, `DERIVED_STATE_RULES.md` §2 und Plan-Template ziehen nach

**Nicht enthalten:**
- Kette ab dem Plan-Review bis vor den Merge (Inbox #182)
- Abschluss-Skript für Merge, Push und Archiv (Inbox #238)
- Weniger Rückfragen in `dtb:impl-review` (Inbox #180)
- Ja zur Spec am Ende der Discovery (Inbox #244)

### Gewuenschtes Verhalten
- Während des Laufs je Phase nur eine Anzeige ohne Halt: Ergebnis der Automated-Kriterien, Commit mit Dateizahl, fremde Pfade (`↷ nicht gestagt`), Zahl der vorgemerkten manuellen Prüfungen, danach `→ weiter mit Phase N+1`
- Reihenfolge am Ende: bauen → `/dtb:impl-review` samt Fixes → Sammel-Gate. Der Mensch prüft den endgültigen Stand (Zielbild der Kit-Landkarte: „Bauen → Prüfen → Tor 2")
- `implement` endet nach der letzten Phase mit dem Verweis auf das Review; ein erneutes `/dtb:implement {slug}` öffnet das Sammel-Gate
- Das Gate listet alle Manual-Kriterien und alle nicht ausführbaren Automated-Kriterien, fortlaufend nummeriert, gegliedert je Phase mit Commit
- Knöpfe: `passt` · `Korrekturen` (mit Nummer) · `Später` (Stopp, das Gate bleibt offen)
- Übernommene Muster: Knopf und Korrektur-Befehle aus `phasen-commit-stille-anzeige` (#242), Beleg-Zeile aus `dtb:workflow-checkpoint` als eine Zeile für das ganze Gate

### Randfaelle
**Halt während des Laufs:**
- Automated-Kriterium rot oder Abweichung vom Plan → Halt wie heute
- Prüfprogramm meldet Schlüssel, Secrets-Namen oder Großdatei, oder es fehlt → Halt vor dem Commit
- Datei-Set nur rekonstruiert (neue Session mitten in der Phase) → das Gate aus #242 erscheint einmal für diese Phase
- Alt-Plan ohne geteilte Kriterien, oder in einer Phase ist kein einziges Automated-Kriterium grün → Halt je Phase wie heute (ohne maschinellen Beleg läuft nichts durch)
- Hook ändert Dateien beim Commit → Kriterien neu prüfen: grün → weiter mit ⚠-Zeile, rot → Halt

**Kein Halt:**
- Einzelnes nicht ausführbares Kriterium, die übrigen grün → mit Grund für das Sammel-Gate vormerken und weiterlaufen (entschieden 2026-12-27, abweichend von der Kit-Landkarte, die bei „nicht prüfbar" anhalten will)

**Am Sammel-Gate:**
- Korrektur → eigener Fix-Commit, dessen SHA zusätzlich an der betroffenen Phase steht; danach Automated-Kriterien aller Phasen neu und das Gate erneut
- Plan ganz ohne Manual-Kriterien → das Gate kommt trotzdem, als kurze Übersicht der Phasen und Commits
- Review-Fixes noch uncommittet → eigener Commit-Block im Gate, `passt` committet sie mit
- `dtb:impl-review` ausgelassen → ⚠-Zeile im Gate, keine Sperre

### Einschraenkungen
**Technisch:**
- Installierte Skills lesen `skills/CLAUDE.md` nicht; alle Laufzeit-Regeln stehen in `dtb:implement` selbst
- `DERIVED_STATE_RULES.md` ist ein Seed und erreicht Bestandsprojekte nicht automatisch; der Skill läuft auch mit der alten Fassung
- Bestehende Pläne ohne die neue Kennzeichnung („spätere Phase baut darauf auf") bleiben gültig
- Die Ritual-Nummern 1 bis 11 bleiben, weil andere Stellen sie zitieren
- `CLAUDE.md` hat nur 39 B Reserve; neuer Text ersetzt alten
- `skills/CLAUDE.md` wird parallel von #244 geändert; dort nur das Nötige anfassen

**Fachlich:**
- „passt" am Sammel-Gate liefert den Beleg, nicht den Status: `implement` schreibt Datum, Beleg-Zeile und geprüfte Punkte in `## Abnahme` in `plan.md`; der nächste Checkpoint setzt daraufhin „Abgenommen" ohne weitere Frage und zeigt es als Zeile an. `dtb:workflow-checkpoint` bleibt einziger Schreiber von „Abgenommen"
- Der Aufruf von `/dtb:implement` gilt als Freigabe für alle Phasen-Commits des Laufs, nur lokal; gepusht wird nie, „Stopp" hält jederzeit an
- Kein Config-Schalter für das alte Verhalten

### Integrationspunkte
**Folgeschritt-Anzeigen:** „Alle Schritte abgehakt" heißt künftig nicht mehr sofort Checkpoint. Dazwischen liegt das offene Sammel-Gate, erkennbar am fehlenden `## Abnahme` in `plan.md`.
- `dtb:workflow-next`, `dtb:pane-start` und „Nächster Befehl" in `dtb:workflow-checkpoint` nennen dieselbe Reihenfolge: ohne Review → `/dtb:impl-review`, danach bei offenem Gate → `/dtb:implement {slug}`, danach Checkpoint
- Die Weiche Wechsel/Ende im Worktree schlägt „Ende" erst vor, wenn das Gate bestanden ist
- Der Abschluss von `dtb:impl-review` verweist auf das Gate statt direkt auf den Checkpoint

**Abschluss-Commit:** `passt` committet `plan.md` (letzte SHAs, `## Abnahme`) und, falls vorhanden, `review.md` als kleinen eigenen Commit; das Gate zeigt ihn vorher an. Grund: Im Worktree läuft kein Checkpoint-Commit, der sie einsammelt.

**Externe Abhängigkeiten:** keine; `git-pruefung.py` wird unverändert genutzt.

---

## Abhaengigkeiten

- **Grundlage, auf `master`:** `phasen-commit-stille-anzeige` (#242, ein Knopf am Phasen-Ende) und `nicht-ausfuehrbar-zustand` (#232, archiviert). Das Phasen-Ritual aus #242 wird umgebaut; sein Knopf bleibt für die Halt-Fälle
- **Überschneidung:** `spec-freigabe` (#244, läuft parallel, noch nicht committet) ändert ebenfalls `skills/CLAUDE.md` (Zuordnungstabelle, F-Tabelle, Summenzeile) und `CLAUDE.md` (Lebenszyklus-Zeile „Work"). Wer als Zweiter gemergt wird, gleicht beide Stellen ab und zählt die Summenzeile neu aus
- **Keine Überschneidung:** `skill-argument-ersetzung` (Bug, behoben; andere Skills)
- **Baut hierauf auf:** Inbox #182 (Kette ab Plan-Review) und #238 (Abschluss-Skript)

---

## Offene Punkte

- Woran erkennen die Folgeschritt-Anzeigen, dass das Review gelaufen ist? `dtb:impl-review` schreibt bei 0 Findings keine `review.md`; ohne anderen Nachweis verweisen sie dann immer wieder auf das Review
- Wie lautet die Pflichtzeile im Phasen-Commit für nicht ausführbare Kriterien? Heute steht dort „vom Menschen akzeptiert"; beim Vormerken stimmt das zum Commit-Zeitpunkt noch nicht
- Wie markiert der Plan ein Manual-Kriterium, auf dem eine spätere Phase aufbaut (Format im Template von `dtb:impl-plan`)?
- Braucht die Rückkante `impl-review` → `implement` eine Gegenkante im Frontmatter oder einen Eintrag in `EDGE_EXCEPTIONS` (`scripts/lint-skills.py`)?

---

**Erstellt mit:** `/dtb:feature-discover`
