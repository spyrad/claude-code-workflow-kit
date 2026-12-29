# Discovery: Abschluss als Skript
<!-- resume: done -->

**Erstellt:** 2026-12-28
**Idee-Referenz:** Inbox #238 — "Abschluss nach der Abnahme als ein Skript statt zehn Befehle"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2026-12-28

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| skills/dtb-worker/SKILL.md | „Abschluss (nach menschlicher Diff-Abnahme)", Z. 561–690: heutige Folge aus Notiz-Prüfung, Übernahme, Klasse-A-Check, Checkpoint-Hinweis, Tab schließen, `git worktree remove`, `git branch -d` — wird auf den Programmaufruf umgestellt |
| skills/dtb-commit-and-push/git-pruefung.py | Unterbefehl `pr` (Hochladen, Pull Request, Vormerken, Warten, Nachziehen) mit Exit-Code-Modell — Vorbild oder Heimat des Abschluss-Programms |
| skills/dtb-pane-start/SKILL.md | „Rueckweg und Abschluss" (Z. 386–404) nutzt den Worker-Abschluss per Referenz — Verweistext nachziehen |
| skills/dtb-kit-sync/SKILL.md | Modus `sync` (Z. 392 ff.): Nachlauf nach der Übernahme (F32) — unverändert, das Programm nennt nur den Befehl |
| skills/dtb-workflow-checkpoint/SKILL.md | Empfangsseite des Hand-off-Blocks, Auto-Commit Schritt 5b — die Bestätigung nennt künftig den Abbau als nächsten Schritt |
| skills/dtb-archive/SKILL.md | Schritt 3 „Alles archivieren?" (F41), 4a–4e — nicht Teil der ersten Fassung |
| skills/dtb-commit-and-push/SKILL.md | Schritt 6 und Kopplungs-Hinweis zum Worker-Abschluss (Programm, Codes) |
| skills/dtb-implement/SKILL.md | Schritt 6 Sammel-Gate: bleibt die Abnahme im Tab, unverändert |
| skills/CLAUDE.md | Zeilen F31, F32, F41, Autonomie-Regel, Klasse-A-Muster `skills/dtb-*/*.py` |
| scripts/tests/test_git_pruefung.py | Testmuster für ein neues Programm |
| scripts/tests/fake_gh.py | `gh`-Attrappe der Tests |
| scripts/tests/test_tab_suche.py | Test der Tab-Suche aus dem Abschluss-Block (Worker Punkt 4) |
| CLAUDE.md | Absatz zu Laufzeit-Abhängigkeiten nennt jedes `.py`-Programm; nur 26 B unter der Grenze von Check 6 |

---

## Anforderungen

### Scope
**Enthalten:**
- Ein Programm fährt nach dem Ja zur Diff-Abnahme den Abschluss aus `dtb:worker` in zwei Läufen, ohne Handbefehle
- Lauf 1: Notiz-Prüfung, Übernahme (`pr` bzw. `git merge --no-ff`), Klasse-A-Check; hält dann an und nennt den nächsten Befehl (`/dtb:kit-sync sync` bei Klasse-A-Dateien, `/dtb:workflow-checkpoint`)
- Lauf 2 nach dem Checkpoint: Tab schließen, Worktree entfernen, Zweig löschen — vom Ja zur Abnahme gedeckt, die Tab-Frage entfällt; die Checkpoint-Bestätigung nennt den Abbau, das Modell fährt ihn ohne weitere Eingabe
- Halt nur bei echtem Fehler, mit einer Zeile `CODE {n} {kurzgrund}`; dazu zählen eine ungesendete Übergabe-Notiz (weiter nur mit Bestätigungsschalter) und ein Tab, der sich nicht schließen lässt
- Wiederholbar: ein zweiter Aufruf überspringt Erledigtes

**Nicht enthalten:**
- Archivieren (`/dtb:archive`) und der Commit danach — spätere Fassung
- Die Abnahme selbst und die Spec-Freigabe — bleiben Tore des Menschen
- Konflikte, rote Prüfungen oder abgelehnte Pushes selbst auflösen; nie `--force`, `git branch -D`, `gh pr merge --admin`
- `kit-sync`, Checkpoint und `commit-and-push` selbst ausführen
- Ein neuer Skill

