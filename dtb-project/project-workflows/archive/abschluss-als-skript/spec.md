# Feature: Abschluss als Skript

**Erstellt:** 2026-12-28
**Ziel:** Nach dem Ja zur Diff-Abnahme läuft der Abschluss eines Arbeitsplatzes bis zum Abbau über ein Programm statt über Handbefehle.
**Prioritaet:** Hoch (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Der Abschluss nach der Abnahme ist jedes Mal dieselbe Folge, heute fährt der Mensch sie Befehl für
Befehl und verteilt über mehrere Sessions (Auszählung in Inbox #238: 18 Minuten bis 3 Stunden 30 je
Feature). Künftig fährt ein Programm den Teil bis zum Abbau des Arbeitsplatzes in zwei Läufen und
hält nur bei einem echten Fehler an. Die Tore des Menschen bleiben die Spec-Freigabe und die Abnahme.
Das Feature ist der letzte offene Teil von Etappe 2 des Kit-Umbaus (#259).

---

## Scope / Abgrenzung

### Enthalten
- Ein Programm fährt nach dem Ja zur Diff-Abnahme den Abschluss aus `dtb:worker` in zwei Läufen, ohne Handbefehle
- Lauf 1: Notiz-Prüfung, Übernahme (`pr` bzw. `git merge --no-ff`), Klasse-A-Check; hält dann an und nennt den nächsten Befehl (`/dtb:kit-sync sync` bei Klasse-A-Dateien, `/dtb:workflow-checkpoint`)
- Lauf 2 nach dem Checkpoint: Tab schließen, Worktree entfernen, Zweig löschen — vom Ja zur Abnahme gedeckt, die Tab-Frage entfällt; die Checkpoint-Bestätigung nennt den Abbau, das Modell fährt ihn ohne weitere Eingabe
- Halt nur bei echtem Fehler, mit einer Zeile `CODE {n} {kurzgrund}`; dazu zählen eine ungesendete Übergabe-Notiz (weiter nur mit Bestätigungsschalter) und ein Tab, der sich nicht schließen lässt
- Wiederholbar: ein zweiter Aufruf überspringt Erledigtes

### Nicht enthalten
- Archivieren (`/dtb:archive`) und der Commit danach — spätere Fassung
- Die Abnahme selbst und die Spec-Freigabe — bleiben Tore des Menschen
- Konflikte, rote Prüfungen oder abgelehnte Pushes selbst auflösen; nie `--force`, `git branch -D`, `gh pr merge --admin`
- `kit-sync`, Checkpoint und `commit-and-push` selbst ausführen
- Ein neuer Skill

### Geklärte Anforderungen

**Verhalten**
- Lauf 1 startet direkt nach dem Ja zur Diff-Abnahme in der Orchestrator-Session, Lauf 2 nach dem Checkpoint
- Das Ja zur Abnahme deckt Tab-Schließen und Abbau mit ab; die eigene Zeile `Tab von {slug} schliessen?` entfällt
- Die Bestätigung des Checkpoints nennt den Abbau als nächsten Schritt, das Modell fährt Lauf 2 danach ohne weitere Eingabe des Menschen
- Muster von `git-pruefung.py`: ein Aufruf aus dem Haupt-Checkout, auf stdout genau eine Zeile `CODE {n} {kurzgrund}`, Details auf stderr, der Skill übersetzt nur den Code
- Das Programm leitet den Stand aus Tatsachen ab (Zweig übernommen? Worktree noch da?), nicht aus einer eigenen Zustandsdatei
- Der Skill-Text in `dtb:worker` „Abschluss" startet das Programm, der Mensch tippt keinen neuen Befehl

**Randfälle**

| Fall | Verhalten |
|------|-----------|
| Stopp aus der Übernahme (Codes 40–48 von `pr`, Konflikt bei `git merge`) | Halt mit einer Zeile, nichts wird abgebaut; nach der Klärung derselbe Aufruf |
| Nichts zu übernehmen (Code 30) | Halt, kein Abbau ohne Nachsehen (wie heute) |
| Worktree hat offene Änderungen | Halt, nie `git worktree remove --force` |
| Zweig nicht vollständig übernommen (z. B. Commits nach der Abnahme) | Halt, nie `git branch -D` |
| Datei-Sperre unter Windows nach dem Schließen des Tabs | kurz warten, erneut versuchen, `git worktree prune`; scheitert es weiter, Halt mit Code, später derselbe Aufruf |
| Wiederholter Aufruf nach Teilerfolg | erledigte Glieder werden übersprungen (schon übernommen, Worktree weg, Zweig weg) |
| Kein Tab zu erwarten (Subagenten-Träger, oder `hc`/`herdr-app` fehlt) | Tab-Glied entfällt, Abbau läuft weiter |
| Lauf 2 vor dem Checkpoint aufgerufen | das Programm prüft das nicht; den Zeitpunkt sichert der Ablauf (der Checkpoint löst Lauf 2 aus) |
| Ungesendete Übergabe-Notiz (`UNGESENDET`, `NOTIZ-UNGEPRUEFT`, Ende-Block erzeugt, aber nicht eingetroffen) | Halt vor der Übernahme mit der bisherigen Warnzeile; weiter nur mit einem Bestätigungsschalter nach dem Ja des Menschen |
| Tab lässt sich nicht schließen (kein von dieser Session gestartetes Terminal, oder Schließen scheitert) | Halt vor dem Entfernen des Worktrees; der Mensch schließt den Tab von Hand, danach derselbe Aufruf |

**Einschränkungen**
- Python ab 3.7, nur Standardbibliothek, lauffähig unter Git Bash (Windows) und Linux/WSL, wie `git-pruefung.py`
- Klasse-A-Artefakt unter `skills/dtb-*/*.py`, damit `kit-sync` es ohne Registrierung verteilt
- Ein Aufruf bleibt unter der Bash-Zeitgrenze von 600 s (`pr` wartet allein bis zu 300 s)
- Tab-Schließen nur für Terminals, die diese Session gestartet hat (Filter auf `parent`, Regel aus Befund #261)
- Selbsttest in `scripts/tests/` mit Attrappen (`gh`, dazu `hc`/`herdr-app`), läuft im CI-Job `lint` mit
- Root-`CLAUDE.md` bleibt unter 15 360 B (heute 26 B Luft): Ein neuer Programmname dort braucht eine Kürzung an anderer Stelle
- Ausbau-Stopp bis Ende Etappe 2: klein halten, kein neuer Skill
- Die Verbote gelten weiter: nie `--force`, `--no-verify`, `gh pr merge --admin`, keine Änderung am Ruleset; `master` nur per Pull Request mit grünem `lint`
- Beide Wege bleiben möglich, `pull_request: true` (über `pr`) und `false` (`git merge --no-ff`), damit es auch in Zielprojekten läuft
- Der Worktree bleibt bis nach dem Checkpoint stehen (Entscheid 2026-08-16), gesichert durch die zwei Läufe
- Pflege-Pflicht in `skills/CLAUDE.md`: Zeile F31 nachziehen, Autonomie-Regel um den Teil nach der Abnahme erweitern, der Bestätigungsschalter für die Notiz bekommt eine eigene F-Zeile
- Nachweis-Rahmen: Dieses Feature selbst soll mit höchstens zwei planmäßigen Rückfragen durchlaufen

**Integrationspunkte**
- Geändert: `dtb:worker` „Abschluss" ruft das Programm auf, statt die Punkte 1, 2 und 4 einzeln zu fahren
- Geändert: `dtb:workflow-checkpoint`, die Bestätigung nennt den Abbau, wenn ein übernommener Arbeitsplatz noch steht
- Geändert: `dtb:pane-start`, Verweistext in „Rueckweg und Abschluss"
- Geändert: `skills/CLAUDE.md` (Zeile F31, Autonomie-Regel, neue F-Zeile) und Root-`CLAUDE.md` (Programmname im Absatz zu den Laufzeit-Abhängigkeiten)
- Genutzt, unverändert: `git-pruefung.py pr` für die Übernahme, die Codes werden durchgereicht
- Genutzt, unverändert: `dtb:kit-sync`, `dtb:commit-and-push`, `dtb:archive`, nur als genannter nächster Befehl
- Unverändert: `dtb:implement` Sammel-Gate bleibt die Abnahme im Tab; Auslöser des Abschlusses ist die Diff-Abnahme in der Orchestrator-Session
- Extern: `git`, `gh` (über `pr`), GitHub mit Ruleset und Auto-Merge; `hc` und `herdr-app` der Herdr-App für das Schließen des Tabs; Python 3

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Ein Arbeitsplatz wird abgebaut, in dem noch gearbeitet wird | Niedrig (Vorschlag) | Hoch (Vorschlag) | Abbau nur für einen vollständig übernommenen Zweig und einen Worktree ohne offene Änderungen, sonst Halt |
| Der falsche Tab wird geschlossen | Niedrig (Vorschlag) | Hoch (Vorschlag) | Nur Terminals, die diese Session gestartet hat; sonst Halt vor dem Entfernen des Worktrees |
| Eine ungesendete Übergabe-Notiz verschwindet mit dem Worktree | Niedrig (Vorschlag) | Mittel (Vorschlag) | Halt vor der Übernahme, weiter nur mit Bestätigungsschalter nach dem Ja des Menschen |
| Skill-Text und Programm nennen verschiedene Codes | Mittel (Vorschlag) | Mittel (Vorschlag) | Jeder Halt-Fall hat einen eigenen Code und einen Selbsttest; der Skill übersetzt nur den Code |
| Root-`CLAUDE.md` überschreitet die Grenze von Check 6 | Mittel (Vorschlag) | Niedrig (Vorschlag) | Kürzung an anderer Stelle im selben Zug, Größe als Erfolgskriterium |
| Datei-Sperre unter Windows lässt den Abbau halb fertig zurück | Mittel (Vorschlag) | Niedrig (Vorschlag) | Warten und Wiederholen, danach Halt mit Code; ein zweiter Aufruf überspringt Erledigtes |

---

## Dependencies

### Erforderlich vor Start
- [x] Discovery freigegeben (2026-12-28)
- [x] `git-pruefung.py pr` vorhanden (#264, seit 2026-12-24)
- [x] Die übrigen Teile von Etappe 2 sind übernommen (#180, #242, #243, #244)

### Abhängigkeiten zu anderen Changes
- Keine: außer diesem Ordner gibt es keinen aktiven Change-Ordner
- Abgrenzung laut Idee (INBOX, nicht begonnen): #98 (Autopilot an den Frage-Stellen), #182 (autonome Kette bis vor den Merge, diese Arbeit deckt den Teil nach der Abnahme ab)

### Referenz-Dokumente
- `features/abschluss-als-skript/discovery.md` - Anforderungen und Entscheidungen
- `INBOX.md` #238 - Auszählung und Vorschlag
- `archive/kit-nur-per-pull-request/` - Entstehung und Proben des Unterbefehls `pr`
- `archive/frage-stellen-inventur/inventur.md` - Herkunft der Zeilen F31, F32 und F41
- `../../mega.dev/lessons/kit-landkarte.md` - Kit-Umbau in Etappen (außerhalb des Repos)

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Nach dem Ja zur Diff-Abnahme tippt der Mensch bis zum Abbau nur noch die genannten Skill-Befehle, keinen `git`-, `gh`- oder `hc`-Befehl
- [ ] Probelauf an einem Wegwerf-Change: Lauf 1 und Lauf 2 enden mit Code 0, danach zeigen `git worktree list` und `git branch` den Arbeitsplatz nicht mehr
- [ ] Jeder Halt-Fall hat einen eigenen Code und einen Selbsttest
- [ ] Ein zweiter Aufruf nach Teilerfolg endet ohne doppelte Wirkung
- [ ] Selbsttest und `lint-skills.py` sind grün, Root-`CLAUDE.md` liegt unter 15 360 B
- [ ] Zeile F31 und Autonomie-Regel in `skills/CLAUDE.md` sind nachgezogen

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** `/dtb:feature-plan`
