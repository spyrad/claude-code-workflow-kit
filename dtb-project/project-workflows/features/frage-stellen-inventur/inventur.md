# Frage-Stellen-Inventur (Vorarbeit zu INBOX #239)

**Datum:** 2026-12-02
**Auftrag:** INBOX #239 (Workflow-Kette Schritt für Schritt auf Automatisierbarkeit untersuchen), Schritte (1)–(3) als Stichprobe; angestoßen aus der mega.dev-Session
**Stand der Skill-Zeilen:** Commit `563e353` (2026-12-01)
**Art der Arbeit:** ausschließlich lesend — kein Skill und keine Regel wurde geändert

Dieser Ordner ist noch kein Change: Er enthält nur diese Notiz, keine `discovery.md`, `spec.md`,
`plan.md` oder `task.md`. Die Einstufung von #239 steht aus.

## Quellen und Zählweise

- **Frage-Stellen:** Grep über `skills/dtb-{idea,idea-review,feature-discover,feature-plan,impl-plan,plan-review,implement,impl-review,kit-sync,workflow-checkpoint,archive,commit-and-push}/SKILL.md`
  nach Fragezeichen, `AskUserQuestion`, „Knopf", „Textzeile", „Sammelliste", „Bestätigung";
  jede Fundstelle im Wortlaut gelesen. Nicht untersucht: `feature-fast`, `task`, `bug-report`,
  `debug-plan`, `worker`, `pane-start`, `lesson-curate` (nicht Teil der genannten Kette).
- **Bestätigungen:** 37 Sitzungs-Mitschnitte (`~/.claude/projects/`: Haupt-Checkout des Kits und die
  fünf Pane-Worktrees zu #199, #214, #215, #216, #217), Zeitraum 2026-10-31 bis 2026-12-02.
  Gezählt wurde je `AskUserQuestion`-Aufruf, ob die Antwort die **erste Option** war (in den Skills
  ist das der Vorschlag). Zuordnung zum zuletzt gestarteten `dtb`-Skill der Sitzung, zur einzelnen
  Stelle über die Überschrift der Frage.
- **Zählskript (wiederholbar):** `auswahlfragen-zaehlen.py` in diesem Ordner, nur lesend, nur
  Standardbibliothek. Aufruf aus diesem Ordner:
  `python auswahlfragen-zaehlen.py "<Ordner 1>;<Ordner 2>;…" dtb:implement dtb:impl-review dtb:commit-and-push dtb:plan-review dtb:kit-sync`
  — je `<Ordner>` ein Pfad oder ein Ordnername unter `~/.claude/projects` (einer für den
  Haupt-Checkout, je einer pro Worktree, L158); die genannten Skills bekommen zusätzlich die
  Aufschlüsselung je Überschrift der Frage. In Git Bash `MSYS2_ARG_CONV_EXCL='*'` voranstellen
  (L157). Für ein Zielprojekt genügt es, dessen Ordnernamen einzusetzen. Gegenprobe 2026-12-02 mit
  der abgelegten Fassung: dieselben Zahlen wie in dieser Notiz.
- **Kurzantworten als Text** („weiter", „ja", „ok", „passt") wurden je Skill mitgezählt, lassen sich
  aber keiner einzelnen Stelle zuordnen.
- **Nicht zählbar:** Fragen, die als Text gestellt werden (Kontrollpunkt und Abnahme im Checkpoint,
  Aktion je Idee im `idea-review`, Klärungsfragen der Discovery).
- **„Erhebung"** in der Spalte Beleg = `archive/rueckfragen-erhebung/erhebung.md` (Session-Logs bis
  2026-09-18). Diese Zahlen sind nur zitiert, nicht neu gezählt.
- **Klasse** = Einstufung nach den drei Fragen aus #239 (Kann Code das Ergebnis prüfen? Ist der
  Schritt billig umkehrbar? Braucht er ein Urteil des Menschen über das „Was"?). Die Klasse ist ein
  Urteil des Bearbeiters, keine Messung.

## Ergebnis in Zahlen

41 Frage-Stellen (gleichartige zusammengefasst — vier Escape-Hatches und drei Überschreib-Fragen
zählen je als eine Stelle):

| Klasse | Stellen |
|--------|---------|
| Code entscheidet | 20 |
| Kleines Modell urteilt | 6 |
| Wartet auf den Menschen | 15 |

Auswahlfragen in der Stichprobe je Skill:

