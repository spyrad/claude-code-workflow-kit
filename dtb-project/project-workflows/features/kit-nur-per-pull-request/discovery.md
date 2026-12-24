# Discovery: Kit nur per Pull Request
<!-- resume: done -->

**Erstellt:** 2026-12-24
**Idee-Referenz:** Inbox #264 — "Kit-Umbau Etappe 1, Teil 3 (#259): Änderungen am Kit nur noch per Pull Request nach `master`, Merge nur bei grüner GitHub-Prüfung „Lint Skills“"
**Status:** Abgeschlossen

---

## Betroffene Module

| Pfad | Beschreibung |
|------|-------------|
| `.github/workflows/lint-skills.yml` | Prüfung, die den Merge sperren soll (Job `lint`); läuft schon bei `push` und `pull_request` |
| `.github/workflows/notify-site.yml` | Startet bei jedem Push auf `master` den Website-Deploy, künftig bei jedem Merge |
| `skills/dtb-workflow-checkpoint/SKILL.md` | Schritt 5b committet im Haupt-Checkout und pusht per Opt-in |
| `skills/dtb-commit-and-push/SKILL.md` | Schritt 6 pusht den aktuellen Branch; kein Pull-Request-Weg |
| `skills/dtb-commit-and-push/git-pruefung.py` | Führt den Push aus; ein geschützter Branch erscheint heute nur als Code `26` |
| `skills/dtb-worker/SKILL.md` | „Abschluss“: `git merge --ff-only` lokal, danach Klasse-A-Check und Abbau |
| `skills/dtb-pane-start/SKILL.md` | Verweist für Merge und Abbau auf den Abschluss in `dtb:worker` |
| `skills/dtb-kit-sync/SKILL.md` | Installiert vom gepushten `master`; der Nachlauf hängt künftig am Merge |
| `skills/dtb-project-init/SKILL.md` | Config-Vorlage für einen neuen Schalter je Repo |
| `workflow.config.yaml` | Config des Kits, Ort für diesen Schalter |
| `skills/CLAUDE.md` | Regeln zu parallelen Sessions und Schreibgrenzen |
| `CLAUDE.md` | Beschreibt Checkpoint-Commit und Verteilmodell |

Dazu ohne Datei: GitHub-Einstellungen von `spyrad/claude-code-workflow-kit` (Branch-Schutz oder Ruleset für `master`).

**Ist-Stand (geprüft 2026-12-24):** `master` ist ungeschützt, kein Ruleset, bisher kein Pull Request.
120 der letzten 200 Commits ohne Merges (2026-10-22 bis 2026-12-24) ändern nur `dtb-project/`.

---

## Anforderungen

### Scope
**Enthalten:**
- GitHub nimmt Änderungen auf `master` nur per Pull Request und nur bei grüner Prüfung „Lint Skills“ an
- Das gilt für **alles**, auch für reine Workflow-Dateien unter `dtb-project/` (Entscheidung Damian, 2026-12-24). Verworfen: Ausnahme für das eigene Konto (Claude arbeitet mit demselben Konto, die Sperre wäre umgehbar) und Auslagerung der Workflow-Dateien (deutlich größerer Umbau)
- `dtb:commit-and-push`, `dtb:workflow-checkpoint` und der Pane-Abschluss in `dtb:worker` beherrschen den Pull-Request-Weg

