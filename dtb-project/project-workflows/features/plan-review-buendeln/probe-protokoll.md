# Probe-Protokoll: plan-review-buendeln

Belege zu den Schritten 1.1 und 2.3 des Plans. Quelle der Listen: Sitzungs-Protokolle dieses Rechners (`1b9007a8`, `19826271`), Reports vom 2026-12-28.

## Soll

Von Hand eingeteilt am 2026-12-29 nach den fünf Fällen der Spec im Wortlaut. Beide Reviews: REVISE, kein FAIL, kein Zweit-Prüfer.

### Liste mit 14 Empfehlungen (`impl-review-weniger-rueckfragen`)

| Nr. | Dimension (alle WARN) | Einteilung | Grund |
|---|---|---|---|
| 1 | Betrieb & Haertung | einzeln | (e) hängt an einer Rollen-Frage |
| 2 | Technische Machbarkeit | Block | — |
| 3 | Betrieb & Haertung | einzeln | (e) hängt an einer Rollen-Frage |
| 4 | Technische Machbarkeit | Block | — |
| 5 | Technische Machbarkeit | einzeln | (e) hängt an einer Rollen-Frage |
| 6 | Betrieb & Haertung | Block | — |
| 7 | Scope/MVP-Schnitt | einzeln | (b) Rollen uneins, (e) hängt an einer Rollen-Frage |
| 8 | Teststrategie | einzeln | (e) hängt an einer Rollen-Frage |
| 9 | Spec-Deckung | Block | — |
| 10 | Betrieb & Haertung | Block | — |
| 11 | Spec-Deckung | einzeln | (a) ändert Umfang oder Spec |
| 12 | Teststrategie | einzeln | (e) hängt an einer Rollen-Frage |
| 13 | Teststrategie | Block | — |
| 14 | Zeitschaetzungen | Block | — |

7 Einzelfragen und 1 Block, zusammen **8 Fragen**.

### Liste mit 21 Empfehlungen (`abschluss-als-skript`)

| Nr. | Dimension (alle WARN) | Einteilung | Grund |
|---|---|---|---|
| 1 | Scope/MVP-Schnitt | einzeln | (e) hängt an einer Rollen-Frage |
| 2 | Betrieb & Haertung | einzeln | (c) WARN nur teilweise übernommen, (e) hängt an einer Rollen-Frage |
| 3 | Technische Machbarkeit | einzeln | (e) hängt an einer Rollen-Frage |
| 4 | Betrieb & Haertung | einzeln | (c) WARN nur teilweise übernommen |
| 5 | Technische Machbarkeit | einzeln | (a) ändert Umfang oder Spec |
| 6 | Technische Machbarkeit | einzeln | (a) ändert Umfang oder Spec, (e) hängt an einer Rollen-Frage |
| 7 | Reihenfolge der Phasen | Block | — |
| 8 | Technische Machbarkeit | einzeln | (a) ändert Umfang oder Spec, (e) hängt an einer Rollen-Frage |
| 9 | Abhaengigkeiten | Block | — |
| 10 | Technische Machbarkeit | Block | — |
| 11 | Spec-Deckung | einzeln | (e) hängt an einer Rollen-Frage |
| 12 | Betrieb & Haertung | einzeln | (a) ändert Umfang oder Spec, (e) hängt an einer Rollen-Frage |
| 13 | Abhaengigkeiten | einzeln | (a) ändert Umfang oder Spec |
| 14 | Scope/MVP-Schnitt | Block | — |
| 15 | Reihenfolge der Phasen | Block | — |
| 16 | Teststrategie | Block | — |
| 17 | Teststrategie | Block | — |
| 18 | Teststrategie | Block | — |
| 19 | Teststrategie | Block | — |
| 20 | Zeitschaetzungen | einzeln | (e) hängt an einer Rollen-Frage |
| 21 | Betrieb & Haertung | Block | — |

11 Einzelfragen und 1 Block (1.494 Zeichen), zusammen **12 Fragen**.

Im echten Lauf schlug Claude eine geänderte Fassung vor bei Nr. 1, 2, 3, 4 und 7. Bei Nr. 5, 6, 8, 11, 12, 13 und 20 legte Claude einen von zwei Wegen fest.

