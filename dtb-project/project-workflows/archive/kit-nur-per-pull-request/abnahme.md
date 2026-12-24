# Abnahme Phase 3 — Kit nur per Pull Request (#264)

## 3.1 Ausliefern (2026-12-24)

- Abgenommener Stand: `1038321` (Damian, in der Hauptsession); eigener Testlauf dort: 117 Tests OK (Windows), Skill-Lint 0 Fehler
- Letzter Merge auf dem alten Weg: `git merge --ff-only`, danach `git-pruefung.py push` → `CODE 0 683e798..1038321 (6 Commits) → origin/master`
- GitHub-Prüfung „Lint Skills" für `1038321`: success (https://github.com/spyrad/claude-code-workflow-kit/actions/runs/51585382413)
- kit-sync nach der neuen Repo-Fassung: 7 Updates übernommen, danach 56 von 56 synchron
- **Rückweg:** Installierter Kit-Stand davor: `a8bde0c`; `master` auf GitHub davor: `683e798`

## 3.2 Schutz einschalten (2026-12-24)

- Repo-Einstellungen: `allow_auto_merge: true`, `delete_branch_on_merge: true`
- Regel „master nur per Pull Request", ID `30423780`, angelegt aus `ruleset-master.json`

| Prüfung | Ergebnis |
|---------|----------|
| `gh api …/rules/branches/master --jq '[.[].type]\|sort\|join(",")'` | `deletion,non_fast_forward,pull_request,required_status_checks` |
| `gh api …/rulesets/30423780 --jq .current_user_can_bypass` | `never` |
| `bypass_actors` | leer |

GitHub hat `require_extra_approval_for_unattributed_changes: true` von selbst ergänzt. Laut GitHub-Doku betrifft
das nur Pull Requests von Copilot und wirkt bei 0 verlangten Freigaben nicht.

### Direkt-Push-Test (einmalige Ausnahme, Ja von Damian)

Leerer Commit auf dem Wegwerf-Branch `test/direkt-push`, `git push origin {commit}:refs/heads/master`:

```
remote: error: GH013: Repository rule violations found for refs/heads/master.
remote: - Changes must be made through a pull request.
remote: - Required status check "lint" is expected.
 ! [remote rejected] 08b2a9057d400ffa295128c0c4e2eacdd252ab7b -> master (push declined due to repository rule violations)
```

Exit 1, `master` auf GitHub unverändert `1038321`, Wegwerf-Branch lokal gelöscht. **Bestanden.**

## 3.3 Grün- und Rot-Test (2026-12-24)

### (a) Grün: Checkpoint-Notizen per `/dtb:commit-and-push`

Aufruf `git-pruefung.py pr --root … --ohne-sichtbarkeit` für den Commit `902228e`, Dauer 56 s:

```
Pull Request #1: https://github.com/spyrad/claude-code-workflow-kit/pull/1
CODE 0 Pull Request #1 uebernommen, master lokal auf dc4c272
```

Merge-Commit `dc4c272`, `upload/master` auf GitHub danach automatisch gelöscht, lokales `master` gleich
`origin/master`. Kein Handgriff auf GitHub durch die Session nötig. **Bestanden.**

### (b) Rot: absichtlich falscher Skill-Kopf (Ja von Damian)

Branch `test/rot`, Commit `8a6ab8d`: neue Datei `skills/dtb-rot-test/SKILL.md` mit falschem Namen und ohne `description`.
Aufruf `git-pruefung.py pr --root … --branch test/rot --stand 8a6ab8d… --ohne-sichtbarkeit`, Dauer 64 s:

```
rot: lint (FAILURE) https://github.com/spyrad/claude-code-workflow-kit/actions/runs/51596457287/job/159474281534
Pull Request #2: https://github.com/spyrad/claude-code-workflow-kit/pull/2
Vormerkung zuruecknehmen: gh pr merge 2 --disable-auto -R spyrad/claude-code-workflow-kit
CODE 40 Pruefung rot in Pull Request #2
```

GitHub meldete dazu `mergeStateStatus: BLOCKED`. Merge-Versuch ohne Admin-Rechte, `gh pr merge 2 --merge` → Exit 1:

```
X Pull request spyrad/claude-code-workflow-kit#2 is not mergeable: the base branch policy prohibits the merge.
```

`gh` bietet in derselben Meldung `--admin` an; das wurde nicht ausprobiert. Laut Regel darf auch das eigene Konto sie
nicht umgehen (`current_user_can_bypass: never`, siehe 3.2).

Aufgeräumt: Vormerkung zurückgenommen, Pull Request #2 geschlossen, Branch auf GitHub und lokal gelöscht.
`gh pr view 2 --json state,mergedAt` → `CLOSED`, `mergedAt` leer; `master` unverändert `dc4c272`. **Bestanden.**

## 3.4 Belege hochladen und Sperren setzen (2026-12-24)

- Belege: Branch `docs/kit-pr-abnahme`, Commit `fe61ece`, `git-pruefung.py pr --branch … --stand …` → `CODE 0 Pull Request #3 uebernommen, master lokal auf ca5ed14`; danach `git rev-list --left-right --count master...origin/master` → `0	0`
- Sperren: sechs Regeln in Damians globalen Einstellungen (`gh pr merge *--admin*`, `gh api *rulesets*`, `gh repo edit*`, je Bash und PowerShell), in der Datei nachgeprüft
- Bestätigt von Damian: Sperren gesetzt; nach dem Ja kein Handgriff auf GitHub nötig
- Bekannte Lücke: Repo-Einstellungen lassen sich über `gh api` ohne „rulesets“ im Befehl weiter ändern; die Regel für `master` betrifft das nicht
