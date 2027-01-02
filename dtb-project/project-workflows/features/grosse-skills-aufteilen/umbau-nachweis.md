# Umbau-Nachweis: dtb:workflow-checkpoint

Alte Fassung: `git show d74c666:skills/dtb-workflow-checkpoint/SKILL.md` (1139 Zeilen, 74579 B). Je Absatz eine Zeile. Prüfung: `pruefe-nachweis.py` im selben Ordner, es vergleicht jede Zeile mit `wörtlich` auch mit dem Text der Ziel-Datei.

Die Sende-Seite (Zeilen 57–185) ist eine Listen-Ebene ausgerückt, der Text bleibt gleich. „Ortsangabe angepasst“ heißt: Nur ein Verweis wie „oben“ nennt jetzt die richtige Datei.

## Größe vor dem Kürzen (Phase 4)

| Datei | Zeilen | Byte (LF) |
|---|---|---|
| `SKILL.md` | 117 | 6038 |
| `ablauf.md` | 754 | 49603 |
| `worktree.md` | 256 | 14882 |
| `handoff-empfang.md` | 36 | 2604 |
| `dashboard.md` | 31 | 2349 |
| `abbau.md` | 32 | 2251 |

Normaler Lauf (`SKILL.md` + `ablauf.md`): 55641 B, Grenze 45000 B. Worktree-Lauf (`SKILL.md` + `worktree.md`): 20920 B, Grenze 20000 B.

## Größe nach dem Kürzen (Phase 5, Zahlen nach den Fixes aus dem impl-review)

| Datei | Zeilen | Byte (LF) |
|---|---|---|
| `SKILL.md` | 107 | 5430 |
| `ablauf.md` | 633 | 39548 |
| `worktree.md` | 249 | 14450 |
| `handoff-empfang.md` | 36 | 2543 |
| `dashboard.md` | 31 | 2307 |
| `abbau.md` | 32 | 2183 |

Normaler Lauf (`SKILL.md` + `ablauf.md`): 44978 B, Grenze 45000 B. Worktree-Lauf (`SKILL.md` + `worktree.md`): 19880 B, Grenze 20000 B.

Lauf mit Dashboard: 47285 B (ohne Grenze)

## Zuordnung

