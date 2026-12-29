# Implementierungsplan: Abschluss als Skript

**Erstellt:** 2026-12-28
**Feature-Spec:** `features/abschluss-als-skript/spec.md`
**Geschaetzte Dauer:** ca. 6,5–7 h Arbeitszeit von Claude, ohne Wartezeit auf den Menschen
**Status:** Reviewed (manuell 2026-12-29: Freigabe durch Damian nach plan-review REVISE; alle Empfehlungen eingearbeitet, zwei bewusst nur teilweise: kein Schalter je Repo, kein Hand-off-Schalter in Lauf 2) <!-- Review-Nachweis (nicht Umsetzungsstand); einziger Pfleger ist dtb:plan-review — Kanon: project-rules/DERIVED_STATE_RULES.md §7 -->

---

## Phasen-Uebersicht

| Phase | Beschreibung | Dauer | Status |
|-------|-------------|-------|--------|
| Phase 1 | Programm `abschluss.py` mit Selbsttest | ca. 3 h (davon 20 min Schritt 1.1) | Geplant |
| Phase 2 | Skills und Kanon auf das Programm umstellen | ca. 2–2,5 h | Geplant |
| Phase 3 | Probelauf mit echtem Tab, Protokoll | ca. 1,5 h | Geplant |

Kurzpfade in diesem Plan: `{change}` = `dtb-project/project-workflows/features/abschluss-als-skript`, `{prog}` = `skills/dtb-worker/abschluss.py`, `{pruef}` = `skills/dtb-commit-and-push/git-pruefung.py`. Alle Kommandos laufen im Wurzelordner des Worktrees in Git Bash. Hilfsläufe mit Python immer als `python -I -B` (L138).

---

## Ist-Analyse

> Ergebnis der Codebase-Research (Quelle: `discovery.md`, Pfade verifiziert; ergänzt um Befunde aus dem Lesen der Stellen).

