# Feature: Worker-Rechte und Zeitbudget in Code

**Erstellt:** 2027-01-02
**Ziel:** Ein autonomer Pane-Worker kann nicht versehentlich hochladen oder zentrale Dateien aendern, und der Mensch erfaehrt von selbst, wenn die Zeit um ist.
**Prioritaet:** Mittel (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Push-Verbot, Schreibgrenze und Zeitlimit des Pane-Workers stehen heute nur im Auftragstext. Kuenftig startet
der Worker mit eigenen Rechten, die Claude Code selbst durchsetzt, und ein Wecker in der Orchestrator-Session
fragt nach Ablauf der Zeit den Menschen. Das haelt auch dann, wenn der Worker den Auftrag falsch liest oder
von fremdem Text abgelenkt wird.

---

## Scope / Abgrenzung

### Enthalten
- Der Pane-Worker (autonome Claude-Session in eigenem Tab) startet mit eigenen Rechten, die nur fuer diese Session gelten
- Gesperrt: `git push` in den Schreibweisen `git …` und `git -C {pfad} …`, je fuer Bash und PowerShell
- Gesperrt: Schreiben auf `WORKFLOW_STATUS.md`, `INBOX.md`, `BACKLOG.md`
- Gesperrt: auch `INBOX-BEFUNDE.md`, Changelog, `lessons.md` und `archive/`, im Worktree und im Haupt-Checkout (`skills/docs/parallele-sessions.md`)
- Gesperrt: Pull Request anlegen oder uebernehmen (`gh pr create`, `gh pr merge`) und die Push-Wege der Kit-Programme `git-pruefung.py` und `abschluss.py`
- Gesperrt: alle verbundenen Dienste (MCP-Werkzeuge), auch context7 und Playwright; sie wirken nach aussen, und die uebrigen Sperren greifen dort nicht (ergaenzt im plan-review 2027-01-02)
- Die Datei-Werkzeuge schreiben nur im eigenen Worktree
- Ein Wecker in der Orchestrator-Session meldet sich nach `worker.max_minutes` von selbst; der Mensch entscheidet, ob der Tab beendet wird
- Texte, die heute „Anweisungs-Ebene" und „kein Auto-Stopp" sagen, nennen den neuen Stand und die verbleibenden Luecken

### Nicht enthalten
- Hintergrund-Worker ohne Tab (Traeger `subagent`, heute der Standard): er laeuft in der Session des Orchestrators und erbt deren Rechte; dort bleibt es beim Auftragstext
- Interaktive Arbeitsplaetze von `dtb:pane-start`: keine Sperren, dort sitzt ein Mensch und gibt selbst frei
- Versuchslimit `max_attempts`: von aussen nicht zaehlbar, bleibt Anweisung
- Eigenes Pruefprogramm, das jeden Befehl vor dem Lauf liest (Hook, INBOX #45): die eingebauten Regeln genuegen, Umwege ueber Shell-Befehle bleiben moeglich
- Weitere Auftragsverbote wie „keine weiteren Agenten" oder „nie `hc send --force`"
- Autopilot und autonome Kette (#98, #182), Limen als Traeger (#254)
- Aenderungen an `~/.claude/settings.json` oder den Settings des Projekts

### Geklaerte Anforderungen

**Verhalten**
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

**Randfaelle**
- Rechte-Datei laesst sich nicht schreiben oder ist kein gueltiges JSON: kein Start, Meldung mit Grund
- Claude Code aelter als 2.1.314: kein Start, Hinweis auf das Update
- Worker ist vor Ablauf fertig oder beendet: der Wecker endet ohne Frage
- Worker wartet bei Ablauf auf eine Antwort im Tab: die Zeit zaehlt mit, die Meldung nennt den offenen Dialog
- Orchestrator-Session ist bei Ablauf geschlossen: der Wecker ist weg, „Stand?" zeigt die Ueberschreitung wie bisher
- Mehrere Worker gleichzeitig: je Worker ein eigener Wecker und eine eigene Rechte-Datei
- Aufgabe verlangt eine gesperrte Datei: der Worker meldet sie als offenen Punkt, der Orchestrator zeigt die Aenderung bei der Abnahme und zieht sie erst nach dem Ja des Menschen nach (praezisiert im plan-review 2027-01-02)
- Aufgabe verlangt Aenderungen an `.claude/settings.json`: die eingebaute Sperre lehnt das auch im Worktree ab; gleiche Behandlung

**Einschraenkungen**
- Verbote (`deny`) gelten in jedem Berechtigungsmodus, auch im Auto-Modus (Doku `permission-modes`)
- Die Sperren sind keine lueckenlose Sicherheitsgrenze: Befehle in anderer Form (`sh -c`, voller Programmpfad, `git -c … push`, eigenes Skript) werden nicht erkannt (Doku `permissions`)
- Die Schreibsperre gilt fuer die Datei-Werkzeuge, nicht fuer Shell-Befehle; dort greifen nur die Datei-Verbote, und nur bei erkannten Befehlen und Umleitungen (Doku `settings-reference`, `permissions`)
- Die Sandbox von Claude Code, die Shell-Befehle dicht begrenzt, gibt es unter Windows nicht (Doku `sandboxing`)
- `.md`-Dateien im Auto-Memory des Projekts bleiben trotz Schreibsperre beschreibbar (Doku `settings-reference`)
- Verbote im Auftragstext bleiben stehen; die Sperre kommt dazu
- Kommandos von `hc` und `herdr-app` stehen nur in den zwei Pane-Abschnitten (`skills/dtb-worker/SKILL.md`)
- Kein wiederkehrender Takt: der Wecker laeuft einmal je Frist

**Integrationspunkte**
- `dtb:pane-start` fuehrt die Start-Sequenz per Referenz aus und prueft drei Ueberschriften; die bleiben unveraendert (`skills/dtb-pane-start/SKILL.md`)
- `abschluss.py` bleibt unveraendert: es laeuft in der Orchestrator-Session, nicht beim Worker (`skills/dtb-worker/SKILL.md`)
- Hand-off-Format und Checkpoint bleiben unveraendert
- Die Git-Sperren aus #229 (`settings.json`) gelten weiter; der Worker macht aus der Rueckfrage bei `git push` ein Verbot

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Die Schreibsperre blockiert auch die Hand-off-Datei, der Worker kann nicht uebergeben | Mittel (Vorschlag) | Hoch (Vorschlag) | Praxisprobe vor dem Umbau |
| Die Rechte kommen beim Start ueber die Herdr-App nicht an, der Worker laeuft ungesichert | Niedrig (Vorschlag) | Hoch (Vorschlag) | Praxisprobe; ohne gueltige Rechte-Datei kein Start |
| Der Wecker meldet sich nicht | Niedrig (Vorschlag) | Mittel (Vorschlag) | Praxisprobe mit voller Frist; „Stand?" bleibt als Netz |
| Die Sperren werden fuer lueckenlos gehalten | Mittel (Vorschlag) | Mittel (Vorschlag) | Verbote im Auftragstext bleiben; die Texte nennen die Luecken |

---

## Dependencies

### Erforderlich vor Start
- [x] `herdr-app-umstellung`, `git-sperren-settings`, `abschluss-als-skript` (alle im Archiv)

### Abhaengigkeiten aus der Discovery
- Keine offenen Change-Ordner, kein Konflikt (0 Features geprueft)
- Baut auf: `herdr-app-umstellung`, `git-sperren-settings`, `abschluss-als-skript` (alle im Archiv)
- Aendert eine fruehere Entscheidung: `herdr-worker-automation` legte fest, dass die Zeit nur auf Nachfrage auffaellt; „kein Auto-Stopp" bleibt
- Nachfolger: #98 und #182 koennen Rechte und Wecker mitnutzen; #254 braucht fuer Limen einen eigenen Weg

### Referenz-Dokumente
- `features/worker-rechte-in-code/discovery.md` - freigegebene Anforderungen, Doku-Quellen
- `archive/worker-job-ende-meldung/probe.md` - Beleg, dass Settings je Session greifen
- `archive/git-sperren-settings/probe/ergebnis.md` - Beleg, wie die Git-Muster greifen

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] In einem gestarteten Pane-Worker werden `git push`, `git -C . push` und Schreiben auf `INBOX.md` abgelehnt; belegt im Probelauf
- [ ] Derselbe Worker kann im Worktree schreiben, committen und den Hand-off-Block in die Datei legen und senden
- [ ] Mit Testfrist 1 Minute meldet sich der Orchestrator ohne „Stand?" und fragt den Menschen
- [ ] Nach dem Lauf sind `~/.claude/settings.json` und die Projekt-Settings unveraendert
- [ ] Eine Session aus `dtb:pane-start` startet ohne diese Sperren

---

## Offene Punkte

- Laesst sich der Git-Verwaltungsordner per `--add-dir` freigeben, obwohl er unter `.git` liegt? (Praxisprobe im Plan)
- Kommen `--settings` und Startzeile ueber `hc run` unter Windows unversehrt bei `claude` an? (Praxisprobe im Plan)
- Weckt ein Hintergrund-Befehl die Orchestrator-Session nach 30 Minuten zuverlaessig? (Praxisprobe im Plan)

---

**Erstellt mit:** `/dtb:feature-plan`