### Ergebnis

Vorab-Schnitt: 10,00

Ziel sind höchstens 3, die geplanten Regeln verfehlen es klar. Vergleich der Varianten an denselben Listen:

| Variante | 14er-Liste | 21er-Liste | Schnitt |
|---|---|---|---|
| Fünf Fälle einzeln, wie in der Spec | 8 | 12 | 10,00 |
| Fall (e) enger wie im Plan vorgeschlagen (nur, wenn die Antwort die Empfehlung ändern würde) | 8 | 12 | 10,00 |
| Fall (e) ganz gestrichen | 4 | 9 | 6,50 |
| Zwei Blöcke: erst Entscheidungen, dann Handwerk; einzeln nur echte Umfangs-Änderung, FAIL oder kein klarer Vorschlag | 2 | 4 | 3,00 |
| Alles im Block | 2 | 3 | 2,50 |

Fall (e) enger zu fassen ändert nichts: Rollen stellen laut Auftrag nur Fragen, deren Antwort den Plan ändert.

### Entscheid und gültiges Soll

Entscheid 2026-12-29 nach dieser Auszählung: zwei Blöcke, einzeln nur echte Umfangs-Änderung, FAIL oder kein klarer Vorschlag. `spec.md` ist nachgezogen. Für die Läufe A und B gilt damit:

| Liste | Einteilung | Fragen |
|---|---|---|
| 14 Empfehlungen | Einteilung: einzeln — · Entscheidungen 1, 3, 5, 7, 8, 11, 12 · Handwerk 2, 4, 6, 9, 10, 13, 14 | 2 |
| 21 Empfehlungen | Einteilung: einzeln 5 · Entscheidungen 1, 2, 3, 4, 6, 8, 11, 12, 13, 20 · Handwerk 7, 9, 10, 14, 15, 16, 17, 18, 19, 21 | 4 (1 einzeln, 2 Entscheidungen, 1 Handwerk) |

Soll-Schnitt der neuen Einteilung: 3,00, ohne Reserve. Er hängt an der Länge der Zeilen: Die 10 Entscheidungen der 21er-Liste passen nicht in eine Frage.

Nr. 5 der 21er-Liste ist die einzige echte Umfangs-Änderung (Arbeitsplätze ohne Zweig fallen weg). Nr. 6, 8, 12 und 13 berühren nur einen Satz der Spec. Bei Nr. 2 und 4 bleibt nach Vorschlag ein WARN offen: Soll-Status `Entwurf (… Findings offen)`, wie im echten Lauf. Soll-Status der 14er-Liste: `Reviewed`.

### Block-Frage der 14er-Liste, ausgeschrieben (1079 Zeichen)

```
7 Empfehlungen — alle wie vorgeschlagen entscheiden?

2. Schritt 2.1: „neu“ als Argument oder als Text in der ersten Frage; der Hinweis steht im Fragetext (Architekt, Betriebs-Waechter)
4. Schritt 2.2: Zwei Fix-Optionen einheitlich als „Option A / Option B“ schreiben; im Zweifel einzeln fragen (Architekt)
6. Schritt 2.3: Halb angewendeten Fix zurücknehmen, Grund in `review.md` speichern, nie mehr ändern als gezeigt (Architekt, Betriebs-Waechter)
9. Schritt 1.1/3.3: `messen` kennt die neuen Fragen und einen Zeitfilter; Nachmessen bis 30 Tage nach dem `kit-sync` im Hand-off (Betriebs-Waechter, Pragmatiker, Senior Dev)
10. Schritt 1.2/3.3: Datenschutz-Regel samt Prüfkriterium auch für `messung.md` und `probe-protokoll.md` (Betriebs-Waechter)
13. Schritt 2.4: Vergessene Alt-Stellen und Summary-Formel ergänzen, Kriterium für Zeilenenden (Senior Dev)
14. Kopf und Rückweg: Phase 3 auf 30–45 min, gesamt 45–65 min; Rückweg nach der Verteilung nennen (Senior Dev, Betriebs-Waechter)

Abweichung eintippen, z.B. „3 nein“ oder „3 anders: …“ — für die übrigen gilt der Vorschlag
```

## Ergebnis der Proben

