# Discovery: Checkpoint Auto-Commit
<!-- resume: done -->

**Erstellt:** 2026-11-13
**Idee-Referenz:** Inbox #199 — "Checkpoint committet eigene Pfade automatisch, Push per Opt-in je Repo"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-workflow-checkpoint/SKILL.md` | Kern: neuer Commit-/Push-Schritt nach Schritt 4b; Schritt 6 „Kein Commit-Nachlauf" und Zeile `→ Weiter mit: /dtb:commit-and-push` umbauen; Git-Blick Schritt 1 (`config.repos`); Worktree-Guard und Sendeseite „Wechsel"/„Ende" |
| `skills/dtb-commit-and-push/SKILL.md` | Red-Flag-Scan (Schritt 3), harte Sicherheitsregeln (Schritt 5), Push-Logik (Schritt 6), Gruppierung nach echtem Git-Root — Referenz oder Kopie; Rolle des Skills danach |
| `skills/CLAUDE.md` | Kanon „Rueckfragen-Defaults (Veto-Form)": Form-Auflage „keiner loest einen Commit aus" und Zeile I aendern; Abschnitt „Parallele Sessions"/Schreibgrenzen |
| `workflow.config.yaml` | Neuer Schluessel `auto_push` je `repos:`-Eintrag |
| `skills/dtb-project-init/SKILL.md` | Config-Template Schritt 3 (`repos:`-Block); Seed-Verteilung `settings.json` (Schritt C) |
| `settings.json` | Seed: moegliche `ask`-Regel fuer `git push` |
| `skills/dtb-kit-sync/SKILL.md` | Artefakt-Klassen kennen nur `.md` — Verteilung eines Stopp-Skripts |
| `skills/dtb-worker/SKILL.md` | Verweise auf Commit-Regeln im Worktree (Rueckweg, Hand-off) |
| `skills/dtb-pane-start/SKILL.md` | Verweise auf Commit-Regeln im Worktree (Rueckweg, Hand-off) |
| `CLAUDE.md` | Beschreibungen `workflow-checkpoint`/`commit-and-push` nachziehen |
| `dtb-project/project-workflows/features/checkpoint-schneller/checkpoint-phasen.py` | Messwerkzeug der Nachmessung; neue Frage „mitnehmen?" beruehrt die Rueckfrage-Kategorien |

---

## Anforderungen

### Scope
**Enthalten:**
- Der Checkpoint committet seine eigenen Schreibpfade ohne Rueckfrage: Session-Log, `WORKFLOW_STATUS.md`, `lessons.md`, `INBOX-BEFUNDE.md` und die Statusanzeigen aus Schritt 2 (BACKLOG.md, `spec.md`-Statusfeld). Feste Message `docs(session): Checkpoint …`; der Red-Flag-Scan laeuft davor
- Fremde Aenderungen im Arbeitsbaum (eigener Code, Panes) → genau eine Rueckfrage „mitnehmen?"
- Push nur bei `auto_push: true` je Eintrag in `config.repos`; danach eine Berichtszeile mit Hash, Bereich und Ziel
- Stopps auch bei `true`: Red-Flag-Treffer, fremdes Remote, fehlendes Tracking, non-fast-forward
- Bei `false` bleibt der Hinweis `→ Weiter mit: /dtb:commit-and-push`, keine Frage

**Nicht enthalten:**
- Kein Push als Standard (`auto_push` fehlt = `false`); nie Push bei Live-Deploy oder oeffentlichem Repo, auch nicht bei `true`
- Nie `--force`, `--no-verify`, `--amend` (wie `commit-and-push`)
- Kein stilles Mitcommitten fremder Aenderungen
- `project-dashboard.html` wird nicht committet (ignoriert)

