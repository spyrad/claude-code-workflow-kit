# Review-Snapshot: review-fremde-modellfamilie
Scope: 12 Dateien aus 5 Commits (`166dd20`, `dff29ed`, `5962cae`, `c4868a9`, `b35a26a`), alle 4 Phasen · Geprueft bis: `b35a26a` · Datum: 2026-12-16
Gesamt-Verdikt: REJECTED

> End-Review ueber das ganze Feature. F1–F10 sind neu (Cap 10), U1–U10 liegen unter dem Cap,
> K1–K12 sind die „Offenen Funde aus Phase 4" aus plan.md, hier zur gemeinsamen Triage uebernommen.
> Der vorige Snapshot (Phase 1, 23/23 FIXED) steht in der Git-Historie (`c4868a9`).
> Belege: „nachgestellt" = im Wegwerf-Repo bzw. am Programm ausgefuehrt, „gelesen" = am Quelltext.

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
skills/dtb-impl-review/zweit-pruefer.py:59, :303 — Geheimnisse werden nur am Dateinamen erkannt, nie am Inhalt; `INHALT_MUSTER` aus git-pruefung.py ist nicht gespiegelt. Ein Commit, der einen festen Schluessel entfernt, sendet ihn als `-`-Zeile. Plan, Spec und Lektionen sind ebenfalls ungeprueft. (gelesen)
Fix: fertigen Prompt in `pruefen()` gegen gespiegelte `INHALT_MUSTER` pruefen; Treffer → Abbruch ohne Aufruf, Kurzgrund nennt nur den Musternamen
Decision: FIXED (Test test_geheimnis_im_inhalt_stoppt, test_geheimnis_in_geloeschter_zeile_stoppt)

### F2 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:320 — `git show --patch` fuehrt textconv-Filter aus; verschluesselt abgelegte Dateien (z.B. git-crypt) gehen entschluesselt in den Prompt. git-pruefung.py:306 schaltet das bewusst ab. (nachgestellt)
Fix: `--no-textconv --no-ext-diff --no-color` ergaenzen, Testfall mit textconv-Treiber
Decision: FIXED (Test test_diff_ohne_textconv)

### F3 — Safety & Quality — [S:Hoch × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:419, :573 — Pi startet im geprueften Repo: (a) der Projektpfad samt Benutzername steht im System-Prompt und geht bei jedem Lauf hinaus; (b) in Pi als vertraut markierte Projekte laden `.pi/SYSTEM.md` und `.pi/APPEND_SYSTEM.md` aus dem Repo — der Pruefgegenstand koennte seinen Pruefer steuern. (a und b gelesen in Pi 1.10.0; auf diesem Rechner ist kein Projekt als vertraut eingetragen)
Fix: Pi-Aufrufe mit `cwd` in einem leeren Temp-Ordner und mit `--no-approve` starten, Prompt-Datei dort ablegen
Decision: FIXED (Test test_pi_laeuft_ausserhalb_des_projekts)

### F4 — Safety & Quality — [S:Mittel × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:540 — ein `|` in der Beobachtung verschiebt die Felder: `if (a || b) ist falsch | && verwenden` ergibt Beobachtung `if (a` und einen unsinnigen Fix, bei Code 0. Frueheres F7 traegt nur fuer das letzte Feld. (nachgestellt)
Fix: nur an freistehenden Trennern teilen (`\s\|\s`, maxsplit), Test mit `||` in der Beobachtung
Decision: FIXED (Test test_doppelstrich_trennt_nicht)

### F5 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:431 — `taskkill` wird mit nacktem Namen gestartet; frueheres F2 deckt nur `pi` und `git` ab. Ein `taskkill.exe` im geprueften Repo liefe bei einer Zeitgrenze mit. (gelesen, von beiden Pruefern unabhaengig gemeldet)
Fix: absoluter Pfad `%SystemRoot%\System32\taskkill.exe`
Decision: FIXED (Test test_13_taskkill_nicht_aus_arbeitsverzeichnis, gegen den alten Code rot belegt)

