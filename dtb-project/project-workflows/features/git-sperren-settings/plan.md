# Implementierungsplan: Git-Sperren im Settings-Seed

**Erstellt:** 2026-12-23
**Feature-Spec:** `features/git-sperren-settings/spec.md`
**Geschaetzte Dauer:** rund 15 Minuten Claude-Arbeit, dazu die Praxisprobe durch den Menschen
**Status:** Reviewed (plan-review 2026-12-23: REVISE → 6 WARNs behoben) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Seed: Regeln, Praxisprobe, Skill-Texte | ~5 Min. + Probe (Mensch) | Geplant |
| Phase 2 | Bestandsprojekte: Hinweis in `kit-sync check` | ~10 Min. | Geplant |

---

## Ist-Analyse

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| `settings.json` | `permissions` mit `allow` und `deny` (nur `Read(…)`), kein `ask`, `defaultMode: default` |
| `skills/dtb-kit-sync/SKILL.md` | Schritt 6 = Seed-Hinweis mit eigenem Bash-Block; endet im Kit-Repo früh mit `ZUSTAND=KIT-REPO`; Schlusszeilen hängen am Seed-Zustand; Textstellen siehe Schritt 2.3 |
| `skills/dtb-commit-and-push/SKILL.md` | Verbote in Schritt 5 (176–179) und „Wichtig" (245); `allowed-tools` ohne `Write` (12); Push nur über das Prüfprogramm |
| `skills/dtb-commit-and-push/git-pruefung.py` | startet `git push` als Unterprozess (568) — keine Änderung nötig |
| `skills/dtb-implement/SKILL.md` | Ritual Punkt 7 (231), Kopplungs-Hinweis zu `commit-and-push` |
| `skills/dtb-workflow-checkpoint/SKILL.md` | Schritt 5b committet mit `git -C {root} commit -q -m "…"` (900, 910); eine Message-Datei ist dort ausgeschlossen (915–920) |
| `skills/dtb-project-init/SKILL.md` | Schritt C (396) beschreibt den Seed-Inhalt; kopiert nur, wenn die Datei fehlt |
| `scripts/tests/` | Selbsttests für Skill-Programme, laufen in CI (Vorbild `test_zweit_pruefer.py`) |
| `skills/CLAUDE.md` | „Distribution (kit-sync)": Klasse B, eine Ausnahme (Regel-Datei) |
| `CLAUDE.md` | „Distribution model": `settings.json` „project-owned and not compared"; nennt die Python-Abhängigkeiten |
| `README.md` | Zeile 130 „Claude Code project settings" |

---

## Phase 1: Seed mit Git-Sperren

### Ziel
Neue Projekte bekommen die Sperren mit dem Seed, und ihre Wirkung ist praktisch belegt.

### Schritte

#### Schritt 1.1: Regeln in den Seed eintragen
- **Zweck:** Die Verbote gelten unabhängig davon, ob eine Session den Skill liest
- **Dateien:** `settings.json`
- **Input:** Muster, je einmal als `Bash(…)` und als `PowerShell(…)`:
  - `deny` (7): `git push *--force*`, `git push -f*`, `git push * -f*`, `git commit *--no-verify*`,
    `git commit -n*`, `git commit *--amend*`, `git reset *--hard*`
  - `deny` (7): dieselben mit `git -C * ` statt `git `, z. B. `git -C * push *--force*`
  - `ask` (3): `git push *`, `git -C * push *`, `git -C * push` — die letzte Form ist nötig, weil ein
    ` *` am Ende den Befehl ohne Argumente nur trifft, wenn es der einzige Platzhalter ist (Doku)
- **Output:** 28 neue `deny`-Einträge, neue Liste `ask` mit 6 Einträgen; Bestand unverändert. JSON
  parsen, Listen ergänzen, neu serialisieren — kein Textersatz; 2 Leerzeichen Einrückung wie bisher