### Gewuenschtes Verhalten
- **Ort im Ablauf:** neuer Schritt 5b zwischen Archiv-Hinweis (Schritt 5) und Bestaetigung (Schritt 6) — die Bestaetigung meldet das Ergebnis
- **Anzeige in Schritt 6:** statt `→ Weiter mit: /dtb:commit-and-push` die Zeile `✔ Commit {short-sha} — {n} Dateien ({Root})`, bei Push zusaetzlich `✔ Push {short-sha} → {remote}/{branch}`; bei Stopp `⚠ {Grund}` und wieder der Hinweis auf `commit-and-push`
- **Frage „mitnehmen?" im Kontrollpunkt** (Entscheid 2026-11-13, Option a): fremde Aenderungen sind ab Schritt 1 aus `git status` bekannt und werden eine weitere nummerierte ja/nein-Frage im `#### Kontrollpunkt` — hoechstens eine Rueckfrage-Runde je Checkpoint bleibt erhalten. Die Knopf-Regel fuer Commits im Kanon (`skills/CLAUDE.md`) wird dafuer gelockert
- **„mitnehmen = ja" → eigener zweiter Commit** mit abgeleiteter Message wie in `commit-and-push`, nicht vermischt — der Checkpoint-Commit bleibt rein `docs(session)`

### Randfaelle
- **Commit scheitert** (z.B. pre-commit-Hook): Dateien bleiben geschrieben, kein Rollback; Bestaetigung `⚠ Commit gescheitert: {Grund}` + Hinweis auf `commit-and-push`; kein Wiederholungsversuch, nie `--no-verify`
- **Push abgelehnt** (non-fast-forward, Auth): Commit bleibt lokal, `⚠`-Zeile; kein Pull, kein Rebase
- **Ohne Git** (`DURCHLASS-NOGIT`): Schritt entfaellt, wie heute die Hinweiszeile
- **Eigene Pfade ignoriert** (`dtb-project/` in `.gitignore` des Zielprojekts): `↷ nichts zu committen (eigene Pfade ignoriert)`, kein Fehler
- **Vorab gestagte fremde Dateien** bleiben draussen: Commit per Pfadangabe (`git commit -- <pfade>`), nicht `git add` + `commit`
- **Sonderzustaende** (Merge/Rebase laeuft, detached HEAD): Stopp mit `⚠`-Zeile, gleiche Erkennung wie `commit-and-push` Schritt 2
- **Eigene Pfade mit aelteren Handaenderungen** (Entscheid 2026-11-13): landen mit im Checkpoint-Commit (git committet dateiweise) — hingenommen, kein Hunk-Staging
- **Verlinkter Worktree** (Entscheid 2026-11-13): kein Auto-Commit, Verhalten unveraendert — der Checkpoint schreibt dort nichts in den Arbeitsbaum (nur Uebergabe-Notiz/Hand-off); offene Aenderungen stehen weiter unter `Uncommittet:` im Hand-off

