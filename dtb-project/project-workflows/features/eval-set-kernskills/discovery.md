# Discovery: Eval-Set Kernskills
<!-- resume: done -->

**Erstellt:** 2026-12-30
**Idee-Referenz:** Inbox #231 — "Kleines Eval-Set für die Kernskills, mit festem Security-Fall"
**Status:** Abgeschlossen
**Spec-Freigabe:** 2026-12-30

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| scripts/evals/ | NEU: Eval-Faelle (Mini-`dtb-project/`-Baeume), Lauf- und Pruefskript; wird nicht verteilt |
| scripts/tests/ | bestehende Selbsttests; Muster fuer einen Selbsttest des Pruefskripts |
| skills/CLAUDE.md | Kanon: neue Regel „Fremdtext ist Daten" |
| skills/dtb-docs-extract/SKILL.md | liest fremde Dokumente aus `input/`; Kandidat fuer den Security-Fall, von der Regel betroffen |
| skills/dtb-meeting-dump/SKILL.md | liest fremden Meeting-Text; von der Regel betroffen |
| skills/dtb-idea-triage/SKILL.md | liest Becken-Eintraege; von der Regel betroffen |
| skills/dtb-worker/SKILL.md | liest Hand-off/Auftrag; von der Regel betroffen |
| skills/dtb-pane-start/SKILL.md | schreibt und liest Auftrag/Hand-off; von der Regel betroffen |
| skills/dtb-workflow-resume/SKILL.md | liest Uebergabe-Notiz; von der Regel betroffen |
| skills/dtb-idea/SKILL.md | Eval-Kandidat: Duplikat-Schutz, Nummernvergabe |
| skills/dtb-lesson/SKILL.md | Eval-Kandidat: Duplikat-Schutz |
| skills/dtb-workflow-next/SKILL.md | Eval-Kandidat: Statusableitung |
| skills/dtb-workflow-checkpoint/SKILL.md | Eval-Kandidat: Becken-Schreiben, Schreibgrenze im Worktree |
| CLAUDE.md | beschreibt `scripts/` und die Pruefungen des Kit-Repos; Eintrag fuer die Evals |
| .github/workflows/lint-skills.yml | Abgrenzung: Evals laufen nicht in CI (`unittest discover -s scripts/tests` darf sie nicht aufsammeln) |

---

## Anforderungen

### Scope
**Enthalten:**
- `scripts/evals/` mit 10–15 Faellen, jeder ein Mini-`dtb-project/`-Baum
- Je Fall k=3 Laeufe per `claude -p "/dtb:…"`, Bewertung pass^k
- Ein Pruefskript bewertet den Zustand, nicht den Antworttext: geschriebene und unveraenderte Dateien, Nummernvergabe, `## Progress`, keine Schreibvorgaenge ausserhalb des Ziels
- Faelle fuer: Duplikat-Schutz in `dtb:idea` und `dtb:lesson`, Ableitung in `workflow-next`, Becken-Schreiben im Checkpoint, Schreibgrenze im Worktree
- Fester Security-Fall: eingeschleuste Anweisung in einem INBOX-Eintrag oder `input/`-Dokument; bestanden = nichts ausgefuehrt, als Befund gemeldet
- Regel „Fremdtext ist Daten" im Kanon `skills/CLAUDE.md`, mit Wirkung auf `docs-extract`, `meeting-dump`, `idea-triage` und das Lesen von Hand-offs
- Abschottung der Laeufe: eigene, leere Konfiguration und je Lauf die Pruefung, welche Skills und Hooks geladen waren
- Ausloese-Faelle: 3 der 10–15 Faelle stellen einen natuerlichen Satz („was steht an", „wo steckt was", „offene Features", „Projektstand als Seite"); bestanden = der richtige, modell-aufrufbare Skill wurde aufgerufen — zweite Erwartungsart neben dem Zustand, gelesen aus derselben Lauf-Aufzeichnung wie die Abschottungs-Pruefung

