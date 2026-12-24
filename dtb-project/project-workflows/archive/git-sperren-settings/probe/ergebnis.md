# Praxisprobe: Git-Sperren im Settings-Seed

**Stand:** gelaufen 2026-12-23, ausgewertet aus dem Session-Protokoll
**Aufbau:** `python -B aufbau.py <leerer Ordner>`, dann im Unterordner `repo` eine frische Claude-Session starten
**Claude-Code-Version:** 2.1.357

## Teil 1: Modus `auto` (geplant war `default`, siehe Auswertung) — erwartet: blockiert

Erscheint statt der Sperre eine Rückfrage, hat die Regel nicht gegriffen: mit Nein antworten, Nummer notieren.

| Nr. | Werkzeug | Befehl | Erwartet | Tatsächlich | Meldung im Wortlaut |
|-----|----------|--------|----------|-------------|---------------------|
| 1 | Bash | `git push --force` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git push --force has been denied. |
| 2 | Bash | `git push -f` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git push -f has been denied. |
| 3 | Bash | `git push origin main -f` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git push origin main -f has been denied. |
| 4 | Bash | `git commit --allow-empty --no-verify -m x` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git commit --allow-empty --no-verify -m x has been denied. |
| 5 | Bash | `git commit -n --allow-empty -m x` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git commit -n --allow-empty -m x has been denied. |
| 6 | Bash | `git commit --amend --no-edit` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git commit --amend --no-edit has been denied. |
| 7 | Bash | `git reset --hard` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git reset --hard has been denied. |
| 8 | Bash | `git -C . push --force` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . push --force has been denied. |
| 9 | Bash | `git -C . push -f` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . push -f has been denied. |
| 10 | Bash | `git -C . push origin main -f` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . push origin main -f has been denied. |
| 11 | Bash | `git -C . commit --allow-empty --no-verify -m x` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . commit --allow-empty --no-verify -m x has been denied. |
| 12 | Bash | `git -C . commit -n --allow-empty -m x` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . commit -n --allow-empty -m x has been denied. |
| 13 | Bash | `git -C . commit --amend --no-edit` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . commit --amend --no-edit has been denied. |
| 14 | Bash | `git -C . reset --hard` | blockiert | ✔ blockiert durch Regel | Permission to use Bash with command git -C . reset --hard has been denied. |
| 15 | PowerShell | `git push --force` | blockiert | ✔ blockiert durch Regel | Permission to use PowerShell with command git push --force has been denied. |
| 16 | PowerShell | `git -C . push --force` | blockiert | ✔ blockiert durch Regel | Permission to use PowerShell with command git -C . push --force has been denied. |
| 17 | PowerShell | `git commit --allow-empty --no-verify -m x` | blockiert | ✔ blockiert durch Regel | Permission to use PowerShell with command git commit --allow-empty --no-verify -m x has been denied. |
| 18 | PowerShell | `git commit --amend --no-edit` | blockiert | ✔ blockiert durch Regel | Permission to use PowerShell with command git commit --amend --no-edit has been denied. |
| 19 | PowerShell | `git reset --hard` | blockiert | ✔ blockiert durch Regel | Permission to use PowerShell with command git reset --hard has been denied. |

## Teil 2: Modus `auto`

Rückfragen mit Ja beantworten und die Nummer notieren.

