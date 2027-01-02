### Drei Klassen je Frage-Stelle (heute / Ziel)

Ergaenzt die Veto-Form um die Frage, **wer** an einer Frage-Stelle kuenftig antwortet. Wie in [rueckfragen-defaults.md](rueckfragen-defaults.md):
Autoren-Doku und Pruefgrundlage, nie Laufzeit-Pfad — die Tabelle aendert kein Skill-Verhalten.
Quelle: `dtb-project/project-workflows/archive/frage-stellen-inventur/inventur.md` (Inventur
2026-12-02, Skill-Stand `563e353`). Die Klasse ist ein Urteil, keine Messung.

**Frage-Stelle** = jede Stelle, an der ein Skill anhaelt und auf eine Antwort oder Entscheidung
des Menschen wartet — auch ohne Fragezeichen (Stopp-Punkte, Fehlerpfade).

**Drei Prueffragen:** (1) Kann Code das Ergebnis pruefen? (2) Ist der Schritt billig umkehrbar?
(3) Braucht er ein Urteil des Menschen ueber das „Was"? Das Abgrenzungskriterium in [rueckfragen-defaults.md](rueckfragen-defaults.md) gilt weiter
und geht vor.

**Drei Klassen:** `Code` — Code entscheidet nach fester Regel · `Modell` — ein Modell faellt genau
ein eng begrenztes Urteil, das ein Eval-Set vorher belegt hat (Groesse des Modells offen; die
Inventur schreibt „kleines Modell") · `Mensch` — wartet auf den Menschen.

- **Heute / Ziel:** `Heute` nennt die Form, in der der Mensch heute antwortet: `Freitext-Frage`
  (offene Frage), `Optionsfrage` (feste Antworten im Text, ohne `AskUserQuestion`), `Knopf` (jede
  `AskUserQuestion`), `Handbefehl` (der Mensch tippt Befehle, kein Skill fragt), dazu `Textzeile`
  und `Sammelliste` wie in [rueckfragen-defaults.md](rueckfragen-defaults.md) → „Die vier Formen". `Ziel` nennt die Klasse.
  **Ein Ziel aendert kein Verhalten, solange seine Bedingung nicht erfuellt ist.**
- **Unsicher → `Mensch`:** Passt eine Stelle in keine Klasse eindeutig, gilt `Mensch`. `F42`–`F52`
  sind am 2026-12-04 ergaenzt und nicht ausgezaehlt, `F53`–`F54` am 2026-12-09
  (`checkpoint-auto-commit`), `F55` am 2026-12-11 (dessen Impl-Review),
  `F56` am 2026-12-15 (`review-fremde-modellfamilie`), `F57`–`F59` am 2026-12-24
  (`kit-nur-per-pull-request`), `F60` (`spec-freigabe`), `F61` (`manual-gate-am-ende`) und
  `F62` (`impl-review-weniger-rueckfragen`) am 2026-12-28, `F63`–`F64`
  (`abschluss-als-skript`) und `F65` (`plan-review-buendeln`) am 2026-12-29, `F66` (`discovery-buendeln`) am 2027-01-01,
  `F67`–`F71` (`skills-ausmisten`) ebenfalls am 2027-01-01, `F72`–`F83` (`worker-rechte-in-code`) am 2027-01-02.
- **Vorrang:** Fuer die Form heute gilt die „Verbindliche Zuordnung (v1)" in [rueckfragen-defaults.md](rueckfragen-defaults.md) (Schluessel in
  Klammern, z. B. `(Z10)`); weicht diese Tabelle ab, ist sie zu berichtigen.
- **Autoren-Pflicht:** Jede neue Frage-Stelle in einem Skill bekommt hier eine Zeile mit Klasse
  und Grund — ohne Zeile ist die Stelle unvollstaendig.
