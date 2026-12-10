# Feature: Checkpoint Auto-Commit

**Erstellt:** 2026-11-13
**Ziel:** Der Checkpoint sichert seine eigenen Schreibergebnisse selbst per Commit und pusht nur dort, wo ein Repo das ausdruecklich erlaubt.
**Prioritaet:** Mittel
**Status:** Fertig zum Testen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Heute endet `dtb:workflow-checkpoint` mit dem Hinweis `→ Weiter mit: /dtb:commit-and-push`; der Mensch muss einen zweiten Befehl absetzen, damit Session-Log, Status und Lektionen gesichert sind. Kuenftig committet der Checkpoint die Dateien, die er selbst schreibt, ohne Rueckfrage und mit fester Message; fremde Aenderungen kommen als genau eine Frage in den bestehenden Kontrollpunkt. Gepusht wird nur per Opt-in je Repo und nie, wenn eine der Sicherheitspruefungen anschlaegt (Idee #199, abgeglichen mit MEGA.dev s02e01/s02e05/s03e04).

---

## Scope / Abgrenzung

### Enthalten
- **Auto-Commit der eigenen Pfade:** Der Checkpoint committet ohne Rueckfrage die zentralen Dateien, die er pflegt — Session-Log, `WORKFLOW_STATUS.md`, `lessons.md`, `INBOX-BEFUNDE.md`, `BACKLOG.md`, `INBOX.md` (Hand-off-Nachzug), `ROADMAP.md` (Status-Sync) —, soweit die Versionsverwaltung sie als geaendert meldet, plus genau die `spec.md`-/`task.md`-Dateien, deren Statusfeld dieser Lauf synchronisiert hat (Entscheid 2026-11-13, 2a; `INBOX.md`/`ROADMAP.md`/`task.md` ergaenzt im plan-review 2026-11-13 — ohne sie blieben Dateien, die erst der Checkpoint selbst aendert, still uncommittet) Feste Message `docs(session): Checkpoint …`. Der Red-Flag-Scan laeuft davor
- **Nur eigene Pfade im Commit:** Vorab gestagte fremde Dateien bleiben draussen; aeltere Handaenderungen in den eigenen Dateien gehen mit (git committet dateiweise — hingenommen, Entscheid 2026-11-13)
- **Frage „mitnehmen?" im Kontrollpunkt:** Fremde Aenderungen im Arbeitsbaum werden eine weitere nummerierte ja/nein-Frage im bestehenden `#### Kontrollpunkt`. Die Frage traegt die abgeleitete Commit-Message; „ja" uebernimmt sie, „ja, Message: …" korrigiert sie (Entscheid 2026-11-13, 1a). Ergebnis: ein eigener zweiter Commit, getrennt vom Checkpoint-Commit. Es bleibt bei hoechstens einer Rueckfrage-Runde je Checkpoint
- **Push per Opt-in:** Nur bei `auto_push: true` am Repo-Eintrag der Config; Standard und fehlender Schluessel = kein Push. Danach eine Berichtszeile mit Hash, Bereich und Ziel
- **Stopps, die auch bei `auto_push: true` greifen:** Red-Flag-Treffer, Geheimnis-Muster in neu hinzugefuegtem Inhalt (vor jedem Commit, nicht nur vor dem Push — Entscheid plan-review 2026-11-13), fremdes Remote, fehlendes Tracking, non-fast-forward, laufender Merge/Rebase, detached HEAD, oeffentliches Repo (Sichtbarkeit beim Hoster nicht ermittelbar zaehlt als Stopp), Live-Deploy (`deploy_on_push: true` am Repo-Eintrag)
- **Eine Quelle fuer die Stopps:** ein ausfuehrbares Pruefprogramm mit einem Exit-Code je Stopp-Grund, aufgerufen vom Checkpoint und von `dtb:commit-and-push`; `dtb:kit-sync` verteilt es mit Drift-Pruefung
- **Bestaetigung zeigt das Ergebnis:** statt der Weiter-Zeile `✔ Commit {short-sha} — {n} Dateien ({Root})`, bei Push zusaetzlich `✔ Push {short-sha} → {remote}/{branch}`; bei Stopp `⚠ {Grund}` und wieder der Hinweis auf `/dtb:commit-and-push`
- **Mehrere Git-Roots:** ein Commit je echtem Root; `auto_push` wird ueber `repo.path` dem Root zugeordnet, ein Root ohne Config-Eintrag wird nie gepusht
- **Kanon und Verteilung nachziehen:** Ausnahmen in `skills/CLAUDE.md` (Form-Auflage, Zeile I, Knopf-Regel), Config-Template in `dtb:project-init`, Beschreibungen in `CLAUDE.md`, neue Rueckfrage-Kategorie im Messwerkzeug `checkpoint-phasen.py`

### Nicht enthalten
- Kein Push als Standard; nie Push bei oeffentlichem Repo oder Live-Deploy, auch nicht bei `auto_push: true`
- Nie `--force`, `--no-verify`, `--amend`; kein Pull, kein Rebase, kein Wiederholungsversuch nach einem Fehlschlag
- Kein stilles Mitcommitten fremder Aenderungen
- Kein Auto-Commit im verlinkten Worktree — dort bleibt der Checkpoint unveraendert (nur Uebergabe-Notiz bzw. Hand-off-Block; offene Aenderungen unter `Uncommittet:`) (Entscheid 2026-11-13)
- Kein Commit von `project-dashboard.html` (ignoriert, lokal)
- Keine `ask`-Regel fuer Push im Seed `settings.json` — sie wuerde das Opt-in aushebeln (Entscheid 2026-11-13, 3a)
- Kein Rollback der geschriebenen Dateien, wenn der Commit scheitert
- `dtb:commit-and-push` wird nicht abgeschafft — er bleibt Weg fuer Code-Commits und Rueckfallweg nach einem Stopp

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Umsetzung vor Abschluss der Nachmessung verfaelscht den Zeitvergleich #177 + #173 | Mittel | Hoch | Umsetzungsbeginn erst nach 2026-12-02 (Dependency unten); Discovery/Spec/Plan vorher |
| Auto-Commit sichert ein Geheimnis, das in einer eigenen Datei gelandet ist (z.B. Lektionstext mit Schluessel, vgl. L71) | Niedrig | Hoch | Red-Flag-Scan und Pruefung neu hinzugefuegter Inhalte auf Geheimnis-Muster vor jedem Commit (Entscheid plan-review 2026-11-13); Push bleibt Opt-in |
| Kanon-Aenderung („kein stiller Default loest einen Commit aus") widerspricht Stellen in anderen Skills, die die alte Regel zitieren | Mittel | Mittel | Im Plan alle Zitate der Regel und von Zeile I per Suche erfassen und gemeinsam nachziehen |
| Pruefprogramm fehlt in einem Zielprojekt (alte Installation, `kit-sync` nicht gelaufen) | Mittel | Mittel | Checkpoint faellt ohne Programm auf den heutigen Hinweis `→ Weiter mit: /dtb:commit-and-push` zurueck — nie Commit ohne Pruefung |
| Plattformfallen beim Pruefprogramm unter Windows (Zeilenenden, Encoding, `~`-Pfade) | Hoch | Mittel | Lektionen L38, L40, L80, L91, L92 als Prior im Plan; Probelaeufe unter Windows |
| `auto_push: true` ohne ermittelbare Sichtbarkeit stoppt jedes Mal | Mittel | Niedrig | Gewollt (sicherer Ausgang); die ⚠-Zeile nennt den Grund |
| Die neue Frage „mitnehmen?" wird im Messwerkzeug als Zuordnungsfrage gezaehlt | Hoch | Niedrig | Eigene Kategorie in `checkpoint-phasen.py` als Teil des Changes |

---

## Dependencies

### Erforderlich vor Start
- [ ] Gemeinsame Nachmessung #177 + #173 abgeschlossen (bis 2026-12-02) — vorher keine Umsetzung
- [ ] Plan reviewed (`/dtb:plan-review`)

### Referenz-Dokumente
- `features/checkpoint-auto-commit/discovery.md` - Discovery mit allen Entscheiden vom 2026-11-13
- `features/checkpoint-ohne-rueckfragen/` - #173: Kontrollpunkt-Zuschnitt und Zeile I, die hier fortgeschrieben werden
- `features/checkpoint-schneller/` - #177: Messwerkzeug `checkpoint-phasen.py` und Nachmessungs-Kriterium
- `skills/dtb-commit-and-push/SKILL.md` - heutiger Red-Flag-Scan, Sicherheitsregeln, Root-Gruppierung
- `skills/CLAUDE.md` - Kanon „Rueckfragen-Defaults (Veto-Form)", Zeile I

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein Checkpoint im Haupt-Checkout ohne fremde Aenderungen endet mit einem Commit der eigenen Pfade, ohne jede Commit-Rueckfrage; die Bestaetigung zeigt Hash, Dateizahl und Root
- [ ] Mit fremden Aenderungen stellt der Checkpoint genau eine Frage „mitnehmen?" im Kontrollpunkt (mit Message); „ja" erzeugt einen zweiten, getrennten Commit, „nein" laesst die Aenderungen unangetastet
- [ ] Vorab gestagte fremde Dateien landen nachweislich nicht im Checkpoint-Commit
- [ ] Eine `spec.md`/`task.md`, deren Status der Lauf nicht synchronisiert hat, landet nicht im Checkpoint-Commit
- [ ] Eine Datei, die erst der Checkpoint selbst aendert (z.B. `INBOX.md` beim Hand-off-Nachzug), landet im Checkpoint-Commit — keine eigene Schreibstelle bleibt uncommittet
- [ ] Ohne `auto_push` oder bei `false` wird nicht gepusht; die Bestaetigung zeigt den Hinweis auf `/dtb:commit-and-push`
- [ ] Bei `auto_push: true` wird gepusht und eine Berichtszeile mit Hash, Bereich und Ziel ausgegeben
- [ ] Jeder Stopp-Grund (Red-Flag, Geheimnis-Muster im Inhalt, fremdes Remote, fehlendes Tracking, non-fast-forward, Merge/Rebase, detached HEAD, oeffentlich/nicht ermittelbar, Live-Deploy) verhindert nachweislich den Push bzw. Commit und erscheint als ⚠-Zeile
- [ ] Im verlinkten Worktree verhaelt sich der Checkpoint wie heute — kein Commit
- [ ] Ohne installiertes Pruefprogramm faellt der Checkpoint auf den heutigen Hinweis zurueck, ohne zu committen
- [ ] `dtb:commit-and-push` und der Checkpoint nutzen dasselbe Pruefprogramm (eine Quelle); `dtb:kit-sync` installiert es und meldet Drift
- [ ] `checkpoint-phasen.py --rueckfragen` weist „mitnehmen?" als eigene Kategorie aus

---

## Offene Punkte

- — keine — (Inhaltspruefung entschieden im plan-review 2026-11-13: immer, eng gefasst; Exit-Code-Schema und Schnittstelle in `plan.md` Schritt 1.1)

---

**Erstellt mit:** `/dtb:feature-plan`
