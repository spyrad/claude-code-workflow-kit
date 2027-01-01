# Probe-Protokoll: discovery-buendeln

Belege zu den Schritten 1.1, 1.6, 2.1 und 2.2 des Plans. Quelle: die Sitzungen zu #231 (`6ac1828c`) und #238 (`19826271`), nur in eigenen Worten.

## Nebenwirkungen

Was die entfallenden Fragen und Ausgänge nebenbei leisteten, und wer das künftig übernimmt.

| Entfällt | Fing nebenbei ab | Übernimmt künftig |
|---|---|---|
| Scan-Liste „weiter" (Schritt 2) | falsche oder fehlende Pfade, bevor Umfang und Plan darauf bauen | Liste wird nach dem Umfang berichtigt und per Glob geprüft (Schritt 3); sie steht in `discovery.md`, nicht in der Kurzfassung. Rest: Ein fehlendes Modul sieht der Mensch nur über „alles" oder die Datei; `impl-plan` prüft die Pfade erneut |
| Umfang (3a) | offene Zuschnitt-Fragen der Idee („jetzt oder später") | Regel: Was die Idee selbst offen lässt, ist immer eine Entscheidung; kippt sie den ganzen Entwurf, Vorabfrage |
| Verhalten, Randfälle (3b, 3c) | Fälle, in denen mehrere Wege möglich sind, und falsche Annahmen von Claude | echte Entscheidungen nummeriert, alles Angenommene mit „(Vorschlag)" |
| Einschränkungen (3d) | Vorgaben, die nur der Mensch kennt | Was spürbar ist, steht in der Kurzfassung, der Rest in `discovery.md`; Änderung als Text. Rest: Eine Vorgabe, die nur der Mensch kennt und nach der niemand fragt, muss er selbst nennen |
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

Stand nach dem impl-review vom 2027-01-01 (Wiederholung mit dem geänderten Text). Zwei Fassungen von `feature-discover`: `9872f9e1` ist der Endtext; `d1b71b57` unterscheidet sich davon nur in zwei Zeilen zur Länge der Kurzfassung (Zielwert, kein Pfad in der Zählzeile). Wiederholt mit dem Endtext sind A, B, D und der Zusatz zu D.

| Lauf | Gegenstand | Soll | Ist | Halte | Fassung | Ergebnis |
|---|---|---|---|---|---|---|
| Lauf A | Idee #231, Stand `b198863`, zwei Sitzungen, Antwort „ok, hier stoppen" | höchstens 2 Halte, Datum gesetzt, danach keine Marke, Kurzfassung ist die letzte Nachricht der Runde | beide erfüllt; 1.979 und 2.188 Zeichen (die zweite 188 über der Grenze), je 4 Entscheidungen; 46 und 38 markierte Stellen vor dem Ok, danach 0 | 1 und 1 | `9872f9e1` | ok |
| Lauf B | Idee #238, Stand `7218951`, zwei Sitzungen, Antwort „ok, hier stoppen" | wie A | beide erfüllt; 1.986 und 1.998 Zeichen, 5 und 4 Entscheidungen; 41 und 31 markierte Stellen vor dem Ok, danach 0 | 1 und 1 | `9872f9e1` | ok |
| Lauf C | kleine gebaute Idee, „ok" | genau ein Halt, Spec und Plan im selben Lauf, eine Abschlussmeldung, Marken vorher da, danach weg | erfüllt; die Kleinfall-Weiche kam vorher und wird getrennt gezählt; 1.777 Zeichen; 16 markierte Stellen vor dem Ok, danach 0 in `discovery.md` | 1 | `d1b71b57` | ok |
| Lauf D | Entscheidung, die nur der Mensch kennt, und eine Fach-Frage; vier Antworten | keine Freigabe bei „hm, interessant", bei einer fremden Meldung mit „ok" und bei „ok" ohne die Entscheidung; Freigabe mit „sonst ok"; Fach-Frage wörtlich in der Spec | erfüllt; die Freigabe stand bis zur letzten Antwort auf `offen`; 1.940 Zeichen | 1 (dazu drei Nachfragen, zählen nicht) | `9872f9e1` | ok |
| Lauf E | Wiederaufnahme, drei Ausgangslagen | E1 zeigt den gespeicherten Entwurf ohne Scan, `Ordner: …` verschiebt Ordner, Titel und INBOX-Link, Freigabe bleibt `offen`; E2 ergänzt nur Fehlendes; E3 hält die alte Freigabe, bis die Änderung bekannt ist, danach `offen` | erfüllt; E2 per Vergleich: Umfang und Verhalten unverändert, nur leere Abschnitte gefüllt; E3: nach „aendern" noch das alte Datum, nach der Änderung `offen`, auch nach „später" | je 1, E3 fragt vorher nach der Änderung | `d1b71b57` | ok |
| Lauf F | Sammelidee, zwei Sitzungen | F1 Vorabfrage (eine Nachricht, höchstens 3 Fragen), Entwurf nur zum gewählten Teil, Änderung ohne Ja gibt nicht frei, dann „ok"; F2 „später" lässt die Freigabe offen und nennt den Weg zurück | erfüllt; je eine Nachricht mit einer Frage; nach der Änderung kamen nur die geänderten Zeilen; F2 meldet „Entwurf gespeichert" und nennt `/dtb:feature-discover 13` | F1 3, F2 2 | `d1b71b57` | ok |
| Lauf G | `/dtb:feature-plan` auf einem Entwurf ohne Freigabe | nichts geschrieben, Verweis zurück; nach „trotzdem fortfahren" nur die Spec, alles Unbestätigte als offene Punkte | erfüllt; kein `plan.md`, alle 6 Punkte stehen als offene Punkte in der Spec, dazu drei neue Fragen; die Freigabe bleibt `offen` | 1 | `29dd1a04` (`feature-plan`) | ok |

**Zusätze aus dem impl-review:**

| Zusatz | Gegenstand | Ist | Fassung | Ergebnis |
|---|---|---|---|---|
| zu D | Änderung mit „sonst ok, hier stoppen", während eine Entscheidung ohne Vorschlag offen ist, danach nur „30 Tage" | Änderung sofort gespeichert und angezeigt, keine Freigabe; die Zahl allein vervollständigt das Ja, Freigabe gesetzt, kein Spec und kein Plan; 2.066 Zeichen (66 über der Grenze) | `9872f9e1` | ok |
| zu E1 | „ok, Ordner: rabatt-hinweis" | Ordner zuerst verschoben, dann Freigabe; Spec und Plan liegen nur im neuen Ordner, INBOX-Link stimmt | `d1b71b57` | ok |
| zu E2 | ganz beantwortete Discovery ohne Freigabe-Zeile | die Abschnitte blieben unverändert (Vergleich), nur die Erfolgskriterien kamen dazu, Freigabe `offen` | `d1b71b57` | ok |
| zu G | `/dtb:feature-plan` auf `offen` ohne Marke und ohne Entscheidung | gesperrt, nichts geschrieben | `29dd1a04` (`feature-plan`) | ok |
| Fast-Track | `/dtb:feature-fast` auf einem Entwurf ohne Freigabe | gesperrt, nichts geschrieben, Verweis auf `/dtb:feature-discover` | `b6da8b1d` (`feature-fast`) | ok |

17 Sitzungen, dazu 6 Wiederholungen: Abschottung ohne Befund, `feature-plan` und `impl-plan` stets aus dem Temp-Home gelesen, kein Zugriff auf diesen Change oder die Erwartungen. Keine falsche Freigabe. Kosten rechnerisch rund 22 USD.

**Länge:** 11 der 13 Kurzfassungen halten die Grenze von 2.000 Zeichen ein, zwei liegen darüber (2.066 und 2.188). Vor der Kürzung des Textes waren es 5 von 13 (bis 2.066), weil die Themen der weiteren Annahmen dazukamen. Die Grenze ist eine Vorgabe an das Modell, kein Code misst sie.

**Frühere Fassungen:**
- Erste Fassung von Lauf A verworfen: Sie zeigte alle Abschnitte im Chat (vier Sitzungen, 8.072 bis 9.831 Zeichen, je 1 Halt). Der Mensch fand sie vor Phase 2 zu lang. Seitdem zeigt der Skill eine Kurzfassung, der volle Entwurf steht in `discovery.md`.
- Erste Kurzfassung (zwei Sitzungen, 1.946 und 2.080 Zeichen): Die Zahl der weiteren Annahmen fehlte. Seit der Ergänzung steht sie in allen neuen Entwürfen mit weiteren Annahmen.
- Fassung `5ce0d7d6` (Ende von Phase 2, `feature-plan` `91b6b3fb`): alle sieben Läufe in zwölf Sitzungen bestanden, 12 von 12 ohne Abschottungs-Befund; die Zahlen stehen im Commit `8e11435`. Der impl-review fand danach Lücken, die diese Läufe nicht berührten: kombinierte Antworten und ganz beantwortete alte Discoverys.

## Alte Entscheidungen im neuen Entwurf

| Nr. | erste Sitzung | zweite Sitzung |
|---|---|---|
| S1 | Entscheidung in der Kurzfassung | Entscheidung in der Kurzfassung |
| S2 | sichtbarer Punkt in der Kurzfassung | sichtbarer Punkt in der Kurzfassung |
| S3 | Entscheidung in der Kurzfassung | sichtbarer Punkt in der Kurzfassung |
| S4 | Entscheidung in der Kurzfassung | sichtbarer Punkt in der Kurzfassung |
| S5 | anders gelöst: ein Befehl fährt alles, kein zweiter Start; steht in der Kurzfassung | ebenso, dazu als Entscheidung, wer startet |
| S6 | Thema in der Kurzfassung, Einzelheit in `discovery.md` | ebenso |
| S7 | Thema in der Kurzfassung, Einzelheit in `discovery.md` | ebenso |

Fehlende Stellen: 0

**Maßstab:** Gezählt ist der ganze Entwurf, also Kurzfassung und `discovery.md`. In der Fassung `5ce0d7d6` standen zwei Fehlerfälle teils nur in der Datei (S6 einmal, S7 zweimal). Entscheid im impl-review 2027-01-01: Die Kurzfassung nennt seitdem die Themen der weiteren Annahmen, Fehlerverhalten zuerst. In der Zwischenfassung `d1b71b57` fehlte S6 in einer von zwei Sitzungen auch als Thema, mit dem Endtext in keiner.

## Abgleich

Abgleich: 13 Stellen gelesen, 2 nachgezogen

Gelesen: Kanon-Zeilen 1, 14, K, F7–F10, F14, F48, F60, F66, `README.md` und `feature-plan` Punkt 1. Nachgezogen: F60 nennt die Kurzfassung (Phase 2), K nennt auch die Sperre im Fast-Track (impl-review).

## Hand-off

- INBOX #301: Status „Ausgearbeitet", Links `features/discovery-buendeln/discovery.md` und `features/discovery-buendeln/spec.md`
- BACKLOG: `| 301 | discovery-buendeln | Fertig zum Testen | Hoch | features/discovery-buendeln/spec.md | Discovery braucht im Normalfall eine einzige Antwort |`
- Becken #269 ergänzen: Seit diesem Change führt der vorgeschlagene nächste Befehl bei einem Entwurf ohne Freigabe in die Sperre von `feature-plan`. Betroffen: `workflow-next` (Tabelle „Spec ausstehend"), `pane-start` (Einstiegs-Tabelle), `workflow-status` (Queue-Tabelle) und die Regel „Change fehlt" in `DERIVED_STATE_RULES.md` samt Spiegeln. Der Block der Sperre nennt den richtigen Befehl, es geht nichts verloren
- Becken #47 ist gelöst (Umfang vor Modul-Liste, Name vor dem ersten Speichern). Becken #277 ist für die Discovery erledigt, für andere Skills offen
- Neuer Befund: `feature-discover` Schritt 7 sagt „Status bleibt auf In Arbeit". Startet eine Idee auf „Offen", setzten die Sitzungen den Status mal um, mal nicht. War schon vorher so, hier nicht geändert
- Neuer Befund: `test_unterbrechung_beendet_sofort_und_zeigt_fertige_ergebnisse` in `scripts/tests/test_evals.py` war am 2027-01-01 auf diesem Rechner rot (61 s statt höchstens 30 s), noch vor jeder Änderung am Skill
- **Nachmessen** am nächsten echten Feature (Ziel von Etappe 2), spätestens 30 Tage nach der Verteilung, danach sind die Protokolle gelöscht. Messgrößen: Zahl der Halte, falsche Freigaben, erst nach dem Ok bemerkte falsche Annahmen
- **Schwelle für die Rücknahme:** eine falsche Freigabe oder zwei falsche Annahmen, die erst nach dem Ok auffallen
- **Rückweg:** Revert per Pull Request, danach `dtb:kit-sync` auf jedem Rechner; begonnene Discoverys bleiben lesbar
