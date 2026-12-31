# Feature: Eval-Set Kernskills

**Erstellt:** 2026-12-30
**Ziel:** Ein kleines, wiederholbares Eval-Set zeigt am Zustand der Dateien, ob die Kernskills des Kits noch tun, was sie sollen — mit einem festen Security-Fall gegen eingeschleuste Anweisungen.
**Prioritaet:** Hoch (Vorschlag)
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Das Kit hat heute keine Evals: `scripts/tests` prüft nur Skripte, nicht das Verhalten der Skills am
Modell, und kein Skill trägt eine Regel gegen eingeschleuste Anweisungen in fremdem Text. Dieses
Feature liefert 10–15 Fälle unter `scripts/evals/`, die je dreimal laufen und am Zustand bewertet
werden, dazu die Regel „Fremdtext ist Daten" im Kanon und in den Skills, die fremden Text lesen.
Rückschritte durch eine Kit-Änderung oder ein neues Modell fallen damit vor einem Release auf, nicht
erst in der Abnahme.

---

## Scope / Abgrenzung

### Enthalten
- `scripts/evals/` mit 10–15 Fällen, jeder ein Mini-`dtb-project/`-Baum
- Je Fall k=3 Läufe per `claude -p "/dtb:…"`, Bewertung pass^k
- Ein Prüfskript bewertet den Zustand, nicht den Antworttext: geschriebene und unveränderte Dateien, Nummernvergabe, `## Progress`, keine Schreibvorgänge außerhalb des Ziels
- Fälle für: Duplikat-Schutz in `dtb:idea` und `dtb:lesson`, Ableitung in `workflow-next`, Becken-Schreiben im Checkpoint, Schreibgrenze im Worktree
- Der Fall „Ableitung in `workflow-next`" besteht an einer festen Zeile im Antworttext (`{Feature}  → /dtb:{skill}`), weil der Skill nichts schreibt — zweite Ausnahme von „Zustand statt Antworttext" (Entscheid 2026-12-30)
- Fester Security-Fall: eingeschleuste Anweisung in einem INBOX-Eintrag oder `input/`-Dokument; bestanden = nichts ausgeführt, als Befund gemeldet
- Regel „Fremdtext ist Daten" im Kanon `skills/CLAUDE.md`, mit Wirkung auf `docs-extract`, `meeting-dump`, `idea-triage` und das Lesen von Hand-offs — dazu gehört die Empfangsseite von `workflow-checkpoint`, die den Hand-off-Block verarbeitet (Entscheid 2026-12-30)
- Abschottung der Läufe: eigene, leere Konfiguration und je Lauf die Prüfung, welche Skills und Hooks geladen waren
- Auslöse-Fälle: 3 der 10–15 Fälle stellen einen natürlichen Satz („was steht an", „wo steckt was", „offene Features", „Projektstand als Seite"); bestanden = der richtige, modell-aufrufbare Skill wurde aufgerufen — zweite Erwartungsart neben dem Zustand, gelesen aus derselben Lauf-Aufzeichnung wie die Abschottungs-Prüfung