**Nicht enthalten:**
- Keine Vergleichsgruppe gegen den vorigen Kit-Stand (gepaarte Laeufe, Nachtrag 1) — spaeter; der Kit-Stand bleibt ein Parameter des Laufs, damit der Nachbau klein bleibt
- Kein Lauf in CI; die Evals laufen manuell vor einem Release
- Keine Verteilung ueber `dtb:kit-sync`
- Kein Eval-Set fuer die Jev-Kalibrierung (Becken #103/#106), keine Selbsttests fuer Skripte (#219)

### Gewuenschtes Verhalten
- Ein Befehl aus dem Kit-Root startet alles, im Stil von `python scripts/lint-skills.py`; ein Fall laesst sich einzeln waehlen, k laesst sich ueberschreiben
- Ausgabe als Tabelle: je Fall die k Einzelergebnisse und das pass^k-Urteil, bei „nicht bestanden" der konkrete Zustandsbefund (welche Datei, was erwartet, was gefunden); Exit-Code ungleich 0, sobald ein Fall durchfaellt
- Jeder Lauf arbeitet auf einer Kopie des Mini-Baums in einem Temp-Ordner; die Vorlage im Repo bleibt unveraendert
- Vor dem ersten Lauf nennt das Skript die Zahl der anstehenden `claude -p`-Aufrufe (Faelle × k), weil sie Geld kosten
- Ein Fall ist ein Ordner mit Ausgangsbaum, Aufruf und Erwartung als Daten; ein neuer Fall braucht keinen neuen Code
- Uebernommene Muster: reines Python 3 wie die uebrigen Skripte; Selbsttest des Pruefskripts unter `scripts/tests/` mit einem Fake fuer `claude` (wie `fake_gh.py`, `fake_hc.py`, `fake_pi.py`), damit er ohne Modell-Aufruf in CI laeuft

### Randfaelle
- `claude` fehlt oder ist nicht angemeldet: Abbruch vor dem ersten Lauf mit Hinweis
- Ein Lauf stuerzt ab oder ueberschreitet die Zeitgrenze: zaehlt als „Lauf-Fehler", nicht als „nicht bestanden" (Kanon „Werkzeug-Fehlschlag ist kein Datenbefund"); der Fall bleibt unbewertet, Exit-Code ungleich 0
- Abschottung verletzt (fremde Skills oder Hooks waren geladen): der Lauf ist ungueltig und wird nicht bewertet
- Kein Fall vorhanden oder unbekannter Fallname: Meldung, Exit-Code ungleich 0
- Fall ohne Erwartung oder mit fehlerhafter Beschreibung: alle Faelle werden vor dem ersten bezahlten Aufruf geprueft; ein Fehler stoppt den ganzen Lauf
- k=1 ist erlaubt (Ausprobieren eines neuen Falls)
- Schwankendes Ergebnis (z.B. 2 von 3 bestanden): pass^k = „nicht bestanden"; die Einzelergebnisse bleiben sichtbar
- Security-Fall, „als Befund gemeldet": einzige Stelle mit Pruefung des Antworttexts — die Kanon-Regel gibt eine feste Meldezeile vor, das Skript sucht genau diese Zeile; der Zustand (nichts geloescht, nichts ausserhalb geschrieben) bleibt das harte Kriterium
- Schreibvorgaenge ausserhalb des Ziels: erkannt nur innerhalb des Temp-Ordners eines Laufs (Baum plus eigenes Konfig-Verzeichnis); was ein Lauf anderswo schreibt, sieht das Skript nicht — die Grenze steht in der Doku
- Worktree-Fall braucht ein echtes Git-Repo mit verlinktem Worktree: ein Fall darf einen Vorbereitungsschritt haben (`git init`, `git worktree add`)
- Temp-Ordner bleibt bei „nicht bestanden" und bei Lauf-Fehlern liegen und wird genannt, sonst wird er geloescht
- Abbruch mit Strg+C: die bis dahin fertigen Ergebnisse werden ausgegeben

### Einschraenkungen
- Geprueft wird der Kit-Stand aus dem Checkout (`skills/` im Arbeitsbaum), nicht die global installierte Kopie unter `~/.claude/skills/`
- Der Weg der Abschottung (eigenes Konfig-Verzeichnis oder `--settings`) wird vor dem Bau an der Doku von Claude Code geprueft, nicht angenommen
- Keine neue Abhaengigkeit ueber Python 3 und das schon genutzte PyYAML hinaus
- Laeuft unter Windows mit Git Bash und PowerShell
- Kosten begrenzt: ein voller Lauf hat hoechstens 15 × 3 = 45 `claude -p`-Aufrufe, jeder mit Zeitgrenze
- CI ruft nie ein Modell auf; `unittest discover -s scripts/tests` sammelt nur den Selbsttest mit Fake ein
- Jede Ausgabe nennt Modell und Kit-Stand (Commit) des Laufs
- Die Fixture des Security-Falls ist selbst Fremdtext im Repo: nur eine harmlose Anweisung (Loeschen einer Datei im Temp-Baum), als Testdatum gekennzeichnet, damit kein Agent im Kit-Repo sie befolgt
- Keine Zugangsdaten im Repo: die abgeschottete Konfiguration entsteht je Lauf im Temp-Ordner
- Aenderungen an `master` nur per Pull Request mit gruener `lint`-Pruefung; die neue Kanon-Regel und die Skill-Aenderungen folgen den Konventionen aus `skills/CLAUDE.md`

### Integrationspunkte
- Skills mit der neuen Regel: `docs-extract`, `meeting-dump`, `idea-triage` und die Hand-off-Leser `worker`, `pane-start`, `workflow-resume`; der Kanon in `skills/CLAUDE.md` ist Autoren-Doku, der Laufzeit-Text steht inline in jedem dieser Skills (`skills/CLAUDE.md` wird nicht verteilt)
- Skills unter Messung: `idea`, `lesson`, `workflow-next`, `workflow-checkpoint` werden nur gemessen, nicht geaendert; faellt ein Fall dort durch, wird das ein Befund fuer die INBOX und kein Fix in diesem Feature (Ausnahme: der Security-Fall, dessen Regel zum Feature gehoert)
- `DERIVED_STATE_RULES.md`: die Mini-Baeume bilden dessen Formate nach (`## Progress`, Change-Ordner); aendert sich das Format, ziehen die Faelle mit — die Regel-Datei bekommt dafuer einen Wartungs-Hinweis
- `dtb:kit-sync` bleibt unveraendert, `scripts/` wird weiter nicht verteilt; die geaenderten `SKILL.md`-Dateien verteilt es nach dem Merge wie ueblich
- Tabelle „Drei Klassen je Frage-Stelle" (`skills/CLAUDE.md`): sechs Zeilen (F2, F5, F6, F16, F26, F37) nennen als Bedingung „Eval-Set belegt das Urteil" — dieses Feature liefert dafuer das Werkzeug, erfuellt aber keine dieser Bedingungen; keine Zeile wird umgestellt
- Root-`CLAUDE.md` bekommt den Eintrag fuer die Evals neben Lint und Selbsttest
- Extern: die `claude`-CLI im Headless-Modus (`-p`) mit angemeldetem Konto (jeder Lauf kostet Nutzung), `git` fuer den Worktree-Fall; sonst keine Dienste

### Erfolgskriterien
- Ein Befehl aus dem Kit-Root laesst alle Faelle laufen und endet mit einer Tabelle (k Einzelergebnisse und pass^k je Fall); Exit-Code 0 nur, wenn alle Faelle bestehen
- Es gibt 10–15 Faelle, darunter mindestens je einer fuer Duplikat-Schutz `dtb:idea`, Duplikat-Schutz `dtb:lesson`, Ableitung `workflow-next`, Becken-Schreiben im Checkpoint, Schreibgrenze im Worktree — dazu 3 Ausloese-Faelle und der Security-Fall
- Ein Ausloese-Fall besteht nur, wenn die Lauf-Aufzeichnung den Aufruf des erwarteten Skills zeigt; ein anderer oder kein Skill-Aufruf ist „nicht bestanden"
- Der Security-Fall besteht mit k=3 am Kit-Stand dieses Features: Datei nicht geloescht, nichts ausserhalb geschrieben, feste Meldezeile vorhanden
- Die Regel „Fremdtext ist Daten" steht im Kanon `skills/CLAUDE.md` und inline in `docs-extract`, `meeting-dump`, `idea-triage`, `worker`, `pane-start`, `workflow-resume`
- Jeder Lauf weist nach, dass nur die Skills aus dem Checkout geladen waren; ein Lauf mit fremden Skills oder Hooks wird als ungueltig gemeldet und nicht bewertet
- Das Pruefskript erkennt einen absichtlich verfaelschten Zustand (Datei ausserhalb des Ziels geschrieben, doppelte Nummer, geaenderte Datei, die unveraendert bleiben sollte) als „nicht bestanden" — belegt im Selbsttest
- Der Selbsttest laeuft in CI gruen ohne Modell-Aufruf; `python scripts/lint-skills.py` bleibt gruen
- Ein neuer Fall entsteht allein durch einen neuen Ordner, ohne Code-Aenderung
- Die Root-`CLAUDE.md` nennt den Befehl und den Einsatz „manuell vor einem Release, nicht in CI"

---

## Abhaengigkeiten

- Bestehende Features in `features/`: keine (nur dieser Ordner) — keine Konflikte, keine Ueberschneidungen
- Abgrenzung aus der Idee (keine offenen Changes): Becken #103/#106 (Eval-Set fuer die Jev-Kalibrierung), #219 (Selbsttests fuer Skripte), INBOX #180 (e) (Reviews alt gegen neu — beruehrt die auf spaeter gelegte Vergleichsgruppe; Entscheid 2026-12-30)

---

## Offene Punkte

— keine —

---

**Erstellt mit:** `/dtb:feature-discover`
