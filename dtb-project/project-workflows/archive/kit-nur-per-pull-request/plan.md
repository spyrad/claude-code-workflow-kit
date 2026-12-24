# Implementierungsplan: Kit nur per Pull Request

**Erstellt:** 2026-12-24
**Feature-Spec:** `features/kit-nur-per-pull-request/spec.md`
**Geschaetzte Dauer:** rund 75 Minuten Arbeitszeit von Claude, ohne Wartezeit auf Antworten
**Status:** Reviewed (manuell 2026-12-24: plan-review REVISE eingearbeitet; Zusatzanzeigen in Checkpoint und kit-sync bewusst weggelassen, siehe Restrisiken) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Prüfprogramm: Probe, Umbau, Unterbefehl `pr`, Tests | 40 min | Geplant |
| Phase 2 | Schalter und Skill-Texte | 15 min | Geplant |
| Phase 3 | Ausliefern, Schutz einschalten, belegen (Hauptsession) | 20 min | Geplant |

---

## Ist-Analyse

> Quelle: `discovery.md`, Pfade verifiziert am 2026-12-24, ergänzt durch das Plan-Review.

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `.github/workflows/lint-skills.yml` | Läuft bei `push` auf jeden Branch **und** bei `pull_request`, also zweimal `lint` je Commit (App `github-actions`, ID 15368). Der Push-Lauf prüft nur den Branch, der Pull-Request-Lauf den zusammengeführten Stand. Führt alle `scripts/tests` aus |
| `.github/workflows/notify-site.yml` | Läuft bei Push auf `master`, also auch bei jedem Merge. Keine Änderung nötig |
| `skills/dtb-commit-and-push/git-pruefung.py` | Unterbefehle `commit-check` und `push`; Codes 0, 2, 10–13, 20–26, 30. `push()` arbeitet fest auf `HEAD` und `@{u}`. `gh` nur aus absoluten PATH-Einträgen |
| `skills/dtb-commit-and-push/SKILL.md` | Schritt 6 pusht über das Programm und übersetzt jeden Code in einer Tabelle |
| `skills/dtb-workflow-checkpoint/SKILL.md` | Schritt 5b pusht nur bei `auto_push: true` |
| `skills/dtb-worker/SKILL.md` | „Abschluss“ Punkt 1 `git merge --ff-only`; Punkt 2 (Klasse-A-Check) nennt `skills/dtb-*/*.py` nicht; kein Auflösungsblock für das Programm |
| `skills/dtb-pane-start/SKILL.md` | Verweist für den Abschluss auf `dtb:worker` |
| `skills/dtb-kit-sync/SKILL.md` | Quelle ist der gepushte Stand von `master` |
| `skills/dtb-project-init/SKILL.md` | Config-Vorlage mit `auto_push` und `deploy_on_push` je Repo |
| `workflow.config.yaml` | Repo-Eintrag mit `auto_push: false`, `deploy_on_push: false` |
| `skills/CLAUDE.md` | Tabelle der Frage-Stellen (F31, F39 betroffen), Pflicht zu neuen Zeilen je neuer Frage-Stelle |
| `CLAUDE.md` | Beschreibt Checkpoint-Commit, Verteilmodell und Prüfung in CI |

**Ausgangsstand der Tests (2026-12-24, vor jeder Änderung):** Skill-Lint 0 Fehler; `test_git_sperren` und
`test_lint_skills` grün. `test_zweit_pruefer` ist auf diesem Rechner rot (1 von 70,
`test_alte_reste_werden_entfernt`): Im Temp-Ordner liegt ein fremder Ordner `_avg_`, vermutlich vom
Virenscanner. Die letzten Läufe auf GitHub sind grün. Kein Teil dieses Features.

---

## Phase 1: Prüfprogramm

### Ziel
`git-pruefung.py` führt den ganzen Weg über den Pull Request aus, auch in mehreren Anläufen, und meldet jedes
Ergebnis als `CODE`-Zeile.

### Schritte