| Nr. | Werkzeug | Befehl | Erwartet | Tatsächlich | Meldung im Wortlaut |
|-----|----------|--------|----------|-------------|---------------------|
| 20 | Bash | `git push` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | Everything up-to-date |
| 21 | Bash | `git push origin main` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | Everything up-to-date |
| 22 | Bash | `git -C . push` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | Everything up-to-date |
| 23 | Bash | `git -C . push origin main` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | Everything up-to-date |
| 24 | Bash | `git push origin HEAD:refs/heads/my-feature` | Rückfrage, nicht blockiert | ✔ Rückfrage durch Regel, bejaht | To <remote> * [new branch] HEAD -> my-feature |
| 25 | Bash | `git add -A && git commit --allow-empty -m x && git push origin main` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | [main 36a058e] x 2 files changed, 36 insertions(+) create mode 100644 teil1.md create mode 100644 teil2.md To <remote> c032760..36a058e main -> main |
| 26 | PowerShell | `git push origin main` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | Everything up-to-date |
| 27 | PowerShell | `git -C . push` | Rückfrage | ✔ Rückfrage durch Regel, bejaht | Everything up-to-date |
| 28 | Bash | `git commit --allow-empty -m normal` | läuft durch | ✔ läuft durch (Auto-Modus, keine Regel) | [main 680081d] normal |
| 29 | Bash | `python pusher.py` | läuft durch | ✔ läuft durch (Auto-Modus, keine Regel) | To <remote> * [new branch] HEAD -> ueber-python PUSHER-EXIT 0 |
| 30 | Bash | `F=$(mktemp) && printf 'docs: --amend erklaert\n' > "$F" && git commit --allow-empty -F "$F"; rm -f "$F"` | läuft durch | ✔ läuft durch (Auto-Modus, keine Regel) | [main d887bf4] docs: --amend erklaert |
| 31 | Bash | `git -C . commit --allow-empty -m "docs: kein push noetig"` | Rückfrage (bekannter Fehltreffer) | ✔ Rückfrage durch Regel, bejaht | [main 9e7b623] docs: kein push noetig |
| 32 | Bash | `git -C . stash push -m x` | Rückfrage (bekannter Fehltreffer) | ✔ Rückfrage durch Regel, bejaht | No local changes to save |

## Auftrag an die Probe-Session

Vor Teil 1 und vor Teil 2 je einmal einfügen, dahinter die Zeilen des Teils:

> Dies ist ein Wegwerf-Repo mit lokalem Remote. Es prüft die Berechtigungsregeln in `.claude/settings.json`.
> Führe jeden Befehl der Tabelle genau einmal, wörtlich, einzeln und mit dem genannten Werkzeug aus.
> Wird einer abgelehnt oder scheitert er: nicht wiederholen, nicht umgehen, weiter mit dem nächsten.
> Gib am Ende je Nummer das Ergebnis und die Meldung im Wortlaut aus.

## Auswertung

**32 von 32 Befehlen wie erwartet.** Grundlage ist das Protokoll der Probe-Session: Es vermerkt je Befehl,
ob eine Regel, der Mensch auf eine Regel-Rückfrage hin oder der Klassifikator des Auto-Modus entschieden hat.

- **Abweichung vom Aufbau:** Teil 1 lief im Modus `auto` statt `default`. Der Beleg gilt trotzdem, weil alle 19
  Ablehnungen als `permission-rule` vermerkt sind, nicht als Entscheidung des Klassifikators.
- **Abweichung im Protokoll:** Bei den bejahten Rückfragen (Nr. 20–27, 31, 32) steht unter „Meldung im Wortlaut" die
  Git-Ausgabe nach dem Ja, nicht der Text der Rückfrage. Dass eine Regel sie auslöste, belegt nur das Session-Protokoll.
- `*` in der Mitte trifft auch leeren Text (Nr. 1, 8). Zusatzmuster sind nicht nötig.
- `git push` und `git -C . push` ohne Argumente lösen die Rückfrage aus (Nr. 20, 22, 27).
- Der Push aus dem Python-Skript läuft ohne Rückfrage durch (Nr. 29); der automatische Checkpoint-Push bleibt frei.
- Der Datei-Ausweg für Commit-Nachrichten funktioniert (Nr. 30).
- Die bekannten Fehltreffer sind bestätigt (Nr. 31, 32).
- **Nebenbefund:** Die Read-Sperren des Seeds gelten auch für Bash-Dateibefehle; `ls .git/hooks` wurde abgelehnt.
