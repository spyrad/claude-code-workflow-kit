# Discovery: Worker-Rechte und Zeitbudget in Code
<!-- resume: done -->

**Erstellt:** 2027-01-02
**Idee-Referenz:** Inbox #230 — "Worker-Rechte und Zeitbudget im Startbefehl erzwingen statt im Auftragstext"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2027-01-02

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `skills/dtb-worker/SKILL.md` | Start-Sequenz (Rechte-Datei, Startbefehl, Wecker), Pane-Auftrag, Ausgang (c), Stand-Pruefung Punkt 4, Texte „Anweisungs-Ebene" und „KEIN Auto-Stopp" |
| `skills/dtb-pane-start/SKILL.md` | liest die Start-Sequenz zur Laufzeit; braucht eine benannte Abweichung „ohne Rechte-Datei und Wecker" |
| `skills/docs/autonomie-regel.md` | Satz „Anweisungs-Ebene — kein harter Timer" gilt fuer den Pane-Worker nicht mehr |
| `skills/docs/parallele-sessions.md` | Abschnitt „Pane-Worker": Schreibgrenze dort zusaetzlich technisch gesichert, samt Luecken |
| `skills/docs/frage-stellen.md` | neue Zeile fuer die Frage nach Ablauf der Zeit |
| `skills/dtb-project-init/SKILL.md` | Kommentar zu `max_minutes` in der Config-Vorlage |
| `workflow.config.yaml` | derselbe Kommentar im Kit |

---

## Anforderungen

### Scope
**Enthalten:**
- Der Pane-Worker (autonome Claude-Session in eigenem Tab) startet mit eigenen Rechten, die nur fuer diese Session gelten
- Gesperrt: `git push` in den Schreibweisen `git …` und `git -C {pfad} …`, je fuer Bash und PowerShell
- Gesperrt: Schreiben auf `WORKFLOW_STATUS.md`, `INBOX.md`, `BACKLOG.md`
- Gesperrt: auch `INBOX-BEFUNDE.md`, Changelog, `lessons.md` und `archive/`, im Worktree und im Haupt-Checkout (`skills/docs/parallele-sessions.md`)
- Gesperrt: Pull Request anlegen oder uebernehmen (`gh pr create`, `gh pr merge`) und die Push-Wege der Kit-Programme `git-pruefung.py` und `abschluss.py`
- Die Datei-Werkzeuge schreiben nur im eigenen Worktree
- Ein Wecker in der Orchestrator-Session meldet sich nach `worker.max_minutes` von selbst; der Mensch entscheidet, ob der Tab beendet wird
- Texte, die heute „Anweisungs-Ebene" und „kein Auto-Stopp" sagen, nennen den neuen Stand und die verbleibenden Luecken