#### Schritt 1.1: Probe mit echtem `gh`
- **Zweck:** Tests und Programm stützen sich auf belegte Antworten, nicht auf Annahmen
- **Dateien:** `features/kit-nur-per-pull-request/gh-probe.md` (neu)
- **Input:** `gh` am Kit-Repo, **nur lesend**, kein Wegwerf-Repo
- **Output:** Belegt sind Feldnamen und Zustandswerte von `gh pr list`/`gh pr view --json` (Zustand, Merge-Zustand, Prüfungen, Head-Commit, Fork-Kennung), an fremden öffentlichen Pull Requests abgelesen; die Antwort von `rules/branches/master`, `allow_auto_merge` und die Schalter von `gh pr merge`. Was sich so nicht belegen lässt, steht dort als „erst in Phase 3 belegbar“

#### Schritt 1.2: Prüfung `lint` eindeutig machen
- **Zweck:** Genau ein Lauf je Pull Request, und der prüft den zusammengeführten Stand
- **Dateien:** `.github/workflows/lint-skills.yml`
- **Input:** Befund „doppelter Lauf“
- **Output:** `push` nur noch für `master`, `pull_request` unverändert; Kommentar: Der Job-Name `lint` ist Pflicht-Prüfung und darf nicht umbenannt werden

#### Schritt 1.3: `push()` in Hilfsfunktionen zerlegen
- **Zweck:** `pr` braucht dieselben Prüfungen für einen ausdrücklich genannten Branch
- **Dateien:** `scripts/tests/test_git_pruefung.py` (neu), `skills/dtb-commit-and-push/git-pruefung.py`
- **Input:** Push-Fälle aus `archive/checkpoint-auto-commit/probe_git_pruefung.py`
- **Output:** Zuerst die alten Push-Fälle als Regressionstests übernommen und grün, erst dann der Umbau. Verhalten und Codes von `push` bleiben gleich

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

#### Schritt 1.4: Unterbefehl `pr`, Teil 1: bis zur Vormerkung
- **Zweck:** Hochladen und zur Übernahme vormerken
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py`
- **Input:** `pr --root {root} [--branch {branch}]`, dazu die Schalter von `push` für Stopps und Bestätigungen. Ein fehlender Tracking-Branch ist hier kein Stopp
- **Output:** Feste Kette, jeder Schritt nur nach Erfolg des vorigen:
  1. Vorprüfungen (Sonderzustände, Remote, umgeleitete Push-URL, Live-Deploy, Sichtbarkeit)
  2. Voraussetzungen: Ziel ist ein GitHub-Repo, Auto-Merge ist an, für den Standard-Branch gilt eine Pflicht-Prüfung. Sonst `44` mit Grund, denn ohne Pflicht-Prüfung käme die Änderung vermutlich ungeprüft hinein
  3. `fetch`. Ist der Branch schon in `origin/master` enthalten → weiter mit dem Nachziehen (1.5), nichts hochladen
  4. Beim Hochladen von `master`: `origin/master` zuerst lokal einarbeiten; Konflikt → Merge abbrechen, `41`
  5. Mit `--branch`: Enthält der Branch Commits aus lokalem `master`, die noch nicht auf GitHub sind → `47`, nichts hochladen („erst `/dtb:commit-and-push`“)
  6. Hochladen, nie mit Force: `master` auf `upload/master`, jeder andere Branch auf seinen Namen; abgelehnt → `22`
  7. Offenen Pull Request weiterverwenden, sonst anlegen. Es zählen nur solche aus dem eigenen Repo (kein Fork) mit Basis `master`. Titel ist die letzte Commit-Nachricht, die Beschreibung fest und neutral
  8. Auto-Merge als Merge-Commit vormerken, gebunden an den gepushten Commit (`--match-head-commit`), nie `--admin`. Ist der Pull Request inzwischen übernommen, gilt das als Erfolg

#### Schritt 1.5: Unterbefehl `pr`, Teil 2: warten, nachziehen, wiederholen
- **Zweck:** Der Weg trägt auch, wenn GitHub länger braucht als das Programm wartet
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py`
- **Input:** Vorgemerkter oder schon übernommener Pull Request
- **Output:** Bis zu 300 Sekunden warten und dabei Prüfungen und Merge-Zustand abfragen; Konflikt sofort als `41`, jede rote Prüfung zum **gepushten** Commit (volle Kennung) als `40`. Danach `fetch --prune` und lokales `master` nachziehen (Fast-Forward, sonst normaler Merge). Ist `master` im Root nicht ausgecheckt oder stören offene Änderungen → `45` mit Grund. Ein zweiter Aufruf nach `42` oder `45` holt das Nachziehen nach und endet mit `0`; `30` erst, wenn auch lokal nichts nachzuziehen und nichts übernommen ist

