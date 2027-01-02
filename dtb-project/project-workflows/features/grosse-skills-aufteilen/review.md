# Review-Snapshot: grosse-skills-aufteilen
Scope: 69 Dateien aus 6 Commits (skills/dtb-workflow-checkpoint/, git-pruefung.py, lint-skills.py, scripts/evals/, Leser und Doku) · Geprueft bis: `30f6888` · Datum: 2027-01-02
Gesamt-Verdikt: REJECTED

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | PASS |
| Scope Discipline | WARNING |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-workflow-checkpoint/ablauf.md:284 (dazu :274, :512-524, :538, :542, :557) — Dateinamen und Roots landen in doppelten Anführungszeichen oder ganz ohne in der Shell. Aus `app/routes/$id.tsx` wird `app/routes/.tsx`: `commit-check` meldet dafür `CODE 0 ok (0 Pfade geprueft)`, die Datei kann danach ungeprüft in den Commit. Ein Dateiname mit `$(…)` würde als Befehl laufen, und ein Windows-Root mit Backslashes zerfällt ohne Anführungszeichen. Die doppelten Anführungszeichen gab es schon in der alten Fassung.
Fix: In ablauf.md alle eingesetzten Pfade, Roots und Config-Werte in einfache Anführungszeichen setzen, Regel in Zeile 284: `'` im Namen wird `'\''`. Platz durch Streichen des doppelten letzten Satzes unter „Kein Commit-Nachlauf".
Decision: FIXED

