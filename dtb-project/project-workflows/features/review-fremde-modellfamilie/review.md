# Review-Snapshot: review-fremde-modellfamilie
Scope: zweit-pruefer.py, fake_pi.py, test_zweit_pruefer.py, dtb-project-init/SKILL.md, workflow.config.yaml (+ Change-Artefakte) · Geprueft bis: `166dd20` · Datum: 2026-12-15
Gesamt-Verdikt: REJECTED
Zweit-Pruefer: internes Modell (intern) · ohne Ergebnis
⚠ Zweit-Pruefer ohne Ergebnis: Pruefgegenstand zu gross (107962 Bytes, Fenster 49200 Tokens)

> Entstanden als Mechanismus-Probe 1 (plan.md Schritt 2.4). Ohne Ergebnis des Zweit-Pruefers
> tragen die Findings keine Marke.

## Verdikt-Achsen

| Achse | Verdikt |
|-------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | PASS |
| Safety & Quality | FAIL |
| Architecture | WARNING |
| Pattern Consistency | WARNING |
| Rules | uebersprungen |

## Findings
### F1 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:136 — Wert in Anfuehrungszeichen mit Kommentar dahinter wird nicht bereinigt: `prompt_praefix: "/no_think"  # …` landet samt Kommentar im Prompt, `modell: "a/b"  # …` gibt faelschlich Code 2. Der Selbsttest deckte den Fall nicht ab (CONFIG ohne Kommentar hinter den Werten).
Fix: Wert per Regex `^(["'])(.*?)\1\s*(#.*)?$` lesen, Testfall mit Kommentar ergaenzen
Decision: FIXED (in Phase 2 bei der Probe-Anpassung, Test `test_wert_in_anfuehrungszeichen_mit_kommentar`)

### F2 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:328, :172, :240 — `shutil.which("pi")` und `["git", …]` suchen unter Windows zuerst im aktuellen Verzeichnis; ein `pi.cmd`/`git.exe` im geprueften Repo liefe mit. `git-pruefung.py` (`finde_programm`) schuetzt genau davor.
Fix: `finde_programm` aus git-pruefung.py uebernehmen (nur absolute PATH-Eintraege, PATHEXT), `pi` und `git` damit aufloesen, `stdin=DEVNULL` auch in `git()`
Decision: FIXED (Triage 2026-12-15: finde_programm, Test test_pi_nicht_aus_arbeitsverzeichnis)

### F3 — Plan Adherence — [S:Mittel × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py antwort_auswerten — Pi-Exit ≠ 0 mit lesbarem `turn_end`/`stop` ergibt CODE 0; der Plan verlangt Code 15 bei Werkzeug-Exit ≠ 0.
Fix: Exit-Code vor der Auswertung pruefen (≠ 0 → Code 15 mit geschwaerztem stderr-Auszug)
Decision: FIXED (Triage 2026-12-15: Exit != 0 trotz Antwort → Code 15, Test test_15_exit_trotz_antwort)

