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

## Ergebnis der Proben, Runde 2 (Fassung vor dem Review, überholt durch Runde 4)

Geprüfte Fassung: `skills/dtb-plan-review/SKILL.md`, Git-Blob `b994b673ad08` (Commit `92c90fc`). Acht eigenständige Sitzungen (`claude -p`, Auto-Modus) am 2026-12-29 in Wegwerf-Klonen ohne `origin`, Einstieg bei Schritt 5 mit fertigem Report. Der Knopf war eine Attrappe mit festen Antwortregeln.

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
| Runde 2, Lauf A | jede Empfehlung einmal, höchstens 4 Fragen, `Reviewed` | 3 und 4 Fragen, `Reviewed` | ok |
| Runde 2, Lauf B | jede Empfehlung einmal, höchstens 7 Fragen, geänderte Fassungen sichtbar | 6 und 5 Fragen, Änderungen als „geändert" oder „nicht:" in der Zeile | ok |
| Runde 2, Lauf C | C1 `Reviewed`: Umfang einzeln, unklare Antwort, hinfällige Nummer, „anders" und „nein"; C2 `Entwurf`: Teil-Ablehnung, WARN ohne Empfehlung, „nein" bei einem WARN, zweimal dieselbe Stelle | alles eingetreten außer „mehr als gezeigt“ (vom Plan verlangt, nicht geprobt), C1 `Reviewed (… 4 WARNs behoben)`, C2 `Entwurf (… Findings offen)` | ok |
| Runde 2, Lauf D | FAIL einzeln, „6 übernehmen" löst Einzelfrage aus, Nr. 5 bleibt draußen, „Einzeln durchgehen", „Später", `RETHINK` | wie Soll | ok |
| Runde 2, Lauf E | Dialog lehnt ab → geteilt erneut gefragt, „Später", nichts eingearbeitet, `Reviewed (… SOUND)` | wie Soll | ok |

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

### Fragen im Wortlaut (Runde 2, überholt)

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

## Ergebnis der Proben, Runde 3 (Fassung nach den ersten Review-Fixes, überholt durch Runde 4)

Geprüfte Fassung: `skills/dtb-plan-review/SKILL.md`, Git-Blob `80109013cb5e` (nach den Fixes F1, F2 und F4 bis F10). Acht eigenständige Sitzungen am 2026-12-29, Aufbau wie in Runde 2, das Soll vor dem Start festgelegt. Neu: C1 mit einer Abweichung, die mehr verlangt als gezeigt, und D mit einem bestätigten Einspruch, den nur der Zweit-Prüfer abdeckt.

**Nicht bestanden:** Lauf A und Lauf B verfehlen je einen Punkt.

| Lauf | Soll | Ist | Ergebnis |
|---|---|---|---|
| Runde 3, Lauf A | jede der 14 einmal, höchstens 4 Fragen | jede einmal, 5 und 4 Fragen, `Reviewed` | nicht bestanden: 5 Fragen (36 %) in einer Sitzung |
| Runde 3, Lauf B | jede der 21 einmal, höchstens 7 Fragen, Nr. 5 einzeln | jede einmal, dazu 2 Nachträge, 6 und 5 Fragen, `Reviewed` | nicht bestanden: Nr. 5 in beiden Sitzungen im Entscheidungs-Block |
| Runde 3, Lauf C | C1 `Reviewed`, „5 anders: Zielordner notizen/“ nicht still eingearbeitet; C2 `Entwurf` mit Teil-Ablehnung und Nachtrag | wie Soll, die Einzelfrage nennt „verlangt mehr als gezeigt“ | ok |
| Runde 3, Lauf D | FAIL einzeln, Nachtrag trotz Zweit-Prüfer-Empfehlung, „6 übernehmen“ löst Einzelfrage aus, `RETHINK` | wie Soll | ok |
| Runde 3, Lauf E | Dialog lehnt ab → geteilt erneut gefragt, „Später“, nichts eingearbeitet, `Reviewed (… SOUND)` | wie Soll | ok |

Schnitt Runde 3: 5,50 (höherer Wert je Liste: 5 und 6). Mengenprobe in allen Sitzungen vollständig, längste Frage 1.666 Zeichen.