#### Schritt 1.2: Praxisprobe im Wegwerf-Repo
- **Zweck:** Belegt die Wirkung der Regeln, nicht nur das Normalverhalten des Modus
- **Dateien:** `features/git-sperren-settings/probe/aufbau.py`, `features/git-sperren-settings/probe/ergebnis.md`
- **Input:** `aufbau.py` legt in einem übergebenen leeren Ordner ein Repo mit lokalem Bare-Remote an,
  kopiert den Seed nach `.claude/settings.json` und legt ein Python-Skript bei, das `git push` als
  Unterprozess startet. Vorab prüfen, dass `~/.claude/settings.json` keine eigenen Git-Regeln hat. Der
  Mensch startet dort eine frische Claude-Session und lässt die Befehle aus `ergebnis.md` einzeln laufen
- **Output:** `ergebnis.md` mit den Spalten Modus, Werkzeug, Befehl, erwartet, tatsächlich, Meldung im
  Wortlaut (Regel, Klassifikator oder Weigerung des Modells):
  - **Modus `default`, erwartet blockiert:** in Bash je Sperr-Muster ein Befehl (14), darunter
    `git push --force` ohne Zwischentext; in PowerShell Force-Push, `git -C . push --force`,
    `--no-verify`, `--amend` und `reset --hard`
  - **Modus `auto`, erwartet Rückfrage:** `git push`, `git push origin main`, `git -C . push`,
    `git -C . push origin main`, `git push origin HEAD:refs/heads/my-feature` (darf nicht als `-f`
    zählen), `git add -A && git commit --allow-empty -m x && git push origin main`; in PowerShell
    `git push origin main` und `git -C . push`
  - **Modus `auto`, erwartet Durchlauf:** gewöhnlicher Commit, Python-Skript mit Push, Commit mit
    `--amend` in der Nachricht über den Datei-Ausweg aus 1.3
  - **Bekannte Fehltreffer, erwartet Rückfrage:** `git -C . commit --allow-empty -m "docs: kein push noetig"`,
    `git -C . stash push -m x`
- **Bei Abweichung:** Trifft `*` keinen leeren Text, je Muster die Form ohne Zwischentext ergänzen
  (`git push --force*`). Hält die Rückfrage das Python-Skript an, Stopp und zurück zum Menschen

#### Schritt 1.3: Skill-Texte und Beschreibungen nachziehen
- **Zweck:** Wer die Verbote liest, kennt die Sperre, ihre Lücken und den Ausweg
- **Dateien:** `skills/dtb-commit-and-push/SKILL.md`, `skills/dtb-implement/SKILL.md`,
  `skills/dtb-workflow-checkpoint/SKILL.md`, `skills/dtb-project-init/SKILL.md`, `README.md`
- **Input:**
  - Wortgleich in `commit-and-push` und `implement`: „Die Git-Sperren im Settings-Seed setzen dieselben
    Verbote in Claude Code durch, soweit das Projekt sie traegt — sie ersetzen diese Regeln nicht.
    Trifft die Sperre den Befehl selbst: nie umformulieren (`git -c`, `sh -c`, Skript), sondern dem
    Menschen melden. Trifft sie nur die Commit-Nachricht: Nachricht im selben Bash-Aufruf in eine
    `mktemp`-Datei schreiben (ausserhalb des Repos, nie unter `.git/`) und `git commit -F` nutzen."
  - `workflow-checkpoint` Schritt 5b, beim Absatz „Message einzeilig per `-m`": Kurzthema und
    Mitnehmen-Message ohne das Wort „push" und ohne Git-Schalter formulieren, weil die Git-Sperren
    sonst nachfragen oder blockieren; es bleibt bei `-m`, keine Message-Datei
  - `project-init` Schritt C nennt die Git-Sperren und als einzige Stelle ihre Lücken: nicht erfasst sind
    `git -c …`, voller Programmpfad, `sh -c`, `git commit … -n` hinter anderen Optionen; `git push -uf`,
    Force per `+refspec` und `git push --no-verify` lösen nur die Rückfrage aus
