# Workflow-Status: claude-code-workflow-kit

**Letztes Update:** 2027-01-02
**Letzter Session-Log:** `dtb-project/project-changelog/2027-01/2027-01-02.md`

---

## Status (generiert aus Artefakten — nicht manuell editieren)

| Item | Status (abgeleitet) | Fortschritt | Naechster Schritt |
|------|---------------------|-------------|-------------------|
| grosse-skills-aufteilen | Abgenommen | 23/23 | /dtb:archive |

---

## Kontext (manuell)

| Kennzahl | Wert |
|----------|------|
| **Blocker** | Keine |
| **Notizen** | Kit-Umbau (#259): Etappe 1 und 2 sind abgeschlossen, Etappe 3 läuft: #231 (Eval-Set), #235 (Kopplungen prüfen) und #181 (Skills ausmisten) sind fertig, #219 (große Skills aufteilen) mit dem ersten Skill, `dtb:workflow-checkpoint`; die übrigen fünf stehen als #310 bis #314 in der INBOX. #234 (`skills/CLAUDE.md` aufteilen) ist jetzt frei. #301: 1 von 2 spät bemerkten falschen Annahmen bis zur Rücknahme. Plan in `../mega.dev/lessons/kit-landkarte.md`. Das Kit kommt nur noch per Pull Request auf `master` |

---

## Offene Aufgaben

- [ ] **#301: weiter nachmessen, spätestens 2027-01-31** — Kontext: erste Messung am 2027-01-01 an #235: 1 Antwort in der Discovery (dazu eine Verständnisfrage von Damian), keine falsche Freigabe, 1 spät bemerkte falsche Annahme (25 statt 26 Hinweise, bemerkt im plan-review; Wertung bestätigt von Damian). #181 (2027-01-01) und #219 (2027-01-01) sind noch nicht ausgezählt. Rücknahme bei einer falschen Freigabe oder der zweiten spät bemerkten falschen Annahme; nach dem 2027-01-31 sind die Sitzungs-Protokolle gelöscht (`archive/discovery-buendeln/probe-protokoll.md` → Hand-off) (seit 2027-01-01)
- [ ] **#301, #235, #181 und #219: `/dtb:kit-sync sync` auf den anderen Rechnern** — Kontext: geändert sind durch #301 `feature-discover`, `feature-plan`, `feature-fast` und `impl-plan`, durch #235 zwölf Skills (Anker-Hinweise, Check 8 in `project-health`), durch #181 dreizehn, durch #219 elf Dateien und fünf neue Teil-Dateien des Checkpoints; dort `sync` zweimal starten, weil erst der zweite Lauf die Teil-Dateien mitbringt, und erst nach einem echten Checkpoint und einem „Ende“ mit der neuen Fassung auf diesem Rechner; fünf entfernte Skills erscheinen dort als „verwaist“ → entfernen; auf diesem Rechner am 2027-01-02 installiert, 57 von 57 synchron (seit 2027-01-01)
- [ ] **#301: entscheiden, ob nach dem Ok erkennbar bleibt, was Claude angenommen hatte** — Kontext: Rollen-Frage aus dem plan-review, unbeantwortet; heute nein, die Marken „(Vorschlag)“ verschwinden mit der Freigabe (seit 2027-01-01)
- [ ] **#301: S7 in Lauf B großzügig gezählt** — Kontext: erste Sitzung, der Entwurf regelt „Tab nicht gefunden oder belegt“, nicht ausdrücklich „Tab lässt sich nicht schließen“ (`archive/discovery-buendeln/probe-protokoll.md`, „Fehlende Stellen: 0“) (seit 2027-01-01)
- [ ] **#301: Probe-Ordner löschen** — Kontext: 42 Ordner `dtb-eval-*` im lokalen Temp-Ordner (23 davon aus den Probeläufen des impl-review, `dtb-eval-xxs3xyp3` aus #181), können laut Hand-off weg, sobald niemand die Mitschriften mehr braucht (seit 2027-01-01)
- [ ] **Becken #47, #277 und #269 nach #301 nachziehen** — Kontext: #47 ist gelöst; #277 für die Discovery erledigt, für andere Skills offen; #269 ergänzen: `workflow-next`, `pane-start` und die Regel „Change fehlt“ in `DERIVED_STATE_RULES.md` führen bei einem Entwurf ohne Freigabe jetzt in die neue Sperre von `feature-plan`; bei der nächsten `/dtb:idea-triage` (seit 2027-01-01)
- [ ] **#235: Restpunkte** — Kontext: `dtb:pane-start` verweist auf den Titel „#### Hinweg: Start-Sequenz“ in `dtb:worker`, weder Register noch Hinweis warnen vor einer Umbenennung (Finding unter dem Cap, Lücke bestand schon vorher); `archive/kopplungen-pruefen/discovery.md` nennt noch 25 Hinweise in 10 Skills statt 26 in 11 (seit 2027-01-01)
- [ ] **#219: ein echtes „Ende“ im Worktree mit der installierten Fassung abwarten** — Kontext: der Checkpoint im Haupt-Checkout lief am 2027-01-02 als erster echter Lauf der neuen Fassung; das „Ende“ von #219 lief noch vor der Installation; erst danach die übrigen Rechner; Abbruch und Notausgang in `features/grosse-skills-aufteilen/plan.md` → „Rueckweg“ (seit 2027-01-02)
- [ ] **#219: ersten echten Abbau mit der neuen Fassung prüfen** — Kontext: nach den Review-Korrekturen nur bis zur Abfrage `stand` belegt; der Abbau des Arbeitsplatzes von #219 läuft am Ende des Checkpoints vom 2027-01-02, nach dem Commit dieser Datei; klappt er, beim nächsten Checkpoint abhaken (seit 2027-01-02)
- [ ] **#219: Restpunkte** — Kontext: `abbau.md` Zeile 20 trägt noch doppelte Anführungszeichen um `{root}`; drei Review-Findings unter dem Cap am Ende von `review.md` (Submodul-Zeiger fehlt in `pfade`, §1.2 nennt die Kurzform in `worktree.md` nicht als Spiegel, Hinweis zu `produces` fehlt beim Checkpoint); im normalen Lauf nur 22 B Luft (44.978 von 45.000 B), jede Ergänzung braucht eine Kürzung oder eine Entscheidung und danach neue Messungen; CRLF in den Testbäumen unter `scripts/evals/faelle`; das Dashboard entsteht vor dem Abbau und zeigt den abgebauten Arbeitsplatz bis zum nächsten Lauf (seit 2027-01-02)
- [ ] **#219: Temp-Ordner und Hilfsskripte löschen** — Kontext: `dtb-eval-huy8j7ci`, `dtb-eval-j_chmjqx` und `dtb-eval-pfgnlnt7` im lokalen Temp-Ordner; Scratchpads der Sitzungen `142802092526`, `995210977857` (`werkzeug`), `091838494621` und `913514138557`, können laut Hand-off weg (seit 2027-01-02)
- [ ] **Etappe 3: nächsten Baustein wählen und entscheiden, ob #219 als fertig zählt** — Kontext: #234 (`skills/CLAUDE.md` aufteilen) ist seit 2027-01-02 frei; die Kit-Landkarte meint mit #219 „die größten Skills“, umgebaut ist erst einer, die übrigen sind #310 bis #314 (seit 2027-01-02)
- [ ] **Becken #307 nachtragen** — Kontext: laut Hand-off #219 war der Test zur Unterbrechung am 2027-01-01 auch einzeln gestartet rot (61 s), „nur im Verbund rot“ stimmt nicht mehr; bei der nächsten `/dtb:idea-triage` (seit 2027-01-02)
- [ ] **#181: Nachkontrolle ab 2027-01-15** — Kontext: neue Zeilen in `INBOX.md` und neue `bug.md` auf ungebetene Einträge durchsehen, weil das Modell `dtb:idea` und `dtb:bug-report` jetzt selbst starten darf; bei Treffern die Sperre im Kit wieder setzen; Notbremse in `archive/skills-ausmisten/plan.md` → „Nach der Übernahme“ (seit 2027-01-01)
- [ ] **#181: `DERIVED_STATE_RULES.md` in den Zielprojekten nachziehen** — Kontext: bis dahin meldet `/dtb:kit-sync check` dort „weicht ab“ (seit 2027-01-01)
- [ ] **#181: Becken #69 und #275 abräumen** — Kontext: #69 ist für `idea` und `bug-report` beantwortet, #275 gegenstandslos (`workflow-status` entfernt); bei der nächsten `/dtb:idea-triage` (seit 2027-01-01)
- [ ] **#231: voller Eval-Lauf vor dem nächsten Release** — Kontext: nach den Review-Fixes am Lauf-Programm liefen nur `checkpoint-becken` und `checkpoint-handoff` neu, die übrigen zehn Fälle nicht; in #181 (2027-01-01) liefen zwölf Fälle, vier nicht (`lesson-duplikat`, `lesson-neu`, `next-ableitung`, `security-input`); `python scripts/evals/run.py`, jetzt 19 Fälle, über das Abo; in #219 (2027-01-02) liefen die vier Checkpoint-Fälle und `lesson-neu` (seit 2026-12-31)
- [ ] **#231: Modell der Evals festlegen** — Kontext: bisher lief alles mit `claude-sonnet-5-6` (Standard der CLI), Schalter `--modell` ist gebaut; Entscheidung bei Damian, am besten vor dem nächsten vollen Lauf (seit 2026-12-31)
- [ ] **#231: Testkopien in WSL löschen** — Kontext: Ubuntu-24.04, `/tmp/dtb-eval-gate.oJMYWQ` und `/tmp/dtb-eval-p5.q2AjPH`, von der Pane-Session angelegt, können weg (seit 2026-12-31)
- [ ] **#238: Restpunkte** — Kontext: vier Korrekturen in `spec.md` (Wortlaut in `probelauf.md` → Hand-off); Text zu Code 60 sagt nichts zu einer gefundenen Übergabe-Notiz und nennt den Pfad nicht; `stand` nennt nach Code 63 oder 64 den Rest nicht wieder; Lektion-Kandidat Erst-Eltern-Kette nicht erfasst (steht in `probelauf.md`) (seit 2026-12-29)
- [ ] **#238: Wegwerf-Repos der Proben löschen** — Kontext: `probe31`, `repo-a` bis `repo-g` im Scratchpad der Sitzung `791270499622`, können laut Hand-off weg (seit 2026-12-29)
- [ ] **#180: Fragen je Lauf nachmessen, spätestens 2027-01-27** — Kontext: `python -B dtb-project/project-workflows/archive/impl-review-weniger-rueckfragen/auswertung.py messen --seit 2026-12-29` (erst ab dem Tag nach der Verteilung, die Läufe vom 2026-12-28 nutzten noch die alte Fassung); nach dem 2027-01-27 sind die Sitzungs-Protokolle gelöscht; Ausgangswert 5,50 Aufrufe je Lauf, Ziel höchstens 3; Läufe vom 2027-01-01: 1 Aufruf bei 10 Befunden (#235), 2 bei 8 (#181, in der Zentrale mitgelesen); Lauf vom 2027-01-02: 4 bei 10 (#219, in der Zentrale mitgelesen), über dem Ziel; Warnsignal: wie oft „Einzeln durchgehen“ oder eine Abweichung je Nummer gewählt wird (seit 2026-12-28)
- [ ] **#276: Fragen je Lauf nachmessen, spätestens 2027-01-29** — Kontext: Läufe vom 2027-01-01: 2 Fragen bei 15 Empfehlungen (#235), 3 bei 21 (#181), 3 bei 26 (#219), die letzten beiden in der Zentrale mitgelesen; nach den ersten 5 echten Läufen von `dtb:plan-review`, spätestens 30 Tage nach dem `kit-sync` vom 2026-12-30 (danach sind die Sitzungs-Protokolle gelöscht); Messgrößen in `archive/plan-review-buendeln/probe-protokoll.md` → Hand-off; dabei auch ansehen, ob eine Wirkung am Ende einer langen Block-Zeile überlesen wird (seit 2026-12-30)
- [ ] **#276: fünf kleine Textpunkte** — Kontext: von den Proben gemeldet, nicht behoben, Liste in `archive/plan-review-buendeln/probe-protokoll.md` → Runde 4; jede Änderung am Skilltext verlangt neue Proben (zuletzt rund 18 $), deshalb sammeln (seit 2026-12-30)
- [ ] **#243: Reste aufräumen** — Kontext: in `archive/manual-gate-am-ende/` führt `spec.md` „Änderung nach der Abnahme“ noch als offenen Punkt, `discovery.md` die alte Hook-Regel, beides ist in `plan.md` entschieden; Probe-Ordner in den Temp-Ordnern der Sitzungen `752996025350` (`scratchpad/probe`) und `386626399762` (`scratchpad`) können laut Hand-off weg (seit 2026-12-28)
- [ ] **Becken #261, #140 und #220 abräumen, #166 prüfen** — Kontext: #261 behoben und installiert (`fa949cb`), Benennen im echten Lauf belegt (#244, #243), Schließen am 2026-12-28 bei den Tabs von #244, #243 und #180 ebenso; #140 und #220 durch #242 erledigt; #166 misst denselben Gegenstand wie #242; bei der nächsten `/dtb:idea-triage` (seit 2026-12-27)
- [ ] **#265 abräumen** — Kontext: behoben, übernommen (`c03fa42`) und installiert; Bug-Ordner `skill-argument-ersetzung` am 2026-12-28 archiviert; offen nur noch der Eintrag #265 im Becken bei der nächsten `/dtb:idea-triage` (seit 2026-12-27)
- [ ] **mega.dev nachziehen** — Kontext: `WORKFLOW_STATUS.md` dort nennt noch „vorher Kit #265“, das ist erledigt; `lessons/kit-landkarte.md` zeigt #301 noch als offen: Etappe 2 ist jetzt 7 von 7 und mit dem Nachweis an #235 abgeschlossen, Etappe 3 steht bei 3 von 5 (#231, #235, #181), insgesamt 13 von 23, dazu #219 mit dem ersten Skill (2027-01-02), der Ausbau-Stopp ist beendet; beim nächsten Checkpoint in mega.dev (seit 2026-12-27)
- [ ] **#264: 3 Review-Kleinigkeiten unter dem Cap** — Kontext: fehlendes lokales `master` meldet Code 2 statt 44; rot zählen nur Pflicht-Prüfungen (Plan: jede); zwei Fehlertexte der Attrappe nicht in `gh-probe.md` belegt (seit 2026-12-24) ⏳
- [ ] **#264: Testkopie `/tmp/dtb-kit-test-264` in WSL löschen** — Kontext: Ubuntu-24.04, von der Pane-Session angelegt, kann weg (seit 2026-12-24) ⏳
- [ ] **#232 Restpunkt** — Kontext: `archive/nicht-ausfuehrbar-zustand/discovery.md` nennt unter Randfälle noch die alte, weitere Fassung; der Weg nach „akzeptieren“ ist seit 2026-12-23 echt gelaufen (`cf556ec`, `0b5f7aa`) (seit 2026-12-23) ⏳
- [ ] **#248 Restpunkte ohne Beleg** — Kontext: Marke „nicht verortbar“ in echtem Lauf, kein Skill-Lauf mit Schalter an, Parser-Mehrdeutigkeit `int | None`; [Fach] zai-coding-cn/KI-Reglement offen (spec.md) (seit 2026-12-18) ⏳
- [ ] **CLAUDE.md über dem Ziel** — Kontext: nach #219 15301 B, nur noch 59 B unter der Grenze von Check 6 (15 360 B); der nächste Eintrag braucht vorher eine Kürzung; Ziel 14 336 B (Becken #250) (seit 2026-12-10) ⏳
- [ ] **#243 vs. #232 entscheiden** — Kontext: „prüfbare Manual-Kriterien zu Automated verschieben" steht nicht in #232; #232 (2026-12-23) und #243 (2026-12-28) sind umgesetzt, in beiden kommt der Punkt nicht vor — bleibt nur eine eigene Idee oder verwerfen (seit 2026-12-04) ⏳
- [ ] **Nachbar-Ideen #199/#238/#180/#232/#231: F-Zeilen als Pflege-Hinweis nachtragen?** — Kontext: Tabelle „Nachbar-Ideen und ihre Tabellenzeilen" in `archive/frage-stellen-inventur/inbox-entwuerfe.md`; #180 (2026-12-28) und #238 (2026-12-29) sind umgesetzt, dort entfällt der Nachtrag; Entscheidung beim Menschen (seit 2026-12-04) ⏳
- [ ] **frage-stellen-inventur: 6 Review-Findings unter dem Cap + spec.md nennt 41 statt 52 Stellen** — Kontext: Liste im Session-Log 2026-12-04 (F31-Zitat, F36 vs. Becken #205, #231 überzeichnet, F12/„drei Knöpfe", F11/F19 ohne Schlüssel, #242 Becken #220/#140 doppelt) (seit 2026-12-04) ⏳
- [ ] **/dtb:idea-review für INBOX #233–#238, #242–#244 und #247** — Kontext: #232–#238 aus mega.dev #85–#91 (#232 und #229 umgesetzt 2026-12-23, #238 am 2026-12-29, #235 am 2027-01-01), #242–#244 aus der Inventur zu #239 (alle drei umgesetzt, 2026-12-28), #247 aus mega.dev #99 (2026-12-14; #248 umgesetzt 2026-12-18, #236 umgesetzt 2026-12-20 und archiviert 2026-12-21); Einstufung Task / Fast-Track / Voll-Schiene macht Damian; #237 (Laufzeile) eher Aufgabe (seit 2026-12-01) ⏳
- [ ] **#215: 4 Nits unter dem Cap aus impl-review** — Kontext: general-purpose statt Explore begründen, Form des Lektionen-Slots, Warte-Regel harness-neutral, Begriffe Agent/Rolle/Subagent; optional erneutes `/dtb:impl-review` (seit 2026-11-27) ⏳
- [ ] **#215: offene Runde-4-Fragen aus plan-review** — Kontext: Subagent-Typ `Plan` statt `general-purpose`? Zahl der Läufe in der 🤖-Zeile zeigen? (seit 2026-11-27) ⏳
- [ ] **#215: Rückfall-Pfade „Agent-Werkzeug fehlt“ und „Rückgabe unbrauchbar“ beobachten** — Kontext: im Probelauf nicht herbeiführbar, ungeprüft; nächster echter `/dtb:plan-review`-Lauf (seit 2026-11-27) ⏳
- [ ] **PKP-Durchlaufzeiten-Seite: Vergleichsabschnitt im Browser ansehen** — Kontext: Abschnitt „Zweiter Monat im Vergleich" auf https://claude.ai/artifact/AA1DVkgDV1WXR2PsjhWUpn; die Seitenprüfung des Dashboards meldete sich nicht, Rechnungen offline geprüft (seit 2026-11-27) ⏳
- [ ] **INBOX-BEFUNDE #46, #58 Fall (1), #88, #195 abräumen** — Kontext: durch skill-lint erledigt (Gegenkanten-Regel, greenfield-prd.after, Stage-Tabelle, Bash in Teil-Guard-Skills), #88 seit #181 auch gegenstandslos (`pipeline-graph` entfernt); beim nächsten `/dtb:idea-triage` (seit 2026-11-26) ⏳
- [ ] **#217 skill-beschreibungen: Auslöse-Probe in frischer Session** — Kontext: „was steht an", „wo steckt was", „offene Features", „Projektstand als Seite" → wählt Claude den passenden Status-Skill? Die ersten drei bestehen seit 2026-12-31 im Eval-Set (#231) je 3 von 3, seit #181 führt „wo steckt was" zum Dashboard (Fall `ausloese-dashboard`, 3 von 3); offen ist nur „Projektstand als Seite" (offener Punkt in archive/skill-beschreibungen/spec.md) (seit 2026-11-26) ⏳
- [ ] **#200 herdr-app-umstellung: restliche Review-Fixes im nächsten echten Worker-/Pane-Lauf beobachten** — Kontext: F1 und F5 belegt (`archive/herdr-app-umstellung/probe.md` → Nachtrag); `pane-start` lief am 2026-11-13 (#199), 2026-11-26 (#217), 2026-11-28 (#216) und 2026-12-23 (#232, #229) sauber, am 2026-12-27 (#242) mit falsch benanntem Tab (#261, behoben), danach (#244, #243, #180, #238, #276, #231, #301, #235, #181, #219) sauber, F2, F3, F4, F9, F10 dort nicht einzeln geprüft; Schließen eines Tabs mit laufender, wartender Claude-Session klappte am 2026-12-24 (Pane #264, Tab-Kennung `adopt:…` von Hand bestimmt, siehe Becken #261) und am 2026-12-28 (#244, #243, #180) mit dem korrigierten Ablauf (seit 2026-11-12) ⏳
- [ ] **herdr-app-umstellung: 5 Review-Findings unter dem Cap** — Kontext: am Ende von `archive/herdr-app-umstellung/review.md`, alles Kleinigkeiten; dazu F6 (Heredoc, L38) übersprungen (seit 2026-11-12) ⏳
- [ ] **INBOX #112 (Checkliste vor dem Feature-Start) auf `dtb:implement` Schritt 1 umhängen** — Kontext: seit #179 startet `feature-start` keine Features mehr; beim nächsten `/dtb:idea-review` umformulieren (Nachtrag 2 zum Hand-off #179) (seit 2026-11-10) ⏳
- [ ] **#178 plan-in-einem-befehl: ersten echten `/dtb:feature-plan`-Lauf beobachten** — Kontext: erster Lauf mit der neuen Fassung am 2026-11-13 in der Pane von #199 (Struktur-Check 5/5, Spec und Plan in einem Lauf); Backlog-Zweig dort planmäßig übersprungen (Worktree), Fehlerpfad „impl-plan nicht installiert" weiter ungefahren — den nächsten Lauf im Haupt-Checkout ansehen (seit 2026-11-09) ⏳
- [ ] **#22 seed-skew-aktiv-melden: fetch-Teil der Abhilfe-Befehle im ersten echten Bestandsprojekt-Lauf beobachten** — Kontext: im Pane bewusst ungetestet (Kit-Klon nicht angefasst), show/diff/mv an einer Kopie gruen; naechster `kit-sync check` in einem Zielprojekt mit altem Seed (z. B. PKP) — seit #179 weicht der Seed (§7.3) überall ab (seit 2026-11-09) ⏳
- [ ] **checkpoint-ohne-rueckfragen: Nachbesserung Erfassungs-Block beim ersten Checkpoint nach dem Merge prüfen** — Kontext: Probelauf-Befund 1 (Alters-Zeile nicht mehr unter „Erfasst:"); erster Echtlauf mit Funden und ⏳ ist der Checkpoint 2026-11-06 — dessen Bestätigung ansehen; die Nachmessung 2026-11-20 hat das nicht geprüft (seit 2026-11-03) ⏳
- [ ] **projekt-dashboard: 2 Review-Findings unter dem Cap** — Kontext: feste Slot-Zahl in Schritt 5 (durch #158 jetzt 9, `grep -c` zaehlt Zeilen), Guard-Kopie ohne Spiegel-Eintrag in `skills/CLAUDE.md` (seit 2026-10-27 · behalten 2026-11-03) ⏳
- [ ] **dtb-assistant: Probeseite project-dashboard.html loeschen oder behalten** — Kontext: Testbett ohne Git, Rest aus dem Probelauf Phase 2 (seit 2026-10-27 · behalten 2026-11-03) ⏳
- [ ] **A1-A4 beim naechsten echten Pane-Wechsel beobachten** — Kontext: Weiche nur „Wechsel"/„Ende", Offene Punkte als Momentaufnahme, kein leerer Wiederholungs-Block, Resume zeigt eigenen Change — in Abnahme 4.2 (Wegwerf-Change) A1, A2, A4 gesehen, A3 nicht; zählt erst an einem echten Change; 2026-11-13 (#199), 2026-11-26 (#217), 2026-11-30 (#216) 2026-12-10 (#199) und 2026-12-23 (#232) nur „Ende"; 2026-12-23 (#229) erster echter „Wechsel" mit späterem „Ende", offene Punkte kamen als Momentaufnahme an, 2026-12-24 (#264) ebenso, 2026-12-27 (#242) nur „Ende", 2026-12-28 (#244, #243 und #180) und 2026-12-29 (#238) und 2026-12-30 (#276) und 2026-12-31 (#231) und 2027-01-01 (#301, #235, #181) und 2027-01-02 (#219) „Wechsel" und „Ende" sauber; A3 weiter offen (seit 2026-10-22 · behalten 2026-10-29) ⏳
- [ ] **triage-vorsortierung: Review-Findings unter dem Cap** — Kontext: in `archive/triage-vorsortierung/review.md`, u. a. B1 (Lektions-Dublette ohne eigenen Vorschlag in 3b), Meldezeile verschobene Zeilen, „streichen" dreifach, Guard-Tabelle (seit 2026-10-18 · behalten 2026-11-03) ⏳
- [ ] **TypeSafe-Key rotieren** — Kontext: L71 auf beiden Rechnern eingetreten, Key steht in zwei Session-Transcripts (seit 2026-09-28 · behalten 2026-10-29) ⏳
- [ ] **`/dtb:idea-triage`** — Kontext: 196 ungesichtet, mit Vorsortierung; #54/#70 sind korrekt escapt (geprüft 2026-11-06) (seit ≤2026-09-09 · behalten 2026-10-29) ⏳

---

## Abgeschlossene Meilensteine (kompakt)

| Datum | Meilenstein | Ergebnis | Details |
|-------|-------------|----------|---------|
| 2027-01-02 | #219 Große Skills aufteilen übernommen und abgenommen, erster Skill `dtb:workflow-checkpoint` | Kurzer Einstieg und fünf Teil-Dateien, ein normaler Lauf lädt 44.978 statt 74.579 B; Dateien trennt jetzt `git-pruefung.py pfade`; 10 Review-Befunde behoben, Pull Request #38, installiert (57 von 57 synchron); L239–L244 | `2027-01/2027-01-02.md` |
| 2027-01-01 | #181 Skills ausmisten übernommen und abgenommen | Fünf ungenutzte Skills entfernt (Liste `archive/skills-ausgemustert.md`), `idea` und `bug-report` startet das Modell auf Bitte selbst; 16 statt 11 Eval-Fälle; 8 Review-Befunde behoben, Pull Request #36, installiert (52 von 52 synchron); L235–L238 | `2027-01/2027-01-01.md` |
| 2027-01-01 | #235 Kopplungen prüfen übernommen und abgenommen, Etappe 2 des Kit-Umbaus abgeschlossen | `scripts/lint-skills.py` meldet umbenannte Anker (36 im Register) und abweichende wortgleiche Blöcke; 10 Review-Befunde behoben, Pull Request #33, installiert (57 von 57 synchron); 5 planmäßige Rückfragen; L233, L234 | `2027-01/2027-01-01.md` |
| 2027-01-01 | #301 Discovery bündelt Fragen übernommen und abgenommen | `dtb:feature-discover` zeigt eine Kurzfassung statt fünf Fragerunden, ein „ok“ gibt frei; `feature-plan` und `feature-fast` halten bei einem Entwurf ohne Freigabe an; 10 Review-Befunde behoben, Pull Request #31, installiert (57 von 57 synchron); L229–L232 | `2027-01/2027-01-01.md` |

---

## Pausierte Themen

Keine.

---

## Handoff

**Naechster Befehl:** `/dtb:archive`
**Empfehlung:** Neue Session mit `/clear` starten, dann `/dtb:workflow-resume` (stellt Kontext her), danach obigen Befehl.
**Becken:** 196 ungesichtet → /dtb:idea-triage
