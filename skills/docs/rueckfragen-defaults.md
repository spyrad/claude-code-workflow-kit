## Rueckfragen-Defaults (Veto-Form)

Eine Rueckfrage, deren Antwort faktisch immer gleich ausfaellt, kostet Aufmerksamkeit ohne
Qualitaet. Diese Konvention legt fest, **welche** Rueckfragen der Voll-Schiene durch einen
sichtbaren Vorschlag oder einen stillen Default ersetzt sind und **in welcher Form**. Quelle der
Entscheidung: `dtb-project/project-workflows/archive/rueckfragen-erhebung/erhebung.md` →
„Festlegung 2026-09-22 (verbindlich)"; Umsetzung: Change `rueckfragen-defaults`.

**Abgrenzungskriterium (ein Satz):** Eine Rueckfrage ist delegierbar, wenn ihre Antwort keine
Festlegung traegt, deren Ruecknahme mehr kostet als einen einzelnen, lokal umkehrbaren
Schreibvorgang (`git mv`, eine Tabellenzeile, ein Feldwert, ein Staging-Set) — sobald die Antwort
Scope, Verhalten oder verteilten Code festlegt oder ein Abnahme-Urteil ersetzt, bleibt sie beim
Menschen. Massstab sind die **Ruecknahmekosten der Folge**, nicht die Haeufigkeit der Abweichung.

### Die vier Formen

| Form | Wann | Laufzeit-Wortlaut (Anker) |
|------|------|---------------------------|
| **Textzeile** (Einzel-Vorschlag) | Vorschlag ohne Commit-Folge | Vorschlag zeigen, darunter `→ weiter = uebernehmen · oder {Alternative} nennen`; „weiter" (oder leere Zustimmung) uebernimmt, Freitext korrigiert |
| **Knopf** (Einzel-Vorschlag) | Vorschlag mit Commit-Folge | blockierende Auswahl (`AskUserQuestion`); **erste Option = Vorschlag**, markiert `(Vorschlag)`; weitere Optionen = die bisherigen Alternativen |
| **Sammelliste** | viele gleichartige Entscheidungen mit Default | alle Eintraege nummeriert und vorbelegt, je Zeile Gegenstand + geplante Wirkung; Knopf `alle uebernehmen` / `Nummern streichen` / `einzeln durchgehen` |
| **Stille Anzeige** | Default ohne Informationsgewinn einer Frage | keine Frage; genau eine Zeile im Abschluss, beginnend mit `→ ` (bzw. `⚠ ` bei Ausfall, `💡 ` bei Vormerkung). Darf auch im Block eines Knopfs oder in der Phasen-Anzeige von `implement` stehen (Z9, Z10) — dann so viele Zeilen, wie der Inhalt braucht |

**Bedienregel:** Knopf bei allem, was zu einem Commit fuehrt — hoechstens einer je Commit; ein Knopf
darf mehrere Commits ausloesen, wenn er jeden vollstaendig zeigt (Umfang und Message). Einzige Ausnahme:
Weicht der fertige Commit vom Gezeigten ab, kommt derselbe Knopf noch einmal (D). Ohne Knopf laufen
nur die beiden Commits aus der Form-Auflage unten. Textzeile bei Kleinem ohne Commit-Folge. Ausnahme: die Frage „mitnehmen?" im Kontrollpunkt von `workflow-checkpoint` bleibt
eine nummerierte ja/nein-Zeile der einen Rueckfrage-Runde, kein Knopf — die Commit-Message steht
sichtbar in der Frage, `ja, Message: …` korrigiert sie (Zeile I).
**Form-Auflage:** jeder Vorschlag ist sichtbar und hat ein eindeutiges „weiter";
ein stiller Default ohne Anzeige ist nie zulaessig, und keiner loest einen Commit aus — genau zwei erklaerte Ausnahmen: (1) der Checkpoint-Commit der eigenen Pfade (`workflow-checkpoint` Schritt 5b: feste Message, auf die eigenen Pfade beschraenkt, Ergebnis als `✔ Commit`-Zeile in der Bestaetigung; Zeile I); (2) der Phasen-Commit von `implement` bei gruenen Automated-Kriterien ohne Halt-Fall (nur lokal, Pruefprogramm davor, Pfadangabe, jede Datei beim Namen in der Phasen-Anzeige; freigegeben durch den Aufruf, abgenommen am Sammel-Gate; Zeile D).
Ein stiller Default darf aber den **Inhalt** eines Commits festlegen, wenn der Knopf, der ihn ausloest,
ihn vollstaendig zeigt: Im Halt-Gate und am Sammel-Gate von `implement` stehen Dateien und Message
(Z9, Z10), den Commit loest dort das Ja des Menschen aus (D), nicht der Default.
(Lehre 2026-07-30: eine Freitext-Bestaetigung ohne Default wurde uebersehen, der Lauf versandete
still. Die Ausnahmen halten das ein: nichts daran ist ein Vorschlag, den man uebersehen koennte —
Umfang und Message sind fest, das Ergebnis steht sichtbar in der Bestaetigung bzw. Phasen-Anzeige.)

