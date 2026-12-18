# Review-Snapshot: review-fremde-modellfamilie
Scope: nur der Triage-Commit `50459ab` (8 Dateien: zweit-pruefer.py, fake_pi.py, test_zweit_pruefer.py, impl-review, plan-review, project-init, skills/CLAUDE.md, workflow.config.yaml) · Geprueft bis: `50459ab` · Datum: 2026-12-16
Gesamt-Verdikt: REJECTED

> Folgelauf nach der End-Review-Triage (L62). Massstab: die 32 beschlossenen Fixes — 28 sitzen,
> 4 nur teilweise (K4, F4, K11, K12). Die Fixes und Entscheide der 32 Findings stehen in `50459ab`.
> „nachgestellt" = am Programm bzw. im Wegwerf-Repo ausgefuehrt, „gelesen" = am Text belegt.

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:319, :758 — K4 unvollstaendig: schlaegt `git` fehl (z.B. SHA nach einem Rebase ungueltig), nennt der Kurzgrund den absoluten Repo-Pfad mit Benutzername; er landet woertlich in der versionierten `review.md`. (nachgestellt, von beiden Pruefern gemeldet)
Fix: `os.path.basename(repo)` in `git()` und den Benutzerordner zentral in `main()` beim Drucken jedes Grundes ersetzen; Test mit unbekannter SHA
Decision: FIXED (zentral in main, Tests test_unbekannte_sha_ohne_pfad, test_benutzerordner_in_jedem_grund)

### F2 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:357 — mit `diff.submodule=diff` in der Git-Config sendet der Diff den Inhalt eines Submoduls mit, an Namensfilter (`.env`) und Freigabe je Repo vorbei. (nachgestellt)
Fix: `--submodule=short` zu den festen Schaltern in `diff_bauen`, Testfall
Decision: FIXED (Test test_submodul_inhalt_bleibt_draussen)

### F3 — Plan Adherence — [S:Mittel × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:601 — das frueher beschlossene Trennen an freistehenden Strichen ist nur fuer `||` umgesetzt; `int | None` oder `string|null` in der Beobachtung verschiebt die Felder weiter bei Code 0. (nachgestellt)
Fix: Inline-Code maskieren und zuerst an Strichen mit Leerzeichen trennen, erst bei zu wenigen Feldern am einzelnen Strich; Tests mit beiden Formen
Decision: FIXED (Test test_einzelner_strich_in_der_beobachtung; ohne Code-Markierung bleibt int | None mehrdeutig)

### F4 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md Schritt 9 — die Skip-Gruppe haengt am Schalter: wird er zwischen Review und Triage ausgeschaltet, stehen gespeicherte fremde Findings wieder auf Fix. Ausserdem sagt die Vorlage weiter „alle werden … gefixt", und bestaetigte `S:Hoch` koennen doppelt erscheinen. (gelesen)
Fix: Gruppe an die Marke binden statt an den Schalter, nur Sammel-Findings, Kopfzeile zaehlt nur die erste Gruppe; gibt es nur fremde, heisst die erste Option „alle ueberspringen"
Decision: FIXED (an die Marke gebunden, eigene Optionen bei nur fremden Findings)

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:577, :591 — antwortet das Modell als Tabelle mit Kopfzeile, zaehlt die Kopfzeile als Befund und die echten Zeilen fallen still weg (vorher Code 15); `BEFUND 1 | …` wird weder gelesen noch gezaehlt. (nachgestellt)
Fix: Schwere-Feld gegen hoch/mittel/niedrig pruefen; jede Zeile mit Artwort am Anfang und `|`, die nicht uebernommen wird, als unlesbar zaehlen; nur unlesbare → Code 15
Decision: FIXED (Tests test_tabelle_mit_kopfzeile_ist_kein_befund, test_schwere_und_verworfene_zeilen)

### F6 — Architecture — [S:Mittel × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:618, :632 — K11 unvollstaendig: aufgeraeumt wird nur beim naechsten Ausfall, nicht bei jedem Lauf; ein Fehler beim Auflisten des Temp-Ordners verdeckt den echten Ausfallgrund. (gelesen)
Fix: Aufruf an den Anfang von `pruefen()`, Auflisten mit absichern, Test mit Erfolgslauf
Decision: FIXED (Aufruf am Anfang jedes Laufs, Test mit Erfolgslauf)

### F7 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/SKILL.md:210 · skills/dtb-plan-review/SKILL.md:232 — die Pruefung auf `'` in Pfaden steht nach dem Kontrollpunkt; der Mensch gibt womoeglich etwas frei, das nie startet.
Fix: in beiden Skills vor die Einstufung ziehen
Decision: FIXED (beide Skills)

### F8 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/CLAUDE.md:359 (Z13), :459 (F29) — kennen die Skip-Gruppe nicht; F29 strebt „Liste ohne Frage angewendet" an und wuerde fremde Befunde wieder automatisch uebernehmen.
Fix: in beiden Zeilen „fremde Zweit-Pruefer-Findings vorbelegt auf Skip, nie ohne Frage"
Decision: FIXED (Z13 und F29)

### F9 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:152 — Kurzgruende und Befundtexte werden nicht auf Schluessel-Muster geschwaerzt; eine Anbieter-Meldung mit Schluessel landete in `review.md`.
Fix: `INHALT_MUSTER` in `schwaerzen()` durch `[geheim]` ersetzen
Decision: FIXED (Test test_geheimnis_in_meldung_geschwaerzt)

### F10 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/SKILL.md:182, :399 · skills/dtb-plan-review/SKILL.md:366 — die Ausfall-Definition kennt die neuen festen Kurzgruende nicht; der Kontrollpunkt verlangt bei mehreren Repos den Namen, der Text hat keinen Platz dafuer.
Fix: „oder ein in Schritt 3b/3a genannter fester Kurzgrund" ergaenzen; bei mehreren Repos `Repo {name}: ` voranstellen
Decision: FIXED (beide Skills)

## Unter dem Cap
### U1 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:371 — `ohne_codebloecke` beachtet Art und Laenge des Zauns nicht; ein Dreier-Zaun in einem Vierer-Zaun kuerzt den Phasentext still.
Fix: oeffnenden Zaun merken, nur mit gleichem Zeichen und mindestens gleicher Laenge schliessen
Decision: FIXED (Fall in test_plan_schritte_verliert_keine_phase)

### U2 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:152 — der Benutzerordner wird ohne Wortgrenze ersetzt: mit `HOME=/root` wird `src/root/a.py` zu `src~/a.py`. (nachgestellt)
Fix: nur ersetzen, wenn davor und dahinter kein Namenszeichen steht
Decision: FIXED (nur bei einteiligem Ordner wie /root noetig, Test test_kurzer_benutzerordner_nur_als_ganzer_pfad)

### U3 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:146 — der Geheimnis-Stopp nennt nicht, wo der Treffer liegt (Plan, Spec, Lektionen oder Diff).
Fix: Abschnittsnamen in den Kurzgrund aufnehmen, nie den Wert
Decision: FIXED (Abschnitt im Kurzgrund)

### U4 — Plan Adherence — [S:Niedrig × I:Niedrig]
dtb-project/project-workflows/features/review-fremde-modellfamilie/spec.md — nennt die Freigabe weiter „je Projekt", gueltig ist „je Repo".
Fix: an den betroffenen Stellen nachziehen
Decision: FIXED (4 Stellen in spec.md)

## Info
2 Workflow-Artefakte im Diff (plan.md, review.md), bekannt — nicht bewertet
