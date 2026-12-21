# Aufgabe: Sende-Zeile für hc send

**Erstellt:** 2026-12-21 (nachträglich — umgesetzt 2026-12-19/20, ohne Change-Ordner)
**Prioritaet:** Mittel
**Status:** Abgeschlossen <!-- explizit gesetzt 2026-12-21 (dtb:archive) — Erledigt 5/5, Commit db101e8 -->
**Bereich:** Skills `dtb:worker`, `dtb:workflow-resume`, `dtb:pane-start` (Rückweg Pane → Orchestrator)

---

## Beschreibung

INBOX #236: Die Wiederholung beim `hc send` des Pane-Workers (Hand-off und `WORKER-MELDUNG`)
stand als Prosa im Pane-Auftrag. Sie wird zu einer festen Bash-Zeile, die das Modell wörtlich in
EINEM Aufruf ausführt: höchstens vier Versuche, Exit 9 = 30 s warten, jeder andere Fehler bricht
ab, nie `--force`. Die Spiegel in `dtb:workflow-resume` (Rückweg-Zeile, Schritt 2a) und
`dtb:pane-start` (Begrüßungstext) ziehen zeichengleich mit.

## Begruendung

Zahl der Versuche, Wartezeit und Exit-Code-Weiche hingen davon ab, ob der Worker den Satz richtig
liest — gerade auf dem Rückweg, auf dem Becken #198/#206 schon Zustellfehler belegen. Regel L118:
Warten und Wiederholen gehören ins Skript, nie in Modell-Anweisungen.

## Schritte

- [x] Sende-Zeile in `dtb:worker` (Pane-Auftrag: Hand-off und `WORKER-MELDUNG`) — Limen-Job `kit-236`
- [x] Spiegel in `dtb:workflow-resume` Schritt 2a (Rückweg-Zeile) zeichengleich mitziehen
- [x] Dritte Kopie in `dtb:pane-start` (Begrüßungstext) mitziehen — Prüfbefund 1 der Kit-Abnahme, Fortsetzung `kit-236b`
- [x] `M=…` und Schleife in eine Zeile, Leer-Schutz `SEND-FEHLT leer` — Prüfbefund 2 (leere Nachricht mit `SEND-OK`, per Attrappe belegt), Fortsetzung `kit-236b`
- [x] Prüfung im Kit: Lint 0 Fehler, Selbsttest grün, Stub-Test 0/9/3/leer; Übernahme als ein Commit `db101e8` auf master, gepusht, installierte Kopien bytegleich (geprüft 2026-12-21)

## Ergebnis

Eine Sende-Zeile, zeichengleich an allen drei Stellen. Beleg: Commit `db101e8`
(`fix(dtb-worker): hc-send-Wiederholung als feste Sende-Zeile statt Prosa (#236)`), Ablauf im
Session-Log `project-changelog/2026-12/2026-12-20.md`. Gebaut von einem Limen-Job im Versuch
mega.dev #104 (Limen als Träger: Becken #254). Die zwei Auftragstexte an Limen liegen daneben
(`limen-auftrag.md`, `limen-auftrag-fortsetzung.md`, 2026-12-21 aus Ubuntu übernommen; Klon,
Bundle und Zweig `limen/236` danach gelöscht).

Offen, nicht Teil dieser Aufgabe: echter Pane-Lauf mit der neuen Zeile (Rückweg an den
Orchestrator am 2026-12-20 einmal mit `SEND-OK` benutzt).

---

**Erfasst mit:** `/dtb:task` (nachträglich, Weg 1 aus der Session 2026-12-21)