### F6 — Pattern Consistency — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:608, :636 — die Freigabe ist nicht an den gezeigten Anbieter gebunden: `--freigeben` traegt ein, was beim zweiten Aufruf in der Config steht. Aendert sich `modell` bei offenem Knopf, gilt das Ja einem anderen Anbieter. (gelesen)
Fix: `--freigeben {anbieter}` mit Pflichtwert, Abweichung von der Config → Code 2; beide Skills mitziehen
Decision: FIXED (Test test_freigabe_nur_fuer_gezeigten_anbieter)

### F7 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:314 — Umbenennungen erscheinen als komplett neue Datei (nur der neue Name wird gelesen): Altcode fuellt das Fenster, und `secrets.yaml` → `app.yaml` sendet den vollen Inhalt. (nachgestellt: 41 Pluszeilen bei einer geaenderten Zeile)
Fix: `--name-status -z -M` lesen, beide Namen pruefen (einer geheim → Datei raus), beide als Pathspec uebergeben
Decision: FIXED (Test test_umbenennung)

### F8 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:520, :541 — nicht passende Befundzeilen fallen ohne Meldung weg: nummerierte Zeilen (`1. BEFUND | …`) ergeben Code 15, `KEINE BEFUNDE` plus eine defekte Zeile ergibt still 0 Befunde. (nachgestellt)
Fix: Nummerierung und fuehrendes `|` zulassen, verworfene Zeilen zaehlen und im Kopf als `· {n} unlesbar` nennen
Decision: FIXED (Test test_andere_zeilenformen_und_unlesbare)

### F9 — Plan Adherence — [S:Mittel × I:Mittel]
dtb-project/project-workflows/features/review-fremde-modellfamilie/plan.md:329 — das Qualitaets-Gate wurde an einer Mini-Probe bestanden; an echten Commits waren alle 4 impl-Befunde falsch und mindestens 3 von 9 plan-Bedenken. Ein neues Urteil des Menschen zu diesen Zahlen ist nicht als Gate-Entscheid festgehalten.
Fix: Variante A (Empfehlung) — Feature behalten, Schalter bleibt aus, Grenze im Config-Kommentar und in project-init nennen, Gate-Urteil im Plan nachtragen · Variante B — vor dem Merge eine Qualitaetsprobe mit einem staerkeren Modell
Decision: FIXED (Variante A: behalten, Schalter aus; Gate-Urteil in plan.md 4.2, Hinweis am Schalter)

### F10 — Plan Adherence — [S:Mittel × I:Niedrig]
skills/dtb-plan-review/SKILL.md:409 — Schritt 3d sagt, abgelehnte Empfehlungen nur vom Zweit-Pruefer halten den Plan nicht im `Entwurf`; Schritt 5 und 6.1 sagen ohne Ausnahme „Findings offen".
Fix: Ausnahme mit Verweis auf 3d in Schritt 5 und neben (nicht in) die Matrix in 6.1 schreiben — die Matrix ist in DERIVED_STATE_RULES §7.2 gespiegelt
Decision: FIXED (Ausnahme in Schritt 5 und neben der Matrix in 6.1)

## Unter dem Cap
### U1 — Safety & Quality — [S:Mittel × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:222 — defekte lokale Einstufungsdatei gilt beim Einstufen still als leer, UTF-8 mit BOM (PowerShell 5.1) zaehlt als defekt; ein interner Anbieter wird dann als extern gemeldet.
Fix: eine gemeinsame Lesefunktion mit `utf-8-sig`: fehlt → leer, unlesbar → Code 2
Decision: FIXED (gemeinsame Lesefunktion, Tests test_lokale_datei_mit_bom, test_lokale_datei_kaputt_wird_gemeldet)

### U2 — Plan Adherence — [S:Mittel × I:Niedrig]
skills/dtb-impl-review/SKILL.md Schritt 3b · skills/dtb-plan-review/SKILL.md Schritt 3a — `{config.paths.…}` und `{repo.path}` stehen in doppelten Anfuehrungszeichen der Bash-Zeile; `$(…)` in diesen Werten wuerde ausgefuehrt. Entscheidung „keine Shell-Injection ueber Config-Werte" gilt so nur fuer `zweit_pruefer`.
Fix: einfache Anfuehrungszeichen, Werte mit `'` nicht einsetzen (kein Start, Ausfall-Zeile)
Decision: FIXED (einfache Anfuehrungszeichen in beiden Skills)