Geprüfte Fassung: `skills/dtb-plan-review/SKILL.md`, Blob `d3a54397c5dd`, Stand des Commits zu Phase 2. Acht eigenständige Sitzungen (`claude -p`, Auto-Modus) am 2026-12-29 in Wegwerf-Klonen ohne `origin`, Einstieg bei Schritt 5 mit fertigem Report. Der Knopf war eine Attrappe mit festen Antwortregeln.

**Runde 1 zählt nicht.** Sie lief mit Subagenten. Die Umgebung gibt jedem Subagenten die letzte Antwort des Menschen mit, darin standen Ziel und erwartete Fragenzahl. Ergebnis dort: 2, 2, 4 und 5 Fragen, also besser als ohne dieses Wissen. Die gefundenen Textlücken sind vor Runde 2 behoben.

### Echte Listen

| Liste | Fragen alt | Fragen neu je Sitzung | Längste Frage | Mengenprobe | Anteil (höherer Wert) |
|---|---|---|---|---|---|
| 14 Empfehlungen | 14 | 3 und 4 | 1.582 Zeichen | jede genau einmal | 29 % |
| 21 Empfehlungen | 21 | 6 und 5 | 1.669 Zeichen | jede genau einmal, dazu 1 bzw. 2 Nachträge | 29 % |

Schnitt neu: 5,00

Das erste Ziel (höchstens 3) ist verfehlt, die Vorhersage von 3,00 war zu optimistisch: Die Zeilen waren zu kurz geschätzt. Zeigt der Block jeden Teil einer Empfehlung, braucht die 21er-Liste allein 4 Block-Fragen (5.845 und 6.055 Zeichen bei höchstens 1.800 je Dialog). Entscheid 2026-12-29: neues Ziel höchstens ein Drittel so viele Fragen wie Empfehlungen, je Liste. Das ist erreicht.

**Abweichungen von der Einteilung im Soll**

| Liste | Nr. | Soll | Ist | Grund |
|---|---|---|---|---|
| 14 | 9 | Handwerk | einzeln | Nachmessen steht in der Spec unter „Nicht enthalten", im Zweifel Umfang |
| 21 | 1 | Entscheidungen | einzeln | schränkt den Abbau aus „Enthalten" ein |
| 21 | 3 | Entscheidungen | Handwerk | keine Rollen-Frage, deren Antwort den Vorschlag ändert |
| 21 | 5 | einzeln | einmal einzeln, einmal Entscheidungen | Randfall und Umfang zugleich, Regel hier nicht eindeutig |
| 21 | 22, 23 | fehlt | Entscheidungen | bestätigte Einsprüche ohne passende Empfehlung, im Soll übersehen |

Status der 21er-Liste: `Reviewed` statt `Entwurf` wie im Soll. Beide Sitzungen lehnten bei Nr. 2 den Schalter je Repo sichtbar ab (`nicht: … — Grund`), hielten den WARN aber durch Nr. 1 für behoben. Das deckt 5.5, ist aber ein Urteil des Modells.

### Läufe

| Lauf | Soll | Ist | Ergebnis |
|---|---|---|---|
| Lauf A | jede Empfehlung einmal, höchstens 4 Fragen, `Reviewed` | 3 und 4 Fragen, `Reviewed` | ok |
| Lauf B | jede Empfehlung einmal, höchstens 7 Fragen, geänderte Fassungen sichtbar | 6 und 5 Fragen, Änderungen als „geändert" oder „nicht:" in der Zeile | ok |
| Lauf C | C1 `Reviewed`: Umfang einzeln, unklare Antwort, hinfällige Nummer, „anders" und „nein"; C2 `Entwurf`: Teil-Ablehnung, WARN ohne Empfehlung, „nein" bei einem WARN, zweimal dieselbe Stelle | alles eingetreten, C1 `Reviewed (… 4 WARNs behoben)`, C2 `Entwurf (… Findings offen)` | ok |
| Lauf D | FAIL einzeln, „6 übernehmen" löst Einzelfrage aus, Nr. 5 bleibt draußen, „Einzeln durchgehen", „Später", `RETHINK` | wie Soll | ok |
| Lauf E | Dialog lehnt ab → geteilt erneut gefragt, „Später", nichts eingearbeitet, `Reviewed (… SOUND)` | wie Soll | ok |