| Pfad | Ist-Befund (relevant fuer den Plan) |
|------|-------------------------------------|
| skills/dtb-worker/SKILL.md | „Abschluss (nach menschlicher Diff-Abnahme)" Z. 561–690: Notiz-Block (Bash), Punkt 1 Übernahme (`pr` oder `git merge --no-ff`), Punkt 2 Klasse-A-Check, Punkt 3 Checkpoint-Hinweis, Punkt 4 Tab-Frage mit Bash-Block (`hc ls --all`, awk über `herdr-app ls`, `tab.close`, `hc rm`), danach `git worktree remove` und `git branch -d`. Code-Tabelle für `pr` Z. 672–686. Ausgang (e) Z. 436 nennt „Abschluss Punkt 4". Zweite Tab-Suche in der Start-Sequenz Z. 367 (bleibt) |
| skills/dtb-commit-and-push/git-pruefung.py | 1 097 Zeilen. `pr` (Z. 963) prüft `--stand`, lädt hoch, merkt vor, wartet, zieht nach; meldet über `melde()`/`Stopp` genau eine Zeile `CODE {n} …`. Wiederverwendbar: `finde_programm`, `git`, `git_root`, `pfad_aufloesen`, `sonderzustaende`, `enthalten`, `commits`, `abgenommen_pruefen`, `main(argv)`. Der Selbsttest lädt die Datei per `importlib` als Modul |
| skills/dtb-pane-start/SKILL.md | Z. 399–404 verweist auf den Worker-Abschluss und nennt die Reihenfolge „Notiz-Pruefung → Merge → Klasse-A-Check → Checkpoint → Worktree/Branch entfernen" |
| skills/dtb-kit-sync/SKILL.md | unverändert; Klasse-A-Muster `skills/dtb-*/*.py` verteilt eine neue Programmdatei ohne Registrierung |
| skills/dtb-workflow-checkpoint/SKILL.md | Schritt 5b (Z. 897) löst `git-pruefung.py` in einem eigenen Bash-Block auf, Schritt 6 (Z. 998) trägt den Sicherungs-Block; „Kein Commit-Nachlauf" (Z. 1052) verbietet Fragen nach der Bestätigung. `allowed-tools` enthält `Bash` |
| skills/dtb-archive/SKILL.md | nicht Teil dieser Fassung, bleibt unberührt |
| skills/dtb-commit-and-push/SKILL.md | Z. 63, 221, 245 nennen den Worker-Abschluss als Mitnutzer von `pr` |
| skills/dtb-implement/SKILL.md | Sammel-Gate bleibt unberührt |
| skills/CLAUDE.md | Zeile F31 (Ziel `Code`, Bedingung „Abschluss-Skript vorhanden"), Restmengen-Satz nennt die Worker-Zeilen, `**Summen:** Code 21 · Modell 6 · Mensch 35`, Autonomie-Regel mit Abgrenzungs-Absätzen |
| scripts/tests/test_git_pruefung.py | Muster: Programm als Modul laden, Wegwerf-Repo mit lokalem Bare-Remote, `gh` als Attrappe (`fake_gh.py`), Aufruf über `main()` |
| scripts/tests/fake_gh.py | Attrappe für `gh`, per Umgebungsvariable gesteuert |
| scripts/tests/test_tab_suche.py | liest zwei awk-Programme aus `dtb-worker/SKILL.md` und erwartet genau zwei; Fälle: `adopt:tb:…`, `far/…`, Tab mit zwei Terminals wird nicht geschlossen |
| scripts/tests/test_zweit_pruefer.py | `test_alte_reste_werden_entfernt` ist am Ausgangsstand `7218951` auf diesem Rechner rot: der Fall vergleicht den ganzen Temp-Ordner und findet einen fremden Ordner `_avg_` (Muster von L184). Gehört nicht zu diesem Feature, bleibt unberührt und geht als Befund in den Hand-off; die Kriterien unten prüfen deshalb die berührten Testdateien einzeln |
| CLAUDE.md | 15 334 B, Grenze 15 360 B; Absatz „There are no build steps …" nennt jedes Programm |
| dtb-project/project-rules/DERIVED_STATE_RULES.md | §10 Z. 654 kennt „gemergt" schon als Tatsache: keine Commits vor dem Hauptbranch und „Branch-Reflog hat mehr als den Anlage-Eintrag" (nur gelesen, Klasse-B-Seed bleibt unverändert) |
| Werkzeuge der Herdr-App | `hc ls --all` liefert JSON mit `terminals[]` (`address`, `name`, `parent`, `state`, `status`), `herdr-app ls` JSON mit `spaces[].tabs[].terminals[].terminal` (gelesen 2026-12-28) |

---

## Phase 1: Programm `abschluss.py` mit Selbsttest

### Ziel
Ein Programm fährt Lauf 1 und Lauf 2 und meldet jeden Ausgang mit genau einer Zeile `CODE {n} {kurzgrund}`. Jeder Halt-Fall ist durch einen Selbsttest belegt, ohne Netz und ohne echte Herdr-App.

### Schritte

#### Schritt 1.1: Werkzeug-Belege und Liste zur Tab-Frage
- **Zweck:** Annahmen über `hc` und `herdr-app` belegen, bevor das Programm sie codiert; festhalten, was die entfallende Tab-Frage nebenbei abfing (L188), bevor der Code-Satz steht.
- **Dateien:** `{change}/probelauf.md` (neu)
- **Input:** die echten Programme auf diesem Rechner (beide `.exe`, gesehen 2026-12-28); `skills/dtb-worker/SKILL.md` „Abschluss" Punkt 4
- **Output:**
  - Abschnitt „Werkzeug-Belege": Aufruf von `hc ls --all` und `herdr-app ls` aus Python per `subprocess`, je Rückgabecode, Laufzeit und Form der Antwort; die vorkommenden Werte von `state` und `status`; ob die Einträge `name` und `parent` tragen. Das Hilfsskript liegt als Datei im Scratchpad (L91), das Protokoll nennt keine Benutzerpfade und keinen Rechnernamen (L109).
  - Im selben Abschnitt: Verhalten von `git worktree remove` bei einer Datei-Sperre unter Windows, nachgestellt in einem Wegwerf-Repo mit offenem Datei-Handle (bleibt die Registrierung, bleibt der Ordner?). Weicht der Beleg von der Annahme in Schritt 1.4 Punkt 4 ab, wird der Punkt vorher berichtigt.
  - Abschnitt „Was die Tab-Frage abfing": je Punkt der Code oder die Zeile der Tabelle „Ausgänge des Tab-Glieds", die ihn künftig abfängt. Ein Punkt ohne Ausgang wird vor Schritt 1.2 in diesen Plan nachgetragen.
  - Weicht ein Beleg von der Tabelle „Ausgänge des Tab-Glieds" ab (anderer Feldname, anderer Wert), wird die Tabelle vor Schritt 1.4 berichtigt.

#### Schritt 1.2: Gerüst, Ausgabevertrag, Arbeitsplatz finden
- **Zweck:** Grundlage beider Läufe; eine Quelle für PATH-Regel, git-Aufruf und Ausgabe.
- **Dateien:** `{prog}` (neu), `scripts/tests/test_abschluss.py` (neu), `scripts/tests/fake_hc.py` (neu, Attrappe für `hc` und `herdr-app`, Grundgerüst), `scripts/tests/test_git_pruefung.py` (ein Fall dazu)
- **Input:** `{pruef}` (wird per `importlib` aus `../dtb-commit-and-push/git-pruefung.py` relativ zur eigenen Datei geladen, davor `sys.dont_write_bytecode = True` — der Skill ruft mit `-I`, aber ohne `-B`; fehlt die Datei → Code 53)
- **Output:**
  - Unterbefehle `uebernehmen`, `abbauen`, `stand` als Parser; Code-Tabelle `CODES` im Programm und im Docstring.
  - Vertrag mit `{pruef}`: Das Programm führt die genutzten Namen in einer Liste (`finde_programm`, `git`, `git_root`, `pfad_aufloesen`, `sonderzustaende`, `enthalten`, `commits`, `abgenommen_pruefen`, `melde`, `Stopp`, `main`) und prüft sie beim Laden; fehlt einer (halber `kit-sync`) → Code 53 mit dem Namen auf stderr. Ein neuer Fall in `test_git_pruefung.py` prüft dieselbe Liste gegen das Modul, damit ein Umbenennen dort auffällt.
  - Jede Ausnahme endet als `CODE`-Zeile (Auffang in `main()` wie in `{pruef}`), nie als Python-Fehler ohne Zeile.
  - Haupt-Checkout = erster Eintrag von `git worktree list --porcelain`, Standard-Zweig = der dort ausgecheckte Zweig (kein Zweig → Code 12 wie bei `git-pruefung.py`). Zeigt `--root` auf einen verlinkten Worktree: `stand` rechnet auf den Haupt-Checkout um (rein lesend), `uebernehmen` und `abbauen` verweigern mit Code 2 — schreibende Läufe gehören in den Haupt-Checkout.
  - Arbeitsplatz aus derselben Liste (Ordnername `pane-{slug}` oder `worker-{slug}` → Pfad und Zweig); der Slug wird vor jeder Verwendung gegen das Muster der Start-Sequenz geprüft (`^[a-z0-9][a-z0-9-]*$`, sonst Code 2). Arbeitsplatz ohne Zweig (detached, Subagenten-Träger) → Code 2 mit dem Kurzgrund „Arbeitsplatz ohne Zweig, Abschluss nach dtb:worker Schritt 9". Fehlt der Worktree schon (zweiter Aufruf von `abbauen` nach Teilerfolg), gelten Zweig und Pfad nach Konvention (`feature/{slug}` zu `pane-{slug}`, `task/{slug}` zu `worker-{slug}`); Code 2 „unbekannter Slug" gibt es nur bei `uebernehmen`.
  - Funktion „übernommen?", genutzt von Schritt 1.3 und 1.4, mit zwei Bedingungen, die beide gelten müssen: (a) die Zweigspitze ist zweiter Elternteil eines Merge-Commits auf der Erst-Eltern-Kette des Standard-Zweigs (beide Wege erzeugen ihn: `git merge --no-ff` und `--merge` bei GitHub), (b) der Reflog des Zweigs hat mehr als den Anlage-Eintrag. (a) allein träfe eine frische Pane auf einem Notiz-Commit, der später über `upload/{standard}` hochgeladen wurde; (b) allein träfe einen frischen, per Merge oder Rebase nachgezogenen Zweig. Die Funktion liefert auch den Merge-Commit; ein nicht lesbarer Reflog zählt als „nicht übernommen".
  - Tests: Aufruffehler (2), fehlender Name im geladenen Modul (53), unerwartete Ausnahme endet als `CODE 2`, unbekannter Slug bei `uebernehmen` (2), Slug mit unzulässigen Zeichen (2), Prüfprogramm fehlt (53), `uebernehmen` und `abbauen` aus einem verlinkten Worktree (2), Arbeitsplatz ohne Zweig (2). Funktion „übernommen?" in fünf Lagen: übernommen → ja; Spitze nicht enthalten → nein; frischer, leerer Zweig → nein; frischer Zweig ohne eigene Commits, per `git merge` des Standard-Zweigs nachgezogen → nein; frischer Zweig auf einem Commit, der später als zweiter Elternteil eines fremden Merge-Commits hineinkam → nein.
  - `setUpModule` belegt vorab, dass `finde_programm` für `gh`, `hc` und `herdr-app` die Attrappen liefert und nicht die echten Programme, sonst bricht der ganze Lauf ab (L177, Muster `test_git_pruefung.py`). `HC_TERMINAL_ID` wird in jedem Fall ausdrücklich gesetzt oder geleert, nie aus der Umgebung geerbt.

#### Schritt 1.3: Lauf 1 `uebernehmen`
- **Zweck:** Notiz-Prüfung, Übernahme und Klasse-A-Check in einem Aufruf.
- **Dateien:** `{prog}`, `scripts/tests/test_abschluss.py`
- **Input:** Aufruf `uebernehmen --root {haupt-checkout} --slug {slug} --stand {abgenommener-commit} --weg pr|merge [--deploy-on-push] [--block-eingetroffen] [--bestaetigt N]… [--bestaetigt-ziel Z]`
- **Output:**
  - Notiz-Prüfung wie der heutige Bash-Block: keine Notiz → weiter; letzter Abschnitt nicht „Ende-Block erzeugt" → Code 50; Verwaltungsordner nicht auflösbar → Code 51; „Ende-Block erzeugt", aber weder Hand-off-Datei noch `--block-eingetroffen` → Code 52. Jeder der drei entfällt nur mit `--bestaetigt 50|51|52`.
  - Der Weg ist Pflichtangabe: `--weg pr` oder `--weg merge`; fehlt sie → Code 2. Es gibt keinen stillen Default — ein vergessener Schalter mergte sonst im Kit lokal an der Prüfung vorbei.
  - Übernahme mit `--weg pr`: `main(["pr", …, "--branch", {zweig}, "--stand", …, "--ohne-sichtbarkeit"])` des geladenen Moduls. Dessen `main()` ruft `reconfigure` auf `sys.stdout`/`sys.stderr` und endet bei Aufruffehlern mit `sys.exit(2)`: Die Ausgabe wird deshalb mit `io.TextIOWrapper(io.BytesIO())` abgefangen und `SystemExit` gefangen (Muster `prog()` in `test_git_pruefung.py`). Von den Bestätigungen gehen nur die Codes von `pr` (21, 24, 25, 46) weiter, 50–52 bleiben im eigenen Programm; jeder Code ≠ 0 wird samt Kurzgrund und stderr unverändert durchgereicht.
  - Übernahme mit `--weg merge`: `sonderzustaende`, `abgenommen_pruefen` (Code 48). Dann drei Fälle, getrennt über die Funktion „übernommen?" aus Schritt 1.2: schon übernommen (zweiter Aufruf) → kein zweiter Merge, weiter mit dem Klasse-A-Check; nicht übernommen und keine Commits vor dem Standard-Zweig → Code 30 (nichts Eigenes); sonst `git merge --no-ff --no-edit {zweig}`, Konflikt → eigener Merge wird abgebrochen, Code 41.
  - Klasse-A-Check über die Dateien des Zweigs seit seinem Abzweig, Muster wörtlich aus `dtb:kit-sync` (L53), segmentweise verglichen. Abzweig vor der Übernahme: Merge-Basis von Standard-Zweig und Zweigspitze. Nach der Übernahme ist diese Basis die Spitze selbst, deshalb dann: Merge-Basis vom ersten Elternteil des Merge-Commits, den die Funktion „übernommen?" liefert, und der Zweigspitze. So nennt auch ein zweiter Aufruf (nach Code 42 oder 45) dieselben Dateien.
  - Erfolg: `CODE 0 uebernommen: {…} · weiter: {/dtb:kit-sync sync, dann }/dtb:workflow-checkpoint` (mit `--weg merge` und Klasse-A-Dateien: `/dtb:commit-and-push, dann /dtb:kit-sync sync, dann …`); Klasse-A-Dateien und Link auf stderr.
  - Tests: fehlendes `--weg` (2); fehlendes `--stand` in beiden Wegen (2); je Code 50, 51, 52 mit und ohne Bestätigung; Merge-Weg Erfolg, 30, 41, 48; `pr`-Weg Erfolg und ein durchgereichter Stopp mit der `gh`-Attrappe (L165: lokales Bare-Remote, nie ein echtes), dazu mit `--bestaetigt 52` (bleibt im eigenen Programm) und mit `--bestaetigt 46` (geht an `pr` weiter); die drei Formen der `weiter:`-Zeile (nur Checkpoint; `kit-sync` und Checkpoint; `commit-and-push`, `kit-sync` und Checkpoint); zweiter Aufruf nach Erfolg in beiden Wegen: kein zweiter Merge, dieselben Klasse-A-Dateien wie beim ersten.

> **3x3-Block:** Nach Schritt 1.3 → Zusammenfassung

#### Schritt 1.4: Lauf 2 `abbauen`, dazu `stand`
- **Zweck:** Tab, Worktree und Zweig entfernen, nur wenn die Tatsachen es tragen.
- **Dateien:** `{prog}`, `scripts/tests/test_abschluss.py`, `scripts/tests/fake_hc.py` (Antworten je Lage)
- **Input:** Aufruf `abbauen --root {haupt-checkout} --slug {slug} [--bestaetigt 50]`; `HC_TERMINAL_ID` aus der Umgebung
- **Output:** Reihenfolge fest, jeder Schritt an den Erfolg des vorigen gebunden (L117):
  1. Übernommen? Funktion aus Schritt 1.2. Nicht erfüllt oder Reflog nicht lesbar → Code 60
  2. Worktree ohne offene Änderungen (`git -C {pfad} status --porcelain`) → sonst Code 61. Danach die Übergabe-Notiz erneut prüfen wie in Lauf 1 (ein „Wechsel" im Tab nach der Übernahme hinterlässt wieder eine ungesendete Notiz): ungesendet → Code 50, entfällt nur mit `--bestaetigt 50`
  3. Tab: Terminals mit Name = Slug (32 Zeichen) in `hc ls --all` suchen, Ausgang nach der Tabelle „Ausgänge des Tab-Glieds" unter dieser Liste. Geschlossen wird nur der Tab, der ausschließlich dieses Terminal enthält (`herdr-app do tab.close`), danach `hc rm`
  4. Worktree entfernen. Nach dem Schließen des Tabs zuerst begrenzt warten, bis das Terminal in `hc ls --all` nicht mehr `live` ist. Dann genau ein `git worktree remove {pfad}`, nie `--force`. git löscht die Registrierung auch, wenn das Löschen des Ordners an einer Sperre scheitert (Beleg aus Schritt 1.1); ein zweites `git worktree remove` liefe dann ins Leere. Steht danach ein Ordnerrest ohne Registrierung, löscht das Programm ihn selbst, höchstens vier Versuche insgesamt mit Pause (L132), danach `git worktree prune`. Erlaubt ist das nur für genau den Pfad des Arbeitsplatzes (`pane-{slug}` bzw. `worker-{slug}` unter `.dtb-worktrees/` neben dem Haupt-Checkout), der nicht mehr als Worktree registriert ist und dessen Zweig noch besteht und nach Punkt 1 übernommen ist. Steht der Rest danach noch → Code 63 mit dem Pfad; ein späterer Aufruf erkennt den Rest und macht hier weiter
  5. `git branch -d {zweig}` → scheitert es, Code 64. Nie `-D`

  **Ausgänge des Tab-Glieds** (Punkt 3; Felder aus `hc ls --all`: `state` = `live`/`finished`, `status` = `working`/`done`/`idle`/`blocked`/`error`; geschlossen wird nur nach Erlaubnisliste):

  | Lage | Ausgang |
  |------|---------|
  | `hc` nicht vorhanden | Glied entfällt |
  | kein Terminal dieses Namens | Glied entfällt |
  | nur beendete Einträge (`state: finished`) mit `parent` = diese Session | kein Tab mehr; Einträge per `hc rm` entfernen, weiter |
  | genau ein lebendes Terminal, `parent` = diese Session, `status` ist `done` oder `idle` | Tab schließen, `hc rm`, weiter — ohne Blick in den Tab; ein unabgeschickter Entwurf dort geht verloren |
  | lebendes Terminal mit anderem `status` (`working`, `blocked`, `error`, unbekannt, leer) | Code 62 |
  | lebendes Terminal, aber anderes `parent` oder `HC_TERMINAL_ID` leer | Code 62 |
  | mehrere lebende Terminals dieses Namens | Code 62 |
  | ein anderes lebendes Terminal dieses Rechners hat seinen Arbeitsordner (`cwd`) im Worktree (Nachtrag aus Schritt 1.1) | Code 62 |
  | `herdr-app` fehlt, kein Tab nur mit diesem Terminal, Schließen scheitert, Antwort unlesbar | Code 62 |

  - `stand --root {root}` listet lesend, was übernommen ist, noch steht und keine ungesendete Übergabe-Notiz trägt: `CODE 0 abbaubereit: {slug, …|keiner}`. Nie gelistet: der Worktree, aus dem der Aufruf kommt, und Arbeitsplätze ohne Zweig.
  - Zeitlimit je Aufruf von `hc` und `herdr-app`: 15 s (Modul-Konstante). Überschritten gilt wie „Antwort unlesbar", also Code 62.
  - Erfolg: `CODE 0 abgebaut: {slug} (Tab {zu|keiner}, Worktree {pfad} entfernt, Zweig {zweig} geloescht, Spitze {sha})`. `{pfad}` ist relativ zum Elternordner des Haupt-Checkouts (`.dtb-worktrees/pane-{slug}`), so steht nie ein Benutzerpfad in der Zeile; mit `{sha}` lässt sich der Zweig per `git branch {zweig} {sha}` wieder anlegen. Übersprungene Glieder stehen als `war schon weg`; ist nichts mehr da (weder Worktree noch Zweig nach Konvention): `CODE 0 nichts abzubauen: {slug}`. Erledigte Glieder werden übersprungen.
  - Adresse und Tab-Kennung aus den Antworten der Werkzeuge gehen nur als einzelne Argumente ohne Shell weiter; ist eine leer oder beginnt sie mit `-` → Code 62.
  - Tab-Suche in Python mit JSON-Parser; die Fälle aus `test_tab_suche.py` (übernommener Tab `adopt:tb:…`, fremder Rechner `far/…`, Tab mit zwei Terminals) wandern in den neuen Test.
  - Tests: Code 60 (die Lagen selbst prüft Schritt 1.2), 61, je Zeile der Tabelle „Ausgänge des Tab-Glieds" ein Fall (vier ohne Halt, sechs mit Code 62), 63 in zwei Lagen (Löschen des Rests scheitert, per ersetzter Funktion; unter Windows zusätzlich mit einem echten offenen Datei-Handle im Worktree, der Fall wird auf anderen Systemen übersprungen), Ordnerrest ohne Registrierung wird beim zweiten Aufruf entfernt, Ordnerrest ohne Zweig bleibt unangetastet, 64; Erfolg mit und ohne Tab; zweiter Aufruf nach Teilerfolg (Tab zu, Worktree noch da); Code 50 in Lauf 2 (ungesendete Notiz nach der Übernahme) mit und ohne Bestätigung, `stand` listet diesen Arbeitsplatz nicht. `stand`: ohne Arbeitsplatz `keiner`; übernommen → gelistet; frisch und leer → nicht; nachgezogen ohne eigene Commits → nicht; aus einem verlinkten Worktree wird der eigene Arbeitsplatz nicht gelistet. Zeitlimit: eine hängende Attrappe endet mit Code 62. Die Erfolgszeile trägt Spitze und relativen Pfad.
  - Zwei statische Tests: `test_jeder_code_hat_einen_fall` vergleicht `CODES` mit einer deklarierten Tabelle Code → Testname und prüft, dass jeder genannte Test existiert (trägt damit auch allein mit `-k`). `test_nur_erlaubte_schalter` liest das Programm per `ast` und vergleicht jede Zeichenkette, die mit `-` beginnt, mit einer Erlaubnisliste; `--force`, `-D`, `--no-verify` und `--admin` stehen nicht darin.
  - Wartezeiten werden im Test über Modul-Konstanten verkürzt, ohne Schalter im Programm (Muster `test_git_pruefung.py`). Unter Windows vergleicht kein Test den ganzen Temp-Ordner (L184).


### Deliverables
- [ ] `{prog}` mit `uebernehmen`, `abbauen`, `stand` und Code-Tabelle im Docstring
- [ ] `scripts/tests/test_abschluss.py`, `scripts/tests/fake_hc.py`
- [ ] `{change}/probelauf.md` mit den Abschnitten „Werkzeug-Belege" und „Was die Tab-Frage abfing"

### Checkpoint-Kriterien

#### Automated
- [ ] Werkzeug-Belege und Liste liegen vor — `grep -cE '^## (Werkzeug-Belege|Was die Tab-Frage abfing)$' dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md` → `2`
- [ ] Selbsttest des Programms grün — `python -m unittest discover -s scripts/tests -p "test_abschluss.py" 2>&1 | tail -1` → `OK`
- [ ] Selbsttests der berührten Teile grün — `for t in abschluss git_pruefung tab_suche lint_skills git_sperren; do python -m unittest discover -s scripts/tests -p "test_$t.py" 2>&1 | tail -1; done | grep -vc '^OK'` → `0`
- [ ] Jeder Code hat einen Fall — `python -m unittest discover -s scripts/tests -p "test_abschluss.py" -k test_jeder_code_hat_einen_fall 2>&1 | tail -1` → `OK`
- [ ] Lesender Aufruf läuft am echten Repo — `python -I -B skills/dtb-worker/abschluss.py stand --root . | grep -c '^CODE 0 abbaubereit: '` → `1`
- [ ] Nur erlaubte Schalter im Programm — `python -m unittest discover -s scripts/tests -p "test_abschluss.py" -k test_nur_erlaubte_schalter 2>&1 | tail -1` → `OK`
- [ ] Kein Bytecode neben den Programmen — `find skills -name __pycache__ -prune -exec rm -r {} +; python -I skills/dtb-worker/abschluss.py stand --root . >/dev/null; git status --short --ignored skills | grep -c pycache` → `0` (ohne `--ignored` wäre das Kriterium immer grün, `.gitignore` deckt den Ordner ab)
- [ ] Selbsttest unter Linux grün (WSL, L185) — `tar cf - --exclude=__pycache__ skills scripts | MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -e sh -c 'D=$(mktemp -d) && tar xf - -C "$D" && cd "$D" && python3 -B -m unittest discover -s scripts/tests -p "test_abschluss.py" 2>&1 | tail -1; rm -rf "$D"' | grep -c '^OK'` → `1`

---

## Phase 2: Skills und Kanon auf das Programm umstellen

### Ziel
Der Skill-Text ruft das Programm auf und übersetzt nur noch Codes. Die Tab-Frage ist weg, der Checkpoint löst Lauf 2 aus, alle Verweise und der Kanon stimmen.

### Schritte

#### Schritt 2.1: `dtb:worker` „Abschluss" umbauen
- **Zweck:** Ein Aufruf je Lauf statt Einzelschritte.
- **Dateien:** `skills/dtb-worker/SKILL.md`, `scripts/tests/test_tab_suche.py`
- **Input:** Code-Tabelle aus `{prog}` (L135: jeden im Skill genannten Code gegen den Docstring greppen)
- **Output:**
  - Abschnitt gliedert sich in „Lauf 1 (direkt nach dem Ja zur Diff-Abnahme)" und „Lauf 2 (im Checkpoint, nach dem Sichern)". Je Lauf EIN selbständiger Bash-Block mit dem Auflösungsblock (Python ab 3.7; `$HOME/.claude/skills/dtb-worker/abschluss.py`, im Kit-Repo Rückfall `skills/dtb-worker/abschluss.py`; L167), Zeitgrenze 600 s bei Lauf 1.
  - Der Skill setzt `--weg` (`pull_request: true` → `pr`, sonst `merge`) und `--deploy-on-push` aus dem `config.repos`-Eintrag und `--block-eingetroffen`, wenn in dieser Session ein `WORKTREE-HANDOFF (dtb) — Quelle: {slug}`-Block eingetroffen ist.
  - Die Definition von `{abgenommener-commit}` (heute erst im Unterabschnitt „Uebernahme per Pull Request") steht vor beiden Wegen am Anfang von Lauf 1: Der Skill setzt `--stand` bei `--weg pr` und bei `--weg merge`, fehlt die Angabe → Code 2.
  - Code-Tabellen: die Zeilen für `pr` bleiben (Codes werden durchgereicht, „derselbe Aufruf" meint jetzt `uebernehmen`), neu 50–53 und 60–64 mit Verhalten, je Code eine eigene Zeile, die mit dem Code in Backticks beginnt (keine Bereiche wie „50–52"). Bei 50–52: Warnzeile wie heute zeigen, nach dem Ja des Menschen derselbe Aufruf mit `--bestaetigt {code}`. Bei 62: Kurzgrund zeigen, bei „kein von dieser Session gestartetes Terminal" die beim Start gemeldete Adresse per `hc get` gegenprüfen (L176), der Mensch schließt den Tab, danach derselbe Aufruf.
  - Die Zeile `Tab von {slug} schliessen?` und der Bash-Block von Punkt 4 entfallen; der Satz „nie von selbst, nie vor der Abnahme" wird zu „vom Ja zur Diff-Abnahme gedeckt, erst wenn der Checkpoint Log und Status geschrieben und gesichert hat". Was die Frage nebenbei abfing, steht seit Schritt 1.1 im Abschnitt „Was die Tab-Frage abfing" von `{change}/probelauf.md`; der neue Text nennt zu jedem Punkt dort den Code (L188).
  - Nach `CODE 0` von Lauf 1 nennt der Skill nur die Befehle aus dem Kurzgrund; Lauf 2 startet der Checkpoint (Schritt 2.2) oder der Mensch auf Zuruf.
  - Ausgang (e) Z. 436: „Abschluss Punkt 4" → „Lauf 2 des Abschlusses".
  - `test_tab_suche.py`: erwartet noch genau ein awk-Programm (Start-Sequenz); der Fall „Tab mit zwei Terminals" lebt in `test_abschluss.py` weiter.

#### Schritt 2.2: `dtb:workflow-checkpoint` löst Lauf 2 aus
- **Zweck:** Der Abbau hängt am Checkpoint, ohne Eingabe des Menschen.
- **Dateien:** `skills/dtb-workflow-checkpoint/SKILL.md`
- **Input:** `stand` und `abbauen` aus `{prog}`
- **Output:**
  - Neuer „Schritt 5c: Abbau übernommener Arbeitsplätze", nach dem Sichern (5b) und **vor** der Bestätigung (Schritt 6), nur bei Guard `HAUPT-CHECKOUT`: eigener Bash-Block (Auflösung wie in 5b, in diesem Block wiederholt) ruft `stand --root {root}`. Programm oder Python fehlt, oder `abbaubereit: keiner` → Schritt entfällt still.
  - `{root}` ist der eigene Root aus Schritt 1 des Checkpoints: der Git-Root des Haupt-Checkouts, aus dem er läuft, denn dort legen `dtb:worker` und `dtb:pane-start` ihre Arbeitsplätze an. Weitere Repos aus `config.repos` prüft 5c nicht.
  - Je Slug: Hat dieser Checkpoint-Lauf den Hand-off-Block des Slugs verarbeitet (Empfangsseite, Kopfzeile `WORKTREE-HANDOFF (dtb) — Quelle: {slug}`) und meldet 5b keinen gestoppten oder gescheiterten Checkpoint-Commit → ein Aufruf `abbauen --root {root} --slug {slug}`, je Slug ein eigener Bash-Aufruf mit fester Zeitgrenze 300 s (`timeout: 300000`). Jeder andere übernommene Arbeitsplatz (Altbestand, von Hand gemergt, Hand-off in einem früheren Lauf verarbeitet, Commit gestoppt) wird nur genannt: `→ Abbau möglich: {slug}`; abgebaut wird er auf Zuruf des Menschen über `dtb:worker` „Abschluss", Lauf 2. Kein dritter Zustand, keine Suche im Session-Log.
  - Ergebniszeile je Aufruf, gesammelt für Schritt 6: `✔ Abbau {slug}: {kurzgrund}` bei Code 0, sonst `⚠ Abbau {slug}: {kurzgrund}` mit dem Verweis `→ dtb:worker „Abschluss", Lauf 2`. Kommt keine `CODE`-Zeile (Zeitgrenze, Absturz) → `⚠ Abbau {slug}: keine Meldung des Programms` mit demselben Verweis, kein weiterer Slug in diesem Lauf. Fehlt sie schon bei `stand` → `⚠ Abbau nicht geprüft: keine Meldung des Programms`, kein Abbau.
  - Schritt 6: die Zeilenformen kommen in die Vorlage, hinter den Sicherungs-Block. „Kein Commit-Nachlauf" bleibt unverändert: Nach der Bestätigung endet der Skill weiterhin.
  - Wartungs-Hinweis (Kopplung) am neuen Schritt: Programm und Codes gehören `dtb:worker`.

#### Schritt 2.3: Verweise nachziehen
- **Zweck:** Kein Text beschreibt mehr die alte Folge.
- **Dateien:** `skills/dtb-pane-start/SKILL.md`, `skills/dtb-commit-and-push/SKILL.md`, `{pruef}` (nur Docstring)
- **Input:** repo-weiter Grep nach `nach menschlicher Diff-Abnahme`, `Abschluss Punkt`, `git-pruefung.py pr` und `worktree remove` über `skills/`, `agents/`, `CLAUDE.md`, `scripts/` (L3, L178); Treffer außerhalb der drei Dateien werden im selben Schritt mitgezogen oder in `{change}/probelauf.md` unter „Bewusst unverändert" begründet
- **Output:** `pane-start` Z. 399–404 nennt die zwei Läufe und das Programm; `commit-and-push` und der Docstring von `{pruef}` nennen `abschluss.py` als Aufrufer von `pr` (Gegen-Hinweis zur Kopplung); der Docstring nennt zusätzlich die Namen, die `abschluss.py` als Vertrag nutzt. Am Verhalten von `{pruef}` ändert sich nichts. Die Textänderung an `skills/dtb-commit-and-push/SKILL.md` ist eine bewusste Abweichung von „Genutzt, unverändert" der Spec: nur der Kopplungs-Hinweis, kein Verhalten.
  - Unverändert bleiben, mit Grund in `{change}/probelauf.md` unter „Bewusst unverändert": der Hinweis `gemergt → aufraeumen (git worktree remove …)` in `dtb-backlog-status` (Z. 85), `dtb-workflow-next` (Z. 161), `dtb-workflow-resume` (Z. 182) und `DERIVED_STATE_RULES.md` §10.3 (Z. 654) — er richtet sich an den Menschen und gilt auch für Worktrees ohne `dtb`-Abschluss, die drei Kopien sind wortgleich und der Regel-Text ist ein Seed; dazu `dtb-worker` Schritt 9 (Z. 823, `--force` bei verworfenem Stand) — Subagenten-Träger, außerhalb dieser Fassung. Die übrigen Nennungen (`dtb-worker` Z. 269 und 591, `dtb-workflow-checkpoint` Z. 242) beschreiben nur, was beim Entfernen verschwindet.

> **3x3-Block:** Nach Schritt 2.3 → Zusammenfassung

#### Schritt 2.4: Kanon in `skills/CLAUDE.md` und Root-`CLAUDE.md`
- **Zweck:** Pflege-Pflicht und Größengrenze.
- **Dateien:** `skills/CLAUDE.md`, `CLAUDE.md`
- **Input:** Stand der Skills nach 2.1–2.3
- **Output:**
  - Zeile F31: `Heute` nennt das Programm in zwei Läufen, den Entfall der Tab-Frage (vom Ja zur Diff-Abnahme gedeckt) und was beim Menschen bleibt (`kit-sync`, Checkpoint, Archiv); „Verbindliche Zuordnung (v1)" bekommt keine neue Zeile; die Bedingung bleibt stehen, weil das Archiv fehlt.
  - Zwei neue Zeilen (Ziel `Mensch`): Bestätigung bei ungesendeter Übergabe-Notiz (Codes 50–52) und Halt im Abbau (Codes 60–64). Nummern fortlaufend nach F62; Restmengen-Satz, Liste der Ergänzungen mit Datum und `**Summen:**` nachziehen.
  - Autonomie-Regel: neuer Absatz `**Abgrenzung Abschluss-Programm:**` — nach der Abnahme fährt Code eine feste Folge, er urteilt nicht, hält bei jedem Zweifel an und berührt nur den abgenommenen Stand. Gegenprobe gegen die Grundregel der Sektion (L162).
  - Root-`CLAUDE.md`: Programmname nur einmal, im Absatz „There are no build steps …"; Kürzung im selben Absatz, jede gestrichene Aussage mit Fundort belegt (L141), Ablage der Belege in `{change}/probelauf.md` unter „Kürzung CLAUDE.md".

### Deliverables
- [ ] Vier geänderte Skill-Dateien, `{pruef}` nur im Docstring
- [ ] `skills/CLAUDE.md` und `CLAUDE.md` nachgezogen
- [ ] `{change}/probelauf.md` um die Abschnitte „Bewusst unverändert" und „Kürzung CLAUDE.md" ergänzt

### Checkpoint-Kriterien

#### Automated
- [ ] Lint grün — `python scripts/lint-skills.py; echo $?` → `0`
- [ ] Selbsttests der berührten Teile grün — `for t in abschluss git_pruefung tab_suche lint_skills git_sperren; do python -m unittest discover -s scripts/tests -p "test_$t.py" 2>&1 | tail -1; done | grep -vc '^OK'` → `0`
- [ ] Der Abschluss-Abschnitt wird gefunden (sonst wäre das nächste Kriterium leer grün) — `awk '/^#### Abschluss \(nach/,/^#### Warteschlange/' skills/dtb-worker/SKILL.md | wc -l` → mindestens `40`
- [ ] Tab-Frage ist aus dem Abschluss weg — `awk '/^#### Abschluss \(nach/,/^#### Warteschlange/' skills/dtb-worker/SKILL.md | grep -c 'schliessen?'` → `0`
- [ ] Worker ruft beide Läufe — `grep -cE '"\$PROG" (uebernehmen|abbauen) ' skills/dtb-worker/SKILL.md` → `2`
- [ ] Checkpoint ruft `stand` und `abbauen` — `grep -cE '"\$PROG" (stand|abbauen) ' skills/dtb-workflow-checkpoint/SKILL.md` → `2`
- [ ] Jeder neue Code steht im Worker-Text — `for c in 50 51 52 53 60 61 62 63 64; do grep -qE "^\| \`$c\`" skills/dtb-worker/SKILL.md || echo fehlt $c; done | wc -l` → `0`
- [ ] Gegen-Hinweise gesetzt — `grep -l 'abschluss\.py' skills/dtb-commit-and-push/git-pruefung.py skills/dtb-commit-and-push/SKILL.md skills/dtb-pane-start/SKILL.md | wc -l` → `3`
- [ ] `git-pruefung.py` nur im Docstring geändert — `python -m unittest discover -s scripts/tests -p "test_git_pruefung.py" 2>&1 | tail -1` → `OK`
- [ ] F31 nennt das Programm — `grep -E '^\| F31 ' skills/CLAUDE.md | grep -c 'abschluss\.py'` → `1`
- [ ] Summen stimmen mit der Tabelle — `awk -F'|' '/^\| F[0-9]+ /{gsub(/ /,"",$5); n[$5]++} END{printf "Code %d · Modell %d · Mensch %d\n", n["Code"], n["Modell"], n["Mensch"]}' skills/CLAUDE.md` → derselbe Text wie hinter `**Summen:**` (`grep -o 'Code [0-9]* · Modell [0-9]* · Mensch [0-9]*' skills/CLAUDE.md`)
- [ ] Autonomie-Regel erweitert — `grep -c '^\*\*Abgrenzung Abschluss-Programm:\*\*' skills/CLAUDE.md` → `1`
- [ ] Root-`CLAUDE.md` unter der Grenze — `test $(wc -c < CLAUDE.md) -le 15360; echo $?` → `0`
- [ ] Unberührte Skills unberührt, geprüft an den Phasen-Commits aus `## Progress` und am Arbeitsbaum (L203) — `U="skills/dtb-kit-sync skills/dtb-archive skills/dtb-implement"; { for c in $(sed -nE 's/^- \[x\] .*[^0-9a-f]([0-9a-f]{7,40})[^0-9a-f]?$/\1/p' dtb-project/project-workflows/features/abschluss-als-skript/plan.md | sort -u); do git show --format= --name-only $c -- $U; done; git status --short -- $U; } | wc -l` → `0`

---

## Phase 3: Probelauf mit echtem Tab, Protokoll

### Ziel
Beide Läufe sind einmal an einem Wegwerf-Change mit einem echten Tab der Herdr-App gelaufen, und der neue Skill-Text ist von einer Session ausgeführt worden, die das erwartete Ergebnis nicht kennt.

### Schritte

#### Schritt 3.1: Probelauf am Wegwerf-Change
- **Zweck:** Erfolgskriterium „Lauf 1 und Lauf 2 enden mit Code 0" am echten Werkzeug.
- **Dateien:** `{change}/probelauf.md`
- **Input:** Wegwerf-Repo im Scratchpad mit lokalem Bare-Remote, ohne `pull_request` (Merge-Weg); Arbeitsplatz `pane-abnahmeprobe-abschluss` mit einem Commit; ein Tab, den diese Session per `hc run --bg --name …` mit einer wartenden Shell startet (kein Claude im Tab nötig); Programm aus der Repo-Fassung `{prog}` (L74)
- **Output:** Protokoll mit Commit-SHA der geprüften Fassung (L196), den wörtlichen `CODE`-Zeilen von Lauf 1, einem Halt (Code 61 durch eine offene Änderung, danach behoben), Lauf 2 und dem Abschnitt „Stand nach Lauf 2" (`git worktree list`, `git branch`, `hc ls --all` gefiltert auf den Namen); das Protokoll nennt keine Benutzerpfade und keinen Rechnernamen (L109). Vor dem Schließen prüft der Lauf per `herdr-app ls`, dass der gefundene Tab nicht der eigene ist (L183). Gelingt der Start eines Tabs aus dieser Session nicht, steht das als Befund im Protokoll und der Schritt läuft mit der Attrappe; der echte Lauf geht dann als offener Punkt in den Hand-off.

#### Schritt 3.2: Text-Probe mit frischer Session
- **Zweck:** Der Skill-Text allein muss tragen (L191, L195).
- **Dateien:** `{change}/probelauf.md`
- **Input:** zweites Wegwerf-Repo mit übernommenem Arbeitsplatz ohne Tab und einer Kopie von `skills/` aus diesem Worktree (mindestens `dtb-kit-sync/SKILL.md`, `dtb-worker/abschluss.py`, `dtb-commit-and-push/git-pruefung.py`), damit der Auflösungsblock die Repo-Fassung findet; frischer Subagent mit dem Auftrag „Lies `skills/dtb-worker/SKILL.md` → Abschluss, Lauf 2, und führe ihn für `{slug}` aus", ein zweiter mit Schritt 5c aus `skills/dtb-workflow-checkpoint/SKILL.md`; das erwartete Ergebnis liegt außerhalb des durchsuchbaren Baums (L194)
- **Output:** je Lauf eine Tabellenzeile `| Probe {A|B} | {Kennung} | {Aufruf} | {CODE-Zeile} | {ok|abweichend} |` und der Normalfall nach jeder Textkorrektur erneut (L195, L180). A prüft `dtb:worker`, B den Checkpoint; `{Kennung}` sind die ersten 10 Zeichen von `git hash-object` der geprüften `SKILL.md`, so ist belegt, dass die Probe am Endtext lief, auch vor dem Commit. `PROGRAMM-FEHLT` in einer Probe zählt als „abweichend".

#### Schritt 3.3: Protokoll abschließen, Hand-off-Notiz
- **Zweck:** Nachweis und offene Enden an einem Ort.
- **Dateien:** `{change}/probelauf.md`
- **Input:** Ergebnisse aus 3.1 und 3.2, Zählung der Rückfragen dieses Features
- **Output:** Abschnitt „Rückfragen dieses Laufs" (planmäßige Rückfragen mit Stelle und Datum) und Abschnitt „Hand-off" mit: INBOX-/BACKLOG-Update nachholen, erster echter Lauf beim Abschluss des nächsten Features beobachten (der Abschluss dieses Features läuft noch nach dem alten, installierten Text), `kit-sync sync` nach der Übernahme, Befund zu `test_zweit_pruefer.py` (siehe Ist-Analyse), Korrektur der Spec-Zeilen zum Subagenten-Träger, zu `herdr-app` und zum Zeitpunkt des Abbaus (siehe Technische Entscheidungen).

> **3x3-Block:** Nach Schritt 3.3 → Zusammenfassung

### Deliverables
- [ ] `{change}/probelauf.md` vollständig

### Checkpoint-Kriterien

#### Automated
- [ ] Lauf 1 mit Code 0 belegt — `grep -c '^CODE 0 uebernommen: ' dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md` → mindestens `1`
- [ ] Lauf 2 mit Code 0 belegt — `grep -c '^CODE 0 abgebaut: ' dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md` → mindestens `1`
- [ ] Stand nach Lauf 2 festgehalten — `grep -c '^## Stand nach Lauf 2$' dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md` → `1`
- [ ] Beide Text-Proben am Endtext bestanden, je mindestens eine ok-Zeile (gilt bis zur nächsten Änderung der beiden Dateien durch ein anderes Feature, L203) — `for x in A:skills/dtb-worker/SKILL.md B:skills/dtb-workflow-checkpoint/SKILL.md; do grep -qE "^\| Probe ${x%%:*} \| $(git hash-object ${x#*:} | cut -c1-10) \|.*\| ok \|$" dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md || echo "fehlt ${x%%:*}"; done | wc -l` → `0`
- [ ] Protokoll ohne Benutzerpfade und Rechnernamen — `grep -ciE "users[/\\]|/home/|$(hostname)" dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md` → `0`
- [ ] Hand-off und Zählung vorhanden — `grep -cE '^## (Hand-off|Rückfragen dieses Laufs)$' dtb-project/project-workflows/features/abschluss-als-skript/probelauf.md` → `2`
- [ ] Lint und Selbsttests am Endstand grün — `python scripts/lint-skills.py >/dev/null && for t in abschluss git_pruefung tab_suche lint_skills git_sperren; do python -m unittest discover -s scripts/tests -p "test_$t.py" 2>&1 | tail -1; done | grep -vc '^OK'` → `0`

#### Manual
- [ ] Protokoll gelesen: Lauf 1, der Halt und Lauf 2 am Wegwerf-Change sind nachvollziehbar, der richtige Tab wurde geschlossen
- [ ] Die neuen Zeilen in `dtb:worker` „Abschluss" und in der Bestätigung des Checkpoints sind ohne Nachschlagen verständlich
- [ ] Die Zählung der planmäßigen Rückfragen dieses Features steht im Protokoll und stimmt mit der Erinnerung überein

---

## Rueckweg

**Die Änderung selbst** liegt nur im Repo. Zurück geht es mit `git revert` der Phasen-Commits (SHAs in `## Progress`) über einen Pull Request, danach `/dtb:kit-sync sync` auf jedem Rechner; vor dem Revert `git log --oneline -- skills/dtb-worker skills/dtb-workflow-checkpoint` gegen spätere Commits prüfen (L59).

**Was ein Revert nicht zurückholt:** Im Betrieb wirkt das Programm außerhalb des Repos. Ein geschlossener Tab samt Gesprächsverlauf, ignorierte Dateien im entfernten Worktree und die Dateien im Git-Verwaltungsordner des Arbeitsplatzes (Übergabe-Notiz, Auftrag, Hand-off) sind nach Lauf 2 weg. Der Zweig bleibt über die Übernahme im Standard-Zweig erhalten.

**Notbremse:** die installierte Datei `~/.claude/skills/dtb-worker/abschluss.py` entfernen. Der Checkpoint überspringt Schritt 5c dann still, Lauf 1 meldet „Prüfprogramm fehlt" und übernimmt nichts. Im Kit-Repo greift der Rückfall auf `skills/dtb-worker/abschluss.py`, dort hilft nur der Revert. Die Notbremse steht auch im Docstring des Programms und im Abschnitt „Abschluss" von `dtb:worker` (Schritt 2.1).

Die Wegwerf-Repos der Probe liegen im Scratchpad und brauchen keinen Rückbau.

---

## Technische Entscheidungen

| Thema | Optionen | Entscheidung | Begruendung |
|-------|----------|-------------|-------------|
| Heimat des Programms | A: neue Unterbefehle in `git-pruefung.py`, B: eigene Datei `skills/dtb-worker/abschluss.py` | B | `git-pruefung.py` hat 1 097 Zeilen und vier Mitnutzer; Tab und Worktree sind kein Prüf-Thema. Das Klasse-A-Muster verteilt die Datei ohne Registrierung |
| Wiederverwendung von `git-pruefung.py` | A: als Modul laden, B: Unterprozess, C: Hilfen kopieren | A | Eine Quelle für PATH-Regel, git-Aufruf und Ausgabevertrag; der Selbsttest lädt die Datei schon so. `pr` läuft über dessen `main()` mit abgefangener Ausgabe |
| Schnitt der Läufe | A: ein Befehl mit Zustandserkennung, B: `uebernehmen` und `abbauen`, dazu lesend `stand` | B | Der Halt am Checkpoint ist gewollt; zwei Befehle machen den Aufrufer eindeutig |
| Woran „übernommen" hängt | A: Marker-Datei, B: Abfrage auf GitHub, C: Spitze im Standard-Zweig enthalten und Reflog mit eigenen Commits, D: Spitze ist zweiter Elternteil eines Merge-Commits auf der Erst-Eltern-Kette **und** Reflog mit mehr als dem Anlage-Eintrag | D (Entscheid Damian, plan-review 2026-12-28) | Die Spec verlangt Tatsachen statt Zustandsdatei; B braucht Netz und gilt nicht für den Merge-Weg. C kippt bei einem nachgezogenen leeren Zweig. Der Merge-Commit allein kippt im Kit bei einer frischen Pane auf einem Notiz-Commit, der über `upload/{standard}` hineinkam; erst beide Bedingungen schließen beide Fehlalarme aus. Der Merge-Commit liefert zugleich den Abzweig für den Klasse-A-Check |
| Ob ein Tab zu erwarten ist | A: Schalter vom Skill, B: aus `hc ls --all` abgeleitet | B | In einer frischen Session kennt niemand den Träger; ein Terminal mit dem Namen des Slugs ist die Tatsache. **Abweichung von der Spec-Zeile „`hc`/`herdr-app` fehlt → Tab-Glied entfällt"** (Entscheid Damian, plan-review 2026-12-28): Das Glied entfällt nur, wenn `hc` fehlt oder kein Terminal dieses Namens existiert; ein gefundenes lebendes Terminal ohne `herdr-app` oder ohne `HC_TERMINAL_ID` ist Code 62, sonst verschwände der Worktree unter einer laufenden Session. Korrektur der Spec-Zeile im Hand-off (Schritt 3.3) |
| Welcher Tab geschlossen wird | A: Verbotsliste (`working`, `blocked`), B: Erlaubnisliste (`done`, `idle`), C: wie B, vorher Bildschirm lesen | B (Entscheid Damian, plan-review 2026-12-28) | Annahme, nicht in der Discovery, vom Menschen bestätigt: Geschlossen wird nur ein Terminal im `status` `done` oder `idle`, jeder andere Wert hält mit Code 62. Kein Blick in den Tab (`hc read` im Programm wäre fragil); ein unabgeschickter Entwurf geht verloren. Läuft der Checkpoint in einem anderen Terminal als dem, das die Pane gestartet hat, greift der `parent`-Filter aus Befund #261 nicht: Code 62, der Mensch schließt den Tab von Hand |
| `--stand` im Merge-Weg | A: nur im Weg über den Pull Request, B: in beiden Wegen Pflicht | B (Entscheid Damian, plan-review 2026-12-29) | Annahme, nicht in der Discovery, vom Menschen bestätigt: Auch ohne Pull Request wird nur der abgenommene Commit übernommen (Code 48). Der Merge läuft künftig ohne weiteren Blick und danach wird abgebaut, eine optionale Angabe fiele still weg |
| Auslöser von Lauf 2 im Checkpoint | A: jeder als übernommen erkannte Arbeitsplatz, B: nur der, dessen Hand-off-Block dieser Checkpoint-Lauf verarbeitet hat; übrige nur nennen | B (Entscheid Damian, plan-review 2026-12-28) | Das Ja zur Abnahme bleibt der Auslöser: Der Checkpoint nach Lauf 1 ist der, der den Hand-off verarbeitet. Altbestand und von Hand Gemergtes werden nur als `→ Abbau möglich: {slug}` genannt und auf Zuruf abgebaut |
| Schalter je Repo für Schritt 5c | A: Schalter am `config.repos`-Eintrag, Standard aus, B: kein Schalter | B (Entscheid Damian, plan-review 2026-12-28) | Der enge Auslöser (Zeile darüber) begrenzt die Wirkung schon auf den Arbeitsplatz nach Lauf 1; ein Schalter mit Standard „aus" schaltete Lauf 2 auch im Kit ab und brächte einen Config-Schlüssel, den Bestandsprojekte über den Seed nicht bekommen. Ersatz: Notbremse im Abschnitt „Rueckweg" |
| Hand-off-Datei in Lauf 2 | A: `abbauen` verlangt einen Schalter „steht im Log", B: keine Prüfung im Programm | B (Entscheid Damian, plan-review 2026-12-28) | Nach einem „Ende" liegt die Datei immer da, der Schalter wäre bei jedem normalen Lauf nötig und schützte nichts mehr. Den Fall deckt der enge Auslöser im Checkpoint. Die Übergabe-Notiz prüft Lauf 2 dagegen erneut (Code 50) |
| `--root` in einem verlinkten Worktree | A: immer umrechnen, B: immer verweigern, C: `stand` rechnet um, schreibende Läufe verweigern | C (Entscheid Damian, plan-review 2026-12-28) | Der Standard-Zweig ist sonst der Arbeitszweig selbst, der eigene Arbeitsplatz gälte als abbaubereit. Lesen ist ungefährlich, Schreiben gehört in den Haupt-Checkout (wie beim Worktree-Guard) |
| Subagenten-Träger | A: mit abdecken, B: außerhalb dieser Fassung | B (Entscheid Damian, plan-review 2026-12-28) | **Abweichung von der Spec-Zeile „Kein Tab zu erwarten (Subagenten-Träger …) → Abbau läuft weiter":** Dieser Träger arbeitet in einem Worktree ohne Zweig, sein Ergebnis liegt als uncommitteter Diff vor, er hat einen eigenen Abschluss (`dtb:worker` Schritt 9). Das Programm meldet dort Code 2. Die Korrektur der Spec-Zeile steht im Hand-off (Schritt 3.3) |
| Ordnerrest nach gescheitertem Entfernen | A: Code 63, der Mensch löscht, B: das Programm löscht den Rest selbst, in engen Grenzen | B (Entscheid Damian, plan-review 2026-12-28) | Sperren nach dem Schließen eines Tabs sind unter Windows der Normalfall; ein Löschen von Hand wäre der Handgriff, den das Feature abschaffen soll. Grenzen: genau der Pfad des Arbeitsplatzes, nicht mehr registriert, Zweig besteht und ist übernommen. Der Rest enthält nur, was git ohnehin gelöscht hätte |
| Wegwerf-Change der Probe | A: echter Pull Request im Kit, B: Wegwerf-Repo mit echtem Tab, Merge-Weg | B (Entscheid Damian, 2026-12-29) | Annahme, nicht in der Discovery, vom Menschen bestätigt: Der Weg über den Pull Request wird nur im Selbsttest mit Attrappe belegt (L165); ein Probe-Commit auf `master` des Kits wäre öffentlich. Erster echter Lauf: Abschluss des nächsten Features |
| `pull_request` und `deploy_on_push` | A: Programm liest die Config, B: Angabe vom Skill | B | Nur Standardbibliothek, kein YAML-Parser; gleiches Muster wie `--deploy-on-push` heute. Der Weg ist Pflichtangabe `--weg pr\|merge` statt eines Schalters (Entscheid Damian, plan-review 2026-12-29): fehlt er, Code 2 statt eines stillen lokalen Merges |
| Tab-Suche | A: awk wie im Skill, B: Python mit JSON-Parser | B | Beide Werkzeuge liefern JSON; die awk-Fälle wandern als Tests mit |
| Zeitpunkt des Abbaus im Checkpoint | A: nach der Bestätigung, B: nach dem Sichern, vor der Bestätigung | B (Entscheid Damian, plan-review 2026-12-29) | Nach der Bestätigung endet der Skill ausdrücklich, der Abbau fiele leicht aus. So zeigt die Bestätigung gleich das Ergebnis. **Abweichung von der Spec-Zeile „Die Bestätigung nennt den Abbau als nächsten Schritt, das Modell fährt Lauf 2 danach"**; Korrektur im Hand-off (Schritt 3.3). Ein gestoppter Checkpoint-Commit verhindert den Abbau: Nicht Umkehrbares läuft erst, wenn der Hand-off gesichert ist |
| Hinweis „aufraeumen" in den Status-Sichten | A: auf Lauf 2 umschreiben, B: unverändert lassen und begründen | B (Entscheid Damian, plan-review 2026-12-29) | A zöge drei Skills und die zentrale Regel-Datei (Seed) in dieses Feature. Begründung je Fundstelle in Schritt 2.3 |
| Linux-Nachweis | A: erster CI-Lauf im Pull Request, B: Lauf in WSL als Kriterium der Phase 1 | B (Entscheid Damian, plan-review 2026-12-29) | Ein Linux-Fehler fiele bei A erst nach der Abnahme auf (Code 40) |
| Eigene Codes | 50–53 Lauf 1, 60–64 Lauf 2 | so | Frei neben den Codes von `git-pruefung.py` (bis 48); kein Präfix `F` (L163). Gleiche Bedeutung nutzt den vorhandenen Code (30, 41, 48) |

---

## Progress

> Single Source of Truth fuer den Umsetzungsstand (Regeln: `project-rules/DERIVED_STATE_RULES.md`).
> Abhaken gemaess Flip-Bedingung §2 (kein Automated-Kriterium der Phase verletzt); SHA-Nachtrag beim
> Phasen-Ende-Commit — geflippte Zeile ohne SHA ist mid-phase gueltig (§2 Regel 4).

- [x] 1.1 Werkzeug-Belege und Liste zur Tab-Frage — `a36aee2`
- [x] 1.2 Gerüst, Ausgabevertrag, Arbeitsplatz finden — `a36aee2`
- [x] 1.3 Lauf 1 `uebernehmen` — `a36aee2`
- [x] 1.4 Lauf 2 `abbauen`, dazu `stand` — `a36aee2`
- [x] 2.1 `dtb:worker` „Abschluss" umbauen — `c915b43`
- [x] 2.2 `dtb:workflow-checkpoint` löst Lauf 2 aus — `c915b43`
- [x] 2.3 Verweise nachziehen — `c915b43`
- [x] 2.4 Kanon in `skills/CLAUDE.md` und Root-`CLAUDE.md` — `c915b43`
- [x] 3.1 Probelauf am Wegwerf-Change — `72054b1`
- [x] 3.2 Text-Probe mit frischer Session — `72054b1`
- [x] 3.3 Protokoll abschließen, Hand-off-Notiz — `72054b1`

---

## Umsetzung

Umsetzung mit `/dtb:implement abschluss-als-skript` — 3x3-Rhythmus und Phasen-Ende-Ritual
(Verifikations-Gate, SHA-Nachtrag) sind dort beschrieben (die eine Quelle).
Wiedereinstieg bei Kontextverlust: `features/abschluss-als-skript/plan.md` laden; der erste nicht
abgehakte Schritt in `## Progress` ist der naechste.
Erkenntnisse/Abweichungen gehoeren in den Session-Log (`/dtb:workflow-checkpoint`).

---

**Erstellt mit:** `/dtb:impl-plan`

## Abnahme

- Datum: 2026-12-29
- Stand: `2f811d0`
- Beleg: am Sammel-Gate bestaetigt
- Geprueft: 3 manuelle Pruefungen, davon 0 nicht ausfuehrbar