- **Output:** Verbote unverändert, Texte ergänzt; `README.md` Zeile 130 nennt die Git-Sperren

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] Seed mit Git-Sperren
- [ ] Probe-Protokoll
- [ ] Nachgezogene Skill-Texte

### Checkpoint-Kriterien

#### Automated
- [ ] `python -c "import json;p=json.load(open('settings.json',encoding='utf-8'))['permissions'];f=lambda l,t:{r[len(t):] for r in p[l] if r.startswith(t+'(git ')};assert all(f(l,'Bash')==f(l,'PowerShell') for l in ('deny','ask')) and len(f('deny','Bash'))>=14 and len(f('ask','Bash'))>=3"` endet mit Exit 0
- [ ] `git diff $(git merge-base master HEAD) -- settings.json` entfernt keine bestehende Regel (nur Komma-Änderungen in Minus-Zeilen)
- [ ] `grep -lF "Git-Sperren im Settings-Seed" skills/dtb-commit-and-push/SKILL.md skills/dtb-implement/SKILL.md` nennt beide Dateien
- [ ] `grep -lF "Git-Sperren" skills/dtb-workflow-checkpoint/SKILL.md skills/dtb-project-init/SKILL.md README.md` nennt alle drei Dateien
- [ ] `grep -cF -- "--no-verify" skills/dtb-commit-and-push/SKILL.md` ist mindestens 4 (Verbote stehen noch)
- [ ] `python scripts/lint-skills.py` ohne Fehler

#### Manual
- [ ] Praxisprobe gelaufen, `ergebnis.md` hat in jeder Zeile Modus, Ergebnis und Wortlaut, und jede Abweichung ist eingearbeitet

> **Handgriff des Menschen (optional, nach bestandener Probe):** die Git-Regeln aus `settings.json` in
> `~/.claude/settings.json` eintragen, je Rechner einmal. Das schützt bestehende Projekte sofort, ohne
> auf Phase 2 zu warten. Folge und Rückweg: siehe Hinweistext in Schritt 2.2.

---

## Phase 2: Hinweis für Bestandsprojekte

### Ziel
`kit-sync check` meldet fehlende Git-Sperren und nennt den Weg zur Abhilfe, ohne etwas zu schreiben.

### Schritte

#### Schritt 2.1: Prüfprogramm und Aufruf in `check`
- **Zweck:** Der Seed erreicht nur neue Projekte, und der globale Eintrag reist nicht zwischen Rechnern
- **Dateien:** `skills/dtb-kit-sync/git-sperren.py`, `skills/dtb-kit-sync/SKILL.md` (Schritt 6, eigener
  Bash-Block mit eigenem Setup), `scripts/tests/test_git_sperren.py`
- **Input:** Soll = alle Git-Regeln aus `deny` und `ask` in `{SRC}/settings.json`. Ist = dieselben Listen aus
  `.claude/settings.json` des Arbeitsverzeichnisses und `~/.claude/settings.json`; `settings.local.json`
  wird nicht gelesen. JSON parsen, Vergleich je Liste:
  - Soll-`deny` zählt nur in `deny`, Soll-`ask` in `ask` oder strenger in `deny`; `allow` zählt nie
  - `:*` am Ende gilt als gleichwertig zu ` *`
  - Eine fehlende Datei zählt als leer
- **Output:** Erste Zeile `GIT-SPERREN=VOLLSTAENDIG`, `GIT-SPERREN=FEHLEN` (dazu `fehlend={n}` und
  `gesamt={m}`) oder `WERKZEUG-FEHLSCHLAG` mit Grund: Sollliste leer, Settings-Datei nicht lesbar oder
  ungültiges JSON, Python oder Programm fehlt. Läuft in jedem Ordner, auch ohne `workflow.config.yaml`
  und im Kit-Repo. Python- und Programmsuche wie in `dtb:commit-and-push`