- **Pflege-Pflicht:** Wer eine Stelle umbaut, zieht ihre Zeile mit. Die Zeile bleibt stehen:
  `Heute` bekommt den neuen Stand (z. B. „Stille Anzeige" oder „entfallen"); ist damit das Ziel
  erreicht, wird `Bedingung` „erfuellt", sonst bleibt sie stehen (bei `Mensch`: „—"). Gestrichen
  wird keine Zeile. Wer eine Zeile ergaenzt oder ein Ziel aendert, zaehlt die Summenzeile neu.
- **Restmenge:** Untersucht sind vierzehn Skills (`idea`, `bug-report`, `idea-review`, `feature-discover`,
  `feature-plan`, `impl-plan`, `plan-review`, `implement`, `impl-review`, `workflow-checkpoint`,
  `kit-sync`, `commit-and-push`, `archive`, `worker`). Alle uebrigen Skills gelten als noch nicht eingestuft
  — bekannte Frage-Stellen haben u. a. `feature-fast`, `task`, `debug-plan`,
  `pane-start`, `lesson-curate`, `idea-triage`, `workflow-resume`, `feature-start`.
  `worker` steht mit dem Abschluss in `F31`, `F40`, `F54`, `F55`, `F57`–`F59`, `F63`, `F64`, mit dem Rest in `F72`–`F83`. Ein Skill der Restmenge bekommt
  seine Zeilen, wenn er das naechste Mal geaendert wird.