### U3 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:454 — bei Code 13 wird die Teilausgabe verworfen, der Plan verlangt Rohausgabe bei jedem Ausfall.
Fix: im Plan festhalten, dass Code 13 keine Rohausgabe hat (zusammen mit K4/K11)
Decision: FIXED (Entscheidung in plan.md: keine Rohausgabe bei Code 13)

### U4 — Scope Discipline — [S:Niedrig × I:Niedrig]
skills/dtb-plan-review/SKILL.md:198 — „Fehlt spec.md → kein Start" steht hinter dem Kontrollpunkt; der Mensch gibt womoeglich etwas frei, das nie startet.
Fix: Spec-Pruefung vor die Einstufung ziehen
Decision: FIXED (Spec-Pruefung vor der Einstufung)

### U5 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:513 — `stopReason: error` meldet keinen Grund (Rate-Limit, Netz, Kontingent sehen gleich aus).
Fix: `errorMessage`, falls vorhanden, gekuerzt und geschwaerzt an den Kurzgrund haengen
Decision: FIXED (Test test_15_fehlergrund)

### U6 — Architecture — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:69 — HOST_MUSTER schwaerzt Code-Bezeichner: `threading.local()` wird `[host]()`. (nachgestellt)
Fix: Lookahead um `\(` erweitern, Test ergaenzen
Decision: FIXED (Test test_schwaerzen_laesst_aufrufe)

### U7 — Pattern Consistency — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/SKILL.md:204 · skills/dtb-plan-review/SKILL.md:231 — der Kopplungs-Hinweis nennt den Kontrollpunkt „gleichlautend", die Texte unterscheiden sich aber.
Fix: mit K3 einen gemeinsamen Wortlaut setzen, der beides nennt
Decision: FIXED (durch K3; project-init nachgezogen)

### U8 — Plan Adherence — [S:Niedrig × I:Niedrig]
dtb-project/project-workflows/features/review-fremde-modellfamilie/plan.md:301 — „75 % statt 2/3"; Plan und erster Code hatten 60 %.
Fix: Zahl berichtigen
Decision: FIXED (60 %)

### U9 — Plan Adherence — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/SKILL.md Schritt 8 — bei 0 Findings „nur das Konsolen-Verdikt": die Ziel-Zeile des Zweit-Pruefers koennte entfallen (Spec-Kriterium 6).
Fix: „bei Schalter an samt Kopfzeile" ergaenzen
Decision: FIXED (Zweit-Pruefer-Zeilen auch bei 0 Findings)

### U10 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/SKILL.md Schritt 3b — Temp-Pfad mit Benutzername bleibt auch nach F3 im `@datei`-Block des Prompts sichtbar.
Fix: im Kontrollpunkt-Text nennen (mit K3)
Decision: FIXED (mit K3: im Kontrollpunkt genannt)