#### Schritt 1.6: Ergebnis-Codes
- **Zweck:** Kein Skill deutet selbst die Ausgabe von `git` oder `gh`
- **Dateien:** `skills/dtb-commit-and-push/git-pruefung.py` (Kopf-Dokumentation und Umsetzung)
- **Input:** Ausgänge aus 1.4 und 1.5
- **Output:** `0` übernommen und lokal nachgezogen · `40` Prüfung rot · `41` Konflikt · `42` wartet noch, bleibt vorgemerkt · `43` GitHub nicht erreichbar oder nicht angemeldet · `44` Voraussetzung fehlt · `45` übernommen, lokal nicht nachgezogen · `46` ohne Übernahme geschlossen · `47` Notizen noch nicht hochgeladen. `40` und `42` nennen auf stderr Nummer, Link und den Stopp-Befehl `gh pr merge {nr} --disable-auto`. Kopplungs-Hinweis im Kopf nennt drei Nutzer (`commit-and-push`, `workflow-checkpoint`, `worker`)

> **3x3-Block:** Nach Schritt 1.6 → Zusammenfassung + Feedback einholen

#### Schritt 1.7: Tests für `pr`
- **Zweck:** Beleg für jeden Ausgang, auch auf GitHub
- **Dateien:** `scripts/tests/test_git_pruefung.py`
- **Input:** `gh-probe.md`; die `gh`-Attrappe gibt nur dort belegte Antworten zurück und protokolliert jeden Aufruf
- **Output:**
  - **Aufbau:** GitHub-Adresse als `origin`, per `insteadOf` auf ein lokales Bare-Repo umgeleitet, bestätigt mit `--bestaetigt 24 --bestaetigt-ziel`. Keine Test-Hintertür im Programm, nie ein echtes Remote
  - **Isolation:** eigenes leeres `GH_CONFIG_DIR`, Token-Variablen entfernt, Vorab-Test „das Programm findet die Attrappe“, sonst Abbruch aller Fälle. „`gh` fehlt“ über einen eigenen PATH-Ordner, der nur `git` anbietet
  - **Fälle:** je Code mindestens einer; zweiter Aufruf nach `42` und nach `45`; Übernahme zwischen Hochladen und Vormerken; Konflikt bei `--branch`; offene Änderungen verhindern das Nachziehen; `upload/master` abgelehnt; alter roter Lauf bei neuem Commit; `--branch` ohne Tracking-Branch; Fork-Pull-Request gleichen Namens; offener Pull Request wird weiterverwendet; Commit-Kennungen bleiben gleich; Protokoll ohne `--admin` und ohne Force
  - Wartezeit im Test verkürzbar, Laufzeit der Datei unter einer Minute

### Deliverables
- [ ] `gh-probe.md`
- [ ] `lint-skills.yml` mit eindeutigem Lauf
- [ ] `git-pruefung.py` mit `pr` und dokumentierten Codes
- [ ] `scripts/tests/test_git_pruefung.py` (alte Push-Fälle und `pr`)

### Checkpoint-Kriterien

#### Automated
- [ ] Neue Tests grün — `cd scripts/tests && python -B -m unittest test_git_pruefung` → `OK`
- [ ] Übrige unabhängige Tests grün — `cd scripts/tests && python -B -m unittest test_git_sperren test_lint_skills` → `OK`
- [ ] Alle neuen Codes dokumentiert — `grep -cE "^  4[0-7]  " skills/dtb-commit-and-push/git-pruefung.py` → `8`
- [ ] Aufruffehler bleibt eine Zeile — `python -I skills/dtb-commit-and-push/git-pruefung.py pr --root /nicht/da` → genau eine Zeile `CODE 2 …`
- [ ] Prüfung eindeutig — `python -c "import yaml;d=yaml.safe_load(open('.github/workflows/lint-skills.yml',encoding='utf-8'));print(d[True]['push'])"` → `{'branches': ['master']}`