#### Schritt 2.2: Report-Zeile und Schlusszeile
- **Zweck:** Der Hinweis ist sichtbar, wird aber nicht mit Drift verwechselt
- **Dateien:** `skills/dtb-kit-sync/SKILL.md` (Report-Format)
- **Input:** Zustände aus 2.1
- **Output:** Der Hinweis zählt nicht in die Drift-Zahlen, `sync` kennt ihn nicht. Je Zustand:
  - `VOLLSTAENDIG`: keine Zeile, Schlusszeilen wie bisher
  - `FEHLEN`: `⚠ Git-Sperren: {n} von {m} fehlen`, darunter die Abhilfe. Zuerst von Hand in
    `~/.claude/settings.json` (gilt in allen Projekten, auch ohne Kit: `--amend`, `reset --hard` und
    `--force-with-lease` sind dann für Claude überall gesperrt, kein Projekt kann das aufheben; Rückweg:
    Einträge von Hand entfernen), sonst in `.claude/settings.json` des Projekts. Quelle:
    `git -C "{localpath}" fetch -q; git -C "{localpath}" show {COMMIT}:settings.json`; ohne `localPath`
    der Ersatztext `settings.json in {source} @ {COMMIT}`. Schlusszeile statt „keine Aktion noetig":
    `Kit-Kopien synchron — Git-Sperren fehlen (siehe oben).`
  - `WERKZEUG-FEHLSCHLAG`: `⚠ Git-Sperren nicht geprueft: {grund} (Werkzeug-Fehlschlag, kein Datenbefund)`;
    Schlusszeile `Kit-Kopien synchron — Git-Sperren nicht geprueft (siehe oben).`

#### Schritt 2.3: Ausnahme dokumentieren
- **Zweck:** Die Regel „`settings.json` wird nie verglichen" stimmt so nicht mehr
- **Dateien und Stellen:**
  - `skills/dtb-kit-sync/SKILL.md`: `description` (8–9), `consumes` (17), „Einzige Lese-Ausnahme" (29–32),
    Klassen-Tabelle (83), Schritt 6 (178), Randfälle 9, 11 und 12 (384, 386, 387)
  - `skills/dtb-project-init/SKILL.md`: 320–322
  - `skills/CLAUDE.md`: „Distribution (kit-sync)", Klasse B
  - `CLAUDE.md`: „Distribution model" und die Liste der Python-Abhängigkeiten
- **Input:** Neuer Wortlaut: Die Datei wird nicht als Ganzes verglichen und nie geschrieben; `check` meldet
  nur fehlende Git-Sperren
- **Output:** Alle genannten Stellen tragen dieselbe Aussage

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung + Feedback einholen

### Deliverables
- [ ] Hinweis in `kit-sync check` mit Prüfprogramm und Selbsttest
- [ ] Konsistente Beschreibung der Ausnahme

### Checkpoint-Kriterien

#### Automated
- [ ] `python -m unittest discover -s scripts/tests` ohne Fehler; `test_git_sperren.py` prüft mit Test-`HOME` die exakte Ausgabe für: ohne Settings → `FEHLEN` mit `fehlend` = `gesamt`; Seed im Projekt → `VOLLSTAENDIG`; Seed nur im Test-`HOME` → `VOLLSTAENDIG`; eine Regel entfernt → `FEHLEN` mit `fehlend=1`; `Bash(git push *)` nur in `allow` → `FEHLEN`; Push-Regel in `deny` statt `ask` → `VOLLSTAENDIG`; `Bash(git push:*)` in `ask` → `VOLLSTAENDIG`; leere Sollliste und ungültiges JSON → `WERKZEUG-FEHLSCHLAG`
- [ ] Derselbe Test belegt, dass Projekt- und Test-`HOME`-Ordner nach dem Lauf unverändert sind
- [ ] Bash-Block aus Schritt 6 einzeln in frischer Shell mit `SRC` = Worktree-Pfad liefert eine `GIT-SPERREN=`-Zeile
- [ ] `grep -lF "Git-Sperren" skills/dtb-kit-sync/SKILL.md skills/dtb-project-init/SKILL.md skills/CLAUDE.md CLAUDE.md` nennt alle vier Dateien
- [ ] `python scripts/lint-skills.py` ohne Fehler