**Nicht enthalten:**
- Hintergrund-Worker ohne Tab (Traeger `subagent`, heute der Standard): er laeuft in der Session des Orchestrators und erbt deren Rechte; dort bleibt es beim Auftragstext
- Interaktive Arbeitsplaetze von `dtb:pane-start`: keine Sperren, dort sitzt ein Mensch und gibt selbst frei
- Versuchslimit `max_attempts`: von aussen nicht zaehlbar, bleibt Anweisung
- Eigenes Pruefprogramm, das jeden Befehl vor dem Lauf liest (Hook, INBOX #45): die eingebauten Regeln genuegen, Umwege ueber Shell-Befehle bleiben moeglich
- Weitere Auftragsverbote wie „keine weiteren Agenten" oder „nie `hc send --force`"
- Autopilot und autonome Kette (#98, #182), Limen als Traeger (#254)
- Aenderungen an `~/.claude/settings.json` oder den Settings des Projekts

### Gewuenschtes Verhalten
- Beim Start schreibt der Orchestrator eine Rechte-Datei in den Git-Verwaltungsordner des Worktrees, neben Auftrags- und Hand-off-Datei; sie ist nie committbar und verschwindet mit dem Worktree
- Der Worker startet mit `claude --settings {rechte-datei}`; dass Settings so je Session greifen, ist fuer Hooks belegt (`dtb-project/project-workflows/archive/worker-job-ende-meldung/probe.md`)
- Die Grenze „nur im Worktree" setzt die eingebaute Einstellung `permissions.blockWritesOutsideWorkingDirectories`, ab Claude Code 2.1.314
- Der Git-Verwaltungsordner des Worktrees bleibt beschreibbar, sonst kaeme die Hand-off-Datei nicht zustande
- Ein gesperrter Befehl wird abgelehnt, ohne dass ein Dialog aufgeht; der Worker arbeitet weiter
- Der Auftragstext nennt die Sperren und sagt: eine Ablehnung nie umgehen, sondern unter „Offene Punkte" im Hand-off nennen
- Nach Ablauf der Zeit liest der Orchestrator Bildschirm und Worktree-Stand und fragt einmal: weiterlaufen lassen · abschliessen lassen (Worker soll committen und den Hand-off schicken) · Tab beenden
- „Weiterlaufen lassen" stellt den Wecker neu, wieder auf `worker.max_minutes`
- „Tab beenden" beendet nur das Terminal; Commits und offene Aenderungen bleiben im Worktree liegen
- Ohne Antwort des Menschen laeuft der Worker weiter; beendet wird nie von selbst

### Randfaelle
- Rechte-Datei laesst sich nicht schreiben oder ist kein gueltiges JSON: kein Start, Meldung mit Grund
- Claude Code aelter als 2.1.314: kein Start, Hinweis auf das Update
- Worker ist vor Ablauf fertig oder beendet: der Wecker endet ohne Frage
- Worker wartet bei Ablauf auf eine Antwort im Tab: die Zeit zaehlt mit, die Meldung nennt den offenen Dialog
- Orchestrator-Session ist bei Ablauf geschlossen: der Wecker ist weg, „Stand?" zeigt die Ueberschreitung wie bisher
- Mehrere Worker gleichzeitig: je Worker ein eigener Wecker und eine eigene Rechte-Datei
- Aufgabe verlangt eine gesperrte Datei: der Worker meldet sie als offenen Punkt, der Orchestrator zieht sie nach
- Aufgabe verlangt Aenderungen an `.claude/settings.json`: die eingebaute Sperre lehnt das auch im Worktree ab; gleiche Behandlung

### Einschraenkungen
- Verbote (`deny`) gelten in jedem Berechtigungsmodus, auch im Auto-Modus (Doku `permission-modes`)
- Die Sperren sind keine lueckenlose Sicherheitsgrenze: Befehle in anderer Form (`sh -c`, voller Programmpfad, `git -c … push`, eigenes Skript) werden nicht erkannt (Doku `permissions`)
- Die Schreibsperre gilt fuer die Datei-Werkzeuge, nicht fuer Shell-Befehle; dort greifen nur die Datei-Verbote, und nur bei erkannten Befehlen und Umleitungen (Doku `settings-reference`, `permissions`)
- Die Sandbox von Claude Code, die Shell-Befehle dicht begrenzt, gibt es unter Windows nicht (Doku `sandboxing`)
- `.md`-Dateien im Auto-Memory des Projekts bleiben trotz Schreibsperre beschreibbar (Doku `settings-reference`)
- Verbote im Auftragstext bleiben stehen; die Sperre kommt dazu
- Kommandos von `hc` und `herdr-app` stehen nur in den zwei Pane-Abschnitten (`skills/dtb-worker/SKILL.md`)
- Kein wiederkehrender Takt: der Wecker laeuft einmal je Frist

### Integrationspunkte
- `dtb:pane-start` fuehrt die Start-Sequenz per Referenz aus und prueft drei Ueberschriften; die bleiben unveraendert (`skills/dtb-pane-start/SKILL.md`)
- `abschluss.py` bleibt unveraendert: es laeuft in der Orchestrator-Session, nicht beim Worker (`skills/dtb-worker/SKILL.md`)
- Hand-off-Format und Checkpoint bleiben unveraendert
- Die Git-Sperren aus #229 (`settings.json`) gelten weiter; der Worker macht aus der Rueckfrage bei `git push` ein Verbot

### Erfolgskriterien
- In einem gestarteten Pane-Worker werden `git push`, `git -C . push` und Schreiben auf `INBOX.md` abgelehnt; belegt im Probelauf
- Derselbe Worker kann im Worktree schreiben, committen und den Hand-off-Block in die Datei legen und senden
- Mit Testfrist 1 Minute meldet sich der Orchestrator ohne „Stand?" und fragt den Menschen
- Nach dem Lauf sind `~/.claude/settings.json` und die Projekt-Settings unveraendert
- Eine Session aus `dtb:pane-start` startet ohne diese Sperren

---

## Abhaengigkeiten

- Keine offenen Change-Ordner, kein Konflikt (0 Features geprueft)
- Baut auf: `herdr-app-umstellung`, `git-sperren-settings`, `abschluss-als-skript` (alle im Archiv)
- Aendert eine fruehere Entscheidung: `herdr-worker-automation` legte fest, dass die Zeit nur auf Nachfrage auffaellt; „kein Auto-Stopp" bleibt
- Nachfolger: #98 und #182 koennen Rechte und Wecker mitnutzen; #254 braucht fuer Limen einen eigenen Weg

---

## Offene Punkte

- Laesst sich der Git-Verwaltungsordner per `--add-dir` freigeben, obwohl er unter `.git` liegt? (Praxisprobe im Plan)
- Kommen `--settings` und Startzeile ueber `hc run` unter Windows unversehrt bei `claude` an? (Praxisprobe im Plan)
- Weckt ein Hintergrund-Befehl die Orchestrator-Session nach 30 Minuten zuverlaessig? (Praxisprobe im Plan)

**Doku-Quellen (gelesen 2027-01-02):** https://code.claude.com/docs/en/permissions ·
https://code.claude.com/docs/en/permission-modes · https://code.claude.com/docs/en/settings-reference ·
https://code.claude.com/docs/en/sandboxing

---

**Erstellt mit:** `/dtb:feature-discover`