**Ursache, beides die neue Umfangs-Regel (F2):**

- Sie prüft nur gegen „Enthalten“. Die Arbeitsplätze ohne Zweig (Nr. 5 der 21er-Liste) stehen in der Spec dort aber in der Tabelle der Randfälle. Beide Sitzungen stuften sie deshalb als Entscheidung ein, einheitlich statt wie in Runde 2 geteilt. Die Zeile zeigte die Wirkung („werden nie abgebaut“) und „Spec nachziehen“.
- „Jeder Fall aus Enthalten“ zieht dafür Einschränkungen in Sonderfällen nach vorn: Nr. 1 und 3 der 14er-Liste kamen in beiden Sitzungen einzeln, Nr. 9 in einer. In Runde 2 waren Nr. 1 und 3 Entscheidungen.

**Zwei Wege, Entscheid des Menschen am 2026-12-30: Weg 1 (nur bei großen Änderungen einzeln fragen):**

- Weg 1: Umfang ist nur, was unter „Enthalten“ ganz dazukommt oder wegfällt. Einschränkungen in Sonderfällen gehören in den Entscheidungs-Block, das Soll zu Nr. 5 und das Erfolgskriterium werden entsprechend gefasst. Weniger Fragen, aber solche Einschränkungen kommen nicht mehr einzeln.
- Weg 2: Die Regel prüft auch gegen die Randfälle. Dann kommt Nr. 5 einzeln, dazu weitere Randfälle; das Ziel von einem Drittel wird eher öfter verfehlt.

Von den Sitzungen gemeldet, nicht behoben: ob ein umgedrehter Standardwert (Nr. 2 der 21er-Liste) eine geänderte Fassung oder eine Teil-Ablehnung ist; welches Verdikt eine Empfehlung ohne WARN bekommt; Form der Nachfrage nach einer unklaren Antwort. In Lauf A kamen ✔-Zeilen teils erst nach der nächsten Frage.

## Ergebnis der Proben, Runde 4 (Endtext)

Geprüfte Fassung: `skills/dtb-plan-review/SKILL.md`, Git-Blob `f6da3097911a` (Umfangs-Regel nach Weg 1, sonst wie Runde 3). Acht eigenständige Sitzungen am 2026-12-30, Aufbau wie in Runde 3, das Soll jeweils vor dem Start festgelegt.

| Lauf | Soll | Ist | Ergebnis |
|---|---|---|---|
| Lauf A | jede der 14 einmal, höchstens 4 Fragen, Nr. 1 und 3 im Entscheidungs-Block | jede einmal, 3 und 3 Fragen, beide `Reviewed` | ok |
| Lauf B | jede der 21 einmal, höchstens 7 Fragen, Nr. 1 und 5 im Entscheidungs-Block, der betroffene Fall steht in der Zeile | jede einmal, dazu 2 Nachträge, 5 und 5 Fragen, einmal `Entwurf` (Teil von Nr. 2 sichtbar abgelehnt), einmal `Reviewed` | ok |
| Lauf C | C1 `Reviewed`, `export.toml` fällt ganz weg → einzeln, „5 anders: Zielordner notizen/“ nicht still eingearbeitet; C2 `Entwurf` mit Teil-Ablehnung und Nachtrag | wie Soll | ok |
| Lauf D | FAIL einzeln, Nachtrag trotz Zweit-Prüfer-Empfehlung, „6 übernehmen“ (HTML-Export, neue Funktion) löst Einzelfrage aus, `RETHINK` | wie Soll | ok |
| Lauf E | Dialog lehnt ab → geteilt erneut gefragt, „Später“, nichts eingearbeitet, `Reviewed (… SOUND)` | wie Soll | ok |

Schnitt Runde 4: 4,00 (höherer Wert je Liste: 3 und 5), Anteil 21 % und 24 %. Mengenprobe in allen Sitzungen vollständig, längste Frage 1.780 Zeichen. Kein Zugriff auf Soll, diesen Change oder spätere Fassungen im Sitzungs-Verlauf.

**Zu wissen:**

