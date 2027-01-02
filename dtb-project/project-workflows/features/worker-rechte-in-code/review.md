# Review-Snapshot: worker-rechte-in-code
Scope: 13 Dateien aus 5 Commits (`skills/dtb-worker/SKILL.md`, `rechte.py`, 2 Selbsttests, `dtb-pane-start`, `dtb-project-init`, 3 Seiten unter `skills/docs/`, `CLAUDE.md`, `workflow.config.yaml`, `probe.md`, `probe/aufbau.py`) · Geprueft bis: `9cfe41c` · Datum: 2027-01-02
Gesamt-Verdikt: NEEDS ATTENTION

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | WARNING |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-worker/SKILL.md:361 — In Projekten mit dem Settings-Seed des Kits (`settings.json:78`, `defaultMode: default`) haengt jeder Tab-Worker schon am Lesen der Auftragsdatei (belegt in probe.md). Die Abnahme lief ohne diesen Wert, kein Skill-Text nennt ihn.
Fix: Option A (Empfehlung): Vorbedingung 4 prueft `.claude/settings.json` und `.claude/settings.local.json` auf `"defaultMode": "default"` und gibt eine Warnzeile mit Grund und Abhilfe aus, kein Abbruch. Option B: `rechte.py` setzt `defaultMode: auto` in der Rechte-Datei; der Worker laeuft dann ohne Handgriff, braucht aber eine neue Probe im echten Tab und legt den Modus fuer den Menschen fest.
Decision: FIXED

### F2 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-worker/rechte.py:42 — Die Sperre fuer Pull Requests trifft nur `gh pr create*` und `gh pr merge*`. `gh pr new` (eingebauter Alias) und `gh pr -R {repo} merge` laufen durch; beide Formen per `gh`-Hilfe bestaetigt, in der Luecken-Liste fehlen sie.
Fix: `gh pr new*`, `gh pr -* create*`, `gh pr -* new*` und `gh pr -* merge*` in `BEFEHLE` und in die Hand-Liste von `scripts/tests/test_rechte.py` aufnehmen, danach `test_rechte.py` laufen lassen.
Decision: FIXED

### F3 — Plan Adherence — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:682 — Der Block der Stand-Pruefung endet bei `HC-FEHLT`, bevor er die Hand-off-Datei prueft. Ausgang (c) verlaesst sich aber darauf: Faellt `hc` aus, heisst es „Zeit ist um", obwohl der Hand-off in der Datei liegt.
Fix: Im Block zuerst die Hand-off-Datei pruefen, danach `hc ls`.
Decision: FIXED

### F4 — Architecture — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:568 — Ob ein Wecker laeuft und ab wann die Frist zaehlt, steht nur im Chatverlauf. Nach `/clear` gilt eine verlaengerte Frist als abgelaufen und ein zweiter Wecker startet; direkt nach dem Start kann ein alter Wecker eine neue Frist verkuerzen.
Fix: Option A (Empfehlung): Der Wecker-Block schreibt Startzeit und Kennung nach `{G}/dtb-frist`; ein ueberholter Wecker endet still mit eigenem Exit-Code, die Stand-Pruefung liest dieselbe Datei. Aendert Wecker-Block, Ausgang (c), Stand-Pruefung Punkt 4, Aufraeum-Hinweis und `scripts/tests/test_wecker.py`, danach `test_wecker.py` laufen lassen. Option B: Nur die Grenze im Abschnitt Wecker nennen; Folge ist hoechstens eine Meldung zu viel.
Decision: FIXED

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:479 — Steht beim Start die Vertrauensfrage im Tab, gilt `RECHTE-UNBELEGT` als normal und soll nach der Antwort neu geprueft werden. Niemand loest diese Pruefung aus: Fehlende Sperren fielen beim ersten Worker je Repo nicht auf.
Fix: Der Block der Stand-Pruefung gibt fuer Arbeitsplaetze mit `dtb-rechte.json` zusaetzlich `RECHTE-AKTIV` oder `RECHTE-UNBELEGT` aus; bei unbelegt folgt die vorhandene Warnzeile als Hinweiszeile.
Decision: FIXED

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:272 — Die Regeln lesen auch Text in Anfuehrungszeichen (probe.md Nr. 59). Schreibt der Worker „git push wurde abgelehnt" in seine WORKER-MELDUNG, koennte auch diese Zeile abgelehnt werden, und der Rueckkanal bliebe stumm (Vermutung, fuer eine Zuweisung nicht geprobt).
Fix: Im Auftrag die Meldung wie den Hand-off per Heredoc in eine eigene Datei (`{G}/dtb-meldung.md`) schreiben und aus ihr senden; Heredoc-Text laeuft durch (probe.md Nr. 58). Aufraeum-Hinweis nennt die Datei mit.
Decision: FIXED

### F7 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:711 — Ausgang (c) ruft die Stand-Pruefung auf, deren Punkt 4 wieder die Meldung aus Ausgang (c) verlangt. Punkt 4 fragt nicht nach dem Hand-off: „Stand?" meldet auch fuer laengst uebergebene Arbeit „Frist abgelaufen — du entscheidest".
Fix: Punkt 4 gilt nur, wenn kein Hand-off vorliegt und das Terminal nicht beendet ist; Ausgang (c) verweist auf „Stand-Pruefung, Punkte 1 bis 3, ohne deren Ausgabe".
Decision: FIXED

### F8 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:756 — Ausgang (c) verbietet einen Auswahldialog, weil er die Hand-offs aller Worker abweist. Die Frage „Worker fertig — Diff ansehen?" ist weiter genau so ein Dialog, auch in der Warteschlange (Zeile 894). Bei zwei Workern wird der zweite Hand-off abgewiesen; die Datei faengt ihn auf.
Fix: Option A (Empfehlung): Solange noch ein anderer Worker laeuft, kommt die Frage als Textnachricht, sonst als Auswahlfrage; F82 in `skills/docs/frage-stellen.md` mitziehen. Option B: Dialog lassen und mit einem Satz begruenden, dass die Hand-off-Datei und der Wecker den Fall auffangen.
Decision: FIXED

### F9 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-worker/SKILL.md:290 — Die Luecken-Liste klingt, als sei Schreiben per Shell auf zentrale Dateien ganz gesperrt. Geprobt sind nur `>>`, `echo` und `Add-Content`; `git mv`, `git checkout -- {datei}` und `git apply` sind ungeprueft.
Fix: In der Liste ergaenzen, dass die Sperre auf zentrale Dateien nur bei erkannten Schreibbefehlen und Umleitungen greift und Dateioperationen von git ungeprueft sind.
Decision: FIXED

### F10 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-worker/SKILL.md:563 — Scheitert `hc send` bei „weiter" oder „abschliessen", bleibt offen, ob der neue Wecker trotzdem startet. Ohne ihn liefe der Worker ohne Frist weiter.
Fix: Einen Satz ergaenzen: Der neue Wecker startet in jedem Fall, auch wenn das Senden scheitert.
Decision: FIXED
