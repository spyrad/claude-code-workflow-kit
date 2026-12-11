# Probe: git-pruefung.py

**Lauf:** 2026-12-11 · Windows 10 · Python 3.11.6 · git version 2.47.0.windows.2
**Aufruf:** `python -I dtb-project/project-workflows/features/checkpoint-auto-commit/probe_git_pruefung.py` (schreibt diese Datei neu)

**Belegzeile:** Belegte Codes: 0, 2, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25, 26, 30 — alle ok

## Faelle

| Fall | erwartet | ist | Kopfzeile | Ergebnis |
|---|---|---|---|---|
| commit-check sauber | 0 | 0 | `CODE 0 ok (1 Pfade geprueft)` | ok |
| Aufruf ohne Unterbefehl | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| commit-check ohne --root | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| Root ist kein Git-Repo | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| Red-Flag Dateiname .env | 10 | 10 | `CODE 10 Red-Flag` | ok |
| Red-Flag Datei > 1 MB | 10 | 10 | `CODE 10 Red-Flag` | ok |
| Red-Flag settings.local.json neu | 10 | 10 | `CODE 10 Red-Flag` | ok |
| Red-Flag settings.local.json im Unterordner | 10 | 10 | `CODE 10 Red-Flag` | ok |
| Red-Flag ignoriert -> kein Stopp (L11) | 0 | 0 | `CODE 0 ok (1 Pfade geprueft)` | ok |
| Merge laeuft | 11 | 11 | `CODE 11 Merge laeuft` | ok |
| Rebase laeuft | 11 | 11 | `CODE 11 Rebase laeuft` | ok |
| Cherry-Pick laeuft | 11 | 11 | `CODE 11 Cherry-Pick laeuft` | ok |
| Revert laeuft (REVERT_HEAD) | 11 | 11 | `CODE 11 Revert laeuft` | ok |
| Sequencer laeuft (Cherry-Pick/Revert-Folge) | 11 | 11 | `CODE 11 Cherry-Pick/Revert laeuft` | ok |
| detached HEAD | 12 | 12 | `CODE 12 detached HEAD` | ok |
| Inhalt: neue Datei | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: Ausgabe ohne Musterwert | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: .env mit Schluessel -> 13 vor 10, beide gemeldet | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: UTF-16LE-Datei mit Schluessel | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: geaenderte Datei, Zeilennummer | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: Treffer hinter \v in derselben Zeile | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: Treffer hinter einzelnem \r | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: hinzugefuegte Zeile beginnt mit ++ | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: textconv verdeckt nichts (--no-textconv) | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Unerwarteter Fehler -> CODE 2 statt Traceback (kein Traceback) | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| Red-Flag settings.local.json per Umbenennen | 10 | 10 | `CODE 10 Red-Flag` | ok |
| Inhalt: Treffer nur in entfernter Zeile -> kein Stopp | 0 | 0 | `CODE 0 ok (1 Pfade geprueft)` | ok |
| Inhalt: Treffer ausserhalb --pfad -> kein Stopp | 0 | 0 | `CODE 0 ok (1 Pfade geprueft)` | ok |
| Inhalt: alle sechs Muster (6 Treffer) | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: Binaerdatei wird mitgeprueft | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Inhalt: getrackte Datei wird binaer | 13 | 13 | `CODE 13 Inhalts-Treffer (Schluesselmuster)` | ok |
| Suchpfad: git aus dem aktuellen Verzeichnis wird ignoriert | 10 | 10 | `CODE 10 Red-Flag` | ok |
| push ok (lokales Ziel) | 0 | 0 | `CODE 0 28567bd..f4b096f (1 Commit) → origin/main` | ok |
| push: Kurzgrund mit Bereich und Anzahl (CODE 0 28567bd..f4b096f (1 Commit) → origin/main) | 0 | 0 | `CODE 0 28567bd..f4b096f (1 Commit) → origin/main` | ok |
| nichts zu pushen | 30 | 30 | `CODE 30 nichts zu pushen` | ok |
| push.default=matching: nur der gepruefte Branch (Remote-Branch zwei unveraendert) | 0 | 0 | `CODE 0 1ca5feb..60de5f7 (1 Commit) → origin/main` | ok |
| non-fast-forward | 22 | 22 | `CODE 22 non-fast-forward` | ok |
| Push aus anderem Grund abgelehnt | 26 | 26 | `CODE 26 Push abgelehnt` | ok |
| kein Tracking-Branch | 20 | 20 | `CODE 20 kein Tracking-Branch` | ok |
| --bestaetigt 20: neuer Branch gepusht, Upstream gesetzt (CODE 0 8216f04 (1 Commit, neuer Branch) → origin/neu) | 0 | 0 | `CODE 0 8216f04 (1 Commit, neuer Branch) → origin/neu` | ok |
| --bestaetigt 20: Deploy-Stopp gilt weiter | 25 | 25 | `CODE 25 Live-Deploy (deploy_on_push)` | ok |
| zweites Remote | 21 | 21 | `CODE 21 fremdes Remote` | ok |
| kein Remote | 21 | 21 | `CODE 21 fremdes Remote` | ok |
| Live-Deploy | 25 | 25 | `CODE 25 Live-Deploy (deploy_on_push)` | ok |
| Live-Deploy ohne neuen Commit -> 30 | 30 | 30 | `CODE 30 nichts zu pushen` | ok |
| --bestaetigt 25: Live-Deploy bestaetigt -> gepusht (Remote = HEAD) | 0 | 0 | `CODE 0 773259d..048ec64 (1 Commit) → origin/main` | ok |
| --bestaetigt 21: Deploy-Stopp gilt weiter | 25 | 25 | `CODE 25 Live-Deploy (deploy_on_push)` | ok |
| --bestaetigt 21: zweites Remote bestaetigt -> gepusht (Remote = HEAD) | 0 | 0 | `CODE 0 c1b7c5d..afbc659 (1 Commit) → origin/main` | ok |
| --bestaetigt nur 20/21/24/25 | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| oeffentliches Repo (Remote unveraendert) | 23 | 23 | `CODE 23 oeffentliches Repo (probe/repo)` | ok |
| --ohne-sichtbarkeit: oeffentlich -> weiter bis 30 | 30 | 30 | `CODE 30 nichts zu pushen` | ok |
| --ohne-sichtbarkeit: nicht ermittelbar -> weiter bis 30 | 30 | 30 | `CODE 30 nichts zu pushen` | ok |
| --ohne-sichtbarkeit: Live-Deploy stoppt weiter | 25 | 25 | `CODE 25 Live-Deploy (deploy_on_push)` | ok |
| Sichtbarkeit: Ziel weder GitHub noch lokal | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (kein GitHub- oder lokales Ziel)` | ok |
| Sichtbarkeit: file:////-UNC ist kein lokaler Pfad | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (kein GitHub- oder lokales Ziel)` | ok |
| Sichtbarkeit: GitHub-URL per insteadOf umgeleitet | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (kein GitHub- oder lokales Ziel)` | ok |
| --ohne-sichtbarkeit: Push-URL umgeleitet (stderr nennt das tatsaechliche Ziel) | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (Push-URL umgeleitet)` | ok |
| --ohne-sichtbarkeit: Umleitung mit Zugangsdaten, kein Token auf stderr (Token nicht ausgegeben) | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (Push-URL umgeleitet)` | ok |
| --bestaetigt 24: nicht lesbares Ziel nicht bestaetigbar | 24 | 24 | `CODE 24 Push-URL umgeleitet, bestaetigtes Ziel stimmt nicht` | ok |
| --bestaetigt 24 ohne Bestaetigung: Stopp | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (Push-URL umgeleitet)` | ok |
| --bestaetigt 24 ohne --bestaetigt-ziel: Aufruffehler | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| --bestaetigt-ziel ohne --bestaetigt 24: Aufruffehler | 2 | 2 | `CODE 2 Aufruffehler` | ok |
| --bestaetigt 24: anderes Ziel bestaetigt -> Stopp (nichts gepusht) | 24 | 24 | `CODE 24 Push-URL umgeleitet, bestaetigtes Ziel stimmt nicht` | ok |
| --bestaetigt 24: gezeigtes Ziel bestaetigt -> gepusht (Remote = HEAD) | 0 | 0 | `CODE 0 17bec65..5dcf841 (1 Commit) → origin/main` | ok |
| --ohne-sichtbarkeit: https->ssh dasselbe Repo -> weiter bis 30 | 30 | 30 | `CODE 30 nichts zu pushen` | ok |
| Sichtbarkeit: mehrere Push-URLs | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (mehrere Push-URLs)` | ok |
| --ohne-sichtbarkeit: mehrere Push-URLs | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (mehrere Push-URLs)` | ok |
| --bestaetigt 24: mehrere Push-URLs bleiben ein Stopp | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (mehrere Push-URLs)` | ok |
| Sichtbarkeit: gh fehlt (PATH nur Git-Ordner) | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (gh fehlt)` | ok |
| Sichtbarkeit: gh Fehler | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (gh Exit 1)` | ok |
| Sichtbarkeit: gh Timeout (Dauer 20.5 s) | 24 | 24 | `CODE 24 Sichtbarkeit nicht ermittelbar (gh Timeout 15 s)` | ok |
| push: detached HEAD | 12 | 12 | `CODE 12 detached HEAD` | ok |

## Unbekannte aus dem plan-review

- (a) gh ohne Anmeldung: gh Exit 4 nach 0.0 s; Programm: CODE 24 Sichtbarkeit nicht ermittelbar (gh Exit 4) — ok
- (b) Commit per Pfadangabe, neuer Monatsordner: Exit 0; im Commit: ['dtb-project/project-changelog/2026-12/2026-12-08.md']; danach gestaged: ['fremd.txt'] — ok
- (c) gh-Attrappe: gefunden: gh.CMD; Antwort visibility=PRIVATE — ok