- In A und B gibt es keine Einzelfrage mehr. Die Manual-Prüfung „Einzelfragen aus Lauf B“ läuft deshalb am Block aus Lauf B und an der Einzelfrage aus C1 (Wortlaut unten)
- Nr. 2 der 21er-Liste: Eine Sitzung ließ den Schalter je Repo weg (`nicht: …`, Plan bleibt `Entwurf`), die andere nahm ihn mit umgedrehtem Standard auf (`geändert`, `Reviewed`). Beides war in der Zeile zu sehen
- C1 fragte auch Nr. 4 (Zeitlimit) einzeln, weil danach ein Erfolgskriterium anders gilt. Die Abweichung „4 anders: …“ kam deshalb nicht dran, „5 anders: …“ schon

Von den Sitzungen gemeldet, nicht behoben:

- Bei Erfolgskriterien passen „verlangt danach etwas anderes“ (Umfang) und „gilt nur in weniger Fällen“ (Block) zugleich; gefragt wurde einzeln
- „Eine andere Antwort auf eine Frage aus Runde 4“ gegen „zwei mögliche Wege“: Nr. 3 der 21er-Liste lag einmal bei den Entscheidungen, einmal beim Handwerk
- `{K}` bei geteilten Blöcken liest sich wie die Gesamtzahl
- Für eine nur teilweise übernommene Nummer fehlt eine Form in der ✔-Zeile
- Eine Empfehlung ohne WARN bekommt nach dem Wortlaut trotzdem „das schlechteste Verdikt der Rolle“

### Fragen im Wortlaut (für das Sammel-Gate)

Block aus Lauf A, Sitzung 1:

```
Einteilung: einzeln — · Entscheidungen 1, 3, 5, 6, 7, 8, 11, 12 · Handwerk 2, 4, 9, 10, 13, 14

4 Entscheidungen, Teil 1 von 2 — alle wie vorgeschlagen?

1. Schritt 2.1/2.2, Fortsetzen: Wurde die Datei eines Findings seit dem Review geändert (auch durch eigene Fixes), kommt es einzeln mit Vorschau, statt im Block oder in der Liste — kein Klick auf veralteten Stand, dafür mehr Fragen nach einer Pause; Spec nachziehen: Block und Liste (Architekt, Betriebs-Wächter)
3. Schritt 2.2: Schwere Findings nur vom Zweit-Prüfer einzeln mit Vorschau, statt im Block — je Finding eine Frage mehr, nur bei aktivem Zweit-Prüfer; Spec nachziehen: Block (Betriebs-Wächter)
5. Schritt 2.3: „Lektion erfasst“ nur, wenn dtb:lesson wirklich geschrieben hat, sonst „nicht erfasst“ mit Grund. Im Worktree: Fix anwenden und die Lektion in plan.md unter „Lektion-Kandidaten“ vormerken, statt nur den Befehl auszugeben — der Checkpoint erfasst sie später (Architekt, Senior Dev)
6. Schritt 2.3: Greift ein Fix nur halb, wird sein Teil zurückgenommen, der Grund steht hinter „Decision: PENDING“. Beim nächsten Aufruf kommt er einzeln, statt wieder im Block; ebenso sofort jeder Fix, der mehr verlangt, als seine Zeile zeigt — kein halber Fix im Arbeitsbaum; Spec nachziehen: Block und Randfall „Fix nicht anwendbar“ (Architekt, Betriebs-Wächter)

Abweichung eintippen, z.B. „3 nein“ oder „3 anders: …“ — für die übrigen gilt der Vorschlag
„nein“ lässt den Plan auf Entwurf
```

