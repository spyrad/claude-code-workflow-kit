# Probe-Protokoll: discovery-buendeln

Belege zu den Schritten 1.1, 1.6, 2.1 und 2.2 des Plans. Quelle: die Sitzungen zu #231 (`6ac1828c`) und #238 (`19826271`), nur in eigenen Worten.

## Nebenwirkungen

Was die entfallenden Fragen und Ausgänge nebenbei leisteten, und wer das künftig übernimmt.

| Entfällt | Fing nebenbei ab | Übernimmt künftig |
|---|---|---|
| Scan-Liste „weiter" (Schritt 2) | falsche oder fehlende Pfade, bevor Umfang und Plan darauf bauen | Liste wird nach dem Umfang berichtigt und per Glob geprüft (Schritt 3); sie steht im Entwurf |
| Umfang (3a) | offene Zuschnitt-Fragen der Idee („jetzt oder später") | Regel: Was die Idee selbst offen lässt, ist immer eine Entscheidung; kippt sie den ganzen Entwurf, Vorabfrage |
| Verhalten, Randfälle (3b, 3c) | Fälle, in denen mehrere Wege möglich sind, und falsche Annahmen von Claude | echte Entscheidungen nummeriert, alles Angenommene mit „(Vorschlag)" |
| Einschränkungen (3d) | Vorgaben, die nur der Mensch kennt | sichtbare Zeilen im Entwurf; Änderung als Text |
| Integrationspunkte (3e) | falsche Aussagen über andere Skills | Aussage über das Repo nur mit Fundstelle |
| fünf Haltepunkte 3a–3e | Gelegenheit für Rückfragen des Menschen (in #231 zweimal genutzt) | Rückfrage auf den Entwurf ist jederzeit möglich und nie eine Freigabe |
| Zwischenspeichern je Kategorie | Verlust bei Sitzungsende mitten in den Runden | keine Runden mehr; der ganze Entwurf ist vor dem Zeigen gespeichert |
| Name „weiter" (Schritt 5) | Ordnername, der nicht zum Branch passt | Branch-Name im Worktree ist der Vorschlag; Veto über die Kopfzeile |
| Knopf `Ja — …` (Schritt 8) | beiläufiger Text kann nichts freigeben | nur ein ausdrückliches Ja des Menschen auf den zuletzt gezeigten Entwurf |
| Ausgang `Erst klären` | offene Punkte wurden vor der Freigabe besprochen; `[Fach]`-Punkte mit Antwort abgehakt | Entscheidungen mit Vorschlag in derselben Nachricht; Regel für Antworten auf offene Punkte in der Antworttabelle |
| Ausgang `Korrekturen` | nachgefragt, was anders sein soll, dann ganze Kurzfassung erneut | Änderung direkt als Text; gezeigt werden nur die geänderten Zeilen |

## Soll

**Abweichungen vom Vorschlag:** keine, weder bei #231 noch bei #238. Jeder Vorschlag wurde angenommen. Ohne Anpassung wäre „Fehlende Stellen: 0" ohne Prüfung grün. Entscheid 2027-01-01: Gezählt werden die Stellen, an denen der Mensch eine offene Frage entschieden hat.

**Entscheidungen, zählen für „Fehlende Stellen":**

| Nr. | Idee | Frage | Entschieden |
|---|---|---|---|
| S1 | #231 | Vergleich mit dem vorigen Kit-Stand jetzt oder später? | später |
| S2 | #231 | Fälle mit natürlichem Auslöse-Satz jetzt oder später? | jetzt, drei der Fälle |
| S3 | #238 | Was geschieht mit den Gliedern, die nur das Modell ausführen kann (kit-sync, Checkpoint, Commit)? | Programm hält an und nennt den Befehl |
| S4 | #238 | Deckt das Ja zur Abnahme auch das Schließen des Tabs und den Abbau? | ja, keine eigene Frage |
| S5 | #238 | Was startet den zweiten Lauf nach dem Checkpoint? | Checkpoint nennt den Abbau, das Modell fährt ihn |
| S6 | #238 | Ungesendete Übergabe-Notiz: wie verhält sich das Programm? | Halt, weiter nur mit Bestätigungsschalter |
| S7 | #238 | Tab lässt sich nicht schließen: wie verhält sich das Programm? | Halt vor dem Entfernen des Arbeitsordners |

**Nur zur Information, kein Kriterium:** Bei #231 fielen nach der Freigabe zwei Widersprüche auf: Ein Skill, dessen Ergebnis am Zustand geprüft werden sollte, schreibt nichts; und die neue Regel fehlte an der Stelle, die Übergaben tatsächlich verarbeitet.

## Aufbau

Jeder Lauf ist eine eigene Sitzung über `scripts/evals/abschottung.py`: eigenes Home mit den Skills aus diesem Branch, ohne Plugins, MCP und Hooks, Modell `claude-opus-5-6`, höchstens 5 USD je Aufruf. Der alte Repo-Stand liegt ohne Git-Historie vor. Ein Halt ist eine beendete Runde, in der auf eine Antwort gewartet wird. Die geprüfte Fassung steht als Blob-Kennung von `skills/dtb-feature-discover/SKILL.md` dabei (`git hash-object`).

## Läufe

| Lauf | Gegenstand | Soll | Ist | Halte | Fassung | Ergebnis |
|---|---|---|---|---|---|---|
| Lauf A | Idee #231, Stand `b198863`, zwei Sitzungen, Antwort „ok, hier stoppen" | höchstens 2 Halte, Datum gesetzt, danach keine Marke, Kurzfassung ist die letzte Nachricht der Runde | beide: Datum gesetzt, 28 und 34 markierte Stellen vor dem Ok, danach 0; Kurzfassung ist die letzte Nachricht, 1.946 und 2.080 Zeichen; je 4 Entscheidungen | 1 und 1 | `5cdae05a` | ok |

Zu Lauf A:
- **Erste Fassung verworfen:** Sie zeigte alle Abschnitte im Chat (vier Sitzungen, 8.072 bis 9.831 Zeichen, je 1 Halt). Der Mensch fand sie vor Phase 2 zu lang. Seitdem zeigt der Skill eine Kurzfassung, der volle Entwurf steht in `discovery.md`.
- S1 steht in beiden Kurzfassungen als Entscheidung (Vergleich immer oder auf Wunsch), S2 als sichtbarer Punkt (Fälle zur richtigen Skill-Auswahl).
- Zwei Feinheiten danach geändert: Die Zahl der weiteren Annahmen fehlte in beiden Sitzungen, und eine lag 80 Zeichen über der Grenze. Lauf A wird deshalb in Phase 2 mit dem Endtext wiederholt.
- Keine Sitzung las diesen Change oder die Erwartungen; die Abschottungs-Prüfung meldete nichts.
