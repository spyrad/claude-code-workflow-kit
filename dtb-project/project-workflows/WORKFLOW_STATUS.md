# Workflow-Status: claude-code-workflow-kit

**Letztes Update:** 2026-12-04
**Letzter Session-Log:** `dtb-project/project-changelog/2026-12/2026-12-04.md`

---

## Status (generiert aus Artefakten — nicht manuell editieren)

| Item | Status (abgeleitet) | Fortschritt | Naechster Schritt |
|------|---------------------|-------------|-------------------|

Kein aktives Feature.

---

## Kontext (manuell)

| Kennzahl | Wert |
|----------|------|
| **Blocker** | Keine |
| **Notizen** | 2026-12-04: #239 frage-stellen-inventur per Pane umgesetzt, abgenommen, gemergt (`e8c7125`) — Kanon „Drei Klassen je Frage-Stelle" (F1–F52) in `skills/CLAUDE.md`, drei Lücken als INBOX #242–#244; wartet auf `/dtb:archive`. Nächster Baustein laut Inventur: #199 (Worktree `pane-checkpoint-auto-commit`, 0/18, kollidiert beim Merge in CLAUDE.md mit #216). Reihenfolge: #219 nach dem #199-Merge, siehe #221 |

---

## Offene Aufgaben

- [ ] **frage-stellen-inventur abbauen: Tab t29 schließen, Worktree `pane-frage-stellen-inventur` entfernen, Branch `feature/frage-stellen-inventur` löschen** — Kontext: gemergt und gepusht `e8c7125`, Hand-off empfangen (seit 2026-12-04)
- [ ] **#239 archivieren (`/dtb:archive`)** — Kontext: abgenommen 2026-12-04; danach prüfen, dass `archive/frage-stellen-inventur/inventur.md` und `inbox-entwuerfe.md` existieren — `skills/CLAUDE.md` verweist schon dorthin (seit 2026-12-04)
- [ ] **#243 vs. #232 entscheiden** — Kontext: „prüfbare Manual-Kriterien zu Automated verschieben" steht nicht in #232 — Nachtrag zu #232 oder Teil (0) von #243; Vorschlag Orchestrator: Nachtrag zu #232 (seit 2026-12-04)
- [ ] **#180 entscheiden: F25/F29 gehen über den Wortlaut hinaus** — Kontext: #180 (b) streicht die Dreiwahl nur ohne Einzel-Findings und behält die Sammelfrage; „immer Triage jetzt"/„Sammelliste ohne Frage" kommen aus der Inventur — Nachtrag zu #180 oder vierter Eintrag; Vorschlag Orchestrator: Nachtrag (seit 2026-12-04)
- [ ] **Nachbar-Ideen #199/#238/#180/#232/#231: F-Zeilen als Pflege-Hinweis nachtragen?** — Kontext: Tabelle „Nachbar-Ideen und ihre Tabellenzeilen" in `features/frage-stellen-inventur/inbox-entwuerfe.md`; Entscheidung beim Menschen (seit 2026-12-04)
- [ ] **frage-stellen-inventur: 6 Review-Findings unter dem Cap + spec.md nennt 41 statt 52 Stellen** — Kontext: Liste im Session-Log 2026-12-04 (F31-Zitat, F36 vs. Becken #205, #231 überzeichnet, F12/„drei Knöpfe", F11/F19 ohne Schlüssel, #242 Becken #220/#140 doppelt) (seit 2026-12-04)
- [ ] **/dtb:idea-review für INBOX #232–#238 und #242–#244** — Kontext: #232–#238 aus mega.dev #85–#91, #242–#244 aus der Inventur zu #239 (2026-12-04, #239 selbst erledigt); Einstufung Task / Fast-Track / Voll-Schiene macht Damian; #236 (hc-send-Wiederholung als Bash-Block) und #237 (Laufzeile) eher Aufgaben (seit 2026-12-01)
- [ ] **/dtb:kit-sync nach #216** — Kontext: `dtb-project-init` (CLAUDE.md-Vorlage) und `dtb-project-health` (Check 6) geändert, master `e713358` gepusht (seit 2026-11-30)
- [ ] **#199: Kollision mit #216 in CLAUDE.md beim Merge vorbereiten** — Kontext: Schritt 3.4 trägt in `### Skill Categories` nur den Skill-Namen ein, kein Datum in der ganzen Datei; nur ~18 B Luft zum Ziel 14 336 B (1 042 B zur 15-KB-Grenze von Check 6) (seit 2026-11-30)
- [ ] **#215: 4 Nits unter dem Cap aus impl-review** — Kontext: general-purpose statt Explore begründen, Form des Lektionen-Slots, Warte-Regel harness-neutral, Begriffe Agent/Rolle/Subagent; optional erneutes `/dtb:impl-review` (seit 2026-11-27) ⏳
- [ ] **#215: offene Runde-4-Fragen aus plan-review** — Kontext: Subagent-Typ `Plan` statt `general-purpose`? Zahl der Läufe in der 🤖-Zeile zeigen? (seit 2026-11-27) ⏳
- [ ] **#215: Rückfall-Pfade „Agent-Werkzeug fehlt“ und „Rückgabe unbrauchbar“ beobachten** — Kontext: im Probelauf nicht herbeiführbar, ungeprüft; nächster echter `/dtb:plan-review`-Lauf (seit 2026-11-27) ⏳
- [ ] **PKP-Durchlaufzeiten-Seite: Vergleichsabschnitt im Browser ansehen** — Kontext: Abschnitt „Zweiter Monat im Vergleich" auf https://claude.ai/artifact/AA1DVkgDV1WXR2PsjhWUpn; die Seitenprüfung des Dashboards meldete sich nicht, Rechnungen offline geprüft (seit 2026-11-27) ⏳
- [ ] **INBOX-BEFUNDE #46, #58 Fall (1), #88, #195 abräumen** — Kontext: durch skill-lint erledigt (Gegenkanten-Regel, greenfield-prd.after, Stage-Tabelle, Bash in Teil-Guard-Skills); beim nächsten `/dtb:idea-triage` (seit 2026-11-26) ⏳
- [ ] **mega.dev-Reihenfolge #221: #216 erledigt, als Nächstes #219 erst nach dem Merge von #199** — Kontext: #216 am 2026-11-30 gemergt; #219 (große Skills aufteilen) wartet auf #199 (seit 2026-11-26) ⏳
- [ ] **#217 skill-beschreibungen: Auslöse-Probe in frischer Session** — Kontext: „was steht an", „wo steckt was", „offene Features", „Projektstand als Seite" → wählt Claude den passenden Status-Skill? (offener Punkt in archive/skill-beschreibungen/spec.md) (seit 2026-11-26) ⏳
- [ ] **#200 herdr-app-umstellung: Zweig `feature/herdr-app-umstellung` auf GitHub und lokal löschen** — Kontext: archiviert 2026-11-23; am 2026-12-01 geprüft: `origin/feature/herdr-app-umstellung` und der lokale Zweig existieren beide noch (seit 2026-11-12) ⏳
- [ ] **#199 checkpoint-auto-commit: Umsetzung nach der Nachmessung (bis 2026-12-02)** — Kontext: `/dtb:implement Checkpoint Auto-Commit` im Tab `checkpoint-auto-commit` (Worktree `pane-checkpoint-auto-commit` auf diesem Rechner, letzter Commit 2026-11-13); Plan Reviewed 0/18, Schritt 4.5 (kit-sync-Nachweis) erst nach Merge und Push; Messung 2026-11-27: Checkpoint → commit-and-push 35× (#224); Termin 2026-12-02 erreicht, laut Inventur zu #239 der erste Schritt der Reihenfolge (`commit-and-push` 25 von 25 bestätigt); am 2026-12-04 entschieden: #239 zuerst, dann #199 — Kanon-Zeile F39 beim Umbau mitziehen (seit 2026-11-13) ⏳
- [ ] **#199 checkpoint-auto-commit: übersprungene globale Updates beim Merge nachtragen** — Kontext: INBOX #199 → Ausgearbeitet mit Links auf discovery/spec/plan; BACKLOG-Zeile „Checkpoint Auto-Commit · Geplant · Mittel"; vorher zeigen die Links ins Leere (#114, #131) (seit 2026-11-13) ⏳
- [ ] **#200 herdr-app-umstellung: restliche Review-Fixes im nächsten echten Worker-/Pane-Lauf beobachten** — Kontext: F1 und F5 belegt (`archive/herdr-app-umstellung/probe.md` → Nachtrag); `pane-start` lief am 2026-11-13 (#199), 2026-11-26 (#217) und 2026-11-28 (#216) sauber, F2, F3, F4, F9, F10 dort nicht einzeln geprüft; Schließen eines Worker-Tabs mit laufender Claude-Session offen (seit 2026-11-12) ⏳
- [ ] **herdr-app-umstellung: 5 Review-Findings unter dem Cap** — Kontext: am Ende von `archive/herdr-app-umstellung/review.md`, alles Kleinigkeiten; dazu F6 (Heredoc, L38) übersprungen (seit 2026-11-12) ⏳
- [ ] **INBOX #112 (Checkliste vor dem Feature-Start) auf `dtb:implement` Schritt 1 umhängen** — Kontext: seit #179 startet `feature-start` keine Features mehr; beim nächsten `/dtb:idea-review` umformulieren (Nachtrag 2 zum Hand-off #179) (seit 2026-11-10) ⏳
- [ ] **#178 plan-in-einem-befehl: ersten echten `/dtb:feature-plan`-Lauf beobachten** — Kontext: erster Lauf mit der neuen Fassung am 2026-11-13 in der Pane von #199 (Struktur-Check 5/5, Spec und Plan in einem Lauf); Backlog-Zweig dort planmäßig übersprungen (Worktree), Fehlerpfad „impl-plan nicht installiert" weiter ungefahren — den nächsten Lauf im Haupt-Checkout ansehen (seit 2026-11-09) ⏳
- [ ] **#22 seed-skew-aktiv-melden: fetch-Teil der Abhilfe-Befehle im ersten echten Bestandsprojekt-Lauf beobachten** — Kontext: im Pane bewusst ungetestet (Kit-Klon nicht angefasst), show/diff/mv an einer Kopie gruen; naechster `kit-sync check` in einem Zielprojekt mit altem Seed (z. B. PKP) — seit #179 weicht der Seed (§7.3) überall ab (seit 2026-11-09) ⏳
- [ ] **checkpoint-ohne-rueckfragen: Nachbesserung Erfassungs-Block beim ersten Checkpoint nach dem Merge prüfen** — Kontext: Probelauf-Befund 1 (Alters-Zeile nicht mehr unter „Erfasst:"); erster Echtlauf mit Funden und ⏳ ist der Checkpoint 2026-11-06 — dessen Bestätigung ansehen; die Nachmessung 2026-11-20 hat das nicht geprüft (seit 2026-11-03) ⏳
- [ ] **projekt-dashboard: 2 Review-Findings unter dem Cap** — Kontext: feste Slot-Zahl in Schritt 5 (durch #158 jetzt 9, `grep -c` zaehlt Zeilen), Guard-Kopie ohne Spiegel-Eintrag in `skills/CLAUDE.md` (seit 2026-10-27 · behalten 2026-11-03) ⏳
- [ ] **dtb-assistant: Probeseite project-dashboard.html loeschen oder behalten** — Kontext: Testbett ohne Git, Rest aus dem Probelauf Phase 2 (seit 2026-10-27 · behalten 2026-11-03) ⏳
- [ ] **A1-A4 beim naechsten echten Pane-Wechsel beobachten** — Kontext: Weiche nur „Wechsel"/„Ende", Offene Punkte als Momentaufnahme, kein leerer Wiederholungs-Block, Resume zeigt eigenen Change — in Abnahme 4.2 (Wegwerf-Change) A1, A2, A4 gesehen, A3 nicht; zählt erst an einem echten Change; 2026-11-13 (#199), 2026-11-26 (#217) und 2026-11-30 (#216) nur „Ende", kein Wechsel (seit 2026-10-22 · behalten 2026-10-29) ⏳
- [ ] **triage-vorsortierung: Review-Findings unter dem Cap** — Kontext: in `archive/triage-vorsortierung/review.md`, u. a. B1 (Lektions-Dublette ohne eigenen Vorschlag in 3b), Meldezeile verschobene Zeilen, „streichen" dreifach, Guard-Tabelle (seit 2026-10-18 · behalten 2026-11-03) ⏳
- [ ] **TypeSafe-Key rotieren** — Kontext: L71 auf beiden Rechnern eingetreten, Key steht in zwei Session-Transcripts (seit 2026-09-28 · behalten 2026-10-29) ⏳
- [ ] **`/dtb:idea-triage`** — Kontext: 139 ungesichtet, mit Vorsortierung; #54/#70 sind korrekt escapt (geprüft 2026-11-06) (seit ≤2026-09-09 · behalten 2026-10-29) ⏳
- [ ] **edge-tts auf dem Arbeitsrechner aktualisieren** — Kontext: `pip install --user --upgrade edge-tts --cert ~/.claude/tts/ca-bundle.pem` (L88) (seit 2026-10-15 · behalten 2026-10-29) ⏳

---

## Abgeschlossene Meilensteine (kompakt)

| Datum | Meilenstein | Ergebnis | Details |
|-------|-------------|----------|---------|
| 2026-12-04 | #239 frage-stellen-inventur per Pane umgesetzt, abgenommen, gemergt | Kanon „Drei Klassen je Frage-Stelle" mit F1–F52 (Code 20 / Modell 6 / Mensch 26), INBOX #242–#244; impl-review 10× FIXED; L160–L163, #241 | `2026-12/2026-12-04.md` |
| 2026-12-02 | INBOX #238/#239 aus mega.dev #91/#92 (s04) übernommen, Inventur zu #239 | 41 Frage-Stellen (Code 20 / kleines Modell 6 / Mensch 15), Stichprobe 37 Sitzungen ohne Abweichung vom Vorschlag; Nachtrag in #239, Notiz `features/frage-stellen-inventur/`; L157–L159, #240 | `2026-12/2026-12-02.md` |
| 2026-12-01 | INBOX #232–#237 aus mega.dev #85–#90 (s03/s04) übernommen | 6 Ideen ohne Dublette, 24 Belege bestätigt, Rückmeldung an t1q; L156 (CR-Prüfung korrigiert L104) | `2026-12/2026-12-01.md` |
| 2026-11-30 | #216 claude-md-ohne-codebase-karte per Pane umgesetzt, abgenommen, gemergt | Vorlage ohne Codebase-Karte, Check 6 misst Bytes gegen 15 KB, Kit-CLAUDE.md 26 344 → 14 318 B; impl-review 10× FIXED; #229–#231 aus mega.dev s02; L153–L155 | `2026-11/2026-11-30.md` |
| 2026-11-28 | lesson-curate über 134 Lektionen | 12 ausgemustert (10 überholt, v. a. alte herdr-CLI · 1 doppelt · 1 gehoben), 2 zurückgestellt, 80 → 73 KB; L152, #227 | `2026-11/2026-11-28.md` |

---

## Pausierte Themen

Keine.

---

## Handoff

**Naechster Befehl:** `/dtb:workflow-next`
**Empfehlung:** Neue Session mit `/clear` starten, dann `/dtb:workflow-resume` (stellt Kontext her), danach obigen Befehl.
**Becken:** 139 ungesichtet → /dtb:idea-triage