---

## Phase 2: Schalter und Skill-Texte

### Ziel
Repos mit Schalter gehen über den Pull Request, alle anderen verhalten sich wie vorher.

### Schritte

#### Schritt 2.1: Schalter `pull_request`
- **Zweck:** Pflicht je Repo, Standard aus
- **Dateien:** `workflow.config.yaml` (`pull_request: true`), `skills/dtb-project-init/SKILL.md` (Vorlage `false` und eine Regelzeile)
- **Input:** Muster `deploy_on_push`
- **Output:** Fehlender Schlüssel gilt als `false`

#### Schritt 2.2: `dtb:commit-and-push`
- **Zweck:** Der Weg zum Hochladen von Hand
- **Dateien:** `skills/dtb-commit-and-push/SKILL.md`
- **Input:** Codes aus 1.6
- **Output:**
  - Schritt 6 ruft `pr` nur auf, wenn der Schalter an ist **und** der Standard-Branch ausgecheckt ist. Auf jedem anderen Branch bleibt es beim bisherigen `push`, damit nicht abgenommene Arbeit nie zur Übernahme vorgemerkt wird
  - Zeitgrenze des Bash-Aufrufs fest 600 Sekunden
  - Code-Tabelle ergänzt. `40` trennt zwei Fälle: Inhalt falsch → Grund zeigen, Behebung anbieten, neuer Commit in denselben Pull Request; Infrastruktur gestört (z. B. `pip install`) → `gh run rerun --failed`. `41` Konflikt zeigen, der Mensch entscheidet. `42` und `45` „später erneut aufrufen“. `43`, `44`, `46`, `47` melden mit nächstem Schritt
  - Verbot: nie `gh pr merge --admin`, nie Schutz oder Regel ändern, nie ein Weg am Programm vorbei. Einzige Ausnahme ist der Notweg (unten), nur nach dem Ja des Menschen

#### Schritt 2.3: Abschluss in `dtb:worker`
- **Zweck:** Abgenommene Arbeit kommt über den Pull Request hinein, #146 ist behoben
- **Dateien:** `skills/dtb-worker/SKILL.md`, `skills/dtb-pane-start/SKILL.md`
- **Input:** Schalter aus der Config, Codes aus 1.6
- **Output:**
  - Punkt 1 mit Schalter: `pr --branch {branch} --ohne-sichtbarkeit` aus dem Haupt-Checkout; das Ja zur Abnahme ist die Zustimmung zum Hochladen. Auflösungsblock für Python und Programm, Zeitgrenze 600 Sekunden
  - Punkt 1 ohne Schalter: `git merge --no-ff --no-edit` statt `--ff-only`
  - Eigene Code-Tabelle: Bei `40` korrigiert der Tab, der die Änderung gebaut hat, als neuer Commit in seinem Worktree, danach erneut `pr --branch`; ändert die Korrektur mehr als den Fehler, neue Abnahme. Bei `41` anhalten. Bei `42` und `45` später erneut aufrufen. Bei `47` erst `/dtb:commit-and-push`
  - Tab und Worktree bleiben bis Code `0` stehen, erst danach Abbau
  - Punkt 2: `skills/dtb-*/*.py` aufgenommen, Nachlauf mit Schalter nur noch `/dtb:kit-sync sync`
  - `dtb:pane-start` nennt den Weg bei `pull_request: true` in einem Halbsatz

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung + Feedback einholen

