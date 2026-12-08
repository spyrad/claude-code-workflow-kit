# Stellen-Abgleich (Arbeitsliste zu Schritt 1.1)

**Erstellt:** 2026-12-04 · **Stand der Skills:** Commit `563e353` (Stand-Gegenprobe `git diff --name-only 563e353 master -- 'skills/dtb-*'` leer, 2026-12-04)
**Zweck:** vollständige Vorlage der Tabelle „Drei Klassen je Frage-Stelle" für `skills/CLAUDE.md`. Die ersten sechs Spalten wandern unverändert in den Kanon (Schreibweise ae/ue wie dort), die Spalten „Anker" und „vorhanden" bleiben Arbeitsspalten.
**Abnahme-Objekt:** Der Mensch liest und korrigiert Ziel, Bedingung und Grund hier, bevor etwas in der Regel-Datei steht.

## Arbeitsliste

| # | Skill · Stelle | Heute | Ziel | Bedingung | Grund | Anker (wörtlich, je Skill) | vorhanden |
|---|----------------|-------|------|-----------|-------|----------------------------|-----------|
| F1 | `idea` Schritt 1 — Idee-Text erfragen (ohne Argument) | Freitext-Frage | Mensch | — | Inhalt, kein Vorschlag moeglich | idea: Welche Idee moechtest du festhalten? | ja |
| F2 | `idea` Duplikat-Check — „Trotzdem als neuen Eintrag speichern?" | Optionsfrage | Modell | Eval-Set belegt das Urteil; Kopplungsregel „Meldeform folgt Vergleichsschaerfe" geaendert | unscharfer Vergleich, eine Zeile, billig umkehrbar | idea: Trotzdem als neuen Eintrag speichern? | ja |
| F3 | `idea-review` Schritt 2 — „Gehe ich einzeln durch?" | Optionsfrage | Code | fester Default „Ja" als Anzeige-Zeile | Default ist folgenlos | idea-review: Gehe ich einzeln durch? | ja |
| F4 | `idea-review` Schritt 3 — Aktion je Idee | Optionsfrage | Mensch | — | Urteil ueber das Was | idea-review: Aktion? | ja |
| F5 | `idea-review` Schritt 3 „Aktionen ausfuehren" — Groessen-Einstufung | Optionsfrage | Modell | Eval-Set belegt das Urteil; Satz „nie automatisch" in `idea-review` geaendert | drei Ausgaenge, Fehlwahl kostet einen Neustart der Schiene | idea-review: Uebernehmen? (Ja / lieber | ja |
| F6 | `feature-discover` Schritt 1 — Kleinfall-Weiche (Z5) | Optionsfrage | Modell | Eval-Set belegt das Urteil; Liste „Bewusst beim Menschen" (Z5) geaendert | dasselbe Urteil wie F5 | feature-discover: Fast-Track nehmen? | ja |
| F7 | `feature-discover` Schritt 2 — Scan-Liste (Z14) | Textzeile | Code | Kanon Z14 auf Stille Anzeige geaendert | Pfade per Glob pruefbar | feature-discover: weiter = Liste uebernehmen | ja |
| F8 | `feature-discover` Schritt 3 — Klaerungsfragen 3a–3e | Freitext-Frage | Mensch | — | Urteil ueber das Was, erstes Tor | feature-discover: ## Schritt 3: Klaerungsfragen | ja |
| F9 | `feature-discover` Schritt 3 — Wiederaufnahme anbieten | Freitext-Frage | Code | Resume-Marker in `discovery.md` entscheidet, Anzeige-Zeile | Marker ist eindeutig | feature-discover: biete an, ab der naechsten Kategorie fortzusetzen | ja |
| F10 | `feature-discover` Schritt 5 — Feature-Name/Slug (Z1) | Textzeile | Code | Kanon Z1 auf Stille Anzeige geaendert | `git mv` umkehrbar, Zaehlung in der Inventur | feature-discover: weiter = uebernehmen · oder anderen Namen nennen | ja |
| F11 | `feature-discover` Schritt 5 · `feature-plan` Punkt 3 — Slug-Kollision | Freitext-Frage | Mensch | — | selten, echte Rueckfrage (§4) | feature-discover: melden und einen anderen Namen erfragen // feature-plan: Bei Slug-Kollision mit einem bestehenden Ordner | ja |
| F12 | `feature-plan` Punkt 2 — Idee aus der Inbox waehlen | Optionsfrage | Code | Idee-Referenz aus `discovery.md` uebernommen, Anzeige-Zeile | nach einer Discovery ableitbar | feature-plan: Idee auswaehlen (Nummer) oder neues Feature beschreiben: | ja |
| F13 | `feature-plan` Punkt 4 · `impl-plan` Punkt 4 · `impl-review` Schritt 8 — Ueberschreib-Fragen | Optionsfrage | Mensch | — | Datenverlust, selten | feature-plan: Soll ich die existierende Spec ueberschreiben oder aktualisieren? // impl-plan: Soll ich ueberschreiben oder aktualisieren? // impl-review: Ueberschreiben / Erst Triage fortsetzen / Abbrechen? | ja |
| F14 | `impl-plan` · `implement` Eligibility-Gate · `plan-review` Schritt 1 · `impl-review` Schritt 1c — Escape-Hatch (Z6) | Freitext-Frage | Mensch | — | nie genutzt (Erhebung) | impl-plan: „trotzdem fortfahren" bestaetigen // implement: „trotzdem fortfahren" bestaetigen // plan-review: „trotzdem fortfahren" bestaetigen // impl-review: „trotzdem fortfahren" bestaetigen | ja |
| F15 | `impl-plan` Codebase-Research 2b — Scan bestaetigen (Z14) | Textzeile | Code | Kanon Z14 auf Stille Anzeige geaendert | wie F7 | impl-plan: **2b. Nicht verwertbar → Scan.** | ja |
| F16 | `plan-review` Schritt 5 — Empfehlungen je Finding (Z7) | Freitext-Frage | Modell | Eval-Set belegt das Urteil; Satz „Die Finding-Entscheidungen selbst bleiben einzeln beim Menschen" geaendert; Abgrenzungskriterium (Scope) geaendert oder Urteil auf Findings ohne Scope-Wirkung begrenzt | 4 von 4 angenommen (Inventur); Vorbehalt: Findings koennen Scope festlegen | plan-review: Die Finding-Entscheidungen selbst bleiben einzeln beim Menschen | ja |
| F17 | `plan-review` Schritt 5 — „Anpassungen?" bei SOUND (Z7) | Optionsfrage | Code | fester Default „Nein" als Anzeige-Zeile; Kanon Z7 („bei SOUND unveraendert") geaendert | SOUND kam in der Erhebung nie vor | plan-review: SOUND → Frage bleibt | ja |
| F18 | `plan-review` Runde 4 — Fragen der Rollen | Freitext-Frage | Mensch | — | echte Entscheidungsfragen | plan-review: ## Runde 4: Fragen an Damian | ja |
| F19 | `implement` Schritt 1 — Auswahl bei mehreren Kandidaten | Optionsfrage | Mensch | — | Urteil ueber das Was | implement: Welches Feature? (Nummer oder Name) | ja |
| F20 | `implement` Schritt 1 — genau ein Kandidat (J) | Textzeile | Code | Kanon J auf Stille Anzeige geaendert | eindeutig abgeleitet | implement: **Genau ein Kandidat** | ja |
| F21 | `implement` Schritt 2 Punkt 2 — `## Progress` nachruesten | Freitext-Frage | Code | Zeilen aus dem Plan abgeleitet (§1.4), Anzeige-Zeile | aus dem Plan ableitbar | implement: Nachruestung anbieten | ja |
| F22 | `implement` Ritual Punkt 2 — Manual-Gate (Z8, D) | Knopf | Mensch | — | Urteil bleibt; Buendelung am Ende geplant, liegt quer zu „Kein autonomer Durchlauf" (Entwurf 2) | implement: **Manuelles Bestaetigungs-Gate:** | ja |
| F23 | `implement` Ritual Punkt 3 — Staging bei fremden Pfaden (Z9) | Knopf | Code | Bedienregel „Knopf bei allem, was zu einem Commit fuehrt" und Kanon Z9 geaendert (Entwurf 1) | Staging-Set lokal umkehrbar; immer „nur geplantes Set" (Inventur) | implement: **Staging-Set berechnen:** | ja |
| F24 | `implement` Ritual Punkt 6 — Commit-Message (Z10) | Knopf | Code | Form-Auflage „keiner loest einen Commit aus" und Kanon Z10 geaendert (Entwurf 1) | immer der Vorschlag (Inventur), vor dem Push umkehrbar | implement: **Commit-Message vorschlagen:** | ja |
| F25 | `impl-review` Schritt 8 — Dreiwahl nach dem Report | Knopf | Code | fester Ausgang „Triage jetzt" (Nachtrag zu INBOX #180) | Ausgang jederzeit umkehrbar; immer „Triage jetzt" (Inventur) | impl-review: nach dem Report eine Dreiwahl anbieten | ja |
| F26 | `impl-review` Schritt 9 Durchgang 1 — Einzel-Finding mit einer Fix-Option (Z13) | Knopf | Modell | Eval-Set belegt das Urteil; Kanon Z13 geaendert | Fix im Arbeitsbaum umkehrbar; immer „Fix anwenden" (Inventur) | impl-review: **Durchgang 1 — Einzel-Findings** | ja |
| F27 | `impl-review` Schritt 9 Durchgang 1 — Einzel-Finding mit zwei Fix-Optionen (Z13) | Knopf | Mensch | — | echte Abwaegung | impl-review: **Durchgang 1 — Einzel-Findings** | ja |
| F28 | `impl-review` Schritt 9 — „Fix trotzdem anwenden?" nach einer Lektion | Freitext-Frage | Code | fester Default „Ja" als Anzeige-Zeile; „Pflicht-Rueckfrage" in `impl-review` geaendert | eine Lektion ersetzt keinen Fix | impl-review: „Fix trotzdem anwenden?" | ja |
| F29 | `impl-review` Schritt 9 Durchgang 2 — Sammelliste (Z13) | Sammelliste | Code | Kanon Z13 geaendert: Liste ohne Frage angewendet (Nachtrag zu INBOX #180) | Fixes im Arbeitsbaum umkehrbar; immer „Alle uebernehmen" (Inventur) | impl-review: **Durchgang 2 — Sammel-Findings als EINE Liste** | ja |
| F30 | `workflow-checkpoint` Schritt 2 — Abnahme-Frage mit Beleg-Rueckfrage (I) | Optionsfrage | Mensch | — | zweites Tor | workflow-checkpoint: **Nur explizite Zustaende erfragen** | ja |
| F31 | Abschluss nach der Abnahme (Merge, Push, Tab, Worktree, Zweig) — kein Skill; nur `worker` „Abschluss (nach menschlicher Diff-Abnahme)" | Handbefehl | Code | Abschluss-Skript vorhanden, stoppt bei Konflikt; Autonomie-Regel („zwischen Freigabe und Abnahme") erweitert (INBOX #238) | feste Folge von Handbefehlen | worker: #### Abschluss (nach menschlicher Diff-Abnahme) | ja |
| F32 | `kit-sync` sync Sequenz — Buendel 1 (unkritisch) | Sammelliste | Code | Aufruf durch den Menschen gilt als Zustimmung zu Buendel 1; Abgrenzungskriterium („verteilten Code") dafuer geaendert (INBOX #238) | das Ja zur Verteilung ist der Aufruf | kit-sync: **Buendel 1 — unkritisch (EINE Sammel-Bestaetigung fuer alle):** | ja |
| F33 | `kit-sync` sync Sequenz — Buendel 2 (einzeln) | Optionsfrage | Mensch | — | potenziell zerstoerend | kit-sync: **Buendel 2 — einzeln bestaetigen (potenziell destruktiv):** | ja |
| F34 | `kit-sync` install Sequenz Punkt 2 — bestehendes Lock | Freitext-Frage | Mensch | — | selten, baut das Lock neu auf | kit-sync: **Bestehendes Lock?** | ja |
| F35 | `workflow-checkpoint` Worktree-Guard — Weiche Wechsel/Ende (G) | Textzeile | Code | Ableitungsregel ohne Luecke (Becken #209), Kanon G geaendert | Fehlwahl kostet einen Checkpoint | workflow-checkpoint: Als Textzeile ausgeben und auf die Antwort warten: | ja |
| F36 | `workflow-checkpoint` Worktree-Guard — Orchestrator-Adresse (G) | Textzeile | Code | Adresse aus der Terminal-Kennung gelesen (Becken #205), Kanon G geaendert | lesbar statt erfragt | workflow-checkpoint: Orchestrator-Adresse? · weiter = ohne | ja |
| F37 | `workflow-checkpoint` Schritt 1 — Kontrollpunkt (I) | Optionsfrage | Modell | Eval-Set belegt das Urteil; Kopplungsregel „Meldeform folgt Vergleichsschaerfe" geaendert | Dubletten- und Zuordnungs-Urteil | workflow-checkpoint: #### Kontrollpunkt (eine Rueckfrage-Runde) | ja |
| F38 | `commit-and-push` Schritt 3 — Red-Flag-Treffer | Freitext-Frage | Mensch | — | Code erkennt, der Mensch entscheidet | commit-and-push: **Treffer → STOPP & Rueckfrage** | ja |
| F39 | `commit-and-push` Schritt 4 — „Committen & pushen" | Knopf | Code | Form-Auflage „keiner loest einen Commit aus" und „Kein Commit ohne Bestaetigung" im Skill geaendert (INBOX #199) | Commit lokal umkehrbar, Push nicht — nur mit Opt-in (#199); immer der Vorschlag (Inventur) | commit-and-push: **Bestaetigungs-Muster** | ja |
| F40 | `commit-and-push` Schritt 6 — Auffaelligkeits-Stopp (fremdes oder mehrere Remotes) | Freitext-Frage | Mensch | — | Code erkennt, der Mensch entscheidet | commit-and-push: **Auffaelligkeits-Stopp** | ja |
| F41 | `archive` Schritt 3 — „Alles archivieren?" | Optionsfrage | Code | Abnahme liegt vor; Regel „Immer bestaetigen" in `archive` geaendert (INBOX #238) | `git mv` umkehrbar | archive: Alles archivieren? (Ja / Auswahl treffen / Abbrechen) | ja |
| F42 | `implement` Schritt 3 — Mismatch-Dialog (Z12) | Optionsfrage | Mensch | — | Plan weicht von der Realitaet ab | implement: **Mismatch-Handling (Plan ≠ Realitaet):** | ja |
| F43 | `implement` Schritt 3 Punkt 6 — Stopp nach dem 3x3-Block | Freitext-Frage | Mensch | — | Feedback zum Block | implement: **stoppen und auf Feedback warten** | ja |
| F44 | `commit-and-push` Schritt 6 Edge Cases — non-fast-forward | Freitext-Frage | Mensch | — | Rebase oder Merge | commit-and-push: **non-fast-forward** | ja |
| F45 | `commit-and-push` Schritt 6 Edge Cases — kein Tracking-Branch | Freitext-Frage | Mensch | — | Push-Ziel nicht gesetzt | commit-and-push: **kein Tracking-Branch** | ja |
| F46 | `feature-plan` Punkt 3 · `impl-plan` Punkt 1 · `plan-review` Schritt 1 · `impl-review` Schritt 1a — Feature-Name erfragen, falls unklar | Freitext-Frage | Mensch | — | Angabe fehlt | feature-plan: Frage den Benutzer nach dem Feature-Namen falls nicht klar // impl-plan: Frage den Benutzer nach dem Feature-Namen falls nicht klar // plan-review: Frage den Benutzer nach dem Feature-Namen/Slug // impl-review: Unklar → Feature-Namen erfragen | ja |
| F47 | `impl-plan` Codebase-Research 2b — Scan ohne Treffer, Frage nach den Modulen | Freitext-Frage | Mensch | — | Angabe fehlt | impl-plan: **0 Treffer → Dialog, nie stumm:** | ja |
| F48 | `feature-discover` Schritt 5 — Scope-Schnitt bei einer Sammelidee | Optionsfrage | Mensch | — | Urteil ueber das Was | feature-discover: etwaigen Scope-Schnitt | ja |
| F49 | `implement` Schritt 2 Punkt 4 — „Nachruesten?" bei fehlenden Kriterien | Freitext-Frage | Mensch | — | Alt-Plan | implement: Nachruesten? (/dtb:impl-plan aktualisieren) | ja |
| F50 | `implement` Schritt 5 — Rest-Scan offener Zeilen | Freitext-Frage | Mensch | — | pausieren oder offen lassen | implement: **Rest-Scan:** | ja |
| F51 | `impl-review` Schritt 2 Punkt 4 — Review-Scope erfragen | Freitext-Frage | Mensch | — | Scope nicht ableitbar | impl-review: stoppen und Scope erfragen | ja |
| F52 | `workflow-checkpoint` Schritt 1 Empfangsseite — fehlende Hand-off-Pflichtfelder (I) | Freitext-Frage | Mensch | — | Angabe fehlt | workflow-checkpoint: Pflichtfelder pruefen | ja |

**Summen:** Code 20 · Modell 6 · Mensch 26

## Abweichungen von der Inventur (41 Zeilen)

- **Keine Stelle entfallen:** Alle 41 Stellen stehen im Stand `563e353` noch im Skill; jede hat einen wörtlichen Anker.
- **Vier bekannte Ergänzungen (plan-review 2026-12-04):** `F42` Mismatch-Dialog, `F43` Stopp nach dem 3x3-Block, `F44` non-fast-forward, `F45` kein Tracking-Branch.
- **Sieben weitere Funde (Stopp-Schwelle überschritten, Entscheidung des Menschen 2026-12-04: alle aufnehmen, Ziel `Mensch`, „ergaenzt, ohne Beleg"):** `F46` Feature-Name erfragen, `F47` Scan ohne Treffer, `F48` Scope-Schnitt, `F49` „Nachruesten?", `F50` Rest-Scan, `F51` Review-Scope erfragen, `F52` fehlende Hand-off-Pflichtfelder.
- **Ziel-Klassen der 41 Inventur-Zeilen:** unverändert übernommen (Code 20, Modell 6 — in der Inventur „kleines Modell" —, Mensch 15). Die elf Ergänzungen tragen `Mensch`.
- **Form „heute" bei `F32`:** Der Skill nennt „EINE Sammel-Bestaetigung fuer alle" ohne feste Form; eingetragen als `Sammelliste` (Liste der Aktionen plus eine Bestätigung).

## Suchbefehl und Positivprobe

Befehl aus `plan.md` Schritt 1.1, gelaufen 2026-12-04: 258 Trefferzeilen in 13 Skills. Positivprobe bestanden — getroffen wurden `dtb-kit-sync` („Buendel 1 — unkritisch", „Buendel 2 — einzeln bestaetigen"), `dtb-implement` („stoppen und auf Feedback warten", „Optionen: (1) anpassen und fortfahren", „Nutzer entscheidet") und `dtb-commit-and-push` („non-fast-forward", „kein Tracking-Branch").

## Kanon-Gegenprobe („Verbindliche Zuordnung (v1)" und „Bewusst beim Menschen", nur die zwölf Skills)

| Kanon | Stelle | Ergebnis |
|-------|--------|----------|
| Z1 | `feature-discover` Slug | `F10` |
| Z3 | `feature-plan` Backlog | stille Anzeige, keine Frage |
| Z7 | `plan-review` „Anpassungen?" | REVISE/RETHINK: stille Anzeige, keine Frage; SOUND: `F17`; Finding-Runde: `F16` |
| Z9 | `implement` Staging | `F23` |
| Z10 | `implement` Commit-Message | `F24` |
| Z11 | `implement` nächste Phase | stille Anzeige, keine Frage |
| Z13 | `impl-review` Triage | `F26`, `F27`, `F29` |
| Z14 | Scan-Liste | `F7`, `F15` |
| Z16, C | `impl-plan` Lektion-Kandidat | stille Anzeige, keine Frage |
| D | `implement` Manual-Gate | `F22` |
| G | `workflow-checkpoint` Weiche, Orchestrator-Adresse | `F35`, `F36` (die Lese-Seite in `workflow-resume` liegt außerhalb der zwölf) |
| I | `workflow-checkpoint` Commit, Verlustfunde, ⏳ | stille Anzeige, keine Frage |
| I | `workflow-checkpoint` Kontrollpunkt | `F37` |
| I | `workflow-checkpoint` Abnahme-Frage | `F30` |
| I | `workflow-checkpoint` fehlende Hand-off-Pflichtfelder | fehlte in der Inventur → `F52` |
| J | `implement` genau ein Kandidat | `F20` |
| Z5 | Kleinfall-Weiche | `F6` |
| Z6 | Escape-Hatch | `F14` |
| Z8 | Manual-Gate als Entscheidung | `F22` |
| Z12 | Mismatch-Dialog | fehlte in der Inventur → `F42` |
| — | Überschreib-Fragen | `F13` |

Außerhalb der zwölf Skills (nicht eingestuft): Z2 `task`, Z15 und E `feature-start`, A `bug-report`, F `idea-triage`, H `lesson-curate`, Z17 `feature-fast`. B ist ein Namens-Default ohne Frage.

## Bewusst nicht gezählt (Treffer des Suchbefehls ohne eigene Zeile)

- **Teil einer gezählten Stelle:** Beleg-Rückfrage bei „Abgenommen" (`F30`), Fallback-Rückfrage des Kontrollpunkts (`F37`), Rückfrage `„Wechsel" oder „Ende"?` (`F35`), „Korrekturen" und „Abbrechen" im Ritual (`F22`–`F24`), „verwaist … mit Bestaetigung" in `kit-sync` (`F33`), große Datei „bewusst? nachfragen" (`F38`), Resume-Angebot der Weiter-Triage (`F13`).
- **Kein Warten auf den Menschen:** „Kein Kandidat → melden und stoppen" in `implement` (Ende ohne Entscheidung), Technical-Leak-Lint in `feature-plan` (Hard-Block, der Skill korrigiert selbst), Lektionen-Konflikt „beide zeigen und den Widerspruch melden" (Meldung, kein beschriebener Halt).
- **Vorlagen- und Rollentext:** Fragezeichen in Templates (`spec.md`, `plan.md`, `discovery.md`), Leitfragen der Rollen im `plan-review`, Verweise „Form-Kanon fuer Autoren".
- **`worker`:** Der Skill ist nicht untersucht; seine eigenen Fragen (Freigabe, Umfang, Träger, Diff ansehen, Tab schließen) sind nicht eingestuft. In der Tabelle steht er nur mit der Merge-Folge (`F31`).

## Kanon-Pruefung der Bedingungen (Schritt 1.3, 2026-12-04)

Geprüft wurden alle 26 Zeilen mit Ziel `Code` oder `Modell` gegen fünf heute gültige Regeln. Jede Zeile nennt eine Bedingung; wo das Ziel quer zu einer Regel liegt, nennt die Bedingung sie.

| Heute gültige Regel | Betroffene Zeilen | Steht in der Bedingung |
|---------------------|-------------------|------------------------|
| Liste „Bewusst beim Menschen" (`skills/CLAUDE.md`) | `F6` (Z5) | ja — die übrigen Einträge der Liste (`F13`, `F14`, `F22`, `F42`) tragen Ziel `Mensch` |
| Form-Auflage „keiner loest einen Commit aus" und Bedienregel „Knopf bei allem, was zu einem Commit fuehrt" | `F23`, `F24`, `F39` | ja |
| Kopplungsregel „Meldeform folgt Vergleichsschaerfe" | `F2`, `F37` | ja |
| „Kein autonomer Durchlauf" (`implement`) | `F22` | Ziel bleibt `Mensch`, Hinweis im Grund (Festlegung plan-review) |
| Autonomie-Regel „zwischen expliziter Freigabe und Abnahme" | `F31` — das Abschluss-Skript läuft nach der Abnahme; `F32` und `F41` hängen über INBOX #238 daran | ja (in `F31`) |
| „Verbindliche Zuordnung (v1)" — Form der Stelle | `F7`, `F15` (Z14), `F10` (Z1), `F20` (J), `F26`, `F29` (Z13), `F35`, `F36` (G) | ja, je Zeile der Schlüssel |
| Regel im Skill selbst | `F16` (Satz „Die Finding-Entscheidungen selbst bleiben einzeln beim Menschen"), `F41` (Regel „Immer bestaetigen") | ja |
| Abgrenzungskriterium der Sektion („sobald die Antwort Scope, Verhalten oder verteilten Code festlegt …, bleibt sie beim Menschen") — nachgetragen im impl-review 2026-12-04 (R1) | `F16` (Scope), `F32` (verteilter Code) | ja, seit dem Review |

Ohne Regel-Konflikt, Bedingung = fester Default als Anzeige-Zeile (die Form-Auflage „ein stiller Default ohne Anzeige ist nie zulaessig" bleibt gewahrt): `F3`, `F9`, `F12`, `F21`. Ohne Regel-Konflikt, Bedingung = Voraussetzung in einer INBOX-Idee: `F25` (Nachtrag zu #180). Berichtigt im impl-review 2026-12-04 (R1, R2): `F5`, `F17`, `F28` und `F32` standen hier als konfliktfrei; ihre Bedingung nennt jetzt die Regel, gegen die das Ziel steht (siehe „Nachtraege aus dem impl-review").

In diesem Schritt nachgeschärft: `F26`, `F29` (Kanon Z13 genannt), `F31` (Autonomie-Regel genannt), `F36` (Kanon G genannt).

## Selbstpruefung (Schritt 1.5, 2026-12-04)

Geprüft wurde der fertige Abschnitt `### Drei Klassen je Frage-Stelle (heute / Ziel)` in `skills/CLAUDE.md` gegen diese Arbeitsliste, gegen die Inventur und gegen die Skills.

| Prüfung | Ergebnis |
|---------|----------|
| Tabelle im Kanon gegen die Arbeitsliste, alle sechs Spalten, 52 Zeilen | 0 abweichende Zellen |
| Summen nachgezählt | Code 20 · Modell 6 · Mensch 26 = 52, gleich der Summenzeile |
| Ziel-Klasse `F1`–`F41` gegen die Spalte „Klasse" der Inventur („Kleines Modell" = `Modell`) | 41 von 41 gleich — volle Prüfung statt Stichprobe |
| `F42`–`F52` | alle Ziel `Mensch`, alle elf mit dem Vermerk „ergaenzt 2026-12-04, ohne Beleg" |
| Ziel `Code` oder `Modell` ohne Bedingung · Ziel `Mensch` mit Bedingung | 0 · 0 |
| Form `Heute` gegen die „Verbindliche Zuordnung (v1)" | gleich: `F10` (Z1) Textzeile, `F7`/`F15` (Z14) Textzeile, `F20` (J) Textzeile, `F35`/`F36` (G) Textzeile, `F22` (D) Knopf, `F23` (Z9) Knopf, `F24` (Z10) Knopf, `F29` (Z13) Sammelliste, `F26`/`F27` (Z13) einzeln als Knopf |
| Zeilennummer im Abschnitt (Muster `skill:zahl`) | 0 |
| Umlaute im Abschnitt | 0 |
| Bestehende Abschnitte von `skills/CLAUDE.md` | 0 gelöschte Zeilen gegenüber dem Abzweigpunkt (nur Zugänge) |
| Größe des Abschnitts | 11758 Byte in der Messung des Plans (mit den Zeilenenden der Datei 11854), Grenze 12000 |

**Anker-Probe** (Treffer je Zeile im genannten Skill, fester Suchtext; bei mehreren Skills je Skill ein Wert):
F1 1 · F2 1 · F3 1 · F4 1 · F5 1 · F6 1 · F7 1 · F8 1 · F9 1 · F10 1 · F11 1+1 · F12 1 · F13 1+1+1 · F14 1+1+1+1 · F15 1 · F16 1 · F17 1 · F18 1 · F19 1 · F20 1 · F21 2 · F22 1 · F23 1 · F24 1 · F25 1 · F26 1 · F27 1 · F28 1 · F29 1 · F30 1 · F31 1 · F32 1 · F33 1 · F34 1 · F35 1 · F36 1 · F37 2 · F38 1 · F39 1 · F40 1 · F41 1 · F42 1 · F43 1 · F44 1 · F45 1 · F46 1+1+1+1 · F47 1 · F48 1 · F49 1 · F50 1 · F51 1 · F52 1
Kein Anker ohne Treffer, kein Schritt-Name zu berichtigen.

**Regeltext auf innere Widersprüche gelesen — drei Klarstellungen nachgetragen:**

- **Klasse `Modell`:** Der Halbsatz „die Inventur schreibt ‚kleines Modell'" fehlte (im Plan für Schritt 1.2 verlangt). Ohne ihn stößt, wer dem Quellen-Verweis folgt, auf einen anderen Klassen-Namen.
- **„Entwurf n":** Die Zeilen `F22`, `F23` und `F24` nennen „Entwurf 1" und „Entwurf 2". Der Abschnitt sagte nicht, wo diese Entwürfe liegen — ergänzt um den Satz, dass `inbox-entwuerfe.md` im Ordner der Inventur gemeint ist. Nach dem Eintragen ersetzt der Orchestrator das Wort durch die vergebene Nummer und streicht den Erklärsatz (Hand-off, Auftrag in der Kopfzeile von `inbox-entwuerfe.md`).
- **Restmenge:** Autoren-Pflicht („jede neue Frage-Stelle bekommt eine Zeile") und Restmenge („noch nicht eingestuft") ließen offen, wann ein nicht untersuchter Skill seine Zeilen bekommt. Ergänzt nach der Discovery: wenn er das nächste Mal geändert wird.

Kein weiterer Befund: Die Werteliste für `Heute` im Regeltext deckt alle Werte der Tabelle; „Stille Anzeige" und „entfallen" nennt die Pflege-Pflicht als Werte nach einem Umbau.

## Nachtraege aus dem impl-review (2026-12-04)

Das Review (`review.md`, Verdikt REJECTED, 10 Findings `R1`–`R10`) hat Kanon und Arbeitsliste geändert. Beide Tabellen sind danach wieder in allen sechs Spalten gleich (52 Zeilen, 0 abweichende Zellen); Summen unverändert Code 20 · Modell 6 · Mensch 26. Die Abschnitte oben beschreiben den Stand vor dem Review, soweit sie hier nicht berichtigt sind.

| Finding | Was sich geändert hat | Zeilen |
|---------|-----------------------|--------|
| R1 | Bedingung nennt das Abgrenzungskriterium der Sektion; Grund von `F16` berichtigt | `F16`, `F32` |
| R2 | Bedingung nennt die Regel im Skill bzw. die Kanon-Zeile | `F5`, `F17`, `F23`, `F24`, `F28`, `F39` |
| R3 | Verweis „(INBOX #180)" → „(Nachtrag zu INBOX #180)"; Hinweis für den Orchestrator in `inbox-entwuerfe.md` | `F25`, `F29` |
| R4 | Entwurf 2 nennt die Ablehnung von #98 (f) in der Festlegung 2026-09-22 | — (`inbox-entwuerfe.md`) |
| R5 | Wert `Auswahlfrage` heißt jetzt `Optionsfrage`; der Regeltext erklärt die Werte; `F12` wie `F19` eingestuft | 14 Zeilen und `F12` |
| R6 | Pflege-Pflicht: Bedingung wird nur „erfuellt", wenn der Umbau das Ziel erreicht | Regeltext |
| R7 | Satz „Das Abgrenzungskriterium oben gilt weiter und geht vor" | Regeltext |
| R8 | Auftrag an den Orchestrator, „Entwurf n" nach dem Eintragen zu ersetzen | — (`inbox-entwuerfe.md`) |
| R9 | Grund nennt zuerst die Umkehrbarkeit, dann die Häufigkeit | `F23`, `F25`, `F26`, `F29`, `F39` |
| R10 | Hinweiszeile unter „Verbindliche Zuordnung (v1)" auf die `F`-Zeilen | bestehender Abschnitt, eine Zeile Zugang |

**Folge-Schritt Platz:** Der Vermerk „ergaenzt 2026-12-04, ohne Beleg" steht nicht mehr in den elf Zeilen `F42`–`F52`, sondern als ein Satz im Regeltext (Punkt „Unsicher → `Mensch`").

**Abweichungen vom Plan (vom Menschen im Review entschieden):**

- **Werteliste `Heute`:** Der Plan nennt in seinen Prüfbefehlen `Auswahlfrage`; im Kanon steht seit R5 `Optionsfrage`. Der Plan bleibt unverändert.
- **Byte-Grenze:** Der Abschnitt misst 12449 Byte, der Plan setzte 12000. Die Grenze gilt jetzt als 12500 (Entscheidung 2026-12-04). Der Erklärsatz zu „Entwurf n" (rund 90 Byte) entfällt, sobald der Orchestrator die Nummern einträgt.

**Prüfungen nach den Fixes (2026-12-04):** Zeilenabgleich 0 Abweichungen · Ziel-Klassen `F1`–`F41` gegen die Inventur 41 von 41 · Anker-Probe ohne Fehltreffer · Zeilennummern 0 · Umlaute 0 · Skill-Dateien und `INBOX.md` unberührt · `skills/CLAUDE.md` gegenüber dem Abzweigpunkt 103 Zeilen Zugang, 1 ersetzt · Skill-Lint 0 Fehler, 37 Selbsttests grün.