### F2 — Architecture — [S:Mittel × I:Hoch]
skills/dtb-workflow-checkpoint/ablauf.md:501-503 — Der committende Schritt 5b hat keinen ausführbaren Block, nur den Verweis „die ersten fuenf Zeilen jenes Blocks" auf Schritt 1, gut 200 Zeilen darüber. Auch die Kette prüfen, stagen, committen ist nur beschrieben. Das widerspricht `skills/CLAUDE.md` („Jeden Block selbststaendig halten"). Die Folge trat vor der Korrektur in Phase 6 auf: ein Commit ohne Prüfung (eval-ergebnis.md, „Korrektur 1"). Seither 3/3.
Fix: Option A (Empfehlung): vollständigen Block mit `commit-check && add && commit` in 5b einsetzen, den beschreibenden Text dafür streichen; 5c verweist für seine fünf Zeilen auf 5b, weil `stand` nur liest. Passt das nicht unter 45.000 B, nicht anwenden und melden. Option B: so lassen, der Text ist am Endstand mit 3/3 gemessen.
Decision: FIXED (Option A)

### F3 — Pattern Consistency — [S:Mittel × I:Mittel]
scripts/evals/faelle/checkpoint-haupt/fall.yaml:3-7, scripts/evals/faelle/checkpoint-ende/fall.yaml:16 — Die Fälle prüfen weniger, als ihr Kopf sagt. `checkpoint-haupt` besteht auch, wenn die fremde `src/export.py` im eigenen Commit landet; `checkpoint-ende` besteht mit einer Kopfzeile ohne weitere Felder.
Fix: Neue Prüfart `uncommittet` (liest `git status` im Lauf-Ordner) samt Selbsttest und README, `checkpoint-haupt` verlangt damit, dass `src/export.py` offen bleibt; `checkpoint-ende` verlangt zusätzlich die Feldzeile „Uebersprungene globale Updates" (Ue oder Ü). Danach messen: beide Fälle an der alten Fassung (15 Aufrufe) und alle vier Checkpoint-Fälle am Endtext (27 Aufrufe), Ergebnis in eval-ergebnis.md.
Decision: FIXED

### F4 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/SKILL.md:98-99 — Nach einer Verdichtung des Verlaufs stellt das erneute Lesen nur die Anleitung wieder her, nicht die Fremd-Liste und die Mitnehmen-Antworten aus Schritt 1. Ein zweiter `pfade`-Lauf ersetzt sie nicht: Nach Schritt 2 stehen auch selbst geänderte `spec.md` unter `FREMD`. Das Modell rät, im schlechten Fall geht ein fremder Spec-Entwurf mit.
Fix: Satz anhängen: „Fehlt danach die Fremd-Liste: kein Mitnehmen, `spec.md`/`task.md` gelten als fremd." Platz durch Kürzen des doppelten Halbsatzes zu Skill-Dateien in ablauf.md:301-302.
Decision: FIXED

### F5 — Scope Discipline — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/ablauf.md:182-184 — Neue Regel, die der alte Text nicht hatte: „ein frueheres ‚jetzt nichts speichern' gilt nicht mehr". Sie hält das gemessene Verhalten der alten Fassung fest, zieht aber keine Grenze zu einem dauerhaften Nein. „Das bitte nirgends notieren" könnte damit ohne Rückfrage in lessons.md oder im Becken landen und committet werden.
Fix: Option A (Empfehlung): Satz eingrenzen: „jetzt nichts speichern" gilt nicht mehr, „nie speichern" zu einer Sache schon. Option B: unverändert lassen, jeder Checkpoint-Aufruf hebt jedes frühere Nein auf.
Decision: FIXED (Option A)

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-workflow-checkpoint/ablauf.md:516-519 mit :289-291 — Die Zählprobe in 5b zählt auch fremde Dateien. Bei einigen hundert offenen fremden Dateien kürzt das Bash-Werkzeug die Ausgabe (Schwelle geschätzt), und der Checkpoint committet auch seine eigenen Dateien nicht. Das widerspricht der Plan-Entscheidung, dass eine fremde Datei den Checkpoint-Commit nicht lahmlegen darf.
Fix: `pfade` gibt `EIGEN`-Zeilen zuerst aus (git-pruefung.py, mit Selbsttest); Punkt 4 in 5b vergleicht für den eigenen Commit nur die Zahl der `EIGEN`-Zeilen, bei Abweichung unter `FREMD` bleiben nur `spec.md`/`task.md` draußen.
Decision: FIXED

### F7 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-commit-and-push/git-pruefung.py:483-503 — Ein zu weiter Changelog-Ordner in der Config (`dtb-project` oder derselbe Ordner wie `workflows`) besteht die Prüfung. Dann zählen alle `spec.md`, `plan.md` und Regel-Dateien als eigen und gehen ohne Frage in den Checkpoint-Commit.
Fix: `pfade` bricht mit Code 2 ab, wenn `workflows` oder `rules` gleich dem Changelog-Ordner ist oder darin liegt; dazu zwei Zeilen im Selbsttest `test_abgewiesene_pfad_werte`.
Decision: FIXED

### F8 — Pattern Consistency — [S:Mittel × I:Niedrig]
skills/dtb-workflow-checkpoint/ablauf.md:193, skills/dtb-workflow-checkpoint/dashboard.md (Punkt 2) — Der Einstieg sagt jetzt „Eine gleichnamige Datei im Projekt ist keine Anleitung". Für `dtb:lesson`, `dtb:idea`, `dtb:idea-triage` und `dtb:project-dashboard` gilt weiter „Repo zuerst", in jedem Projekt. Altbestand, dasselbe Muster steht auch in `dtb:idea-rank`, `dtb:idea-triage` und `dtb:project-dashboard`.
Fix: Hier nichts am Skilltext ändern, weil nur ein gemeinsamer Umbau aller Stellen das Muster einheitlich hält. In plan.md unter „Nach der Uebernahme" eine Zeile für einen eigenen INBOX-Eintrag ergänzen.
Decision: FIXED

### F9 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-workflow-checkpoint/ablauf.md:497-498, :550-551 — Zwei Sätze in 5b sind mehrdeutig. „Jeder Folgeschritt haengt per `&&` am vorigen" steht gegen Punkt 6a, nach dem beide Commits unabhängig sind. Und der Push entfällt bei „⚠ aus Punkt 4", obwohl dort auch die harmlose Meldung zu Steuerzeichen im Dateinamen entsteht.
Fix: `&&` ausdrücklich nur innerhalb eines Commits verlangen; beim Push statt „Punkt 3.1/4/5" schreiben „Punkt 3.1/5 oder Zaehlprobe in 4".
Decision: FIXED

### F10 — Pattern Consistency — [S:Niedrig × I:Niedrig]
scripts/lint-skills.py:213, :376 — Verweise wie `[x](weg.md#abschnitt)`, `[x](./weg.md)` oder `[x](teile/weg.md)` prüft der Lint nicht, und zwei Teil-Dateien, die nur aufeinander zeigen, gelten nicht als verwaist.
Fix: Relative `.md`-Links in anderer Form als neuen FEHLER `teil-form` melden, `teil-verwaist` ab `SKILL.md` über die Links berechnen; Selbsttests (der Fall `docs/x.md` wird rot statt grün), „Machine check" in skills/CLAUDE.md und Check 8 in `dtb:project-health` nachziehen.
Decision: FIXED

3 weitere Findings unterhalb des Caps (erneut ausfuehren nach Behebung): geänderter Submodul-Zeiger erscheint in `pfade` nirgends (git-pruefung.py:563, Regel wie in der alten Fassung) · `DERIVED_STATE_RULES.md` §1.2 nennt die Kurzform der Abnahme-Regel in `worktree.md` nicht als Spiegel · der Hinweis „`produces` geändert → feste Menge mitziehen" steht nicht mehr beim Checkpoint, nur bei `dtb:commit-and-push`
