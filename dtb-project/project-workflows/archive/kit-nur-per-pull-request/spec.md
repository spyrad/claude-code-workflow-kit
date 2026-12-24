# Feature: Kit nur per Pull Request

**Erstellt:** 2026-12-24
**Ziel:** Auf `master` des Kits kommt nur, was die GitHub-Prüfung „Lint Skills“ bestanden hat.
**Prioritaet:** Hoch
**Status:** Abgeschlossen <!-- abgeleitete Anzeige, wird von dtb:workflow-checkpoint synchronisiert (project-rules/DERIVED_STATE_RULES.md) -->

---

## Executive Summary

Heute landet jede Kit-Änderung sofort auf `master`, die Prüfung läuft erst danach und hält nichts auf.
Künftig führt der einzige Weg über einen Pull Request, den GitHub nur bei grüner Prüfung übernimmt.
Nach dem Ja des Menschen läuft dieser Weg von selbst. Das Feature schließt Etappe 1 des Kit-Umbaus ab
(Inbox #264, Teil 3 von #259).

---

## Scope / Abgrenzung

### Enthalten
- GitHub nimmt Änderungen auf `master` nur per Pull Request und nur bei grüner Prüfung an, ohne Ausnahme für ein Konto
- Das gilt auch für reine Workflow-Dateien unter `dtb-project/` (Entscheidung Damian, 2026-12-24)
- `git-pruefung.py` beherrscht den ganzen Weg: hochladen, Pull Request anlegen oder weiterverwenden, Übernahme vormerken, kurz warten, `master` lokal nachziehen
- `dtb:commit-and-push` und der Abschluss in `dtb:worker` nutzen diesen Weg, wenn das Repo ihn per Schalter in `workflow.config.yaml` verlangt
- `dtb:workflow-checkpoint` committet weiterhin nur lokal und verweist fürs Hochladen auf `/dtb:commit-and-push`
- Der Abschluss in `dtb:worker` scheitert nicht mehr, wenn die Hauptsession zwischendurch checkpointet hat (#146)

### Nicht enthalten
- Keine Pflicht für andere Projekte; ohne Schalter bleibt dort alles wie bisher (Ausnahme: die Korrektur aus #146)
- Kein Pflicht-Review durch eine zweite Person
- Kein automatisches Hochladen durch den Checkpoint, weil das Repo öffentlich ist
- Kein Umbau des Abschlusses zum Skript (#238) und keine Streichung der Commit-Fragen (#242), beides Etappe 2
- Keine Korrektur der Anzeige „gemergt“ für Arbeitsordner (#228)

---

## Gewünschtes Verhalten

| Situation | Verhalten |
|-----------|-----------|
| Kit-Änderung abgenommen | Die Hauptsession legt den Pull Request an, GitHub übernimmt ihn bei Grün; kein Klick auf GitHub |
| Notizen hochladen | Der Mensch startet `/dtb:commit-and-push`, danach derselbe Weg |
| Prüfung rot | Nichts kommt auf `master`; Grund zeigen, Behebung anbieten; die Korrektur geht als neuer Commit in denselben Pull Request |
| Prüfung dauert zu lange | Nach höchstens 5 Minuten endet das Warten mit der Angabe, was noch offen ist; die Übernahme bleibt vorgemerkt |
| GitHub nicht erreichbar | Alles bleibt lokal committet; Meldung, kein Ausweichweg |
| Notizen-Pull-Request noch offen | Neue Notizen kommen dort hinein; Kit-Änderungen aus eigenen Tabs behalten je einen eigenen |
| Konflikt | Anhalten und zeigen, der Mensch entscheidet |
| Nichts hochzuladen | Kurze Meldung, kein leerer Pull Request |
| Prüfung selbst defekt | Nur Damian öffnet die Sperre, von Hand auf GitHub; Claude tut das nie |

---

## Risiken & Mitigationen

| Risiko | Wahrscheinlichkeit | Impact | Mitigation |
|--------|-------------------|--------|------------|
| Aussperren: der Schutz ist aktiv, bevor die neuen Skills installiert sind | Mittel | Hoch | Feste Reihenfolge: ausliefern, dann Schutz einschalten |
| Übernahme ohne Prüfung, weil der Schutz fehlt oder abgeschaltet ist | Mittel | Hoch | Das Programm prüft vorher, ob die Pflicht-Prüfung wirklich gilt, und stoppt sonst |
| Claude umgeht die Sperre mit den Admin-Rechten des Kontos | Niedrig | Hoch | Regel ohne Ausnahmen, Sperre des Admin-Merges in den globalen Einstellungen, Verbot im Skill-Text. Restrisiko: Änderung der Regel selbst |
| Ein zweiter Pull Request ist für sich grün, zusammen mit dem ersten aber fehlerhaft | Niedrig | Mittel | GitHub prüft `master` nach jedem Merge erneut |
| Lokales `master` läuft auseinander | Mittel | Mittel | Nur Merge-Commits, Nachziehen im selben Lauf, Konflikt führt zum Stopp |
| Private Angaben in Titel oder Beschreibung | Niedrig | Mittel | Titel aus der Commit-Nachricht, die ohnehin öffentlich wird; feste, neutrale Beschreibung |

---

## Dependencies

### Erforderlich vor Start
- [x] Discovery abgeschlossen (2026-12-24)
- [x] Prüfung „Lint Skills“ läuft bei Pull Requests (`.github/workflows/lint-skills.yml`)
- [x] Admin-Zugriff auf das Repo und `gh` vorhanden

### Referenz-Dokumente
- `features/kit-nur-per-pull-request/discovery.md` - Anforderungen und Entscheidungen
- `../../mega.dev/lessons/kit-landkarte.md` - Kit-Umbau in fünf Etappen (ausserhalb des Repos)
- `archive/checkpoint-auto-commit/` - Entstehung und Proben von `git-pruefung.py`

---

## Success Criteria

**Das Feature gilt als erfolgreich wenn:**
- [ ] Ein Pull Request mit roter Prüfung lässt sich nicht übernehmen
- [ ] Ein direkter Push auf `master` wird abgelehnt, auch mit Damians Konto
- [ ] Notizen und Kit-Änderungen kommen nach dem Ja ohne Handgriff auf GitHub nach `master`
- [ ] Nach der Übernahme steht `master` lokal auf demselben Stand, und die Commit-Kennungen sind unverändert
- [ ] In einem Repo ohne Schalter verhält sich `dtb:commit-and-push` wie vorher
- [ ] Die Tests für den neuen Weg laufen in der GitHub-Prüfung mit

---

## Offene Punkte

- Bindet die Regel auch Admins? Die gelesene GitHub-Dokumentation sagt es nicht ausdrücklich; Klärung durch den direkten Push im Rot-Test (Phase 3)

---

**Erstellt mit:** `/dtb:feature-plan`