| Skill | Fragen | erste Option | andere Antwort |
|-------|--------|--------------|----------------|
| `implement` | 34 | 32 | 2 (beide in frei gestellten Fragen außerhalb des Rituals) |
| `commit-and-push` | 26 | 25 | 0 (1 ohne Antwort) |
| `impl-review` | 18 | 18 | 0 |
| `plan-review` | 4 | 4 | 0 |
| `kit-sync` | 3 | 3 | 0 |

An keiner der festen Stellen dieser Skills wich die Antwort vom Vorschlag ab. Von den 34 Fragen
in `implement` gehören 26 zu festen Stellen (Manual-Gate 12, Commit-Message 11, Staging 3), 8
waren frei gestellte Fragen.

Die Stellen mit den meisten reinen Bestätigungen:

1. `commit-and-push:131` „Committen & pushen" — 25 von 25
2. `feature-discover:79` und `:172` (Scan-Liste, Slug) — zusammen 13 Kurzantworten, nicht trennbar
3. `implement:201` Manual-Gate je Phase — 12 von 12 „passt"
4. `implement:222` Commit-Message — 11 von 11
5. `impl-review:352` Einzel-Findings — 8 von 8 „Fix anwenden"

## Tabelle: Frage-Stelle → Skill:Zeile → Klasse → Beleg

