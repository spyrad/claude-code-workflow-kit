# Workflow-Status: claude-code-workflow-kit

**Letztes Update:** 2026-12-28
**Letzter Session-Log:** `dtb-project/project-changelog/2026-12/2026-12-28.md`

---

## Status (generiert aus Artefakten — nicht manuell editieren)

| Item | Status (abgeleitet) | Fortschritt | Naechster Schritt |
|------|---------------------|-------------|-------------------|
| Manual-Gate am Ende (#243) | Fertig zum Testen | 12/12 | /dtb:implement manual-gate-am-ende (Sammel-Gate) |
| Spec-Freigabe am Ende der Discovery (#244) | Fertig zum Testen | 6/6 | /dtb:implement spec-freigabe (Sammel-Gate) |
| Phasen-Commit mit stiller Anzeige (#242) | Fertig zum Testen | 4/4 | /dtb:implement phasen-commit-stille-anzeige (Sammel-Gate) |
| Bug: Skill-Argument-Ersetzung | Behoben | 4/4 | /dtb:archive |

---

## Kontext (manuell)

| Kennzahl | Wert |
|----------|------|
| **Blocker** | Keine |
| **Notizen** | Kit-Umbau (#259), Etappe 2 (Umbau auf zwei Tore): #242, #243 und #244 übernommen und installiert; als Nächstes #180, es ist zugleich der erste echte Durchlauf der neuen Fassungen, zum Schluss #238. Ausbau-Stopp gilt bis Ende Etappe 2; Plan in `../mega.dev/lessons/kit-landkarte.md`. Das Kit kommt nur noch per Pull Request auf `master` |

---

## Offene Aufgaben

- [ ] **Kit-Umbau Etappe 2 in zwei Strängen umsetzen** — Kontext: #242 (2026-12-27), #244 (Pull Request #11) und #243 (Pull Request #13, beide 2026-12-28) übernommen und installiert; jetzt #180 (weniger Rückfragen in `dtb:impl-review`) als erster echter Durchlauf mit den neuen Fassungen, danach #238 (Abschluss als Skript); fertig, wenn ein echtes Feature mit höchstens zwei geplanten Rückfragen durchläuft; #231 (Eval-Set) erst nach Etappe 2 (seit 2026-12-27)
- [ ] **#243: ersten echten Durchlauf bis zum Sammel-Gate beobachten, dann abnehmen** — Kontext: laufen grüne Phasen ohne Rückfrage durch, hält der Lauf nur in den festen Fällen, ist das Sammel-Gate beim ersten Lesen verständlich (neues Beispiel in `probe-protokoll.md`); kein zweites Review über die 11 Fixes, nur Nachprobe; Abnahme über `/dtb:implement manual-gate-am-ende` (seit 2026-12-28)
- [ ] **Arbeitsplatz von #243 abbauen** — Kontext: Tab `manual-gate-am-ende` (t36), Worktree `../.dtb-worktrees/pane-manual-gate-am-ende`, Branch `feature/manual-gate-am-ende` (`520a485`, auf `master`) (seit 2026-12-28)
- [ ] **#243: Reste aufräumen** — Kontext: `spec.md` führt „Änderung nach der Abnahme“ noch als offenen Punkt, `discovery.md` die alte Hook-Regel, beides ist in `plan.md` entschieden; Probe-Ordner in den Temp-Ordnern der Sitzungen `752996025350` (`scratchpad/probe`) und `386626399762` (`scratchpad`) können laut Hand-off weg (seit 2026-12-28)
- [ ] **#244: ersten echten Lauf der Spec-Freigabe beobachten, dann abnehmen** — Kontext: erster Lauf ist #180; installierte Skills, Einträge in Inbox und Backlog im Haupt-Checkout; nicht erprobt sind die Zeile „⚠ Neue offene Frage in der Spec“, der Verweis auf `/dtb:workflow-next` bei vorhandenem Plan und die Liste „Nicht geprüft“ in `probelauf.md`; darauf achten, ob nicht genannte Zugriffsrechte als bloße Annahme im Plan reichen (seit 2026-12-28)
- [ ] **#242: nach der Übernahme von #243 abnehmen** — Kontext: #243 übernommen, Commit-Text und Dateiliste stehen jetzt im Fragetext; fünf echte Phasen am 2026-12-28 (#244: 2, #243: 3) mit je einem Knopf und direktem Commit; Abnahme nach dem Durchlauf von #180 (Entscheid 2026-12-28); nicht erprobt sind PowerShell-Schreibweise und `commit -F` sowie der zweite Einstieg nach Teilfehler mit beiden SHAs (seit 2026-12-27)
- [ ] **Becken #261, #140 und #220 abräumen, #166 prüfen** — Kontext: #261 behoben und installiert (`fa949cb`), Benennen im echten Lauf belegt (#244, #243), Schließen am 2026-12-28 beim Tab von #244 ebenso; #140 und #220 durch #242 erledigt; #166 misst denselben Gegenstand wie #242; bei der nächsten `/dtb:idea-triage` (seit 2026-12-27)
- [ ] **#265 abräumen** — Kontext: behoben, übernommen (`c03fa42`) und installiert; Bug-Ordner `skill-argument-ersetzung` per `/dtb:archive`, Eintrag #265 im Becken bei der nächsten `/dtb:idea-triage` (seit 2026-12-27)
- [ ] **mega.dev nachziehen** — Kontext: dort steht noch „vorher Kit #265 beheben“, das ist erledigt; `lessons/kit-landkarte.md` zeigt Etappe 1 noch nicht als fertig; beim nächsten Checkpoint in mega.dev (seit 2026-12-27)
- [ ] **#264: 3 Review-Kleinigkeiten unter dem Cap** — Kontext: fehlendes lokales `master` meldet Code 2 statt 44; rot zählen nur Pflicht-Prüfungen (Plan: jede); zwei Fehlertexte der Attrappe nicht in `gh-probe.md` belegt (seit 2026-12-24)
- [ ] **#264: Testkopie `/tmp/dtb-kit-test-264` in WSL löschen** — Kontext: Ubuntu-24.04, von der Pane-Session angelegt, kann weg (seit 2026-12-24)
- [ ] **#232 Restpunkt** — Kontext: `archive/nicht-ausfuehrbar-zustand/discovery.md` nennt unter Randfälle noch die alte, weitere Fassung; der Weg nach „akzeptieren“ ist seit 2026-12-23 echt gelaufen (`cf556ec`, `0b5f7aa`) (seit 2026-12-23)
- [ ] **#248 Restpunkte ohne Beleg** — Kontext: Marke „nicht verortbar“ in echtem Lauf, kein Skill-Lauf mit Schalter an, Parser-Mehrdeutigkeit `int | None`; [Fach] zai-coding-cn/KI-Reglement offen (spec.md) (seit 2026-12-18) ⏳
- [ ] **CLAUDE.md über dem Ziel** — Kontext: nach #244 15 334 B, nur noch 26 B unter der Grenze von Check 6 (15 360 B); Ziel 14 336 B (Becken #250) (seit 2026-12-10) ⏳
- [ ] **#243 vs. #232 entscheiden** — Kontext: „prüfbare Manual-Kriterien zu Automated verschieben" steht nicht in #232; #232 (2026-12-23) und #243 (2026-12-28) sind umgesetzt, in beiden kommt der Punkt nicht vor — bleibt nur eine eigene Idee oder verwerfen (seit 2026-12-04) ⏳
- [ ] **#180 entscheiden: F25/F29 gehen über den Wortlaut hinaus** — Kontext: #180 (b) streicht die Dreiwahl nur ohne Einzel-Findings und behält die Sammelfrage; „immer Triage jetzt"/„Sammelliste ohne Frage" kommen aus der Inventur — Nachtrag zu #180 oder vierter Eintrag; Vorschlag Orchestrator: Nachtrag (seit 2026-12-04) ⏳
- [ ] **Nachbar-Ideen #199/#238/#180/#232/#231: F-Zeilen als Pflege-Hinweis nachtragen?** — Kontext: Tabelle „Nachbar-Ideen und ihre Tabellenzeilen" in `archive/frage-stellen-inventur/inbox-entwuerfe.md`; Entscheidung beim Menschen (seit 2026-12-04) ⏳
- [ ] **frage-stellen-inventur: 6 Review-Findings unter dem Cap + spec.md nennt 41 statt 52 Stellen** — Kontext: Liste im Session-Log 2026-12-04 (F31-Zitat, F36 vs. Becken #205, #231 überzeichnet, F12/„drei Knöpfe", F11/F19 ohne Schlüssel, #242 Becken #220/#140 doppelt) (seit 2026-12-04) ⏳
- [ ] **/dtb:idea-review für INBOX #233–#238, #242–#244 und #247** — Kontext: #232–#238 aus mega.dev #85–#91 (#232 und #229 umgesetzt 2026-12-23), #242–#244 aus der Inventur zu #239 (alle drei umgesetzt, 2026-12-28), #247 aus mega.dev #99 (2026-12-14; #248 umgesetzt 2026-12-18, #236 umgesetzt 2026-12-20 und archiviert 2026-12-21); Einstufung Task / Fast-Track / Voll-Schiene macht Damian; #237 (Laufzeile) eher Aufgabe (seit 2026-12-01) ⏳
- [ ] **#215: 4 Nits unter dem Cap aus impl-review** — Kontext: general-purpose statt Explore begründen, Form des Lektionen-Slots, Warte-Regel harness-neutral, Begriffe Agent/Rolle/Subagent; optional erneutes `/dtb:impl-review` (seit 2026-11-27) ⏳
- [ ] **#215: offene Runde-4-Fragen aus plan-review** — Kontext: Subagent-Typ `Plan` statt `general-purpose`? Zahl der Läufe in der 🤖-Zeile zeigen? (seit 2026-11-27) ⏳
- [ ] **#215: Rückfall-Pfade „Agent-Werkzeug fehlt“ und „Rückgabe unbrauchbar“ beobachten** — Kontext: im Probelauf nicht herbeiführbar, ungeprüft; nächster echter `/dtb:plan-review`-Lauf (seit 2026-11-27) ⏳
- [ ] **PKP-Durchlaufzeiten-Seite: Vergleichsabschnitt im Browser ansehen** — Kontext: Abschnitt „Zweiter Monat im Vergleich" auf https://claude.ai/artifact/AA1DVkgDV1WXR2PsjhWUpn; die Seitenprüfung des Dashboards meldete sich nicht, Rechnungen offline geprüft (seit 2026-11-27) ⏳
- [ ] **INBOX-BEFUNDE #46, #58 Fall (1), #88, #195 abräumen** — Kontext: durch skill-lint erledigt (Gegenkanten-Regel, greenfield-prd.after, Stage-Tabelle, Bash in Teil-Guard-Skills); beim nächsten `/dtb:idea-triage` (seit 2026-11-26) ⏳
- [ ] **mega.dev-Reihenfolge #221: #216 und #199 erledigt, als Nächstes #219** — Kontext: #216 am 2026-11-30, #199 am 2026-12-10 gemergt und am 2026-12-11 abgenommen; #219 (große Skills aufteilen) ist jetzt frei (seit 2026-11-26) ⏳
- [ ] **#217 skill-beschreibungen: Auslöse-Probe in frischer Session** — Kontext: „was steht an", „wo steckt was", „offene Features", „Projektstand als Seite" → wählt Claude den passenden Status-Skill? (offener Punkt in archive/skill-beschreibungen/spec.md) (seit 2026-11-26) ⏳
- [ ] **#200 herdr-app-umstellung: restliche Review-Fixes im nächsten echten Worker-/Pane-Lauf beobachten** — Kontext: F1 und F5 belegt (`archive/herdr-app-umstellung/probe.md` → Nachtrag); `pane-start` lief am 2026-11-13 (#199), 2026-11-26 (#217), 2026-11-28 (#216) und 2026-12-23 (#232, #229) sauber, am 2026-12-27 (#242) mit falsch benanntem Tab (#261, behoben), danach (#244, #243) sauber, F2, F3, F4, F9, F10 dort nicht einzeln geprüft; Schließen eines Tabs mit laufender, wartender Claude-Session klappte am 2026-12-24 (Pane #264, Tab-Kennung `adopt:…` von Hand bestimmt, siehe Becken #261) und am 2026-12-28 (#244) mit dem korrigierten Ablauf (seit 2026-11-12) ⏳
- [ ] **herdr-app-umstellung: 5 Review-Findings unter dem Cap** — Kontext: am Ende von `archive/herdr-app-umstellung/review.md`, alles Kleinigkeiten; dazu F6 (Heredoc, L38) übersprungen (seit 2026-11-12) ⏳
- [ ] **INBOX #112 (Checkliste vor dem Feature-Start) auf `dtb:implement` Schritt 1 umhängen** — Kontext: seit #179 startet `feature-start` keine Features mehr; beim nächsten `/dtb:idea-review` umformulieren (Nachtrag 2 zum Hand-off #179) (seit 2026-11-10) ⏳
- [ ] **#178 plan-in-einem-befehl: ersten echten `/dtb:feature-plan`-Lauf beobachten** — Kontext: erster Lauf mit der neuen Fassung am 2026-11-13 in der Pane von #199 (Struktur-Check 5/5, Spec und Plan in einem Lauf); Backlog-Zweig dort planmäßig übersprungen (Worktree), Fehlerpfad „impl-plan nicht installiert" weiter ungefahren — den nächsten Lauf im Haupt-Checkout ansehen (seit 2026-11-09) ⏳
- [ ] **#22 seed-skew-aktiv-melden: fetch-Teil der Abhilfe-Befehle im ersten echten Bestandsprojekt-Lauf beobachten** — Kontext: im Pane bewusst ungetestet (Kit-Klon nicht angefasst), show/diff/mv an einer Kopie gruen; naechster `kit-sync check` in einem Zielprojekt mit altem Seed (z. B. PKP) — seit #179 weicht der Seed (§7.3) überall ab (seit 2026-11-09) ⏳
- [ ] **checkpoint-ohne-rueckfragen: Nachbesserung Erfassungs-Block beim ersten Checkpoint nach dem Merge prüfen** — Kontext: Probelauf-Befund 1 (Alters-Zeile nicht mehr unter „Erfasst:"); erster Echtlauf mit Funden und ⏳ ist der Checkpoint 2026-11-06 — dessen Bestätigung ansehen; die Nachmessung 2026-11-20 hat das nicht geprüft (seit 2026-11-03) ⏳
- [ ] **projekt-dashboard: 2 Review-Findings unter dem Cap** — Kontext: feste Slot-Zahl in Schritt 5 (durch #158 jetzt 9, `grep -c` zaehlt Zeilen), Guard-Kopie ohne Spiegel-Eintrag in `skills/CLAUDE.md` (seit 2026-10-27 · behalten 2026-11-03) ⏳
- [ ] **dtb-assistant: Probeseite project-dashboard.html loeschen oder behalten** — Kontext: Testbett ohne Git, Rest aus dem Probelauf Phase 2 (seit 2026-10-27 · behalten 2026-11-03) ⏳
- [ ] **A1-A4 beim naechsten echten Pane-Wechsel beobachten** — Kontext: Weiche nur „Wechsel"/„Ende", Offene Punkte als Momentaufnahme, kein leerer Wiederholungs-Block, Resume zeigt eigenen Change — in Abnahme 4.2 (Wegwerf-Change) A1, A2, A4 gesehen, A3 nicht; zählt erst an einem echten Change; 2026-11-13 (#199), 2026-11-26 (#217), 2026-11-30 (#216) 2026-12-10 (#199) und 2026-12-23 (#232) nur „Ende"; 2026-12-23 (#229) erster echter „Wechsel" mit späterem „Ende", offene Punkte kamen als Momentaufnahme an, 2026-12-24 (#264) ebenso, 2026-12-27 (#242) nur „Ende", 2026-12-28 (#244 und #243) „Wechsel" und „Ende" sauber; A3 weiter offen (seit 2026-10-22 · behalten 2026-10-29) ⏳
- [ ] **triage-vorsortierung: Review-Findings unter dem Cap** — Kontext: in `archive/triage-vorsortierung/review.md`, u. a. B1 (Lektions-Dublette ohne eigenen Vorschlag in 3b), Meldezeile verschobene Zeilen, „streichen" dreifach, Guard-Tabelle (seit 2026-10-18 · behalten 2026-11-03) ⏳
- [ ] **TypeSafe-Key rotieren** — Kontext: L71 auf beiden Rechnern eingetreten, Key steht in zwei Session-Transcripts (seit 2026-09-28 · behalten 2026-10-29) ⏳
- [ ] **`/dtb:idea-triage`** — Kontext: 165 ungesichtet, mit Vorsortierung; #54/#70 sind korrekt escapt (geprüft 2026-11-06) (seit ≤2026-09-09 · behalten 2026-10-29) ⏳

---

## Abgeschlossene Meilensteine (kompakt)

| Datum | Meilenstein | Ergebnis | Details |
|-------|-------------|----------|---------|
| 2026-12-28 | #243 eine Abnahme am Feature-Ende übernommen | Grüne Phasen laufen ohne Rückfrage durch, am Ende steht ein Sammel-Gate; Pull Request #13, dazu mehr Muster in der Schlüssel-Prüfung (Pull Request #14), installiert (56 von 56 synchron); L196–L200, Abnahme nach dem ersten echten Lauf | `2026-12/2026-12-28.md` |
| 2026-12-28 | #244 ein Ja zur Spec am Ende der Discovery übernommen | Die Discovery fragt einmal nach der Freigabe, danach entstehen Spec und Plan im selben Lauf; Pull Request #11, installiert (56 von 56 synchron); L193–L195, Abnahme nach dem ersten echten Lauf | `2026-12/2026-12-28.md` |
| 2026-12-27 | #242 ein Knopf am Phasen-Ende von `dtb:implement` übernommen | Commit-Text, Dateien und Prüfergebnis stehen im einen Bestätigungs-Knopf, Pull Request #9, installiert (56 von 56 synchron); L188–L191, Abnahme nach der ersten echten Phase | `2026-12/2026-12-27.md` |
| 2026-12-27 | #261 Tab-Suche in `dtb:worker` behoben | Benennen und Schließen treffen auch übernommene Tabs (`adopt:`), neuer Test, Pull Request #8; L192 | `2026-12/2026-12-27.md` |

---

## Pausierte Themen

Keine.

---

## Handoff

**Naechster Befehl:** `/dtb:pane-start 180`
**Empfehlung:** Neue Session mit `/clear` starten, dann `/dtb:workflow-resume` (stellt Kontext her), danach obigen Befehl.
**Becken:** 165 ungesichtet → /dtb:idea-triage