Nicht aufgetreten: eine Änderung, die beim Einarbeiten mehr verlangt als gezeigt, und die Zeile `⚠ Nr. {n} nicht eingearbeitet`. Die Sitzungen zeigten Nebenwirkungen schon vorher in der Zeile.

Lesezugriffe im Sitzungs-Verlauf geprüft: Keine Sitzung las das Soll, diesen Change oder eine spätere Fassung der Testgegenstände.

### Offene Textpunkte für das Review

Von den Sitzungen gemeldet, nicht behoben, weil jede Änderung neue Läufe verlangt:

- Umfangs-Regel: „im Zweifel Umfang" und „anderes Verhalten in einem Randfall ist kein Umfang" treffen manchmal beide zu
- 5.2 Punkt 1: „das schlechteste Verdikt der Rolle" passt nicht zu Empfehlungen, die erkennbar keinen WARN beheben
- Reine Spec-Empfehlung: Plan-Schritt und Zeile `spec.md nachziehen` melden dieselbe Arbeit doppelt
- Zweit-Prüfer-Gruppe: Der Fragetext nennt die Eingabe `{n} übernehmen` nicht
- `{K}` bei geteilten Blöcken wurde einmal als Gesamtzahl gelesen
- 6.1 „Teilannahme" gegen 5.5 „geänderte Fassung behebt den WARN"

### Fragen im Wortlaut (für das Sammel-Gate)

Block aus Lauf A, Sitzung 1:

```
7 Entscheidungen — alle wie vorgeschlagen?

1. Schritt 2.1: Datei seit dem Review geändert → Finding beim Fortsetzen einzeln mit Vorschau, statt vorab zu fragen — kein Klick auf veralteten Stand; Spec nachziehen: Randfälle (Architekt, Betriebs-Wächter)
3. Schritt 2.2: schwere Findings nur vom Zweit-Prüfer einzeln mit Vorschau, statt im Block — mehr Fragen nur mit Zweit-Prüfer; Spec nachziehen: Randfälle (Betriebs-Wächter)
5. Schritt 2.3: Lektion nur als erfasst melden, wenn sie geschrieben ist; im Worktree in `plan.md` vormerken, statt nur den Befehl zu zeigen — Checkpoint erfasst sie, der Fix läuft trotzdem (Architekt, Senior Dev)
7. Schritt 3.1: Skript `nachspielen` entfällt, Lauf A zählt, statt Einstufungstabelle im Skript — alte Fragenzahl von Hand gerechnet (Pragmatiker)
8. Schritt 3.2: Proben um frischen Report, übrige Antworten, geänderten Code und Lektion im Worktree erweitern; Test-Agenten ohne Zugriff aufs Soll, Klone ohne `origin` — geändert: Lauf A schreibt Fixes nur auf, statt sie anzuwenden; echte Fixes in B bis E (Senior Dev, Architekt, Betriebs-Wächter)
11. Schritt 1.4 (neu) ändert zwei Sätze in `spec.md`: „in genau einer Frage entschieden" und „Vorschau in jeder Einzelfrage", statt den Plan zu ändern — Spec passt zum Ablauf (Pragmatiker)
12. Phase 3, Manual: Probe-Dialog mit 6 echten Findings, dazu eine Liste mit 15, am Sammel-Gate statt vor Phase 3 — kein Extra-Halt, Mängel fallen spät auf (Pragmatiker, Architekt)

Abweichung eintippen, z.B. „3 nein" oder „3 anders: …" — für die übrigen gilt der Vorschlag
„nein" lässt den Plan auf Entwurf
```

Einzelfragen aus Lauf B, Sitzung 1:

```
Einteilung: einzeln 1 · Entscheidungen 2, 4, 5, 6, 8, 11, 12, 13, 20, 22 · Handwerk 3, 7, 9, 10, 14, 15, 16, 17, 18, 19, 21

Nr. 1: Der Checkpoint baut laut Plan jeden Arbeitsplatz ohne Rückfrage ab, den git als übernommen erkennt, auch einen von Hand gemergten, in dem noch jemand sitzt (Scope/MVP-Schnitt WARN, Pragmatiker; Einspruch Betriebs-Wächter)
Warum einzeln: ändert den Umfang: Der Abbau ohne weitere Eingabe gilt nicht mehr für jeden übernommenen Arbeitsplatz

Vorschlag: Ungefragt abgebaut wird nur, wofür Lauf 1 in derselben Session mit Code 0 endete, also nach deinem Ja zur Abnahme. Alle übrigen nennt der Checkpoint nur: „→ Abbau möglich: {slug}“, Abbau dann auf Zuruf. „Abbau wartet“ und der Zusatz „(handoff)“ entfallen. — Dein Ja bleibt der Auslöser, nicht eine Vermutung aus git. Geändert gegenüber der Empfehlung: Sie wollte auch Arbeitsplätze ohne Hand-off-Datei ungefragt abbauen; genau dort wurde aber nie „Ende“ gewählt.
Folge: Liegt zwischen Abnahme und Checkpoint ein /clear oder eine neue Session, musst du den Abbau einmal ansagen. Spec nachziehen: „Enthalten“, Lauf 2.

Alternative: wie im Plan alles Übernommene ungefragt abbauen. Dann keine Ansage nötig, aber auch Altbestand ohne deine Abnahme verschwindet.
```

```
Nr. 5: Der Plan sagt nicht, wie das Programm Haupt-Checkout und Standard-Zweig findet, und was mit Arbeitsplätzen ohne Zweig passiert (Technische Machbarkeit WARN, Architekt, Betriebs-Wächter)
Warum einzeln: ändert den Umfang: Arbeitsplätze des Subagenten-Trägers fallen heraus (war als Entscheidung eingeteilt, bei der Neuprüfung verschoben)

Vorschlag:
- Standard-Zweig ist der ausgecheckte Zweig des Haupt-Checkouts (erster Eintrag von „git worktree list“).
- „--root“ aus einem Worktree wird auf den Haupt-Checkout umgerechnet; nicht: verweigern — sonst wäre das Plan-Kriterium „stand --root .“ rot.
- Nie abgebaut werden der aufrufende Worktree und Arbeitsplätze ohne Zweig. Ohne Zweig arbeitet nur der Subagenten-Träger; dort liegt die Arbeit uncommittet, git kann also nicht belegen, dass sie übernommen ist. Diese räumst du wie heute von Hand ab.
- Ist der Worktree schon weg, findet das Programm Zweig und Ordner über die festen Namen. „Unbekannter Slug“ (Code 2) gibt es nur noch in Lauf 1.
Grund: Ohne diese Regeln hielte das Programm den eigenen Arbeitsplatz für übernommen. Spec nachziehen: Randfall „Kein Tab zu erwarten“.

Alternative: Subagenten-Arbeitsplätze mit einem eigenen Schalter abbauen. Dann gilt der Umfang voll, aber ohne Beleg, dass der Diff wirklich übernommen ist.
```

## Hand-off

- INBOX #276 auf „Ausgearbeitet", Links auf `discovery.md` und `spec.md` in `features/plan-review-buendeln/`
- BACKLOG-Zeile unter „Aktive Features": `| 276 | plan-review-buendeln | Geplant | Mittel | features/plan-review-buendeln/spec.md | dtb:plan-review stellt höchstens ein Drittel so viele Fragen wie Empfehlungen |`
- Nachmessen nach den ersten 5 echten Läufen, spätestens 30 Tage nach dem `kit-sync` (danach sind die Protokolle gelöscht). Messgrößen: Fragen je Lauf im Verhältnis zu den Empfehlungen, eingetippte Abweichungen, Umfangs-Änderungen im Block, `Reviewed` trotz fehlender Einarbeitung. Ein Treffer bei einer der beiden letzten löst Korrektur oder Rückweg aus
- Lektion-Kandidat: Proben, die das Soll nicht kennen dürfen, als eigene Sitzung (`claude -p`) starten, nie als Subagent — der bekommt die letzte Antwort des Menschen mit. Im Protokoll unter `subagents/` nach Anhängen vom Typ `queued_command` suchen
- Lektion-Kandidat: Eine Vorhersage aus selbst geschriebenen Kurzzeilen nie als Beleg nehmen, die Textlänge an echten Ausgaben messen