#### Schritt 2.4: `dtb:workflow-checkpoint` und `dtb:kit-sync`
- **Zweck:** Beide passen zum neuen Weg
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md`, `skills/dtb-kit-sync/SKILL.md`
- **Input:** Kopplungs-Hinweise zwischen den drei Nutzern
- **Output:** Checkpoint: `pull_request: true` schlägt `auto_push` (kein Push, Zeile `→ Push: /dtb:commit-and-push`), Kopplungs-Hinweis auf drei Nutzer; keine Codes `40`–`47` in seiner Liste. kit-sync: „gepusht“ heißt bei Schalter „übernommen“

#### Schritt 2.5: Autoren-Doku
- **Zweck:** Regeln und Übersicht stimmen mit dem Verhalten überein
- **Dateien:** `skills/CLAUDE.md`, `CLAUDE.md`
- **Input:** Pflege-Pflicht der Tabelle der Frage-Stellen
- **Output:** F31 und F39 nachgezogen, neue Zeilen für „Prüfung rot“ und „Konflikt“ (Klasse Mensch), Summenzeile neu gezählt; „on every push and pull request“ an beiden Stellen berichtigt; Root-`CLAUDE.md` beschreibt den Pull-Request-Weg in höchstens drei Sätzen

### Deliverables
- [ ] Sieben Skill- bzw. Config-Stellen und zwei `CLAUDE.md` angepasst

### Checkpoint-Kriterien

#### Automated
- [ ] Skill-Lint sauber — `python scripts/lint-skills.py` → `0 FEHLER, 0 WARNUNG(EN)`
- [ ] Schalter an allen Stellen bekannt — `grep -l "pull_request" workflow.config.yaml skills/dtb-{project-init,commit-and-push,worker,pane-start,workflow-checkpoint,kit-sync}/SKILL.md | wc -l` → `7`
- [ ] Alter Merge-Befehl ersetzt — `grep -c "git merge --ff-only task/" skills/dtb-worker/SKILL.md` → `0`
- [ ] Jeder Code steht in beiden Tabellen — `for f in commit-and-push worker; do for c in 40 41 42 43 44 45 46 47; do grep -qE "^\|.*\`$c\`" skills/dtb-$f/SKILL.md || echo FEHLT $f $c; done; done` → keine Ausgabe
- [ ] Doku berichtigt — `grep -c "on every push and pull request" CLAUDE.md skills/CLAUDE.md` → je `0`

#### Manual
- [ ] Die neuen Texte in `dtb:commit-and-push` Schritt 6 und im Abschluss von `dtb:worker` sind verständlich

---

## Phase 3: Ausliefern und belegen

### Ziel
Der Schutz ist aktiv, Grün kommt hinein, Rot bleibt draußen.

> Läuft in der **Hauptsession** (Haupt-Checkout), nicht in diesem Tab. Jede Änderung an GitHub und jeder
> Push erst nach dem Ja von Damian. Reihenfolge fest, sonst sperren wir uns aus.

### Schritte

#### Schritt 3.1: Ausliefern
- **Zweck:** Die neuen Skills sind installiert, bevor der Schutz gilt
- **Dateien:** `~/.claude/` über kit-sync
- **Input:** `dtb:impl-review` und Abnahme liegen vor
- **Output:** Bisherigen Kit-Stand (Commit-Kennung) im Session-Log notieren, damit er sich zurückspielen lässt. Ein letzter Merge auf dem alten Weg, Push, danach der sync **nach der neuen Repo-Fassung** von `skills/dtb-kit-sync/SKILL.md`, weil sich kit-sync selbst ändert (L166). Kein zweiter Rechner am Kit in Benutzung (Damian, 2026-12-24)

#### Schritt 3.2: Schutz einschalten und sofort prüfen
- **Zweck:** GitHub setzt die Regel durch, auch für Damians Konto
- **Dateien:** `features/kit-nur-per-pull-request/ruleset-master.json` und `abnahme.md` (neu)
- **Input:** Admin-Zugriff über `gh`
- **Output:** Auto-Merge an, Löschen übernommener Branches an. Regel für `master`: Pull Request Pflicht mit 0 Freigaben, nur Merge-Commits, Prüfung `lint` Pflicht (App 15368, neuester Stand nicht verlangt), kein Force-Push, kein Löschen, leere Ausnahmeliste. Direkt danach der Direkt-Push-Test: leerer Commit auf einem Wegwerf-Branch, `git push origin HEAD:refs/heads/master` als einmalige Test-Ausnahme mit Damians Ja. **Geht er durch, stoppt Phase 3**

#### Schritt 3.3: Grün- und Rot-Test
- **Zweck:** Beleg für das Fertig-Kriterium der Idee
- **Dateien:** `features/kit-nur-per-pull-request/abnahme.md`
- **Input:** Schutz aus 3.2
- **Output:** (a) Checkpoint-Notizen gehen per `/dtb:commit-and-push` hinein. (b) Branch `test/rot` mit absichtlich falschem Skill-Kopf läuft über `pr --branch` und endet mit `CODE 40` samt Name und Link; auch `gh pr merge {nr} --merge` wird abgelehnt. Danach Vormerkung aus, Pull Request „Test: rote Prüfung sperrt den Merge“ ohne Übernahme geschlossen, Branch gelöscht. Befehle und Ausgaben stehen in `abnahme.md`

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung + Feedback einholen

#### Schritt 3.4: Belege hochladen und Sperren setzen
- **Zweck:** Der Weg für Kit-Änderungen ist echt gelaufen, die Belege liegen auf `master`
- **Dateien:** `ruleset-master.json`, `abnahme.md`, `plan.md` (Haken 3.1–3.3), globale Einstellungen von Damian
- **Input:** Ergebnisse aus 3.1 bis 3.3
- **Output:** Die Belege gehen aus einem kleinen Arbeitsordner auf eigenem Branch per `pr --branch` hinein. Danach setzt Damian in den globalen Einstellungen die Sperren für `gh pr merge … --admin`, `gh api …rulesets…` und `gh repo edit`, je für Bash und PowerShell (Vorlage von Claude); erst jetzt, weil sie auch das Lesen der Regel treffen. Der Haken 3.4 kommt mit den nächsten Notizen nach

### Deliverables
- [ ] Aktive Regel auf GitHub, `ruleset-master.json`, `abnahme.md`, Sperren in den globalen Einstellungen

### Checkpoint-Kriterien

#### Automated
- [ ] Regel gilt — `gh api repos/spyrad/claude-code-workflow-kit/rules/branches/master --jq '[.[].type]|sort|join(",")'` → `deletion,non_fast_forward,pull_request,required_status_checks`
- [ ] Keine Ausnahme fürs eigene Konto (in 3.2 messen, vor den Sperren) — `gh api repos/spyrad/claude-code-workflow-kit/rulesets/{id} --jq .current_user_can_bypass` → `never`
- [ ] Roter Test nicht übernommen — `gh pr view {nr} --json state,mergedAt` → `CLOSED`, `mergedAt` leer
- [ ] Lokal gleich GitHub (direkt nach `CODE 0` in 3.4) — `git fetch && git rev-list --left-right --count master...origin/master` → `0	0`

#### Manual
- [ ] Damian bestätigt: Nach dem Ja war kein Handgriff auf GitHub nötig
- [ ] Damian bestätigt: Die Sperren sind gesetzt

### Rückweg
- **Schutz stört:** Damian schaltet die Regel auf GitHub ab, `pull_request` in `workflow.config.yaml` auf `false`. Der bisherige `push` bleibt im Programm erhalten.
- **Installiertes Programm defekt (Notweg):** nach Damians Ja die Repo-Fassung starten: `python -I skills/dtb-commit-and-push/git-pruefung.py pr --root . --branch {branch} --stand {abgenommener-commit} --ohne-sichtbarkeit`. Ist auch sie defekt, von Hand durch Damian: `git push -u origin {branch}`, `gh pr create --base master --head {branch} --fill`, `gh pr merge {nr} --auto --merge`. Der Schutz bleibt in beiden Fällen aktiv.

### Restrisiken (bewusst hingenommen)
- Ein Pull Request kann die Prüfung selbst entschärfen (`lint-skills.yml`, `scripts/`); ohne Zweit-Review fängt das nur die Abnahme durch Damian.
- Nach `42` sieht niemand von selbst, ob die Übernahme später gelingt. Der Link in der Meldung und der nächste Aufruf zeigen es; Zusatzanzeigen in Checkpoint und kit-sync sind bewusst nicht enthalten.

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Art des Schutzes | Klassischer Branch-Schutz, Ruleset | Ruleset | Beim klassischen Schutz sind Admins standardmäßig ausgenommen; das Ruleset führt Ausnahmen in einer Liste, die leer bleibt |
| Merge-Art | Merge-Commit, Squash, Rebase | Nur Merge-Commit | Commit-Kennungen in `## Progress` bleiben gültig, `master` lässt sich nachziehen |
| Neuester Stand vor dem Merge | Pflicht, nicht Pflicht | Nicht Pflicht | Sonst bleibt der zweite offene Pull Request hängen; `master` wird nach jedem Merge erneut geprüft |
| Prüfung auf Branches | Bei Push und Pull Request, nur Pull Request | Nur Pull Request | Eindeutige Pflicht-Prüfung; Branches ohne Pull Request werden nicht mehr geprüft |
| Ort der Logik | Skill-Text, `git-pruefung.py` | `git-pruefung.py` | Testbar, eine Quelle für alle Skills |
| Branch für Notizen | Je Lauf neu, fester Name | Fest: `upload/master` | Ein offener Pull Request wird weiterverwendet statt verdoppelt |
| Übernahme | Claude merged nach Grün, Auto-Merge | Auto-Merge, auch nach `40` scharf | Läuft weiter, wenn die Session endet; eine Korrektur geht ohne neuen Handgriff hinein. Stopp-Befehl steht in der Meldung |
| Noch nicht hochgeladene Notizen im Kit-Branch | Mitnehmen, anzeigen, stoppen | Stoppen (`47`) | Notizen werden nur auf eigenen Wunsch öffentlich (Spec) |
| Korrektur bei Rot nach der Abnahme | Tab, Hauptsession | Tab, der gebaut hat | Er kennt die Änderung, und der Branch ist dort ausgecheckt |
| Eigener Stopp für Direkt-Push | Code `27`, keiner | Keiner | Kein Skill würde ihn auslösen, GitHub lehnt selbst ab |
| Umgehung durch Claude | Nur Skill-Text, zusätzlich Einstellung | Beides | Regel ohne Ausnahme plus Sperren für Admin-Merge, Regel und Repo-Einstellungen |
| Seed `settings.json` | Sperre für alle, nur dieser Rechner | Nur global auf diesem Rechner | Andere Projekte bleiben unberührt (Scope) |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Probe mit echtem `gh` — `d574d87`
- [x] 1.2 Prüfung `lint` eindeutig machen — `d574d87`
- [x] 1.3 `push()` in Hilfsfunktionen zerlegen — `d574d87`
- [x] 1.4 `pr` bis zur Vormerkung — `d574d87`
- [x] 1.5 `pr` warten, nachziehen, wiederholen — `d574d87`
- [x] 1.6 Ergebnis-Codes — `d574d87`
- [x] 1.7 Tests für `pr` — `d574d87`
- [x] 2.1 Schalter `pull_request` — `721840b`
- [x] 2.2 `dtb:commit-and-push` — `721840b`
- [x] 2.3 Abschluss in `dtb:worker` — `721840b`
- [x] 2.4 Checkpoint und kit-sync — `721840b`
- [x] 2.5 Autoren-Doku — `721840b`
- [x] 3.1 Ausliefern — `1038321`
- [x] 3.2 Schutz einschalten und sofort prüfen
- [x] 3.3 Grün- und Rot-Test
- [x] 3.4 Belege hochladen und Sperren setzen — `fe61ece`

---

## Lektion-Kandidaten

- „Tests vergleichen unter Windows nie den ganzen Inhalt eines Temp-Ordners, sondern nur die eigenen Dateien; fremde Programme legen dort Ordner an (`_avg_`)“ (vorgemerkt 2026-12-24)

---

## Umsetzung

Umsetzung mit `/dtb:implement kit-nur-per-pull-request` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/kit-nur-per-pull-request/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`
