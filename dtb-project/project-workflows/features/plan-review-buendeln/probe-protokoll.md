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