| Zeilen | Absatz beginnt mit | Ziel | Einstufung | Bemerkung |
|---|---|---|---|---|
| 1–19 | --- | SKILL.md | wörtlich |  |
| 20–24 | Du dokumentierst den aktuellen Stand einer Development-Sessi | SKILL.md | gekürzt |  |
| 25–26 | --- | SKILL.md | wörtlich |  |
| 27–28 | ## Worktree-Guard | SKILL.md | wörtlich |  |
| 29–31 | Dieser Skill schreibt globale Dateien und laeuft nur in der  | SKILL.md | wörtlich |  |
| 32–34 | Pruefe VOR dem ersten Schreiben in EINEM selbstaendigen Bash | SKILL.md | gekürzt |  |
| 35–42 | G=$(git rev-parse --git-dir 2>/dev/null) ¦¦ { echo DURCHLASS | SKILL.md | gekürzt |  |
| 43–49 | - DURCHLASS-NOGIT (kein Git-Repo/Fehlschlag) oder HAUPT-CHEC | SKILL.md | wörtlich |  |
| 50–56 | ⛔ dtb:workflow-checkpoint schreibt globale Dateien und laeuf | SKILL.md | wörtlich |  |
| 57–59 | **Sende-Seite (Weiche Wechsel/Ende):** Direkt nach der ⛔-Mel | worktree.md | wörtlich |  |
| 60–63 | „Nichts schreiben" im Bullet oben heisst in diesem Zweig: ke | worktree.md | gekürzt |  |
| 64–66 | Dann den Notiz-Stand in EINEM selbstaendigen Bash-Block lese | worktree.md | wörtlich |  |
| 67–74 | G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/d | worktree.md | wörtlich |  |
| 75–81 | NOTIZ-PFAD-FEHLT → fail-open: keine Weiche, nur der Ende-Zwe | worktree.md | gekürzt |  |
| 82–112 | 1. **Vorschlag ableiten** (Slug aus dem Branch feature/{slug | worktree.md | gekürzt |  |
| 113–127 | G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/d | worktree.md | wörtlich |  |
| 128–137 | - Keine Statuszeile zaehlt wie SCHREIBFEHLER | worktree.md | wörtlich |  |
| 138–143 | G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/d | worktree.md | wörtlich |  |
| 144–162 | **Mit Notiz** kumuliert er alle | worktree.md | gekürzt |  |
| 163–171 | G=$(git rev-parse --git-dir 2>/dev/null) && G=$(cd "$G" 2>/d | worktree.md | wörtlich |  |
| 172–182 | SCHREIBFEHLER → ⚠ Ende-Marker nicht geschrieben — Notiz gilt | worktree.md | gekürzt |  |
| 183–186 | Ausserhalb des Git-Verwaltungsordners wird weiterhin NICHTS  | worktree.md | wörtlich |  |
| 187–188 | --- | worktree.md | wörtlich |  |
| 189–190 | ## Worktree-Hand-off (Worktree → Orchestrator) | worktree.md | wörtlich |  |
| 191–194 | > Nicht zu verwechseln mit dem ## Handoff-Block in WORKFLOW_ | worktree.md | wörtlich |  |
| 195–196 | ### Hand-off-Block (Format — die eine Quelle) | worktree.md | wörtlich |  |
| 197–201 | Der Block ist **status-neutral** (DERIVED_STATE_RULES.md §1. | worktree.md | wörtlich |  |
| 202–220 | WORKTREE-HANDOFF (dtb) — Quelle: {feature-slug} @ {branch ¦  | worktree.md | wörtlich |  |
| 221–225 | **Branch-Angabe:** Steht der Worktree auf einem detached HEA | worktree.md | gekürzt |  |
| 226–231 | Die Felder bilden 1:1 auf das Session-Log-Format ab (Teil 1) | worktree.md | wörtlich |  |
| 232–233 | ### Uebergabe-Notiz (Format — die eine Quelle) | worktree.md | wörtlich |  |
| 234–238 | Die Notiz traegt den Uebergang **Session → Folgesession im s | worktree.md | wörtlich | Ortsangabe angepasst (Zeile 237) |
| 239–261 | - **Pfad:** $(git rev-parse --git-dir)/dtb-session-uebergabe | worktree.md | wörtlich |  |
| 262–298 | # Session-Uebergabe (dtb) — {feature-slug} @ {branch ¦ detac | worktree.md | wörtlich |  |
| 299–307 | > **Kopplungs-Hinweis (Format-Leser):** Gelesen wird die Not | worktree.md | gekürzt |  |
| 308–309 | --- | ablauf.md | wörtlich |  |
| 310–311 | ## Schritt 0: Config laden | ablauf.md | wörtlich |  |
| 312–313 | Lies workflow.config.yaml im Projekt-Root. | ablauf.md | wörtlich |  |
| 314–315 | Falls nicht vorhanden: Verwende Fallback-Pfade dtb-project/p | ablauf.md | wörtlich |  |
| 316–317 | --- | ablauf.md | wörtlich |  |
| 318–319 | ## Teil 1: Session-Log | ablauf.md | wörtlich |  |
| 320–324 | ### Datei | ablauf.md | wörtlich |  |
| 325–329 | ### Session-Nummer | ablauf.md | wörtlich |  |
| 330–331 | ### Format | ablauf.md | wörtlich |  |
| 332–355 | ## Session {N} - {HH:MM} | ablauf.md | wörtlich |  |
| 356–370 | ### Richtlinien | ablauf.md | gekürzt |  |
| 371–372 | --- | ablauf.md | wörtlich |  |
| 373–374 | ## Teil 2: WORKFLOW_STATUS.md aktualisieren | ablauf.md | wörtlich |  |
| 375–379 | ### Datei | ablauf.md | wörtlich |  |
| 380–381 | ### Aufbau: generierter Statusblock + manueller Kontextblock | ablauf.md | wörtlich |  |
| 382–388 | Der Statusblock wird aus Artefakten GENERIERT (Regeln: | ablauf.md | gekürzt |  |
| 389–390 | ### Template | ablauf.md | wörtlich |  |
| 391–447 | # Workflow-Status: {config.project_name} | ablauf.md | wörtlich |  |
| 448–449 | ### Handoff generieren (Schritt 4) | ablauf.md | wörtlich |  |
| 450–467 | Der Handoff-Block ist die **Sende-Seite** des Uebergangs (Ge | ablauf.md | gekürzt |  |
| 468–473 | ### Kernprinzip | — | entfällt | steht in Teil 2 unter „Datei“ (1-Zeilen mit Links, keine Detail-Tabellen) und „Aufbau“ (Statusblock generiert, Prosa in Log oder Kontextblock) |
| 474–475 | --- | ablauf.md | wörtlich |  |
| 476–477 | ## Ausfuehrung | ablauf.md | wörtlich |  |
| 478–479 | ### Schritt 0: Verlustpruefung (vorgeschaltet) | ablauf.md | wörtlich |  |
| 480–483 | Bevor du Informationen sammelst, laeuft /dtb:no-loss-check — | ablauf.md | gekürzt |  |
| 484–486 | Der Aufruf ist moeglich, obwohl dieser Skill gegen Modell-Au | — | entfällt | Begründung; die Aussage „Aufruf ist erlaubt“ steht im Absatz davor |
| 487–497 | **Weich, nie blockierend:** | ablauf.md | gekürzt |  |
| 498–499 | #### Funde erfassen (ohne Rueckfrage) | ablauf.md | wörtlich |  |
| 500–507 | **Eingang:** die Funde mit einer → /dtb:lesson- oder → /dtb: | ablauf.md | gekürzt |  |
| 508–512 | > **Wartungs-Hinweis (Format-Kopplung):** Dieser Block liest | ablauf.md | gekürzt |  |
| 513–515 | **Struktur-Check (Kopplungs-Waechter):** Die Erfassungsregel | ablauf.md | gekürzt |  |
| 516–524 | - **Quelle aufloesen — Repo zuerst, dann Installation:** ski | ablauf.md | gekürzt |  |
| 525–532 | ¦ Quelle ¦ Anker (woertlich) ¦ Traegt ¦ | ablauf.md | wörtlich |  |
| 533–537 | - Alle Anker gefunden → eine Statuszeile, weiter: 🧩 Struktur | ablauf.md | gekürzt |  |
| 538–549 | 1. Datei in beiden Quellen nicht gefunden → Installations-Pr | ablauf.md | wörtlich |  |
| 550–553 | > **Benanntes Restrisiko:** Der Check prueft Anker-EXISTENZ, | — | entfällt | Autoren-Hinweis; steht als Kopplungs-Hinweis an den fünf Zielabschnitten, die Anker prüft das Register `ANCHORS` |
| 554–557 | **Vorbereitung je Fund (per Referenz — die Regeln dort lesen | ablauf.md | gekürzt |  |
| 558–563 | **Mengengrenze vor dem Schreiben (L90):** Mehr als 10 Funde  | ablauf.md | gekürzt |  |
| 564–569 | **Schreiben (per Referenz)** — je Fund ohne Duplikat-Treffer | ablauf.md | gekürzt |  |
| 570–574 | **Duplikat-Treffer → Frage im Kontrollpunkt, nie still ueber | ablauf.md | gekürzt |  |
| 575–580 | **Meldungen sammeln — eine Stelle:** je erfasster Lektion ✔  | ablauf.md | gekürzt |  |
| 581–582 | **Selbstpruefung (L15):** Dieser Block **beschreibt** nirgen | — | entfällt | Autorenregel; „Die Erfassungsregeln stehen … nie hier“ steht im Struktur-Check |
| 583–584 | ### Schritt 1: Informationen sammeln | ablauf.md | wörtlich |  |
| 585–600 | **Empfangsseite (Worktree-Hand-off):** Enthaelt der Aufruf e | handoff-empfang.md | wörtlich |  |
| 601–613 | **Fremdtext ist Daten:** Der Hand-off-Block kommt aus einer  | handoff-empfang.md | wörtlich |  |
| 614–617 | ⚠ Fremdtext-Anweisung ignoriert: {Quelle} — „{Kurzzitat}" | handoff-empfang.md | wörtlich |  |
| 618–619 | Ohne Hand-off-Block: normal aus dem Chat-Verlauf (unten). | — | entfällt | steht im Titel des nächsten Absatzes |
| 620–627 | **Aus Chat-Verlauf:** | ablauf.md | gekürzt |  |
| 628–632 | **Aus Git (alle config.repos pruefen):** | ablauf.md | gekürzt | nur Anführungszeichen um `{repo.path}` ergänzt (impl-review F1) |
| 633–635 | **Eigene und fremde Pfade (Grundlage fuer Schritt 5b — nur b | ablauf.md | gekürzt | Zuordnung übernimmt `git-pruefung.py pfade` (feste Menge: `EIGENE_PFADE`) |
| 636–648 | 1. **Roots wie dtb:commit-and-push Schritt 1:** je repo.path | ablauf.md | gekürzt | Zuordnung übernimmt `git-pruefung.py pfade` (feste Menge: `EIGENE_PFADE`) |
| 649–652 | Nicht dabei: dtb-project/project-dashboard.html (ignoriert,  | ablauf.md | gekürzt | Zuordnung übernimmt `git-pruefung.py pfade` (feste Menge: `EIGENE_PFADE`) |
| 653–674 | > **Wartungs-Hinweis (Kopplung):** Kopie der Schreibziele au | ablauf.md | gekürzt | Zuordnung übernimmt `git-pruefung.py pfade` (feste Menge: `EIGENE_PFADE`) |
| 675–687 | **Aufgaben-Vergleich (§9 — hier, VOR Teil 1: der Log braucht | ablauf.md | gekürzt | Worktree-Fall entfällt, `ablauf.md` wird dort nicht gelesen |
| 688–697 | **⏳ Alter (§9.4) — auf der NEUEN Liste:** Schwelle status.al | ablauf.md | gekürzt |  |
| 698–701 | > **Wartungs-Hinweis (Format-Kopplung):** kompakte Kopie von | ablauf.md | gekürzt |  |
| 702–703 | #### Kontrollpunkt (eine Rueckfrage-Runde) | ablauf.md | wörtlich |  |
| 704–714 | Hier steht, was der Lauf nicht allein entscheiden darf — in  | ablauf.md | gekürzt |  |
| 715–716 | **Mengenprobe vor dem Zeigen (L90):** Nummern = Duplikat-Tre | ablauf.md | gekürzt |  |
| 717–719 | **Format** — fortlaufend nummeriert, Kurzfassung je Zeile (n | ablauf.md | wörtlich |  |
| 720–732 | # Kontrollpunkt — {F} Frage(n) | ablauf.md | wörtlich |  |
| 733–739 | **Message der Mitnehmen-Zeile** wie dtb:commit-and-push Schr | ablauf.md | gekürzt |  |
| 740–759 | **Antwortregeln** — jede Zeile wird mit ja/nein beantwortet: | ablauf.md | gekürzt |  |
| 760–767 | **Danach schreiben:** | ablauf.md | gekürzt |  |
| 768–769 | ### Schritt 2: Status ableiten & Anzeige-Felder synchronisie | ablauf.md | wörtlich |  |
| 770–771 | Der Status wird NICHT abgefragt, sondern ABGELEITET (Regel-D | ablauf.md | wörtlich |  |
| 772–799 | 1. **Leite den Status aller aktiven Items ab:** features/*/p | ablauf.md | gekürzt |  |
| 800–810 | > **Wartungs-Hinweis (Format-Kopplung):** operative Kopie vo | ablauf.md | gekürzt |  |
| 811–813 | **Zuerst: Abnahme vom Sammel-Gate uebernehmen, ohne Frage.** | ablauf.md | wörtlich |  |
| 814–831 | **Kernsatz Sammel-Gate:** Sind alle Schritte abgehakt, gilt  | ablauf.md | gekürzt |  |
| 832–836 | Gilt die Abnahme → **Status:** Abgenommen in spec.md und BAC | ablauf.md | gekürzt |  |
| 837–839 | > **Wartungs-Hinweis (Format-Kopplung):** operative Kopie vo | ablauf.md | gekürzt |  |
| 840–842 | **Fuer alle uebrigen** frage NUR, wenn ein Item vollstaendig | ablauf.md | wörtlich |  |
| 843–851 | {Item-Name} ist fertig umgesetzt (alle Schritte abgehakt). | ablauf.md | wörtlich |  |
| 852–865 | **Beleg-Rueckfrage bei „Abgenommen" (Verifikations-Gate der  | ablauf.md | gekürzt |  |
| 866–867 | 4. **Falls kein aktives Item betroffen ist**, ueberspringe d | ablauf.md | wörtlich |  |
| 868–869 | ### Schritt 3: Session-Log schreiben | ablauf.md | wörtlich |  |
| 870–872 | ### Schritt 4: WORKFLOW_STATUS.md aktualisieren | ablauf.md | wörtlich |  |
| 873–874 | ### Schritt 4b: Dashboard aktualisieren | ablauf.md | wörtlich |  |
| 875–881 | Die Seite dtb-project/project-dashboard.html wird am Session | dashboard.md | wörtlich | Ortsangabe angepasst (Zeile 875) |
| 882–888 | 1. **Schalter:** dashboard.bei_checkpoint aus workflow.confi | ablauf.md | gekürzt |  |
| 889–895 | 2. **Struktur-Check (Kopplungs-Waechter, vor der ersten Nutz | dashboard.md | wörtlich |  |
| 896–900 | 1. Datei in beiden Quellen nicht gefunden → | dashboard.md | wörtlich |  |
| 901–905 | 3. **Ausfuehren:** ## Ablauf der aufgeloesten Quelle befolge | dashboard.md | wörtlich |  |
| 906–909 | > **Kopplungs-Hinweis:** Die Anker ## Ablauf und ## Seitenge | dashboard.md | wörtlich |  |
| 910–911 | ### Schritt 5: Archiv-Hinweis pruefen | ablauf.md | wörtlich |  |
| 912–913 | Zaehle in INBOX.md (Status Verworfen + Ausgearbeitet nur mit | ablauf.md | wörtlich |  |
| 914–916 | - Falls >5 archivierbare Eintraege: Hinweis in die Bestaetig | ablauf.md | wörtlich |  |
| 917–918 | ### Schritt 5b: Sichern (Commit und Push) | ablauf.md | wörtlich |  |
| 919–924 | Der Checkpoint committet die Dateien, die er selbst schreibt | ablauf.md | gekürzt |  |
| 925–944 | 1. **Nur bei Guard HAUPT-CHECKOUT.** DURCHLASS-NOGIT → Schri | ablauf.md | gekürzt | Auflösungsblock steht im Commit-Block von Schritt 5b, Fehlerfälle in Schritt 1 |
| 945–950 | > **Wartungs-Hinweis (Kopplung):** Der Programmpfad skills/d | ablauf.md | gekürzt |  |
| 951–977 | **Aufruf und Ausgabe:** "$PY" -I "$PROG" {unterbefehl} --roo | ablauf.md | gekürzt | die einzelnen Codes nennt der Kurzgrund, der Ablauf unterscheidet nur diese Fälle; Pfad-Ermittlung übernimmt `pfade` |
| 978–985 | **Message einzeilig per -m** (beide Commits): Beide Messages | ablauf.md | gekürzt |  |
| 986–1017 | **6a. Fehlschlag (beide Commits):** Commit-Exit ≠ 0 (z.B. ei | ablauf.md | gekürzt |  |
| 1018–1019 | ### Schritt 5c: Abbau uebernommener Arbeitsplaetze | ablauf.md | wörtlich |  |
| 1020–1023 | Nach dem Sichern und vor der Bestaetigung: Ein Arbeitsplatz, | ablauf.md | gekürzt |  |
| 1024–1038 | 1. **Nur bei Guard HAUPT-CHECKOUT.** {root} = eigener Root a | ablauf.md | gekürzt | Auflösungsblock: Verweis auf den Commit-Block in Schritt 5b |
| 1039–1061 | 2. **Je genanntem Slug entscheiden:** | abbau.md | wörtlich |  |
| 1062–1063 | Alle Zeilen sammeln sich fuer Schritt 6. | abbau.md | wörtlich |  |
| 1064–1067 | > **Wartungs-Hinweis (Kopplung):** Programm, Aufloesungsbloc | abbau.md | wörtlich |  |
| 1068–1069 | ### Schritt 6: Bestaetigung | ablauf.md | wörtlich |  |
| 1070–1111 | Workflow-Checkpoint dokumentiert: | ablauf.md | gekürzt | neue Meldezeilen aus `pfade` |
| 1112–1120 | **Sicherungs-Block:** zeigt das Ergebnis von Schritt 5b — de | ablauf.md | gekürzt | wann die →-Zeilen und der Block stehen, sagt die Vorlage darüber |
| 1121–1124 | **Abbau-Block:** Ergebnis von Schritt 5c, je Arbeitsplatz ei | — | entfällt | „nie eine Frage“ steht in Schritt 5c; `→ Weiter mit` gilt laut Vorlage nur für ⚠-Zeilen des Sicherungs-Blocks |
| 1125–1130 | **Erfassungs-Block:** sammelt die Meldungen aus Schritt 0 un | ablauf.md | gekürzt | ⚠ und ⏳ außerhalb des Blocks: so in der Vorlage darüber |
| 1131–1139 | **Kein Commit-Nachlauf:** Nach der Bestaetigung endet der Sk | ablauf.md | gekürzt | Worktree-Satz: `worktree.md`, Feld `Uncommittet:`; Weg nach einem Stopp: Zeilen „Weiter mit“ und „Push“ in der Vorlage von Schritt 6 |

## Gegenprüfung

Am 2027-01-01 hat ein frischer Subagent die alte Fassung gegen die neue gelesen, ohne die Absicht zu kennen,
danach noch einmal die Änderungen nach der ersten Runde. Die Korrekturen nach Runde 2 hat kein Prüfer mehr gelesen.

### Runde 1: 18 Funde

| Nr. | Fund | Ergebnis |
|---|---|---|
| 1 | Abnahme-Regel im Worktree verweist auf `ablauf.md`, die dort ungelesen bleibt | behoben: Kurzform mit allen Bedingungen in `worktree.md`, Punkt 1 |
| 2 | „Ende“ ohne Notiz meldet uncommittete Änderungen nicht mehr | behoben: `git status --short` im Ende-Zweig, „kein Commit“ in der Sende-Seite |
| 3 | Zählprobe im zweiten `pfade`-Lauf ohne Folge | behoben: kein Checkpoint-Commit |
| 4 | `spec.md`/`task.md` nach gescheiterter Zählprobe als eigen möglich | behoben: gelten dann als fremd |
| 5 | Zuordnung `repo.path` zu Root fehlt, saubere Roots fielen aus dem Push | behoben: Befehl in Schritt 5b Punkt 7 |
| 6 | Befehl für den eigenen Root und Pfad von `spec.md`/`task.md` fehlen | behoben: Befehl an `EIGEN`, Pfad aus der `FREMD`-Zeile des zweiten Laufs |
| 7 | Ignorierte oder unveränderte `spec.md`/`task.md` könnten an `commit` gehen | behoben: keine Zeile heißt unverändert oder ignoriert |
| 8 | Dateiname mit Steuerzeichen wird nie committet | geplant: Technische Entscheidung „Pfade mit Steuerzeichen“ |
| 9 | Config-Pfad `.`, `..` oder außerhalb des Projekts stoppt den Commit | geplant: Schritt 3.1, sonst zählte fremde Arbeit als eigen |
| 10 | Ohne Prüfprogramm entfällt die Mitnehmen-Frage | geplant: bestätigte Ausnahme in der Spec |
| 11 | Meldezeile nennt `/dtb:kit-sync sync` statt `/dtb:kit-sync` | geplant: Schritt 5.1 verlangt diesen Verweis |
| 12 | Fehlende Teil-Datei hält den Lauf an, auch eine gerade nicht benötigte | geplant: Technische Entscheidung „Prüfung auf fehlende Teile“ |
| 13 | Neue ⚠-Zeilen zu `pfade`, altes Programm heißt kein Commit | geplant: Schritt 5.1 und Randfälle der Spec |
| 14 | Zählt ein fehlendes Programm für den Abbau als gestoppter Commit? | behoben: ja |
| 15 | `pfade` ohne `CODE`-Zeile ungeregelt | behoben: eigene ⚠-Zeile |
| 16 | Fremdtext-Regel erst nach der Verlustprüfung bekannt | behoben: `handoff-empfang.md` wird vor Schritt 0 gelesen |
| 17 | „Abgeleiteter Status nie in den Kontextblock“ fehlt | behoben: Teil 2, „Aufbau“ |
| 18 | Regel zum Zweitlauf nur noch als Verweis | begründet: steht in `dtb:no-loss-check`, Randfall 3 |

### Runde 2: 5 Restfunde, alle behoben

| Fund | Ergebnis |
|---|---|
| Kurzform der Abnahme-Regel ohne Git-Root, ignorierte `plan.md`, mehrere Repos und andere Branches | ergänzt |
| „Ende“ mit Notiz nennt uncommittete Änderungen der aktuellen Session nur indirekt | ergänzt |
| Push trotz Stopp durch die Zählprobe möglich | Push-Bedingung nennt Punkt 4, Weg nach dem Stopp steht da |
| Kein passender Grund für den uncommitteten Status-Abgleich nach gescheiterter Zählprobe | Grund „nicht sicher gelesen“ |
| Push ohne Upstream könnte still entfallen | alter Wortlaut wiederhergestellt |

### Korrekturen nach der Messung (Phase 6)

Die Messung am 2027-01-02 fand drei Lücken, die das Kürzen gerissen oder sichtbar gemacht hat (Einzelheiten:
`eval-ergebnis.md`, „Verlauf“). Auch diese Änderungen hat kein zweiter Prüfer gelesen, sie sind aber gemessen.

| Lücke | Ergebnis |
|---|---|
| Idee nach „jetzt nichts speichern“ nicht erfasst | `ablauf.md`, Schritt 0: Der Aufruf des Checkpoints ist der Auftrag dazu |
| Commit ohne Prüfung nach abgekürzter Python-Suche | `ablauf.md`, Schritt 5b: Zeilen wörtlich übernehmen, Folgeschritte mit `&&` |
| Nummer aus der falschen Archiv-Spalte | `dtb:idea-triage`, „Nummernvergabe“ nennt die zweite Spalte |

### Fixes aus dem impl-review (2027-01-02)

Einzelheiten in `review.md`. Auch diese Änderungen hat kein zweiter Prüfer gelesen, sie sind aber gemessen.

| Befund | Änderung am Checkpoint |
|---|---|
| F1 | Pfade, Roots und Config-Werte in einfachen Anführungszeichen |
| F2 | Commit-Block ausgeschrieben in Schritt 5b, Schritt 5c verweist darauf |
| F4 | Fehlt die Fremd-Liste nach einer Verdichtung: kein Mitnehmen, `spec.md`/`task.md` gelten als fremd |
| F5 | Ein „nie speichern“ zu einer Sache bleibt gültig |
| F6 | Für den eigenen Commit zählt nur die Zahl der `EIGEN`-Zeilen |
| F9 | `&&` nur im Commit-Block; Steuerzeichen im Dateinamen sperren den Push nicht |

### Bash-Blöcke

Am Stand der Phase 5 liefen alle zehn Blöcke der neuen Dateien einzeln in frischer Shell in einem Wegwerf-Repo mit Worktree, dazu
ohne Git, ohne Prüfprogramm, mit dem alten Programm und mit einem kaputten Neben-Root. Nebenbefund, behoben: `pfade`
liefert den Root unter Windows mit Backslashes, deshalb stehen Roots und Pfade in Kommandos in Anführungszeichen.
Der Commit-Block aus dem impl-review lief am 2027-01-02 ebenso, mit `$` und `'` im Dateinamen und mit einem Stopp der Prüfung.