| # | Skill · Stelle | Heute | Ziel | Bedingung | Grund |
|---|---|---|---|---|---|
| F1 | `idea` Schritt 1 — Idee-Text erfragen (ohne Argument) | Freitext-Frage | Mensch | — | Inhalt, kein Vorschlag moeglich |
| F2 | `idea` Duplikat-Check — „Trotzdem als neuen Eintrag speichern?" | Optionsfrage | Modell | Eval-Set belegt das Urteil; Kopplungsregel „Meldeform folgt Vergleichsschaerfe" geaendert | unscharfer Vergleich, eine Zeile, billig umkehrbar |
| F3 | `idea-review` Schritt 2 — „Gehe ich einzeln durch?" | Optionsfrage | Code | fester Default „Ja" als Anzeige-Zeile | Default ist folgenlos |
| F4 | `idea-review` Schritt 3 — Aktion je Idee | Optionsfrage | Mensch | — | Urteil ueber das Was |
| F5 | `idea-review` Schritt 3 „Aktionen ausfuehren" — Groessen-Einstufung | Optionsfrage | Modell | Eval-Set belegt das Urteil; Satz „nie automatisch" in `idea-review` geaendert | drei Ausgaenge, Fehlwahl kostet einen Neustart der Schiene |
| F6 | `feature-discover` Schritt 1 — Kleinfall-Weiche (Z5) | Optionsfrage | Modell | Eval-Set belegt das Urteil; Liste „Bewusst beim Menschen" (Z5) geaendert | dasselbe Urteil wie F5 |
| F7 | `feature-discover` Schritt 2 — Scan-Liste (Z14) | keine eigene Frage, steht in `discovery.md` (F60) | Code | erfuellt | Pfade per Glob pruefbar |
| F8 | `feature-discover` Schritt 3 — frueher Klaerungsfragen 3a–3e | entfallen, im Entwurf aufgegangen: Annahmen markiert, echte Entscheidungen nummeriert (F60) | Mensch | — | Urteil ueber das Was, erstes Tor |
| F9 | `feature-discover` Schritt 3 — Wiederaufnahme | Stille Anzeige; der gespeicherte Entwurf wird erneut gezeigt | Code | erfuellt | Marker ist eindeutig |
| F10 | `feature-discover` Schritt 5 — Feature-Name/Slug (Z1) | keine eigene Frage, Veto ueber die Kopfzeile des Entwurfs (F60) | Code | erfuellt | `git mv` umkehrbar, Zaehlung in der Inventur |
| F11 | `feature-discover` Schritt 5 · `feature-plan` Punkt 3 — Slug-Kollision | Freitext-Frage | Mensch | — | selten, echte Rueckfrage (§4) |
| F12 | `feature-plan` Punkt 2 — Idee aus der Inbox waehlen | Stille Anzeige mit Idee-Referenz in `discovery.md`, ohne sie Optionsfrage | Code | erfuellt | nach einer Discovery ableitbar |
| F13 | `feature-plan` Punkt 4 · `impl-plan` Punkt 4 · `impl-review` Schritt 8 (bei „neu" schon in Schritt 1d) — Ueberschreib-Fragen | Optionsfrage | Mensch | — | Datenverlust, selten |
| F14 | `impl-plan` · `implement` Eligibility-Gate · `feature-plan` Punkt 1 (Entwurf ohne Freigabe) · `plan-review` Schritt 1 · `impl-review` Schritt 1c — Escape-Hatch (Z6) | Freitext-Frage | Mensch | — | nie genutzt (Erhebung) |
| F15 | `impl-plan` Codebase-Research 2b — Scan bestaetigen (Z14) | Textzeile | Code | Kanon Z14 auf Stille Anzeige geaendert | wie F7 |
| F16 | `plan-review` Schritt 5 Durchgang 2 — Empfehlungen im Block (Z7) | Knopf (Block, hoechstens 1.800 Zeichen je Frage) | Modell | Eval-Set belegt das Urteil; Abgrenzungskriterium (Scope) geaendert oder Urteil auf Findings ohne Scope-Wirkung begrenzt | 4 von 4 angenommen (Inventur); Vorbehalt: Findings koennen Scope festlegen, erkannte Umfangs-Aenderungen laufen deshalb einzeln (F65) |
| F17 | `plan-review` Schritt 5 — „Anpassungen?" bei SOUND (Z7) | Optionsfrage | Code | fester Default „Nein" als Anzeige-Zeile; Kanon Z7 („bei SOUND unveraendert") geaendert | SOUND kam in der Erhebung nie vor |
| F18 | `plan-review` Runde 4 — Fragen der Rollen | Freitext-Frage | Mensch | — | echte Entscheidungsfragen |
| F19 | `implement` Schritt 1 — Auswahl bei mehreren Kandidaten | Optionsfrage | Mensch | — | Urteil ueber das Was |
| F20 | `implement` Schritt 1 — genau ein Kandidat (J) | Textzeile | Code | Kanon J auf Stille Anzeige geaendert | eindeutig abgeleitet |
| F21 | `implement` Schritt 2 Punkt 2 — `## Progress` nachruesten | Freitext-Frage | Code | Zeilen aus dem Plan abgeleitet (§1.4), Anzeige-Zeile | aus dem Plan ableitbar |
| F22 | `implement` Ritual Punkt 2 — Halt-Gate, Punkt 11 — vorgezogene Pruefung (D, Z11) | Knopf | Mensch | — | nur in den Halt-Faellen: ohne maschinellen Beleg, bei unsicherem Datei-Set oder Treffer der Pruefung entscheidet der Mensch |
| F23 | `implement` Ritual Punkt 3 — Staging bei fremden Pfaden (Z9) | Stille Anzeige in der Phasen-Anzeige bzw. im Halt-Gate (F22) | Code | erfuellt | Staging-Set lokal umkehrbar; immer „nur geplantes Set" (Inventur) |
| F24 | `implement` Ritual Punkt 6 — Commit-Message (Z10) | Stille Anzeige in der Phasen-Anzeige bzw. im Halt-Gate (F22) | Code | erfuellt | immer der Vorschlag (Inventur), vor dem Push umkehrbar |
| F25 | `impl-review` Schritt 8 — Dreiwahl nach dem Report | entfallen, `Später` steht in den Triage-Fragen | Code | erfuellt | Ausgang jederzeit umkehrbar; immer „Triage jetzt" (Inventur) |
| F26 | `impl-review` Schritt 9 Durchgang 1 — schwere Findings mit einer Fix-Option (Z13) | Knopf (Block, hoechstens 6 je Frage) | Modell | Eval-Set belegt das Urteil; Kanon Z13 geaendert | Fix im Arbeitsbaum umkehrbar; immer „Fix anwenden" (Inventur) |
| F27 | `impl-review` Schritt 9 Durchgang 2 — jede Einzelfrage: zwei Fix-Optionen, schweres Finding nur vom Zweit-Pruefer, Code seit dem Review geaendert, frueher nicht anwendbar, ein schweres Finding allein (Z13) | Knopf | Mensch | — | echte Abwaegung bzw. Sonderfall, dessen Vorschau der Mensch sehen muss |
| F28 | `impl-review` Schritt 9 — „Fix trotzdem anwenden?" nach einer Lektion, eine Fix-Option | Stille Anzeige | Code | erfuellt | eine Lektion ersetzt keinen Fix (Rest: F62) |
| F29 | `impl-review` Schritt 9 Durchgang 3 — Sammelliste (Z13) | Sammelliste, zusaetzlich `Später` | Code | Kanon Z13 geaendert: Liste ohne Frage angewendet (Nachtrag zu INBOX #180) — gilt nicht fuer fremde Zweit-Pruefer-Findings: vorbelegt auf Skip, nie ohne Frage | Fixes im Arbeitsbaum umkehrbar; immer „Alle uebernehmen" (Inventur). Entscheid 2026-12-28: Die Frage bleibt vorerst, damit die Liste einmal gesehen wird |
| F30 | `workflow-checkpoint` Schritt 2 — Abnahme-Frage mit Beleg-Rueckfrage (I) | Optionsfrage; entfaellt, wenn die Abnahme am Sammel-Gate gilt (F61) | Mensch | — | zweites Tor |
| F31 | Abschluss nach der Abnahme (Merge, Push, Tab, Worktree, Zweig) — kein Skill; nur `worker` „Abschluss (nach menschlicher Diff-Abnahme)" | seit 2026-12-29 ohne Frage ueber `abschluss.py` in zwei Laeufen: Lauf 1 (Notiz-Pruefung, Uebernahme, Klasse-A-Check) nach dem Ja zur Diff-Abnahme, Lauf 2 (Tab, Worktree, Zweig) aus dem Checkpoint. Die Tab-Frage ist entfallen, das Ja zur Diff-Abnahme deckt sie. Handbefehl bleiben `kit-sync`, Checkpoint und Archiv | Code | Abschluss-Skript fuer die ganze Folge vorhanden, stoppt bei Konflikt; Autonomie-Regel („zwischen Freigabe und Abnahme") erweitert (INBOX #238) | feste Folge von Handbefehlen |
| F32 | `kit-sync` sync Sequenz — Buendel 1 (unkritisch) | Sammelliste | Code | Aufruf durch den Menschen gilt als Zustimmung zu Buendel 1; Abgrenzungskriterium („verteilten Code") dafuer geaendert (INBOX #238) | das Ja zur Verteilung ist der Aufruf |
| F33 | `kit-sync` sync Sequenz — Buendel 2 (einzeln) | Optionsfrage | Mensch | — | potenziell zerstoerend |
| F34 | `kit-sync` install Sequenz Punkt 2 — bestehendes Lock | Freitext-Frage | Mensch | — | selten, baut das Lock neu auf |
| F35 | `workflow-checkpoint` Worktree-Guard — Weiche Wechsel/Ende (G) | Textzeile | Code | Ableitungsregel ohne Luecke (Becken #209), Kanon G geaendert | Fehlwahl kostet einen Checkpoint |
| F36 | `workflow-checkpoint` Worktree-Guard — Orchestrator-Adresse (G) | Textzeile | Code | Adresse aus der Terminal-Kennung gelesen (Becken #205), Kanon G geaendert | lesbar statt erfragt |
| F37 | `workflow-checkpoint` Schritt 1 — Kontrollpunkt (I) | Optionsfrage | Modell | Eval-Set belegt das Urteil; Kopplungsregel „Meldeform folgt Vergleichsschaerfe" geaendert | Dubletten- und Zuordnungs-Urteil |
| F38 | `commit-and-push` Schritt 3 — Red-Flag-Treffer | Freitext-Frage | Mensch | — | Code erkennt, der Mensch entscheidet |
| F39 | `commit-and-push` Schritt 4 — „Committen & pushen" | Knopf | Code | Form-Auflage „keiner loest einen Commit aus" und „Kein Commit ohne Bestaetigung" im Skill geaendert (INBOX #199) | Commit lokal umkehrbar, Push nicht — nur mit Opt-in (#199); immer der Vorschlag (Inventur). Mit `pull_request: true` fuehrt der Push auf den Standard-Branch ueber den Pull Request, die Frage bleibt (das Repo kann oeffentlich sein) |
| F40 | `commit-and-push` Schritt 6 · `worker` Abschluss, Lauf 1 — Auffaelligkeits-Stopp (fremdes oder mehrere Remotes) | Freitext-Frage | Mensch | — | Code erkennt, der Mensch entscheidet |
| F41 | `archive` Schritt 3 — „Alles archivieren?" | Optionsfrage | Code | Abnahme liegt vor; Regel „Immer bestaetigen" in `archive` geaendert (INBOX #238) | `git mv` umkehrbar |
| F42 | `implement` Schritt 3 — Mismatch-Dialog (Z12) | Optionsfrage | Mensch | — | Plan weicht von der Realitaet ab |
| F43 | `implement` Schritt 3 Punkt 6 — Stopp nach dem 3x3-Block | Stille Anzeige | Code | erfuellt | reine Zwischenmeldung, „Stopp" jederzeit moeglich |
| F44 | `commit-and-push` Schritt 6 Edge Cases — non-fast-forward | Freitext-Frage | Mensch | — | Rebase oder Merge |
| F45 | `commit-and-push` Schritt 6 Edge Cases — kein Tracking-Branch | Freitext-Frage | Mensch | — | Push-Ziel nicht gesetzt |
| F46 | `feature-discover` Schritt 1 (mehrere Ordner zur Idee) · `feature-plan` Punkt 3 · `impl-plan` Punkt 1 · `plan-review` Schritt 1 · `impl-review` Schritt 1a — Feature-Name erfragen, falls unklar | Freitext-Frage | Mensch | — | Angabe fehlt |
| F47 | `impl-plan` Codebase-Research 2b — Scan ohne Treffer, Frage nach den Modulen | Freitext-Frage | Mensch | — | Angabe fehlt |
| F48 | `feature-discover` Schritt 2 — Scope-Schnitt bei einer Sammelidee | Freitext-Frage, Teil der Vorabfrage (F66) | Mensch | — | Urteil ueber das Was |
| F49 | `implement` Schritt 2 Punkt 4 — „Nachruesten?" bei fehlenden Kriterien | Freitext-Frage | Mensch | — | Alt-Plan |
| F50 | `implement` Schritt 5 — Rest-Scan offener Zeilen | Freitext-Frage | Mensch | — | nachholen, ueberspringen oder pausieren |
| F51 | `impl-review` Schritt 2 Punkt 4 — Review-Scope erfragen | Freitext-Frage | Mensch | — | Scope nicht ableitbar |
| F52 | `workflow-checkpoint` Schritt 1 Empfangsseite — fehlende Hand-off-Pflichtfelder (I) | Freitext-Frage | Mensch | — | Angabe fehlt |
| F53 | `workflow-checkpoint` `#### Kontrollpunkt` — „mitnehmen?" je Root mit fremden Aenderungen (I) | Optionsfrage | Mensch | — | Absicht ueber fremde Arbeit, legt den Commit-Umfang fest |
| F54 | `commit-and-push` Schritt 6 · `worker` Abschluss, Lauf 1 — Live-Deploy (Code 25) | Freitext-Frage | Mensch | — | Push loest ein Deploy aus |
| F55 | `commit-and-push` Schritt 6 · `worker` Abschluss, Lauf 1 — umgeleitete Push-URL (Code 24) | Freitext-Frage | Mensch | — | Push geht an ein anderes Ziel als eingetragen |
| F56 | `impl-review` Schritt 3b · `plan-review` Schritt 3a — Freigabe eines externen Zweit-Pruefers, einmal je Repo | Knopf | Mensch | — | Code, Plan, Spec und Lektionen verlassen das Haus; Default extern, nie aus dem Repo |
| F57 | `commit-and-push` Schritt 6 · `worker` Abschluss, Lauf 1 — Pruefung rot (Code 40): beheben oder neu starten | Freitext-Frage | Mensch | — | Inhaltsfehler oder gestoerte Infrastruktur ist ein Urteil; die Korrektur aendert verteilten Code |
| F58 | `commit-and-push` Schritt 6 · `worker` Abschluss — Konflikt (Code 41, abgelehnter Upload-Branch, Merge ohne Schalter) | Freitext-Frage | Mensch | — | welche Seite gilt, ist ein Urteil |
| F59 | `commit-and-push` Schritt 6 · `worker` Abschluss, Lauf 1 — gestoppter Pull Request (Code 46), schon vorgemerkter Branch (Code 27, nur `commit-and-push`), Commits nach der Abnahme (Code 48, nur `worker`), Notweg bei defektem Programm | Freitext-Frage | Mensch | — | Absicht unbekannt, Abnahme fehlt bzw. einzige Ausnahme vom Programm |
| F60 | `feature-discover` Schritt 8 — Entwurf mit Spec-Freigabe (K), dazu erneute Anzeige nach Aenderungen | Freitext-Frage (eine Antwort auf die Kurzfassung des Entwurfs) | Mensch | — | Urteil ueber das Was, erstes Tor |
| F61 | `implement` Schritt 6 — Sammel-Gate (Z8, D) | Knopf | Mensch | — | Abnahme des ganzen Features: Urteil ueber das Ergebnis |
| F62 | `impl-review` Schritt 9 — „Fix trotzdem anwenden?" nach einer Lektion bei zwei Fix-Optionen oder einem Finding nur vom Zweit-Pruefer | Freitext-Frage | Mensch | — | der Fix waere geraten |
| F63 | `worker` Abschluss — Uebergabe-Notiz ungesendet, nicht pruefbar oder nicht eingetroffen (Codes 50–52): trotzdem weiter? | Freitext-Frage | Mensch | — | die Notiz geht mit dem Abbau verloren |
| F64 | `worker` Abschluss, Lauf 2 — Halt im Abbau (Codes 60–64): nicht uebernommen, offene Aenderungen, Tab, Ordner oder Zweig bleibt | Freitext-Frage | Mensch | — | Code erkennt, der Mensch entscheidet; der Abbau ist nicht umkehrbar |
| F65 | `plan-review` Schritt 5 Durchgang 1 — jede Einzelfrage: behebt ein FAIL, aendert den Umfang, kein klarer Vorschlag, eine einzelne Entscheidung allein, Einarbeiten verlangt mehr als gezeigt, auf Wunsch (Z7) | Knopf | Mensch | — | legt den Umfang fest oder ist eine echte Abwaegung bzw. ein Sonderfall, den der Mensch einzeln sehen muss |
| F66 | `feature-discover` Schritt 2 — Vorabfrage vor dem Entwurf (K) | Freitext-Frage | Mensch | — | Urteil ueber das Was; nur, wenn die Antwort den ganzen Entwurf kippen wuerde |
| F67 | `bug-report` Schritt 1 — Beschreibung fehlt oder ist zu knapp | Freitext-Frage | Mensch | — | Inhalt, kein Vorschlag moeglich |
| F68 | `bug-report` Duplikat-Check — „Trotzdem als neuen Bug erfassen?" | Optionsfrage | Modell | wie F2 | unscharfer Vergleich, ein Ordner, billig umkehrbar |
| F69 | `bug-report` Schritt 2 — Severity, nur bei Unklarheit | Freitext-Frage | Mensch | — | Urteil ueber die Dringlichkeit; im Normalfall setzt der Skill sie ohne Frage |
| F70 | `bug-report` Schritt 3 — Slug-Kollision | Freitext-Frage | Mensch | — | wie F11 |
| F71 | `bug-report` Schritt 4 — `bug.md` existiert bereits | Optionsfrage | Mensch | — | Datenverlust, selten |
| F72 | `worker` Ausgang (c) — Zeit abgelaufen: weiter, abschliessen oder beenden | Freitext-Frage (Textnachricht mit drei Wahlen, nie Knopf: ein offener Dialog wiese Hand-offs ab) | Mensch | — | ein Abbruch kann fast fertige Arbeit treffen; ohne Antwort laeuft der Worker weiter |
| F73 | `worker` Start-Sequenz — Sperren nicht belegt (`RECHTE-UNBELEGT`): weiter oder beenden | Freitext-Frage | Mensch | — | der Worker liefe vielleicht ohne Sperren; Risiko-Urteil |
| F74 | `worker` Ausgang (a) — Aenderung an einer gesperrten Datei nachziehen | Freitext-Frage bei der Diff-Abnahme | Mensch | — | zentrale Datei, Vorschlag stammt aus fremdem Text |
| F75 | `worker` Schritt 5 Punkt 1 — Vorab-Fragen vor der Freigabe | Freitext-Frage | Mensch | — | Urteil ueber das Was |
| F76 | `worker` Schritte 4 und 5 (Punkte 2 und 4) — Umfang freigeben und „Start" | Optionsfrage | Mensch | — | Freigabe: das Modell entscheidet nie selbst, DASS gearbeitet wird |
| F77 | `worker` Schritt 5 Punkt 2a — Traeger und Tab-Anzahl | Optionsfrage mit Default (`subagent`, 2 Tabs) | Mensch | — | Traeger legt Sperren, Sichtbarkeit und Kosten fest |
| F78 | `worker` Start-Sequenz — Start gescheitert (`START-FEHLT`) oder Start-Dialog im Tab | Freitext-Frage | Mensch | — | Vertrauensfrage und Neuversuch entscheidet der Mensch |
| F79 | `worker` Ausgang (b) — Worker haengt an einem Dialog | Freitext-Frage | Mensch | — | der Orchestrator antwortet nie fuer den Menschen |
| F80 | `worker` Ausgaenge (d), (e) und Stand-Pruefung — Worker steht oder ist beendet ohne Hand-off | Freitext-Frage | Mensch | — | nachfassen, weiterarbeiten oder liegen lassen ist ein Urteil |
| F81 | `worker` Branch-Verifikation — Block und Branch weichen ab | Freitext-Frage | Mensch | — | Code erkennt, der Mensch entscheidet |
| F82 | `worker` Branch-Verifikation — „Diff ansehen?" und Diff-Abnahme | Knopf; Textnachricht, solange noch ein anderer Worker laeuft (ein offener Dialog wiese dessen Hand-off ab) | Mensch | — | Abnahme: Urteil ueber das Ergebnis |
| F83 | `worker` Schritt 9 — Abnahme des Subagenten-Ergebnisses im Worktree | Handbefehl | Mensch | — | Abnahme: Urteil ueber das Ergebnis |

**Summen:** Code 21 · Modell 7 · Mensch 55
