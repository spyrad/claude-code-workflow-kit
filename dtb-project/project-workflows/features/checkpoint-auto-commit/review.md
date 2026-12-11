# Review-Snapshot: checkpoint-auto-commit
Scope: git-pruefung.py, workflow-checkpoint/commit-and-push/kit-sync/project-init SKILL.md, skills/CLAUDE.md, CLAUDE.md, workflow.config.yaml, Probe-Skripte (16 Dateien aus 7 Commits) · Geprueft bis: `4ad1fa3` · Datum: 2026-12-11
Gesamt-Verdikt: REJECTED

Vorgaenger-Snapshot (2026-12-10, Stand `9de5a73`): REJECTED, F1–F10 FIXED in `4ad1fa3` — Stichprobe dieses Laufs: alle zehn Fixes im Code, F3/F4/F7 mit Restformen (unten F3, F6, F9).

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | WARNING |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:344-349 + skills/dtb-commit-and-push/SKILL.md:141-143 — `commit_check` bricht bei Red-Flag (Code 10) ab, bevor die Inhaltspruefung laeuft; Schritt 3.2 prueft danach nur die uebrigen Pfade „ohne die bestaetigten". Eine bestaetigte `.env*`/`credentials.*`-Datei wird nie auf Schluesselmuster geprueft — der Mensch bestaetigt den Namen, nicht den Inhalt (im Hauptkontext nachgelesen).
Fix: In `commit_check` immer beide Pruefungen fahren; Inhaltstreffer → Code 13 (Vorrang), sonst Code 10; Details beider auf stderr. Schritt 3.2 in commit-and-push entsprechend: der erneute Lauf schliesst bestaetigte Pfade nur von der Red-Flag-Pruefung aus, nicht von der Inhaltspruefung.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-commit-and-push/git-pruefung.py:293, :305 (Docstring :284) — Inhalt wird als UTF-8 dekodiert und gegen ASCII-Muster geprueft; UTF-16-Dateien (Standard von `>`/`Out-File` in Windows PowerShell 5.1) tragen NUL zwischen den Zeichen, kein Muster trifft. Der Docstring „Binaerinhalt wird mitgeprueft" verspricht mehr.
Fix: In beiden Pfaden vor dem Musterabgleich `text = text.replace("\x00", "")`; Probe-Fall mit UTF-16LE-Datei ergaenzen.
Decision: FIXED

### F3 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-commit-and-push/SKILL.md:216 — Bei Code 20 (kein Upstream) zeigt der Skill ein rohes `git push -u origin <branch>`; nach `ja` laeuft der Push am Programm vorbei (ohne Pruefung 24/25, ohne expliziten Refspec). Restform von F4 des Vorgaengers; die Nachbarzeilen sagen „nie ein `git push` am Programm vorbei".
Fix: `--bestaetigt 20` im Programm (pusht nach allen uebrigen Pruefungen `-u … HEAD:refs/heads/{branch}`), Tabellenzeile ruft wie bei 21/25 erneut `push` auf; Probe-Fall ergaenzen.
Decision: FIXED

### F4 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:920-927, git-pruefung.py:529 — Mit `auto_push` pusht Schritt 5b jeden Root, auch ohne Checkpoint-Commit in diesem Lauf, und nimmt alle lokal vorausliegenden Commits mit; die Zeile `✔ Push {sha} → {ziel}` nennt nur HEAD. spec.md:22/79 verlangen „Hash, Bereich und Ziel".
Fix: Kurzgrund bei Code 0 auf `{alt}..{neu} ({n} Commits) → {remote}/{branch}` erweitern (`n` liegt in :498 schon vor), Berichtszeile in Schritt 5b uebernimmt ihn.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:628-630 (Schritt 1 Punkt 3) — „ausserhalb der festen Menge" vergleicht Git-Root-relative Statuspfade mit der Projekt-Root-relativen festen Menge; `{praefix}` greift erst in 5b Punkt 4. Im Meta-/Poly-Repo gelten alle eigenen Dateien als fremd → Mitnehmen-Frage mit fremder Message, `docs(session)`-Commit leer.
Fix: Punkt 3 auf „ausserhalb von `{praefix}{feste Menge}`" aendern, wie in 5b Punkt 4.
Decision: FIXED