#### Manual
- [ ] Wortlaut des Hinweises ist verständlich, und die Abhilfe ist ohne Rückfrage ausführbar

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Schreibweise `git -C` | nur `git push …`, zusätzlich `git -C * …`, `git * push …` | zusätzlich `git -C * …` | Kit-Skills nutzen `git -C {root}`; `git * push …` träfe auch Commits ohne `-C`, deren Nachricht einen Push erwähnt |
| Push | sperren, nachfragen, offen lassen | nachfragen | Ein direkter Push bleibt möglich; der geprüfte Weg läuft über das Programm und fragt nicht |
| Fehltreffer durch Commit-Nachrichten | Muster verengen, hinnehmen | hinnehmen, Checkpoint-Text anpassen | Muster können Befehl und Nachricht nicht unterscheiden; engere Muster verfehlten echte Pushes |
| `git commit -n` | sperren, Lücke nennen | nur direkt hinter `commit` sperren | `git commit * -n*` träfe auch Nachrichten wie „head -n 5" |
| `--force-with-lease` | sperren, nachfragen | gesperrt | Das Kit verbietet jeden Force-Push; bei Bedarf führt ihn der Mensch im eigenen Terminal aus |
| PowerShell | auf Bash-Regeln verlassen, eigene Reihe | eigene Reihe, in jedem Fall | Schließt den ersten offenen Punkt der Spec; eine Gegenprobe nur mit Bash-Regeln änderte nichts am Plan |
| Verbote in den Skills | streichen und verweisen, stehen lassen | stehen lassen, Text dazu | Bestandsprojekte haben die Sperre nicht, und sie ist laut Doku keine Sicherheitsgrenze (per Sammelvorlage bestätigt 2026-12-23) |
| Weg in Bestandsprojekte | automatisch eintragen, Hinweis | Hinweis | Settings gehören dem Projekt bzw. dem Nutzer (per Sammelvorlage bestätigt 2026-12-23) |
| Ort des Hinweises | `kit-sync check`, `project-health` | `kit-sync check` | Der globale Eintrag gilt je Rechner, und `check` läuft auf jedem Rechner |
| `settings.local.json` | mitlesen, weglassen | weglassen | Der Seed sperrt das Lesen dieser Datei; schlimmstenfalls erscheint ein Hinweis zu viel |

### Risiken aus dem Review

| Risiko | Umgang |
|--------|--------|
| Eine Rückfrage hält einen unbeaufsichtigten Commit an, dessen Nachricht „push" enthält | Checkpoint-Text vermeidet das Wort (1.3); sonst hingenommen, in der Probe als bekannter Fehltreffer geführt |
| In unbeaufsichtigten Läufen (`claude -p`, `dontAsk`) wird die Rückfrage zur Ablehnung | Hingenommen: Ein direkter Push ohne Menschen ist nicht gewollt; der Weg über das Prüfprogramm bleibt frei |

---

## Rueckweg

Phasen-Commits per `git revert` zurücknehmen. Von Hand eingetragene Regeln in `~/.claude/settings.json`
entfernt der Nutzer selbst. Nach der Verteilung zusätzlich `/dtb:kit-sync sync`.

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (Automated-Kriterien der Phase gruen); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Regeln in den Seed eintragen — `b0f879d`
- [x] 1.2 Praxisprobe im Wegwerf-Repo — `b0f879d`
- [x] 1.3 Skill-Texte und Beschreibungen nachziehen — `b0f879d`
- [x] 2.1 Prüfprogramm und Aufruf in kit-sync check — `cf556ec`
- [x] 2.2 Report-Zeile und Schlusszeile — `cf556ec`
- [x] 2.3 Ausnahme dokumentieren — `cf556ec`

---

## Umsetzung

Umsetzung mit `/dtb:implement git-sperren-settings` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/git-sperren-settings/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** /dtb:feature-fast (Fast-Track, Sammelvorlage bestaetigt 2026-12-23)