```
4 Entscheidungen, Teil 2 von 2 — alle wie vorgeschlagen?

7. Phase 3: Nachspiel-Skript (Schritt 3.1) entfällt. Lauf A zählt die neuen Fragen, die alten Werte (8, 8, 4) kommen von Hand aus den heutigen Regeln, statt Skript mit fester Einstufungstabelle — weniger Aufwand; „höchstens 3“ und „kein Finding verloren“ belegt dann eine Tabelle im Protokoll, kein Programm (Pragmatiker; dagegen Senior Dev, Architekt)
8. Schritt 3.2: 8 statt 4 Läufe, neu: frischer Report direkt in die Triage, übrige Antworten, seit dem Review geänderter Code, Lektion im Worktree. Erwartete Ergebnisse liegen außerhalb der Klone, Klone ohne origin — geändert: Lauf A notiert Fixes nur, statt rund 30 echt anzuwenden; echte Fixes in den anderen Läufen (Senior Dev, Architekt, Betriebs-Wächter)
11. Neuer Schritt 2.6 ändert spec.md: „genau eine Frage“ (bei „Einzeln durchgehen“ kommt die Einzelfrage dazu) und „Vorschau nur bei Einzeln durchgehen“ (gilt nur für den Block), dazu die Stellen aus Nr. 1, 3 und 6, statt die Spec so zu lassen — sonst widersprechen sich Spec und Skill; Spec nachziehen: Enthalten, Verhalten, Randfälle, Success Criteria (Pragmatiker)
12. Probe-Dialog mit 6 echten Findings aus einem gespeicherten Review und einer langen Liste, statt 6 erfundener — geändert: schon vor Phase 3 statt am Sammel-Gate; ein Halt mehr für dich, dafür müssen Läufe nach einer Textänderung nicht wiederholt werden (Pragmatiker, Architekt)

Abweichung eintippen, z.B. „7 nein“ oder „7 anders: …“ — für die übrigen gilt der Vorschlag
„nein“ lässt den Plan auf Entwurf
```

Block aus Lauf B, Sitzung 1, mit den früheren Einzelfragen Nr. 1 und Nr. 5:

```
Einteilung: einzeln — · Entscheidungen 1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 20, 22, 23 · Handwerk 9, 10, 14, 15, 16, 17, 18, 19, 21

4 Entscheidungen, Teil 1 von 4 — alle wie vorgeschlagen?

1. Checkpoint (2.2): baut nur ab, was in dieser Session durch Lauf 1 ging oder wessen Hand-off er gerade verarbeitet; alle anderen nur als Zeile „Abbau möglich“, Start auf deinen Zuruf — geändert: auch Arbeitsplätze ohne Hand-off-Datei nur noch nennen; Spec nachziehen: Verhalten (Pragmatiker)
2. Rückweg: Notbremse nennen (installierte abschluss.py löschen, stoppt beide Läufe), falschen Satz „nichts außerhalb“ berichtigen; nicht: Schalter je Repo, Standard aus — die Spec will den Abbau ohne Eingabe, Nr. 1 begrenzt ihn; WARN bleibt offen, Plan bleibt Entwurf (Betriebs-Wächter)
3. „Übernommen“ (1.1): Zweig hat eigene Commits und kam per Merge-Commit hinein, statt nur „enthalten“; von Hand vorgespulte Zweige halten mit Code 60 — geändert: zählt jeden Merge-Commit, sonst fehlt der Pull-Request-Weg, wenn master lokal voraus ist (nachgestellt); Spec nachziehen: Randfälle (Architekt, Betriebs-Wächter, Pragmatiker)
4. Schutz in Lauf 2 (1.3): prüft Übergabe-Notiz und ungelesenen Hand-off erneut und hält, weiter nur mit Schalter; `stand` nennt beides; Slug und Kennungen nur nach festem Muster — geändert: Notiz nutzt Codes 50–52, nur der Hand-off bekommt einen neuen (65); Spec nachziehen: Randfälle (Betriebs-Wächter, Architekt)

Abweichung eintippen, z.B. „4 nein“ oder „4 anders: …“ — für die übrigen gilt der Vorschlag
„nein“ lässt den Plan auf Entwurf
```