### Einschraenkungen
- **Fachlich — Zeitpunkt:** Umsetzung erst nach der Nachmessung bis 2026-12-02 (sonst verfaelscht sie den Zeitvergleich #177 + #173); Discovery und Planung vorher sind unkritisch
- **Fachlich — Messwerkzeug:** die neue Kontrollpunkt-Frage „mitnehmen?" braucht eine eigene Kategorie in `checkpoint-phasen.py --rueckfragen`, sonst zaehlt sie als Zuordnungsfrage
- **Stopp-Skript** (Entscheid 2026-11-13, Option 1a): Python-Skript in `skills/dtb-commit-and-push/` als eine Quelle fuer Red-Flag-Scan und alle Stopps (Red-Flag, fremdes Remote, fehlendes Tracking, non-fast-forward, Sonderzustaende, oeffentlich, Live-Deploy); Exit-Code je Stopp-Grund; aufgerufen von `commit-and-push` und vom Checkpoint. Erstes Nicht-`SKILL.md`-Artefakt eines Skills → `kit-sync` bekommt die Klasse A `skills/dtb-*/*.py`. Python statt Bash wegen Windows-Quoting (L38, L91); Windows-Fallen beachten: CRLF in der Ausgabe (L80), Encoding bei `-I` (L92), `~`-Pfade (L40)
- **Erkennung oeffentlich/Live** (Entscheid 2026-11-13, Option 2a): oeffentlich per `gh repo view --json visibility`; nicht ermittelbar (kein `gh`, kein GitHub-Remote) → Stopp mit `⚠`. Live-Deploy per Config: `deploy_on_push: true` am Repo-Eintrag sperrt den Push
- **Keine `ask`-Regel fuer `git push` im Seed `settings.json`** (Entscheid 2026-11-13, Option 3a): die Skript-Stopps sind die Sicherung; eine `ask`-Regel wuerde das Opt-in `auto_push: true` aushebeln

### Integrationspunkte
- **`dtb:commit-and-push`:** bleibt der Weg fuer Code-Commits und der Rueckfallweg nach einem Stopp; ruft kuenftig dasselbe Stopp-Skript auf. Zweck unveraendert, nur der Checkpoint faellt als haeufigster Anlass weg
- **Kanon `skills/CLAUDE.md`:** Form-Auflage „keiner loest einen Commit aus" bekommt genau eine erklaerte Ausnahme — den Checkpoint-Commit der eigenen Pfade (feste Message, pfadbeschraenkt, Ergebnis sichtbar in der Bestaetigung); Zeile I neu; die Knopf-Regel bekommt die zweite Ausnahme „mitnehmen?" im Kontrollpunkt
- **Mehrere Git-Roots:** eigene Pfade nach echtem Root gruppiert (`git rev-parse --show-toplevel`, wie `commit-and-push`), ein Commit je Root; `auto_push` ueber `repo.path` dem Root zugeordnet; Root ohne Config-Eintrag → kein Push
- **`dtb:project-init`:** Template bekommt je Repo `auto_push: false` und `deploy_on_push: false`; Bestandsprojekte ohne Schluessel verhalten sich wie `false`
- **`dtb:kit-sync`:** neue Klasse A `skills/dtb-*/*.py` (Drift-Check wie `SKILL.md`)
- **Extern:** `git` (Pflicht), Python (Pflicht fuer das Stopp-Skript), `gh` (optional — nur fuer die Pruefung „oeffentlich"; ohne `gh` kein Push)

---

## Abhaengigkeiten

- **Keine Konflikte:** alle drei bestehenden Change-Ordner sind fertig (`## Progress` vollstaendig abgehakt), kein weiterer Worktree aktiv
- **`checkpoint-ohne-rueckfragen` (#173, fertig):** Ueberschneidung — hat Zeile I und den `#### Kontrollpunkt` auf Duplikate + Zuordnungsfragen reduziert; dieser Change fuegt dort „mitnehmen?" hinzu und schreibt Zeile I neu. Die Begruendung der Commit-Frage-Streichung (Messung 2026-11-02: 35 % der Wartezeit) bleibt gueltig — der Auto-Commit ersetzt die Stille Anzeige, er bringt keine Frage zurueck
- **`checkpoint-schneller` (#177, fertig):** Ueberschneidung — Nachmessung bis 2026-12-02 (gemeinsam mit #173) bestimmt den fruehesten Umsetzungsbeginn; `checkpoint-phasen.py` braucht danach die neue Kategorie
- **`herdr-app-umstellung` (#200, fertig):** Beruehrungspunkt Worktree-Sendeseite (Hand-off, Uebergabe-Notiz) — bleibt per Entscheid unveraendert, kein Konflikt

---

## Offene Punkte

- ~~Message des zweiten Commits („mitnehmen = ja")~~ — geklaert 2026-11-13 (1a): die abgeleitete Message steht in der Kontrollpunkt-Frage, „ja" uebernimmt sie, „ja, Message: …" korrigiert; keine zweite Runde → `spec.md`
- Exit-Code-Schema des Stopp-Skripts (ein Code je Stopp-Grund) und seine Aufrufschnittstelle fuer Checkpoint und `commit-and-push` — im Plan festlegen
- ~~Genaue Liste der eigenen Pfade je Lauf~~ — geklaert 2026-11-13 (2a): feste Menge der zentralen Dateien, soweit als geaendert gemeldet, plus nur die `spec.md`, deren Statusfeld der Lauf synchronisiert hat → `spec.md`

---

**Erstellt mit:** `/dtb:feature-discover`