### Gewünschtes Verhalten
- Zwei Läufe. Lauf 1 direkt nach dem Ja zur Diff-Abnahme: Notiz-Prüfung, Übernahme, Klasse-A-Check, dann Halt mit der Zeile, die den nächsten Befehl nennt (`/dtb:kit-sync sync` nur bei Klasse-A-Dateien, danach `/dtb:workflow-checkpoint`). Lauf 2 nach dem Checkpoint: Tab schließen, Worktree entfernen, Zweig löschen
- Das Ja zur Abnahme deckt Tab-Schließen und Abbau mit ab — die eigene Zeile `Tab von {slug} schliessen?` entfällt
- Die Bestätigung des Checkpoints nennt den Abbau als nächsten Schritt, das Modell fährt Lauf 2 danach ohne weitere Eingabe des Menschen
- Muster von `git-pruefung.py`: ein Bash-Aufruf aus dem Haupt-Checkout, auf stdout genau eine Zeile `CODE {n} {kurzgrund}`, Details auf stderr, der Skill übersetzt nur den Code
- Das Programm leitet den Stand aus Tatsachen ab (Zweig übernommen? Worktree noch da?), nicht aus einer eigenen Zustandsdatei
- Aufruf über den Skill-Text in `dtb:worker` „Abschluss": das Modell startet das Programm, der Mensch tippt keinen neuen Befehl

### Randfälle
- Stopp aus der Übernahme (Codes 40–48 von `pr`, Konflikt bei `git merge`) → Halt mit einer Zeile, nichts wird abgebaut; nach der Klärung derselbe Aufruf
- Nichts zu übernehmen (Code 30) → Halt, kein Abbau ohne Nachsehen (wie heute)
- Worktree hat offene Änderungen → Halt, nie `git worktree remove --force`
- Zweig nicht vollständig übernommen (z. B. Commits nach der Abnahme) → Halt, nie `git branch -D`
- Datei-Sperre unter Windows nach dem Schließen des Tabs → kurz warten, erneut versuchen, `git worktree prune`; scheitert es weiter, Halt mit Code, später derselbe Aufruf
- Wiederholter Aufruf nach Teilerfolg → erledigte Glieder werden übersprungen (schon übernommen, Worktree weg, Zweig weg)
- Kein Tab zu erwarten (Subagenten-Träger, oder `hc`/`herdr-app` fehlt) → Tab-Glied entfällt, Abbau läuft weiter
- Lauf 2 vor dem Checkpoint aufgerufen → das Programm prüft das nicht; den Zeitpunkt sichert der Ablauf (der Checkpoint löst Lauf 2 aus)
- Ungesendete Übergabe-Notiz (`UNGESENDET`, `NOTIZ-UNGEPRUEFT`, Ende-Block erzeugt, aber nicht eingetroffen) → Halt vor der Übernahme mit der bisherigen Warnzeile; weiter nur mit einem Bestätigungsschalter nach dem Ja des Menschen
- Tab lässt sich nicht schließen (kein von dieser Session gestartetes Terminal, oder Schließen scheitert) → Halt vor dem Entfernen des Worktrees; der Mensch schließt den Tab von Hand, danach derselbe Aufruf