| # | Frage-Stelle | Skill:Zeile | Klasse | Beleg |
|---|--------------|-------------|--------|-------|
| 1 | Idee-Text erfragen (nur ohne Argument) | `idea:71` | Mensch | Inhalt, kein Vorschlag möglich |
| 2 | Dublette? „Trotzdem als neuen Eintrag speichern?" | `idea:99` | Kleines Modell | unscharfer Vergleich, eine Zeile, billig umkehrbar; kein Fall in der Stichprobe |
| 3 | „Gehe ich einzeln durch?" | `idea-review:112` | Code | Default „Ja" ist folgenlos; kein Fall in der Stichprobe |
| 4 | Aktion je Idee (behalten, ausarbeiten, verwerfen, zusammenlegen) | `idea-review:133` | Mensch | Urteil über das Was; Textfrage, nicht zählbar |
| 5 | Größen-Einstufung Task / Fast-Track / Voll-Schiene „Übernehmen?" | `idea-review:163` | Kleines Modell | Urteil mit drei Ausgängen, Fehlwahl kostet einen Neustart der Schiene |
| 6 | Kleinfall-Weiche „Fast-Track nehmen?" | `feature-discover:56` | Kleines Modell | dasselbe Urteil wie Nr. 5; in `skills/CLAUDE.md` bisher „bewusst beim Menschen" (Z5) |
| 7 | Scan-Liste übernehmen (Textzeile) | `feature-discover:79` | Code | schon Vorschlag mit Veto (Z14); mit Nr. 10 zusammen 13 Kurzantworten; Pfade per Glob prüfbar |
| 8 | Klärungsfragen 3a–3e (fünf Runden, Freitext) | `feature-discover:93` | Mensch | Urteil über das Was — das erste Tor |
| 9 | Wiederaufnahme ab der nächsten Kategorie anbieten | `feature-discover:103` | Code | der Marker in `discovery.md` entscheidet |
| 10 | Feature-Name/Slug übernehmen (Textzeile) | `feature-discover:172` | Code | schon Vorschlag mit Veto (Z1); Erhebung: 30 von 33 unverändert; `git mv` |
| 11 | Slug-Kollision: anderen Namen erfragen | `feature-discover:181`, `feature-plan:152` | Mensch | selten, echte Rückfrage (§4) |
| 12 | Idee aus der Inbox wählen oder Feature beschreiben | `feature-plan:140` | Code | nach einer Discovery steht die Idee-Referenz in `discovery.md` |
| 13 | Vorhandene Datei überschreiben oder aktualisieren | `feature-plan:155`, `impl-plan:230`, `impl-review:333` | Mensch | Datenverlust; selten |
| 14 | Escape-Hatch „trotzdem fortfahren" ohne Vorgänger-Artefakt | `impl-plan:58`, `plan-review:60`, `implement:109`, `impl-review:70` | Mensch | Erhebung: 0× genutzt (Z6) |
| 15 | Scan vor der Planung bestätigen | `impl-plan:81` | Code | schon Vorschlag mit Veto (Z14) |
| 16 | Empfehlungen des Plan-Reviews je Finding annehmen, ändern, ablehnen | `plan-review:296` | Kleines Modell | 4 von 4 angenommen; Erhebung: 3 Abweichungen auf Finding-Ebene in 26 Läufen; Findings können Scope festlegen |
| 17 | „Anpassungen vornehmen?" bei Verdikt SOUND | `plan-review:300` | Code | Erhebung: in 26 Läufen nie SOUND; Default „Nein" |
| 18 | Runde 4: Entscheidungsfragen der Rollen | `plan-review:421` | Mensch | echte Entscheidungsfragen |
| 19 | Feature-Auswahl bei mehreren Kandidaten | `implement:78` | Mensch | Urteil über das Was |
| 20 | Feature übernehmen bei genau einem Kandidaten (Textzeile) | `implement:81` | Code | schon Vorschlag mit Veto (J) |
| 21 | `## Progress` nachrüsten, Nutzer bestätigt | `implement:120` | Code | aus dem Plan ableitbar (§1.4) |
| 22 | Manual-Gate je Phase (Knopf) | `implement:201` | Mensch | 12 von 12 „passt — Phasen-Commit"; Erhebung: 6 Bestätigungen, 1 Korrektur; Urteil bleibt, Form bündelbar |
| 23 | Staging bei fremden Pfaden (Knopf) | `implement:210` | Code | 3 von 3 „nur geplantes Set"; Becken #220 |
| 24 | Commit-Message (Knopf) | `implement:222` | Code | 11 von 11 Vorschlag; Commit auf dem Feature-Zweig, vor dem Push umkehrbar |
| 25 | Dreiwahl nach dem Report (Triage jetzt / später / nur speichern) | `impl-review:305` | Code | 6 von 6 „Triage jetzt"; INBOX #180 (b) |
| 26 | Einzel-Finding mit einer Fix-Option | `impl-review:352` | Kleines Modell | 8 von 8 „Fix anwenden"; nicht getrennt nach einer oder zwei Fix-Optionen gezählt |
| 27 | Einzel-Finding mit zwei Fix-Optionen | `impl-review:352` | Mensch | echte Abwägung, Begründung in Schritt 9 des Skills |
| 28 | „Fix trotzdem anwenden?" nach einer Lektion | `impl-review:360` | Code | Default „Ja"; kein Fall in der Stichprobe |
| 29 | Sammelliste der übrigen Findings | `impl-review:364` | Code | 4 von 4 „Alle übernehmen"; Erhebung: 94 % Fix |
| 30 | Abnahme-Frage (vier Zustände) mit Beleg-Rückfrage | `workflow-checkpoint:728` | Mensch | das zweite Tor; Becken #186 (Frage wiederholt sich je Checkpoint) |
| 31 | Merge, Push, Tab schließen, Worktree und Zweig entfernen | kein Skill (nur `worker:594` für die Worker-Schiene) | Code | heute Handbefehle ohne Frage; Kern von INBOX #238; Stopp bei Konflikt |
| 32 | Sammel-Bestätigung für Bündel 1 (unkritische Updates) | `kit-sync:325` | Code | 3 von 3; das Ja zur Verteilung ist der Aufruf selbst |
| 33 | Bündel 2 einzeln (lokal geändert, Konflikt, verwaist) | `kit-sync:333` | Mensch | potenziell zerstörend |
| 34 | `install` bei bestehendem Lock bestätigen | `kit-sync:295` | Mensch | selten, baut das Lock neu auf |
| 35 | Weiche „Wechsel" oder „Ende" im Worktree | `workflow-checkpoint:88` | Code | Vorschlag ist abgeleitet; die Regel hat eine Lücke (Becken #209) |
| 36 | Orchestrator-Adresse | `workflow-checkpoint:98` | Code | aus der Terminal-Kennung lesbar; Becken #205 |
| 37 | Kontrollpunkt (Dublette? gleiche Aufgabe? erledigt?) | `workflow-checkpoint:631` | Kleines Modell | Dubletten- und Zuordnungs-Urteil; Textfrage, nicht zählbar |
| 38 | Red-Flag-Treffer vor dem Staging | `commit-and-push:114` | Mensch | Code erkennt, der Mensch entscheidet |
| 39 | „Committen & pushen" (Knopf) | `commit-and-push:131` | Code | 25 von 25 Vorschlag; INBOX #199 |
| 40 | Auffälligkeits-Stopp bei fremdem oder mehreren Remotes | `commit-and-push:171` | Mensch | Code erkennt, der Mensch entscheidet |
| 41 | „Alles archivieren?" | `archive:125` | Code | 3 Kurzantworten „ja" im Skill; `git mv` umkehrbar; Voraussetzung: Abnahme liegt vor |

**Kandidaten für das kleine Modell (Jev, INBOX #99 / Becken #103):** Nr. 2, 5, 6, 16, 26, 37. Becken
#106 gilt weiter: Stellen ohne Streuung taugen nicht zur Kalibrierung — in der Stichprobe streut
keine dieser Stellen, ein Eval-Set (INBOX #231) muss die abweichenden Fälle erst liefern.

## Nicht doppelt gezählt

Die Stellen, die der Change `rueckfragen-defaults` schon zu einer stillen Anzeige gemacht hat,
stellen keine Frage mehr und stehen nicht in der Tabelle: Backlog-Eintrag (Z2, Z3, A),
plan-review „Anpassungen?" bei REVISE/RETHINK (Z7), nächste Phase (Z11), Lektion-Kandidat (Z16),
Abschluss von `feature-start` (Z15, E), Commit-Frage und Verlustfunde im Checkpoint (I).
Die Stellen, die dort zu einer Textzeile oder einem Knopf wurden (Nr. 7, 10, 15, 20, 22, 23, 24,
29), stehen in der Tabelle, weil die Kette dort weiterhin auf eine Antwort wartet; ihre alten
Zahlen aus der Erhebung sind nur als Beleg zitiert.

## Befund zur Spec-Freigabe

- Eine Spec-Freigabe als eigene Frage gibt es heute nicht. `feature-plan` schreibt `spec.md` und
  `plan.md` in einem Lauf ohne Halt (Punkt 8 und 8a); angehalten wird nur bei der Überschreib-Frage.
- Die zwei „Ja" zwischen Discovery und Umsetzung sind Befehle: `/dtb:feature-plan` nach der
  Discovery (`feature-discover:278`) und `/dtb:plan-review` nach dem Plan (`feature-plan:313`).
- Ein Ja am Ende der Discovery ist machbar: Die Discovery zeigt eine Kurzfassung (Umfang,
  Nicht-Umfang, Erfolgskriterien) und führt nach der Zustimmung `feature-plan` per Referenz aus —
  das Muster dafür steht in `feature-plan` Punkt 8a.
- Bedingung: Bei offenen `[Fach]`-Fragen oder „nie erfinden"-Lücken hält der Lauf an.
- Risiko (Einschätzung): Fehler der Spec fallen erst im Plan-Review auf, denn dort wird der Plan
  gegen die Spec geprüft, nicht die Spec gegen die Discovery; nach einer langen Discovery ist der
  Kontext der Sitzung zudem schon stark gefüllt.

## Empfohlene Reihenfolge

1. **Abschluss in Code:** zuerst INBOX #199 (Checkpoint committet selbst), dann INBOX #238
   (Abschluss als Skript) — deckt Nr. 31, 32, 39, 41.
2. **`implement`:** Commit-Message und Staging nur noch als stille Anzeige (Nr. 23, 24).
3. **`impl-review`:** Dreiwahl streichen, Sammelliste ohne Frage anwenden (Nr. 25, 29; INBOX #180).
4. **Manual-Gate (Nr. 22):** prüfbare Kriterien zu den Automated-Kriterien verschieben (INBOX #232),
   den Rest gebündelt am Ende stellen — verlangt eine Änderung der Autonomie-Regel
   (`skills/CLAUDE.md`, `implement` „Kein autonomer Durchlauf").
5. **Kleines Modell:** erst das Eval-Set (INBOX #231), dann Größen-Einstufung (Nr. 5, 6),
   Finding-Übernahme (Nr. 16, 26) und Dubletten (Nr. 2, 37).
6. **Spec-Freigabe:** ein Ja am Ende der Discovery — klein, unabhängig von den übrigen Schritten.

## Grenzen

- Stichprobe aus einem Projekt (dem Kit selbst) über rund einen Monat; die PKP-Sitzungen des
  Arbeitsrechners sind nicht enthalten.
- Die Zuordnung einer Frage zur Stelle folgt der Überschrift der Frage und dem zuletzt gestarteten
  Skill; einzelne Fehlzuordnungen sind möglich.
- Erste Option = Vorschlag gilt für die Knopf-Stellen der Skills; bei frei gestellten Fragen ist
  die erste Option nicht immer ein Vorschlag.
- Claude Code löscht Protokolle nach 30 Tagen (L106); eine Wiederholung mit dem Zählskript sieht
  deshalb ein anderes Fenster als diese Notiz.