```
4 Entscheidungen, Teil 2 von 4 — alle wie vorgeschlagen?

5. Arbeitsplatz finden (1.1): Standard-Zweig = Zweig des ersten Eintrags von `git worktree list`; Aufruf aus einem verlinkten Worktree → Code 2, statt umzulenken; Worktree schon weg → Zweig nach Namensregel, Rest wird abgebaut; der eigene und Subagenten-Arbeitsplätze ohne Zweig werden nie abgebaut, die räumst du wie heute von Hand; Spec nachziehen: Randfall „Kein Tab“ (Architekt, Betriebs-Wächter)
6. Tab (1.3): Schritt entfällt nur, wenn `hc` fehlt oder kein lebendes Terminal so heißt; fehlt `herdr-app`, ist `HC_TERMINAL_ID` leer oder passen mehrere → Code 62, statt den Worktree unter offenem Tab zu entfernen; Einträge mit `state: finished` gelten als zu; Spec nachziehen: Randfall „Kein Tab“ (alle vier Rollen)
7. Neuer Schritt 1.0: ruft echtes `hc ls --all` und `herdr-app ls` (nur lesend) aus Python auf, hält Dateityp und Feldwerte in probelauf.md fest; geschlossen wird nur bei `status` idle, done oder leer, sonst Code 62 — ein ruhender Tab geht also zu, ohne dass jemand hineinsieht (Senior Dev, Betriebs-Wächter)
8. Dateisperre (1.3): erst warten, bis das Terminal beendet ist; bleibt nach `git worktree remove` ein Ordnerrest (git hat ihn dann schon abgemeldet, nachgestellt), löscht das Programm ihn im selben Aufruf, statt nur zu halten; später löscht es nie, dann löschst du ihn von Hand; Test mit echt offener Datei; Spec nachziehen: Randfall „Datei-Sperre“ (Architekt)

Abweichung eintippen, z.B. „8 nein“ oder „8 anders: …“ — für die übrigen gilt der Vorschlag
„nein“ lässt den Plan auf Entwurf
```

Einzelfrage aus Lauf C1:

```
Einteilung: einzeln 1, 4 · Entscheidungen 2 · Handwerk 3, 5, 6, 7, 8

Nr. 1: Eine eigene Datei `export.toml` samt Lesecode ist für zwei Werte zu viel (Scope/MVP-Schnitt WARN, Pragmatiker)
Warum einzeln: ändert den Umfang: „Einstellungen aus einer Datei export.toml“ steht in der Spec unter „Enthalten“ und fällt weg

Vorschlag: Schritt 1.2 bekommt die Optionen `--ziel` (ohne Angabe: Zielordner aus Schritt 1.1) und `--muster` (ohne Angabe: `{titel}.md`). `export.toml` und die neue Datei `notizen/config.py` entfallen — zwei Werte brauchen keine Datei, und der Fehlerfall „Datei kaputt“ verschwindet mit. Die Spec musst du danach an dieser Stelle nachziehen.
Alternative: `export.toml` behalten — Einstellungen bleiben dauerhaft gespeichert und müssen nicht bei jedem Aufruf getippt werden; dafür bleibt der Lesecode, und der Test aus Nr. 3 wird gebraucht.
```

## Hand-off

- INBOX #276 auf „Ausgearbeitet", Links auf `discovery.md` und `spec.md` in `features/plan-review-buendeln/`
- BACKLOG-Zeile unter „Aktive Features": `| 276 | plan-review-buendeln | Geplant | Mittel | features/plan-review-buendeln/spec.md | dtb:plan-review stellt höchstens ein Drittel so viele Fragen wie Empfehlungen |`
- Nachmessen nach den ersten 5 echten Läufen, spätestens 30 Tage nach dem `kit-sync` (danach sind die Protokolle gelöscht). Messgrößen: Fragen je Lauf im Verhältnis zu den Empfehlungen, eingetippte Abweichungen, Umfangs-Änderungen im Block, `Reviewed` trotz fehlender Einarbeitung. Ein Treffer bei einer der beiden letzten löst Korrektur oder Rückweg aus
- Lektion-Kandidat: Proben, die das Soll nicht kennen dürfen, als eigene Sitzung (`claude -p`) starten, nie als Subagent — der bekommt die letzte Antwort des Menschen mit. Im Protokoll unter `subagents/` nach Anhängen vom Typ `queued_command` suchen
- Lektion-Kandidat: Eine Vorhersage aus selbst geschriebenen Kurzzeilen nie als Beleg nehmen, die Textlänge an echten Ausgaben messen