### Einschränkungen
- Technisch: Python ab 3.7, nur Standardbibliothek, lauffähig unter Git Bash (Windows) und Linux/WSL, wie `git-pruefung.py`
- Technisch: Klasse-A-Artefakt unter `skills/dtb-*/*.py`, damit `kit-sync` es ohne Registrierung verteilt
- Technisch: ein Aufruf bleibt unter der Bash-Zeitgrenze von 600 s (`pr` wartet allein bis zu 300 s)
- Technisch: Tab-Schließen nur für Terminals, die diese Session gestartet hat (Filter auf `parent`, Regel aus Befund #261)
- Technisch: Selbsttest in `scripts/tests/` mit Attrappen (`gh`, dazu `hc`/`herdr-app`), läuft im CI-Job `lint` mit
- Technisch: Root-`CLAUDE.md` bleibt unter 15 360 B (heute 26 B Luft) — ein neuer Programmname dort braucht eine Kürzung an anderer Stelle
- Technisch: Ausbau-Stopp bis Ende Etappe 2 — klein halten, kein neuer Skill
- Fachlich: Verbote gelten weiter — nie `--force`, `--no-verify`, `gh pr merge --admin`, keine Änderung am Ruleset; `master` nur per Pull Request mit grünem `lint`
- Fachlich: beide Wege bleiben möglich — `pull_request: true` (über `pr`) und `false` (`git merge --no-ff`), damit es auch in Zielprojekten läuft
- Fachlich: der Worktree bleibt bis nach dem Checkpoint stehen (Entscheid 2026-08-16), gesichert durch die zwei Läufe
- Fachlich: Pflege-Pflicht in `skills/CLAUDE.md` — Zeile F31 nachziehen, Autonomie-Regel um den Teil nach der Abnahme erweitern, der Bestätigungsschalter für die Notiz bekommt eine eigene F-Zeile
- Fachlich: Nachweis-Rahmen — dieses Feature selbst soll mit höchstens zwei planmäßigen Rückfragen durchlaufen

### Integrationspunkte
- Geändert: `dtb:worker` „Abschluss" ruft das Programm auf, statt die Punkte 1, 2 und 4 einzeln zu fahren; die Zeile `Tab von {slug} schliessen?` entfällt
- Geändert: `dtb:workflow-checkpoint` — die Bestätigung nennt den Abbau als nächsten Schritt, wenn ein übernommener Arbeitsplatz noch steht
- Geändert: `dtb:pane-start` — Verweistext in „Rueckweg und Abschluss"
- Geändert: `skills/CLAUDE.md` (Zeile F31, Autonomie-Regel, neue F-Zeile für den Bestätigungsschalter) und Root-`CLAUDE.md` (Programmname im Absatz zu den Laufzeit-Abhängigkeiten)
- Genutzt, unverändert: `git-pruefung.py pr` für die Übernahme (Aufruf durch das neue Programm, Codes werden durchgereicht)
- Genutzt, unverändert: `dtb:kit-sync`, `dtb:commit-and-push`, `dtb:archive` — nur als genannter nächster Befehl
- Unverändert: `dtb:implement` Sammel-Gate bleibt die Abnahme im Tab; Auslöser des Abschlusses ist die Diff-Abnahme in der Orchestrator-Session
- Extern: `git`, `gh` (über `pr`), GitHub mit Ruleset und Auto-Merge; `hc` und `herdr-app` der Herdr-App für das Schließen des Tabs; Python 3

### Erfolgskriterien
- Nach dem Ja zur Diff-Abnahme tippt der Mensch bis zum Abbau nur noch die genannten Skill-Befehle, keinen `git`-, `gh`- oder `hc`-Befehl
- Probelauf an einem Wegwerf-Change: Lauf 1 und Lauf 2 enden mit Code 0, danach zeigen `git worktree list` und `git branch` den Arbeitsplatz nicht mehr
- Jeder Halt-Fall hat einen eigenen Code und einen Selbsttest
- Ein zweiter Aufruf nach Teilerfolg endet ohne doppelte Wirkung
- Selbsttest und `lint-skills.py` sind grün, Root-`CLAUDE.md` liegt unter 15 360 B
- Zeile F31 und Autonomie-Regel in `skills/CLAUDE.md` sind nachgezogen

---

## Abhängigkeiten

- Keine: außer diesem Ordner gibt es keinen aktiven Change-Ordner
- Abgrenzung laut Idee (INBOX, nicht begonnen): #98 (Autopilot an den Frage-Stellen), #182 (autonome Kette bis vor den Merge — diese Arbeit deckt den Teil nach der Abnahme ab)

---

## Offene Punkte

- — keine —

---

**Erstellt mit:** `/dtb:feature-discover`