**Nicht enthalten:**
- Keine Pflicht für andere Projekte: Der Weg greift nur, wo ein Repo ihn per Config einschaltet
- Kein Pflicht-Review durch eine zweite Person
- Kein Umbau des gesamten Abschlusses zum Skript (bleibt #238, Etappe 2)

### Gewünschtes Verhalten
- **Kit-Änderung:** Nach dem Ja zur Abnahme läuft alles von selbst: Pull Request anlegen, Auto-Merge setzen, GitHub übernimmt bei grüner Prüfung. Kein Klick auf GitHub nötig. Voraussetzung: Repo-Einstellung `allow_auto_merge` einschalten (Stand 2026-12-24: aus)
- **Checkpoint:** committet weiterhin nur lokal. Das Hochladen startet der Mensch mit `/dtb:commit-and-push`; ab da läuft es von selbst über den Pull Request. Kein automatisches Veröffentlichen, weil das Repo öffentlich ist (Stopp-Code `23` bleibt)
- **Warten:** Claude wartet kurz auf das Ergebnis (Prüfung dauert rund 30 s) und meldet „ist drin“ oder „ist rot, weil …“. Nach wenigen Minuten endet das Warten mit der Angabe, was noch offen ist

### Randfälle
- **Prüfung rot:** Nichts kommt auf `master`. Claude zeigt den Grund und bietet die Behebung an; die Korrektur geht als neuer Commit in denselben Pull Request
- **GitHub nicht erreichbar:** Alles bleibt lokal committet. Meldung, kein Ausweichweg; der Mensch startet das Hochladen später erneut
- **Pull Request noch offen, erneutes Hochladen:** Workflow-Dateien kommen in den offenen Pull Request dazu. Jede Kit-Änderung aus einem eigenen Tab behält ihren eigenen Pull Request
- **Konflikt zweier Änderungen:** Anhalten und zeigen, der Mensch entscheidet die Auflösung
- **Nichts hochzuladen:** kurze Meldung, kein leerer Pull Request
- **Notausgang** (Prüfung selbst defekt): Nur Damian öffnet die Sperre, von Hand in den GitHub-Einstellungen. Claude tut das nie, auch wenn es technisch ginge (gleiches Konto mit Admin-Rechten), und schlägt es höchstens vor

### Einschränkungen
- **Commit-SHAs bleiben erhalten:** Pläne führen SHAs in `## Progress` als Beleg, und lokales `master` muss per Fast-Forward nachziehen können. Kein Squash- und kein Rebase-Merge auf GitHub, nur Merge-Commits
- **Reihenfolge:** Erst die angepassten Skills ausliefern (`dtb:kit-sync`), zuletzt den Schutz auf GitHub einschalten
- **Keine neue Abhängigkeit:** Python 3 und `gh` genügen, beide nutzt `git-pruefung.py` schon
- **Öffentliches Repo:** Titel und Beschreibung eines Pull Requests sind öffentlich, keine privaten Angaben
- **Website-Deploy je Merge** über `notify-site.yml` ist gewollt (Entscheidung Damian, 2026-12-24); das Ja zur Abnahme deckt ihn mit ab. Damit ist die offene Frage zu Entscheidung 3 der Kit-Landkarte beantwortet, soweit sie den Website-Deploy betrifft
- **Beleg der Sperre:** ein absichtlich roter Test-Pull-Request mit klarem Titel, danach ohne Merge geschlossen (Entscheidung Damian, 2026-12-24)

### Integrationspunkte
- **Zuständigkeit:** Ein eigener Tab (Worktree) committet nur lokal. Nach dem Ja zur Abnahme legt die Hauptsession den Pull Request an, wartet auf Grün und holt `master` lokal nach
- **Mitgenommen: #146** (Becken) — `git merge --ff-only` im Abschluss von `dtb:worker` scheitert, sobald die Hauptsession während des Laufs checkpointet; diese Stelle wird ohnehin ersetzt
- **Kopplung:** `git-pruefung.py` wird von `dtb:commit-and-push` und `dtb:workflow-checkpoint` (Schritt 5b) gemeinsam genutzt; neue Unterbefehle oder Exit-Codes auf beiden Seiten nachziehen
- **Extern:** GitHub (Pull Requests, Actions, Branch-Schutz), angesprochen über `gh`

---

## Abhängigkeiten

- Kein anderer Change-Ordner aktiv, keine Konflikte
- Überschneidungen, bewusst draußen: #228 (Worktree gilt fälschlich als gemergt), #238 (Abschluss als ein Skript, Etappe 2), #242 (weniger Fragen beim Committen, Etappe 2)

---

## Offene Punkte

- Lässt sich das Umgehen der Sperre durch Claude (z.B. `gh pr merge --admin`, Ändern des Branch-Schutzes per `gh api`) zusätzlich per Einstellung sperren, oder bleibt es bei der Regel im Skill?
- Muss ein Pull Request vor dem Merge auf dem neuesten Stand von `master` sein? Streng verlangt, bleibt ein zweiter offener Pull Request stehen, bis ihn jemand aktualisiert
- Für `git-pruefung.py` liegt unter `scripts/tests/` keine eigene Testdatei: Tests für den neuen Weg mit einplanen?

---

**Erstellt mit:** `/dtb:feature-discover`