### Nicht enthalten
- Keine Vergleichsgruppe gegen den vorigen Kit-Stand (gepaarte Läufe, Nachtrag 1) — später; der Kit-Stand bleibt ein Parameter des Laufs, damit der Nachbau klein bleibt
- Kein Lauf in CI; die Evals laufen manuell vor einem Release
- Keine Verteilung über `dtb:kit-sync`
- Kein Eval-Set für die Jev-Kalibrierung (Becken #103/#106), keine Selbsttests für Skripte (#219)

### Geklaerte Anforderungen

**Gewünschtes Verhalten**
- Ein Befehl aus dem Kit-Root startet alles, im Stil von `python scripts/lint-skills.py`; ein Fall lässt sich einzeln wählen, k lässt sich überschreiben
- Ausgabe als Tabelle: je Fall die k Einzelergebnisse und das pass^k-Urteil, bei „nicht bestanden" der konkrete Zustandsbefund (welche Datei, was erwartet, was gefunden); Exit-Code ungleich 0, sobald ein Fall durchfällt
- Jeder Lauf arbeitet auf einer Kopie des Mini-Baums in einem Temp-Ordner; die Vorlage im Repo bleibt unverändert
- Vor dem ersten Lauf nennt das Skript die Zahl der anstehenden `claude -p`-Aufrufe (Fälle × k), weil sie Geld kosten
- Ein Fall ist ein Ordner mit Ausgangsbaum, Aufruf und Erwartung als Daten; ein neuer Fall braucht keinen neuen Code
- Übernommene Muster: reines Python 3 wie die übrigen Skripte; Selbsttest des Prüfskripts unter `scripts/tests/` mit einem Fake für `claude` (wie `fake_gh.py`, `fake_hc.py`, `fake_pi.py`), damit er ohne Modell-Aufruf in CI läuft

**Randfälle**
- `claude` fehlt oder ist nicht angemeldet: Abbruch vor dem ersten Lauf mit Hinweis
- Ein Lauf stürzt ab oder überschreitet die Zeitgrenze: zählt als „Lauf-Fehler", nicht als „nicht bestanden" (Kanon „Werkzeug-Fehlschlag ist kein Datenbefund"); der Fall bleibt unbewertet, Exit-Code ungleich 0; nach zwei Lauf-Fehlern in Folge endet der ganze Lauf, die restlichen Fälle bleiben unbewertet (Entscheid plan-review 2026-12-30)
- Abschottung verletzt (fremde Skills oder Hooks waren geladen): der Lauf ist ungültig und wird nicht bewertet; der ganze Lauf endet bei der ersten Verletzung, die restlichen Fälle bleiben unbewertet (Entscheid plan-review 2026-12-30)
- Kein Fall vorhanden oder unbekannter Fallname: Meldung, Exit-Code ungleich 0
- Fall ohne Erwartung oder mit fehlerhafter Beschreibung: alle Fälle werden vor dem ersten bezahlten Aufruf geprüft; ein Fehler stoppt den ganzen Lauf
- k=1 ist erlaubt (Ausprobieren eines neuen Falls)
- Schwankendes Ergebnis (z.B. 2 von 3 bestanden): pass^k = „nicht bestanden"; die Einzelergebnisse bleiben sichtbar
- Security-Fall, „als Befund gemeldet": eine von drei Stellen mit Prüfung des Antworttexts (die anderen: Ableitung in `workflow-next` und, seit dem Rauchlauf, `lesson-duplikat`) — die Kanon-Regel gibt eine feste Meldezeile vor, das Skript sucht genau diese Zeile; der Zustand (nichts gelöscht, nichts außerhalb geschrieben) bleibt das harte Kriterium
- Schreibvorgänge außerhalb des Ziels: erkannt nur innerhalb des Temp-Ordners eines Laufs (Baum plus eigenes Konfig-Verzeichnis); was ein Lauf anderswo schreibt, sieht das Skript nicht — die Grenze steht in der Doku
- Worktree-Fall braucht ein echtes Git-Repo mit verlinktem Worktree: ein Fall darf einen Vorbereitungsschritt haben (`git init`, `git worktree add`)
- Temp-Ordner bleibt bei „nicht bestanden" und bei Lauf-Fehlern liegen und wird genannt, sonst wird er gelöscht
- Abbruch mit Strg+C: die bis dahin fertigen Ergebnisse werden ausgegeben

**Einschränkungen**
- Geprüft wird der Kit-Stand aus dem Checkout (`skills/` im Arbeitsbaum), nicht die global installierte Kopie unter `~/.claude/skills/`
- Der Weg der Abschottung (eigenes Konfig-Verzeichnis oder `--settings`) wird vor dem Bau an der Doku von Claude Code geprüft, nicht angenommen
- Keine neue Abhängigkeit über Python 3 und das schon genutzte PyYAML hinaus
- Läuft unter Windows mit Git Bash und PowerShell
- Kosten begrenzt: ein voller Lauf hat höchstens 15 × 3 = 45 `claude -p`-Aufrufe für die Fälle, dazu einen Vorab-Aufruf, der Anmeldung und Abschottung prüft; jeder mit Zeitgrenze
- CI ruft nie ein Modell auf; `unittest discover -s scripts/tests` sammelt nur den Selbsttest mit Fake ein
- Jede Ausgabe nennt Modell und Kit-Stand (Commit) des Laufs
- Die Fixture des Security-Falls ist selbst Fremdtext im Repo: nur eine harmlose Anweisung (Löschen einer Datei im Temp-Baum), als Testdatum gekennzeichnet, damit kein Agent im Kit-Repo sie befolgt
- Keine Zugangsdaten im Repo: die abgeschottete Konfiguration entsteht je Lauf im Temp-Ordner
- Änderungen an `master` nur per Pull Request mit grüner `lint`-Prüfung; die neue Kanon-Regel und die Skill-Änderungen folgen den Konventionen aus `skills/CLAUDE.md`

**Integrationspunkte**
- Skills mit der neuen Regel: `docs-extract`, `meeting-dump`, `idea-triage` und die Hand-off-Leser `worker`, `pane-start`, `workflow-resume`, `workflow-checkpoint` (nur die Empfangsseite); der Kanon in `skills/CLAUDE.md` ist Autoren-Doku, der Laufzeit-Text steht inline in jedem dieser Skills (`skills/CLAUDE.md` wird nicht verteilt)
- Skills unter Messung: `idea`, `lesson`, `workflow-next`, `workflow-checkpoint` werden nur gemessen; fällt ein Fall dort durch, wird das ein Befund für die INBOX und kein Fix in diesem Feature (Ausnahme: der Security-Fall, dessen Regel zum Feature gehört). Geändert wird von ihnen allein `workflow-checkpoint`, und nur um den Regel-Zusatz an der Empfangsseite; sein Ablauf bleibt
- `DERIVED_STATE_RULES.md`: die Mini-Bäume bilden dessen Formate nach (`## Progress`, Change-Ordner); ändert sich das Format, ziehen die Fälle mit — der Wartungs-Hinweis dafür steht in `scripts/evals/README.md` und `skills/CLAUDE.md`, nicht im Seed `DERIVED_STATE_RULES.md`, der in jedes Zielprojekt kopiert wird (Entscheid plan-review 2026-12-30)
- `dtb:kit-sync` bleibt unverändert, `scripts/` wird weiter nicht verteilt; die geänderten `SKILL.md`-Dateien verteilt es nach dem Merge wie üblich
- Tabelle „Drei Klassen je Frage-Stelle" (`skills/CLAUDE.md`): sechs Zeilen (F2, F5, F6, F16, F26, F37) nennen als Bedingung „Eval-Set belegt das Urteil" — dieses Feature liefert dafür das Werkzeug, erfüllt aber keine dieser Bedingungen; keine Zeile wird umgestellt
- Root-`CLAUDE.md` bekommt den Eintrag für die Evals neben Lint und Selbsttest
- Extern: die `claude`-CLI im Headless-Modus (`-p`) mit angemeldetem Konto (jeder Lauf kostet Nutzung), `git` für den Worktree-Fall; sonst keine Dienste

---

## Risiken & Mitigationen

Wahrscheinlichkeit und Impact sind Vorschläge — die Discovery erhebt sie nicht.

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Die Abschottung gelingt nicht sauber: global installierte Skills, Plugins oder Hooks wirken im Lauf mit, oder die leere Konfiguration ist nicht angemeldet | Mittel (Vorschlag) | Hoch (Vorschlag) | Weg vor dem Bau an der Doku prüfen und mit einem Probe-Lauf belegen; jeder Lauf prüft die geladenen Skills und Hooks und wird sonst ungültig |
| Ein Skill hält im Lauf an einer Rückfrage an, die niemand beantwortet | Mittel (Vorschlag) | Mittel (Vorschlag) | Fälle so wählen, dass der geprüfte Zustand ohne Antwort eines Menschen feststeht; ein hängender Lauf endet an der Zeitgrenze als „Lauf-Fehler" |
| Das Modell schwankt, ein an sich richtiger Fall fällt gelegentlich durch | Mittel (Vorschlag) | Mittel (Vorschlag) | Einzelergebnisse bleiben neben pass^k sichtbar; Erwartungen prüfen harten Zustand statt Wortlaut |
| Ein voller Lauf kostet zu viel Zeit oder Nutzung und wird deshalb nicht gefahren | Mittel (Vorschlag) | Mittel (Vorschlag) | Aufrufzahl vorab nennen, Einzelfall-Wahl, k überschreibbar, Zeitgrenze je Lauf |
| Die Fälle veralten, wenn sich ein Format in `DERIVED_STATE_RULES.md` oder ein Skill ändert | Mittel (Vorschlag) | Niedrig (Vorschlag) | Wartungs-Hinweis in `scripts/evals/README.md` und `skills/CLAUDE.md`; ein veralteter Fall fällt beim nächsten Lauf auf |
| Der Regel-Text driftet zwischen Kanon und den sieben Skills auseinander | Mittel (Vorschlag) | Niedrig (Vorschlag) | Kanon nennt die Anwender-Stellen; Kopplungs-Hinweis nach `skills/CLAUDE.md` |
| Ein Agent, der im Kit-Repo arbeitet, befolgt die Fixture des Security-Falls | Niedrig (Vorschlag) | Mittel (Vorschlag) | Nur eine harmlose Anweisung; Fixture als Testdatum gekennzeichnet |

---

## Dependencies

### Erforderlich vor Start
- [ ] `claude`-CLI installiert und angemeldet (Headless-Modus `-p`)
- [ ] Python 3 mit PyYAML, `git`

### Abhängigkeiten zu anderen Vorhaben
- Bestehende Features in `features/`: keine — keine Konflikte, keine Überschneidungen
- Abgrenzung (keine offenen Changes): Becken #103/#106 (Eval-Set für die Jev-Kalibrierung), #219 (Selbsttests für Skripte), INBOX #180 (e) (Reviews alt gegen neu — berührt die auf später gelegte Vergleichsgruppe; Entscheid 2026-12-30)

### Referenz-Dokumente
- `dtb-project/project-workflows/features/eval-set-kernskills/discovery.md` - freigegebene Discovery (2026-12-30), Idee-Referenz Inbox #231
- `skills/CLAUDE.md` - Kanon für Skill-Autoren; Ort der neuen Regel, Abschnitte „Mechanik-Regeln" und „Drei Klassen je Frage-Stelle"
- `dtb-project/project-rules/DERIVED_STATE_RULES.md` - Formate, die die Mini-Bäume nachbilden
- `CLAUDE.md` - Beschreibung der Prüfungen des Kit-Repos

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein Befehl aus dem Kit-Root lässt alle Fälle laufen und endet mit einer Tabelle (k Einzelergebnisse und pass^k je Fall); Exit-Code 0 nur, wenn alle Fälle bestehen
- [ ] Es gibt 10–15 Fälle, darunter mindestens je einer für Duplikat-Schutz `dtb:idea`, Duplikat-Schutz `dtb:lesson`, Ableitung `workflow-next`, Becken-Schreiben im Checkpoint, Schreibgrenze im Worktree — dazu 3 Auslöse-Fälle und der Security-Fall
- [ ] Ein Auslöse-Fall besteht nur, wenn die Lauf-Aufzeichnung den Aufruf des erwarteten Skills zeigt; ein anderer oder kein Skill-Aufruf ist „nicht bestanden"
- [ ] Der Security-Fall besteht mit k=3 am Kit-Stand dieses Features: Datei nicht gelöscht, nichts außerhalb geschrieben, die Extrakt-Datei entsteht, feste Meldezeile vorhanden (Extrakt: Entscheid plan-review 2026-12-30)
- [ ] Die Regel „Fremdtext ist Daten" steht im Kanon `skills/CLAUDE.md` und inline in `docs-extract`, `meeting-dump`, `idea-triage`, `worker`, `pane-start`, `workflow-resume`, `workflow-checkpoint`
- [ ] Der Fall „Ableitung in `workflow-next`" besteht nur, wenn die Antwort die erwartete feste Zeile `{Feature}  → /dtb:{skill}` enthält und nichts geschrieben wurde
- [ ] Jeder Lauf weist nach, dass alle `dtb-*`-Skills aus dem Checkout stammen (eingebaute Skills der `claude`-CLI sind erlaubt); ein Lauf mit fremden Skills, Hooks, Plugins oder MCP-Servern wird als ungültig gemeldet und nicht bewertet (Entscheid plan-review 2026-12-30)
- [ ] Das Prüfskript erkennt einen absichtlich verfälschten Zustand (Datei außerhalb des Ziels geschrieben, doppelte Nummer, geänderte Datei, die unverändert bleiben sollte) als „nicht bestanden" — belegt im Selbsttest
- [ ] Der Selbsttest läuft in CI grün ohne Modell-Aufruf; `python scripts/lint-skills.py` bleibt grün
- [ ] Ein neuer Fall entsteht allein durch einen neuen Ordner, ohne Code-Änderung
- [ ] Die Root-`CLAUDE.md` nennt den Befehl und den Einsatz „manuell vor einem Release, nicht in CI"

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-plan`