## Bekannte Funde aus Phase 4
### K1 — Safety & Quality — [S:Hoch × I:Mittel]
skills/dtb-impl-review/SKILL.md Schritt 9 — Sammelliste belegt fremde Befunde auf Fix vor und zeigt die Marke nicht. Hochgestuft: widerspricht der Spec („Kein automatisches Uebernehmen fremder Befunde").
Fix: fremde Findings auf Skip vorbelegen, Marke in der Listenzeile zeigen
Decision: FIXED (eigene Gruppe, vorbelegt auf Skip, Marke in der Zeile)

### K2 — Safety & Quality — [S:Hoch × I:Hoch]
skills/dtb-impl-review/zweit-pruefer.py:303 — Freigabe gilt fuer `--root`, `--sha` nimmt auch andere Repos an. Hochgestuft: ein Ja fuer Projekt A sendet Code aus Repo B (Spec-Kriterium 5).
Fix: Einstufung je Repo aus `--sha`; ein Repo ohne Freigabe → Code 2 mit Repo-Name, kein Aufruf
Decision: FIXED (Einstufung je Repo in Programm und Schritt 3b, Test test_freigabe_je_repo)

### K3 — Safety & Quality — [S:Mittel × I:Mittel]
Kontrollpunkt in beiden Skills — nennt nicht alles, was hinausgeht: Lektionen fehlen, ein Ja in plan-review gilt auch fuer Code.
Fix: gemeinsamer Wortlaut „Code, Plan, Spec und Lektionen gehen an {anbieter} (extern), auch bei kuenftigen Laeufen beider Reviews"
Decision: FIXED (ein Wortlaut in beiden Skills)

### K4 — Safety & Quality — [S:Hoch × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:581 — Kurzgrund mit absolutem Temp-Pfad (Benutzername) gelangt in die versionierte `review.md`. Hochgestuft: das Kit-Repo ist oeffentlich. Im bisherigen Diff steht kein Benutzername (gegrept).
Fix: im Kurzgrund nur den Dateinamen nennen (`Rohausgabe im Temp-Ordner: {name}`)
Decision: FIXED (nur Dateiname; Benutzerordner in Fehlertexten wird zu ~)

### K5 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:342 — `plan_schritte` verliert Phasen still (SHA nicht am Zeilenende, Ueberschrift im Codeblock).
Fix: SHA an beliebiger Stelle der Zeile suchen, Codebloecke beim Gliedern ueberspringen; nicht zugeordnete SHA → ganzer Plan
Decision: FIXED (Test test_plan_schritte_verliert_keine_phase)

### K6 — Safety & Quality — [S:Mittel × I:Mittel]
skills/dtb-impl-review/SKILL.md Schritt 8 — die Resume-Pruefung steht erst nach dem Versand in Schritt 3b.
Fix: PENDING-Pruefung in Schritt 1 vorziehen, Schritt 8 verweist darauf
Decision: FIXED (neuer Schritt 1d)

### K7 — Plan Adherence — [S:Mittel × I:Mittel]
beide Skills, Auswertung der Einstufung — `CODE 0 aus` trotz Schalter an bleibt ohne Meldezeile (Spec-Kriterium 4).
Fix: bei Schalter an als Ausfall-Zeile melden (`Config vom Programm als aus gelesen`)
Decision: FIXED (Ausfall-Zeile in beiden Skills)

### K8 — Architecture — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/SKILL.md Schritt 7 — Hinweis `phase N` auch bei einem Lauf mit `phase N`; bei Code 14 kein Hinweis.
Fix: Hinweis bei Code 12 und 14, nur wenn ohne `phase N` gelaufen
Decision: FIXED (Code 12 und 14, nur ohne phase N)

### K9 — Pattern Consistency — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/SKILL.md Schritt 7/8 — widersprechen sich bei Ausfall (Marken, Kopfzeile „bzw."); gekappte Befunde fehlen in der Kopfzeile.
Fix: Schritt 8 an Schritt 7 angleichen, `· {K} gekappt` in die Kopfzeile beider Skills
Decision: FIXED (Schritt 8 an 7 angeglichen, gekappt/unlesbar in der Kopfzeile)

### K10 — Safety & Quality — [S:Niedrig × I:Niedrig]
skills/dtb-impl-review/zweit-pruefer.py:176 — leerer Wert mit Kommentar wird als Wert gelesen.
Fix: Kommentar auch am Wertanfang entfernen, Testfall
Decision: FIXED (Test test_leerer_wert_mit_kommentar)

### K11 — Safety & Quality — [S:Niedrig × I:Mittel]
skills/dtb-impl-review/zweit-pruefer.py:553 — Rohausgaben bleiben unbegrenzt im Temp, auch vom Selbsttest.
Fix: eigene Rohausgaben aelter als 7 Tage beim naechsten Lauf entfernen; Selbsttest nutzt einen eigenen Temp-Ordner
Decision: FIXED (Test test_alte_reste_werden_entfernt)

### K12 — Plan Adherence — [S:Mittel × I:Niedrig]
plan.md `## Probe-Belege` — ohne Beleg: Marken `nur {Modell}` und `nicht verortbar` im Skill-Lauf (Kernnutzen, Spec-Kriterium 2); POSIX-Pfad (CI) erst nach dem Push.
Fix: nach der Triage ein Skill-Lauf mit internem Modell, Beleg nachtragen; CI-Nachweis nach dem Push
Decision: FIXED (teilweise: beide und nur {Modell} belegt, siehe plan.md End-Review-Nachlauf; nicht verortbar und CI bleiben offen)

## Info
2 Workflow-Artefakte im Diff (plan.md, review.md), bekannt — nicht bewertet