### Feste Zeilen (woertlich in jede Anwender-Stelle)

- Backlog eingetragen: `→ in BACKLOG.md eingetragen (Status: {Status})`
- Backlog ausgelassen: `→ kein BACKLOG-Eintrag (Testordner)`
- Backlog nicht schreibbar: `⚠ BACKLOG.md fehlt oder ist unlesbar — kein Eintrag, weiter`
- Lektion vorgemerkt: `💡 Lektion-Kandidat vorgemerkt: „{knappe Regel}" → wird beim Checkpoint erfasst`
- **Testordner** = Slug beginnt mit `zz-test-` oder `abnahmeprobe-`

Im verlinkten Worktree gilt weiterhin der Teil-/Voll-Guard des Skills (zentrale Dateien werden
nicht beschrieben, der Backlog-Eintrag geht in den Hand-off) — diese Konvention aendert keinen Guard.

### Verbindliche Zuordnung (v1)

Z = Zeile der Festlegung 2026-09-22; A–E = Zusaetze der Discovery 2026-09-30; F = Zusatz
`triage-vorsortierung` 2026-10-16; G = Zusatz `pane-session-neustart` 2026-10-21; H = Zusatz
`lektionen-kuratieren` 2026-10-28; I = Zusatz `checkpoint-schneller` 2026-11-02 (erweitert `checkpoint-ohne-rueckfragen` 2026-11-03, `checkpoint-auto-commit` 2026-12-09); J = Zusatz `implement-ohne-feature-start` 2026-11-10; K = Zusatz `spec-freigabe` 2026-12-27
(neu gefasst `discovery-buendeln` 2027-01-01, zusammen mit den Zeilen 1 und 14).
Zeile 13 erweitert durch `impl-review-weniger-rueckfragen` 2026-12-28, Zeile 7 durch
`plan-review-buendeln` 2026-12-29.