### F4 — Pattern Consistency — [S:Mittel × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:53 — Geheimnis-Liste weicht von `RED_FLAG_NAMEN` in git-pruefung.py ab (dort zusaetzlich `credentials.*`, `secrets.*`, `id_rsa*`, `*.p12`, `*.pfx`, `*.keystore`, `.npmrc`, ohne Gross-/Kleinschreibung); diese Dateien gingen ans fremde Modell.
Fix: GEHEIMNISSE als Spiegel von RED_FLAG_NAMEN fuehren (Basename, case-insensitiv, plus `**/secrets/**`), Kopplung im Docstring ergaenzen
Decision: FIXED (Triage 2026-12-15: GEHEIMNISSE spiegelt RED_FLAG_NAMEN (Dateiname, ohne Gross-/Kleinschreibung) plus **/secrets/**, Test test_geheimnisse_wie_red_flag_namen)

### F5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:564 — `main` faengt nur `Abbruch`; UnicodeDecodeError, TimeoutExpired/FileNotFoundError aus `git()`, AttributeError bei nicht-dict `message`, OSError in `roh_sichern` enden mit Traceback ohne CODE-Zeile.
Fix: nach `except Abbruch` ein `except Exception` → `CODE 15 interner Fehler: {Typname}`
Decision: FIXED (Triage 2026-12-15: except Exception → CODE 15, Test test_interner_fehler_mit_code_zeile)

### F6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:258 — `git show --name-only` quotet Nicht-ASCII-Pfade (core.quotePath) → Datei faellt still aus dem Diff, Ausschluss-Muster greifen nicht; Namen mit `*`, `[`, `:` werden als Pathspec gelesen.
Fix: `git -c core.quotePath=false show --format= --name-only -z` und `git --literal-pathspecs show … -- …`
Decision: FIXED (Triage 2026-12-15: core.quotePath=false, -z, --literal-pathspecs, Test test_nicht_ascii_pfad)

### F7 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:443 — Befundzeilen ohne Feldzahl-Pruefung; ein `|` im Fix verschiebt die Felder, `BEFUND | x` mit 2 Feldern wird angenommen — der Abgleich in impl-review liest Felder nach Position.
Fix: Feldzahl je Art festlegen (BEFUND 5, BEDENKEN 4, EMPFEHLUNG 3), `split("|", n-1)`, kuerzere Zeilen verwerfen
Decision: FIXED (Triage 2026-12-15: FELDER je Art, Tests test_feldzahl_je_art, test_nur_zu_kurze_zeilen_unlesbar)

### F8 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:202 — `freigeben` ueberschreibt eine unlesbare lokale Datei mit `{"freigaben": …}`; `intern_anbieter` geht still verloren.
Fix: in `freigeben` ohne Rueckfall lesen, bei ValueError `Abbruch(2, "lokale Einstufungsdatei unlesbar")`
Decision: FIXED (Triage 2026-12-15: freigeben liest ohne Rueckfall, Test test_freigeben_kaputte_datei_bleibt)

### F9 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:388 — Kurzgrund von Code 11 ungeschwaerzt, ungekuerzt, ggf. mehrzeilig (bricht „erste Zeile = CODE-Zeile").
Fix: `kuerzen(schwaerzen(aus.strip() or "Exit {}".format(code)), 160)` wie bei Code 15
Decision: FIXED (Triage 2026-12-15: Kurzgrund gekuerzt und geschwaerzt, Test test_11_grund_einzeilig_geschwaerzt)

### F10 — Plan Adherence — [S:Mittel × I:Niedrig]
plan.md `## Probe-Belege` — CI-Lauf (POSIX) fehlt (Kriterium verlangt beide Laeufe im Beleg); das Urteil des manuellen Qualitaets-Gates („Rauschen tragbar") steht nicht im Beleg.
Fix: Gate-Urteil nachtragen; CI-Lauf nach dem Push ergaenzen
Decision: FIXED (Triage 2026-12-15: Gate-Urteil unter Probe-Belege 1.4 nachgetragen; CI-Lauf (POSIX) bleibt offen bis zum Push)

### F11 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py projekt_schluessel — Freigaben laufen ueber den absoluten git-common-dir statt „Projektpfad"; vertretbar (Worktrees teilen die Freigabe), aber nicht wie geplant.
Fix: Abweichung im Plan bzw. Session-Log als Entscheidung festhalten
Decision: FIXED (Triage 2026-12-15: Entscheidung: Freigabe-Schluessel = git-common-dir, damit alle Worktrees eines Repos eine Freigabe teilen — bewusst statt Projektpfad)

### F12 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py diff_bauen — Artefakt- und Geheimnis-Muster sind nur Funktionsparameter mit Default, nicht ueber die Kommandozeile uebergebbar (Lesart von „als Parameter mit Default (L143)").
Fix: Lesart bestaetigen oder `--artefakt`/`--geheimnis` als Optionen ergaenzen
Decision: FIXED (Triage 2026-12-15: Variante A — Lesart bestaetigt: Parameter mit Default = Funktionsparameter, kein Code)

### F13 — Plan Adherence — [S:Niedrig × I:Niedrig]
scripts/tests/test_zweit_pruefer.py — der Praefix wird nur im plan-Modus geprueft, nicht im impl-Modus.
Fix: Praefix-Assertion in `test_diff_ausschluesse_und_lektionen` ergaenzen
Decision: FIXED (Triage 2026-12-15: Praefix-Pruefung in test_diff_ausschluesse_und_lektionen)

### F14 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:229 — Lektionen-Zeilen mit unescaptem `|` (≠ 6 Zellen) werden still verworfen (#17, #36 mit `alle`); die Skill-Seite liest tolerant — die Spiegel ergeben verschiedene Mengen.
Fix: ab 6 Zellen `zellen[-1]` als Applies-to und `zellen[-2]` als Rule nehmen
Decision: FIXED (Triage 2026-12-15: ab 6 Zellen letzte/vorletzte Spalte, Lektion mit 7 Zellen in beiden Prompt-Tests)

### F15 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:435 — Backtick-Entpacken trifft jede Zeile, die mit Backtick beginnt und endet, nicht nur ganz umschlossene (`` `BEFUND` | … `range(n)` `` verliert einen Backtick) — dieselbe Fehlerklasse wie der Probe-Fund.
Fix: nur bei genau zwei Backticks entpacken, Fall in `test_backticks_bleiben_ganz` ergaenzen
Decision: FIXED (Triage 2026-12-15: nur bei genau zwei Backticks, Fall in test_backticks_bleiben_ganz)

### F16 — Safety & Quality — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:65 — HOST_MUSTER schwaerzt auch Datei-/Attributnamen (`settings.local.json` → `[host].json`); die Fundstelle wird dadurch „nicht verortbar".
Fix: Lookahead `(?![\w.])` hinter die TLD-Gruppe, Test mit `settings.local.json` und echtem Hostnamen
Decision: FIXED (Triage 2026-12-15: Lookahead hinter der Endung, Test test_schwaerzen_laesst_dateinamen)

### F17 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:418 — `stopReason == "length"` wird vor der Modellpruefung ausgewertet; falsches Modell im Limit meldet 14 statt 16.
Fix: provider/model-Abgleich vor die stopReason-Auswertung
Decision: FIXED (Triage 2026-12-15: Modellabgleich vor stopReason, Test test_16_vor_14)

### F18 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:114, :528 — ein ausdruecklich angegebenes, fehlendes `--config` gilt still als „aus".
Fix: nur der Standardpfad darf fehlen; explizites `--config` nicht lesbar → `Abbruch(2, "Config nicht lesbar")`
Decision: FIXED (Triage 2026-12-15: config_lesen(pflicht) fuer explizites --config, Tests test_explizite_config_fehlt, test_standard_config_fehlt_aus)

### F19 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:434 — Bereinigungskette aus strip/lstrip/Backtick-Entpacken ist Sonderfall um Sonderfall gewachsen (Ursprung von F15).
Fix: Art per einer Regex verorten, z.B. `\b(BEFUND|BEDENKEN|EMPFEHLUNG)\b[`*\s]*\|(.*)$`, unpaarige `*`/`` ` `` am Ende entfernen
Decision: FIXED (Triage 2026-12-15: ART_MUSTER/KEINE_MUSTER statt Bereinigungskette, ungepaarter Schluss-Backtick entfernt)

### F20 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:462 — `pruefen(args, …)` bekommt den ganzen Namespace, braucht nur `args.pi_befehl` (Geschmack).
Fix: `pruefen(pi_befehl, cfg, prompt, arten)`
Decision: FIXED (Triage 2026-12-15: pruefen(pi_arg, …))

### F21 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:474, :485 — Dauer per `time.time()`; Uhrsprung verfaelscht die Angabe.
Fix: `time.monotonic()`
Decision: FIXED (Triage 2026-12-15: time.monotonic())

### F22 — Architecture — [S:Niedrig × I:Niedrig]
scripts/tests/test_zweit_pruefer.py:210 — `test_10_nicht_startbar` mischt einen Code-2-Fall mit relativen Pfaden ein und baut den Aufruf von Hand nach.
Fix: `lauf(..., pi=PI)` als Schluesselwort-Parameter, Code-2-Teil in eigenen Test mit absoluten Pfaden unter `self.root`
Decision: FIXED (Triage 2026-12-15: lauf(…, pi=, cwd=), eigener Test test_2_plan_datei_fehlt)

### F23 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:193 — `str(a)` nach `isinstance(a, str)` ueberfluessig.
Fix: `[a for a in daten.get("intern_anbieter", []) if isinstance(a, str)]`
Decision: FIXED (Triage 2026-12-15: str(a) entfernt)