### F6 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-workflow-checkpoint/SKILL.md:628-629 gegen :896 gegen git-pruefung.py:226 — dieselbe Pfadliste wird dreifach verschieden erhoben (`-z` im Programm, `-c core.quotepath=off --porcelain=v1` in Schritt 1, nacktes `--porcelain` in 5b Punkt 4). `quotepath=off` hebt nur das Quoting von Bytes > 0x80 auf; `"`, `\`, Steuerzeichen bleiben C-gequotet — der Satz „Pfade unescaped … wie im Pruefprogramm" stimmt nicht (Restform F7 des Vorgaengers; Drift- und Craft-Pruefung unabhaengig).
Fix: Punkt 3 und 5b Punkt 4 auf denselben Befehl `git -c core.quotepath=off status --porcelain=v1 --untracked-files=all` setzen und ergaenzen: Pfad in `"…"` → C-Quoting aufloesen, bevor er an `--pfad`/`commit --` geht.
Decision: FIXED

### F7 — Plan Adherence — [S:Niedrig × I:Mittel]
features/checkpoint-auto-commit/plan.md Schritte 1.1, 1.3, 2.3, 3.1 — Umsetzung weicht begruendet vom Plantext ab, der Plan ist nicht nachgezogen: Code 30 vor 25 und Sichtbarkeit (F10), Push mit Refspec `HEAD:refs/heads/{ziel}`, lokaler Pfad als Ziel = keine Veroeffentlichung, Code 26 „Push-Ziel nicht ermittelbar", Commits per `-m` statt `-F {msgdatei}` (Nachtrag 2026-12-09); Schalter `--ohne-sichtbarkeit` und `--bestaetigt 21|25` ohne Plan-Grundlage (EXTRA, fachlich noetig).
Fix: Abschnitt „Abweichungen von der Planung" in plan.md unter `## Umsetzung` mit diesen sechs Punkten je mit Herkunft (`be177c0`, `3e3993b`, F4, F10, Nachtrag 2026-12-09).
Decision: FIXED

### F8 — Pattern Consistency — [S:Niedrig × I:Mittel]
features/checkpoint-auto-commit/probe_projekt.py:4 gegen :208-216 — seit F2 (installierte Kopie zuerst) und dem kit-sync in 4.5 testet jeder neue Probelauf still die installierte Kopie statt der Repo-Fassung; der Docstring verspricht „nie die installierte Kopie", die Warnung kommt nur bei `--ohne-programm` (L166).
Fix: WARNUNG bei jeder vorhandenen installierten Kopie ausgeben, nicht nur bei `--ohne-programm`.
Decision: FIXED

### F9 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:415-423 (`umleitung`) — ein selbst gesetzter Kurzalias (`url."git@github.com:".insteadOf gh:`) ergibt die Kennung `("gh", …)` statt `("github.com", …)` → commit-and-push stoppt dort bei jedem Push mit Code 24 (Restform F3 des Vorgaengers; Verbreitung solcher Aliase ist Vermutung).
Fix: Mit `--ohne-sichtbarkeit` nur bei mehreren Push-URLs stoppen; die tatsaechliche Push-Kennung in die `CODE 0`-Zeile schreiben, damit der Mensch das Ziel sieht.
Decision: FIXED (anders: --bestaetigt 24 statt Stopp entfernen — der Umleitungs-Stopp stammt aus dem Sicherheits-Review p3; Ziel steht im Stopp, F55 in skills/CLAUDE.md; Sicherheitspruefung 2026-12-11: Bestaetigung per --bestaetigt-ziel an das gezeigte Ziel gebunden, Zugangsdaten nie auf stderr)

### F10 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-workflow-checkpoint/SKILL.md:909-910 — „die Zeichen `"`, `` ` ``, `$` und `\` entfernen (ein `"` wird zu `'`)" widerspricht sich: entfernen oder ersetzen? (Cap-Punkt des Vorgaengers, bestaetigt)
Fix: „`"` durch `'` ersetzen; `` ` ``, `$` und `\` entfernen".
Decision: FIXED

5 weitere Findings unterhalb des Caps (erneut ausfuehren nach Behebung): vorab geaenderte Dateien der festen Menge nicht in der `✔ Commit`-Zeile (Cap-Punkt des Vorgaengers, bestaetigt) · untracked eingebettetes Repo endet als Code 13 mit falschem Grund, untracked Symlink wird ueber sein Ziel gelesen · Code-24-Stopp in commit-and-push ohne F-Zeile in `skills/CLAUDE.md` (Autoren-Pflicht, F55) · Belege 4.2–4.4 stammen vom Stand `033a7be`, die F2/F7-Aenderungen in Schritt 1/5b sind nicht erneut durchgespielt · `rev-list`-Fehler wird als „nichts zu pushen" (Code 30) gelesen.