Wer hier eine Zeile aendert, zieht `Heute` der F-Zeilen mit demselben Schluessel mit ([frage-stellen.md](frage-stellen.md):
„Drei Klassen je Frage-Stelle").

| Z | Skill · Stelle | Frueher | Jetzt (Form) |
|---|----------------|---------|--------------|
| 1 | `feature-discover` Schritt 5 · `feature-fast` Schritt 1 Punkt 3 — Slug | discover: Optionsliste, 2026-10-01 bis 2027-01-01 **Textzeile** · fast: still abgeleitet | beide: **keine eigene Frage** — Veto ueber die Kopfzeile `Ordner: …` (discover: Entwurf in Schritt 8, fast: Sammelvorlage in Schritt 4); Kollision bleibt echte Rueckfrage (§4) |
| 2 | `task` Schritt 5 — Backlog | Ja/Nein | **Stille Anzeige**, Testordner-Ausnahme |
| 3 | `feature-plan` Schritt 10 · `feature-fast` Schritt 5.7 — Backlog | Ja/Nein | **Stille Anzeige**, Testordner-Ausnahme |
| 7 | `plan-review` Schritt 5 — „Anpassungen? (Ja/Nein)" und Finding-Runde | Ja/Nein, danach eine Frage je Empfehlung | bei REVISE/RETHINK **Stille Anzeige** + direkt in die Finding-Runde; bei SOUND unveraendert, nach „Ja" dieselbe Runde. Runde: zuerst einzeln als **Knopf** `Wie vorgeschlagen` / `Ablehnen` / `Später` nur, was ein FAIL behebt, den Umfang aendert oder keinen klaren Vorschlag hat (dann ohne Marke „(Vorschlag)"), dazu die Sonderfaelle in F65; danach alles uebrige als **Block**, erst der Teil Entscheidungen (strittig, haengt an einer Rollen-Frage, beruehrt einen Satz der Spec, nur der Wortlaut der Empfehlung aendert den Umfang, laesst einen WARN offen, Nachtrag der Gegenprobe), dann der Teil Handwerk: **Knopf** `Alle wie vorgeschlagen` / `Einzeln durchgehen` / `Später`, Abweichung je Nummer als Text. Je Empfehlung eine Zeile mit dem Vorschlag im Fragetext (Grund wie bei K), jeder Fragetext hoechstens 1.800 Zeichen (wie Z13), sonst auf weitere Fragen verteilt; Ziel hoechstens ein Drittel so viele Fragen wie Empfehlungen. Empfehlungen nur vom Zweit-Pruefer als eigene Gruppe am Ende des Blocks, vorbelegt auf „nicht übernehmen", nie ohne Zutun uebernommen |
| 9 | `implement` Ritual Punkt 3 — Staging bei fremden Pfaden | 1/2/3, 2026-10-01 bis 2026-12-27 eigener Knopf | **Stille Anzeige** in der Phasen-Anzeige, im Halt-Fall im Halt-Gate (D): Datei-Set aus Touched-Set, `plan.md` und eigenem Change-Ordner, vollstaendig gelistet; Fremdes als `↷ nicht gestagt (…)`, nie mitcommittet (Commit per Pfadangabe); steht ein fremder Pfad in den `Dateien:`-Zeilen der Phase → Halt-Gate |
| 10 | `implement` Ritual Punkt 6 — Commit-Message | Freitext-Korrektur, 2026-10-01 bis 2026-12-27 eigener Knopf | **Stille Anzeige** in der Phasen-Anzeige (Subject), im Halt-Gate (D) vollstaendig, Aenderung dort ueber `Korrekturen` |
| 11 | `implement` Ritual Punkt 11 — Naechste Phase | 1/2/3 | **Stille Anzeige** „weiter mit Phase N+1"; Schwelle 2 Phasen je Session oder Kontext verdichtet → Wiedereinstiegs-Kommando; Kriterium `**Vor Phase {M}:**` im Plan → **Knopf** vor Phase M |
| 13 | `impl-review` Schritt 9 — Triage | eine Frage je Finding | startet ohne Dreiwahl direkt nach dem Report. Schwere Findings (`S:Hoch` oder FAIL-Achse) mit einer Fix-Option als **Block**: **Knopf** `Alle wie vorgeschlagen` / `Einzeln durchgehen` / `Später`, hoechstens 6 je Frage, Problem und Fix je Finding im Fragetext (Grund wie bei K), jeder Fragetext hoechstens 1.800 Zeichen (der Dialog lehnt ab etwa 2.000 ab), sonst auf weitere Fragen verteilt; einzeln mit Vorschau nur zwei Fix-Optionen, schwere Findings nur vom Zweit-Pruefer, seit dem Review geaenderter Code, frueher nicht anwendbare Fixes und ein einzelnes schweres Finding; Rest als **Sammelliste** im Fragetext, zusaetzlich `Später`, fremde Zweit-Pruefer-Findings darin als eigene Gruppe, vorbelegt auf Skip, nie ohne Frage uebernommen; Achsen-Verdikte stehen im Snapshot (Resume), das Fortsetzen fragt nicht |
| 14 | `feature-discover` Schritt 2 · `impl-plan` 2b — Scan-Liste | „Stimmt das so?", in der Discovery bis 2027-01-01 **Textzeile** | `impl-plan`: **Textzeile** · `feature-discover`: **keine eigene Frage** — die Liste steht in `discovery.md` (K) |
| 15 | `feature-start` Abschluss (Feature) | „Bereit? Starte …" | seit 2026-11-10 entfallen — Feature-Weg fuehrt direkt in `implement` (feature-start nur noch Bug/Aufgabe, siehe E) |
| 16 | `impl-plan` · `debug-plan` · `impl-review` (nur wenn `dtb:lesson` abbricht: Worktree oder falscher Branch) — Lektion-Kandidat | ja/nein | **Stille Anzeige** (Vormerk-Zeile), siehe C |
| A | `bug-report` Schritt 5 — Backlog | Ja/Nein | **Stille Anzeige**, Testordner-Ausnahme |
| B | Slug-Default (zu Z1) | kit-spezifisch | „Liefert das Feature etwas mit festem Namen (Skill, Datei, Befehl), uebernimmt der Slug diesen Namen"; in `feature-discover` geht der Branch `feature/{slug}` im verlinkten Worktree vor (Anker der Uebernahme) — inline, NICHT in `DERIVED_STATE_RULES.md` (Klasse-B-Seed) |
| C | Lektion-Kandidat (zu Z16) | Rueckfrage | Ablage unter `## Lektion-Kandidaten` in `plan.md`/`bug.md` (status-neutral, ueberlebt Kompression/Worktree) + Vormerk-Zeile im Chat; `no-loss-check` liest beide Quellen als sichere Kandidaten, `workflow-checkpoint` erfasst; Spiegel in `lesson` („Zwei Eingangskanaele"). Dritter Schreiber der Sektion ist `impl-review` Schritt 9 („Vormerken"), mit eigener Meldezeile `→ F{n}: Lektion vorgemerkt, …` statt der Vormerk-Zeile |
| D | `implement` Ritual Punkt 2 — Halt-Gate · Schritt 6 — Sammel-Gate | Freitext „passt", 2026-10-01 bis 2026-12-28 **Knopf** je Phase | **Durchlauf ohne Knopf**, solange die Automated-Kriterien gruen sind und kein Halt-Fall zutrifft · **Halt-Gate** nur in den Halt-Faellen der Tabelle in Punkt 2: **Knopf** `passt — Phasen-Commit` / `passt — Commit, dann Stopp` / `Korrekturen` / `Abbrechen`, zeigt Dateien, Message und Pruefergebnis; bei einem Treffer der Pruefung nur `Korrekturen` / `Abbrechen`; weicht der Commit vom Geprueften ab (z.B. umformatierender Hook), erste Option `passt — so uebernehmen` · **Sammel-Gate** einmal je Feature nach `impl-review`: **Knopf** `passt` / `Korrekturen` / `Spaeter`, zeigt alle manuellen Pruefungen aller Phasen und die Abschluss-Commits · beide Gates: nummerierte Pruefungen, ⚠-Zeilen und Commits mit Dateizahl stehen **im Fragetext** (Grund wie bei K), nur Dateilisten, Message-Body und Eintrag im Chat davor; die Entscheidung bleibt beim Menschen, nur ihr Zeitpunkt ist gebuendelt |
| E | `feature-start` Abschluss (Bug, Aufgabe) | „Bereit? Sage Los" | **Stille Anzeige** `→ Weiter mit: …` (passender Einstieg) |
| F | `idea-triage` Schritt 5 — Vorschlaege der Vorsortierung | eine Frage je Befund | **Sammelliste** (`Alle uebernehmen` / `Nummern streichen` / `Einzeln durchgehen`); Einzelfaelle (`Unklar`, Verwerfen unter `hoch` oder ohne pruefbaren Ort, Dublette eines Funds oder Nachtrag an einen Fund im selben Lauf, ohne Vorschlag) einzeln in Schritt 6; gestrichen = einzeln, nie verworfen |
| G | `workflow-checkpoint` Sende-Seite (verlinkter Worktree) — Weiche Wechsel/Ende · `workflow-resume` Schritt 2a — Orchestrator-Adresse | — (neu) | **Textzeile**, Vorschlag abgeleitet (Checkliste des Changes vollstaendig, keine Zeile `^Decision: PENDING` in `review.md` und, mit `plan.md`, Abnahme am Sammel-Gate gueltig → Ende, sonst Wechsel; Fehlwahl kostet nur einen erneuten Checkpoint) — benannte Abweichung von der Textzeilen-Form: Antwort nur `„Wechsel"`/`„Ende"`, KEIN `weiter = uebernehmen` (Abnahme 2026-10-22: „weiter" wurde als „Arbeit geht weiter" gelesen und landete in „Ende"); fehlende bzw. nicht erreichbare Adresse → **Textzeile** `weiter = ohne (Block manuell tragen)` |
| H | `lesson-curate` Schritt 4/5 — Ausmusterungs-Vorschlaege der Voranalyse | — (neu) | **Sammelliste** wie F (`Alle uebernehmen` / `Nummern streichen` / `Einzeln durchgehen`), nur Sicherheit `hoch` mit pruefbarem Ort; Einzelfaelle (`mittel`, ohne Ort, Ketten/Kreise bei `doppelt`) einzeln mit Knopf `Ausmustern` / `Behalten` (bei `doppelt` zusaetzlich `Die andere ausmustern`); gestrichen = einzeln, nie ausgemustert; unklare Antwort → behalten |
| I | `workflow-checkpoint` Schritt 5b/6 — Commit nach dem Checkpoint · Schritt 0 — Verlustfunde · Schritt 1 „⏳ Alter" und `#### Kontrollpunkt (eine Rueckfrage-Runde)` | Commit: vom Modell ungefragt angeboten (in keinem Skill verlangt), 2026-11-03 bis 2026-12-09 **Stille Anzeige** `→ Weiter mit: /dtb:commit-and-push` · drei Runden nacheinander (Verlust-Sammelvorlage, Zuordnungsfragen, ⏳-Vorlage), 2026-11-02 gebuendelt zu einem Kontrollpunkt mit drei Teilen | Commit: **Auto-Commit der eigenen Pfade** im Haupt-Checkout (Schritt 5b, feste Message `docs(session): …`, pfadbeschraenkt, Pruefprogramm `git-pruefung.py` davor; Ergebnis `✔ Commit …` in der Bestaetigung), ausdruecklich keine Commit-Rueckfrage; fremde Aenderungen nur ueber die Mitnehmen-Frage im Kontrollpunkt (eigener zweiter Commit); Push nur per Opt-in `auto_push: true` am Repo-Eintrag (`pull_request: true` schlaegt es: kein Push; ebenso keiner, solange nicht abgenommene Phasen-Commits dabei sind); ohne Programm, nach einem Stopp oder ohne Push-Opt-in **Stille Anzeige** `→ Weiter mit: /dtb:commit-and-push` bzw. `→ Push: /dtb:commit-and-push` · Verlustfunde: Schritt 0 erfasst ohne Rueckfrage, sichtbar im Erfassungs-Block der Bestaetigung (je Lektion der gekuerzte Regelsatz, Korrekturweg `/dtb:lesson-curate`); mehr als 10 Funde → nichts erfassen, Befehle bleiben im Report · ⏳: **Stille Anzeige** (eine Zeile in der Bestaetigung), keine Frage, kein `· behalten`-Stempel · Kontrollpunkt: EINE Nachricht nur noch fuer moegliche Duplikate (unscharfer Vergleich, Kopplungsregel „Meldeform folgt Vergleichsschaerfe"), unsichere Aufgaben-Zuordnung bzw. Abgang ohne Beleg und je Root mit fremden Aenderungen die Frage „mitnehmen?" (Message in der Frage; `ja` / `ja, Message: …` / `nein`), fortlaufend nummeriert, je Nummer ja/nein; ohne solche Frage keine Runde; ohne Angabe genau eine Fallback-Rueckfrage (sonst stille Dublette); Abnahme-Frage und fehlende Hand-off-Pflichtfelder bleiben eigene Fragen (Messung 2026-11-02: Warten = 39 % der Checkpoint-Zeit, Commit-Frage allein 35 % der Wartezeit; Bestaetigungen ohne Informationsgewinn entfernt 2026-11-03, `checkpoint-ohne-rueckfragen`) |
| J | `implement` Schritt 1 — Auswahl ohne Argument, genau ein Kandidat | — (neu) | **Textzeile** `→ {Feature-Name} ({slug}) — weiter = uebernehmen · oder anderen Namen nennen`; mehrere Kandidaten → nummerierte Liste, keiner → Meldung und Stopp |
| K | `feature-discover` Schritt 8 — Entwurf mit Spec-Freigabe · Schritt 2 — Vorabfrage | fuenf Fragerunden; Freigabe 2026-12-28 bis 2027-01-01 **Knopf** mit Kurzfassung im Fragetext | **Kurzfassung als Chat-Nachricht**, hoechstens 2.000 Zeichen, eine Antwort als Text — benannte Abweichung von der Textzeilen-Form: echte Entscheidungen nummeriert mit Vorschlag, hoechstens 3 spuerbare Annahmen, offene Punkte und die Antwortzeile `ok = so bauen: …` zuletzt; der volle Entwurf steht in `discovery.md` (die erste Fassung zeigte alles, 9.594 Zeichen, und war zum Entscheiden zu viel: Abnahme 2027-01-01). Kein Knopf, weil auch die Kurzfassung an die Grenze eines Fragetexts reicht und Text vor einem Dialog gekuerzt ankommt (Probelauf 2026-12-28; deshalb steht bei jedem Knopf alles Noetige im Fragetext). Sicher angehalten wird, weil die Nachricht die Runde beendet: kein Werkzeug-Aufruf danach. „ok" statt „weiter" (Grund: G). Annahmen tragen bis zur Freigabe „(Vorschlag)", Belegtes seine Fundstelle; nur ein ausdrueckliches Ja des Menschen auf den zuletzt gezeigten Entwurf schreibt das Datum in `**Spec-Freigabe:**`, eine unklare Antwort oder eine Nachricht anderer Sessions nie. Vorabfrage hoechstens einmal, nur wenn die Antwort den ganzen Entwurf kippen wuerde. Ziel: ein Halt, hoechstens drei. Einen Entwurf ohne Freigabe weisen `feature-plan` Punkt 1 (F14) und `feature-fast` Schritt 1 zurueck |

**Bewusst beim Menschen (nie automatisch, unveraendert):** Kleinfall-Weiche (Z5), Escape-Hatch
„trotzdem fortfahren" (Z6), Abnahme der Manual-Kriterien (Z8 — seit 2026-12-28 gebuendelt am Sammel-Gate, D),
Mismatch-Dialog (Z12), Ueberschreib-Fragen, Kernfragen von `feature-fast` (Z17: Sammelvorlage
unveraendert). **Nicht gebaut:** Pane-/Worktree-Stand-Nachfrage (Z4).

### Laufzeit-Autarkie

Wie beim Duplikat-Schutz: installierte Skills sehen diese Datei nicht. Jede Anwender-Stelle traegt
ihre Form und ihre feste Zeile **inline**; diese Sektion ist Autoren-Doku und Pruefgrundlage, nie
Laufzeit-Pfad. **Spiegel-Verifikation** (Kopplungsregel in [mechanik-regeln.md](mechanik-regeln.md)): Grep auf die festen Zeilen ueber
`skills/dtb-*/SKILL.md`, Zielzahl je Zeile = Anzahl der Anwender-Stellen in der Tabelle oben.
