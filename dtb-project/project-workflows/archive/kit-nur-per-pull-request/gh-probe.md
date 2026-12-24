# Probe: Antworten des echten `gh`

**Lauf:** 2026-12-24 · Windows 11 · `gh` 2.96.0 · nur lesend, nichts angelegt oder geändert
**Zweck:** Grundlage für `git-pruefung.py pr` und die `gh`-Attrappe in `scripts/tests/test_git_pruefung.py`. Die
Attrappe gibt nur Antworten zurück, die hier belegt sind, oder die unten als „erst in Phase 3 belegbar“ stehen.

## Kit-Repo, Stand vor dem Einschalten

| Abfrage | Antwort |
|---|---|
| `gh api repos/{repo}/rules/branches/master` | `[]` (keine Regel aktiv, Exit 0) |
| `gh api repos/{repo}` | `allow_auto_merge: false`, `delete_branch_on_merge: false`, `allow_merge_commit: true`, `default_branch: "master"`, `visibility: "public"` |
| `gh pr list --head {unbekannt} --state all --json number` | `[]`, Exit 0 |
| `gh pr view 999999 --json state` | Exit 1, stderr `GraphQL: Could not resolve to a PullRequest with the number of 999999. (repository.pullRequest)` |
| Beliebiger Aufruf ohne Anmeldung | Exit 4, stderr beginnt mit `To get started with GitHub CLI, please run:  gh auth login` |
| Serverfehler (zufällig getroffen) | stderr `HTTP 502: 502 Bad Gateway (https://api.github.com/graphql)` |
| `gh api repos/{repo}/commits/master/check-runs` | Läufe `lint` und `notify`, `status: completed`, `conclusion: success` (klein geschrieben), App 15368, `head_sha` volle Kennung |

## Aktive Regel mit Pflicht-Prüfung

Abgelesen an `vitejs/vite` (`rules/branches/main`). Die Antwort ist eine flache Liste, je Regel ein Objekt:

```json
[{"type": "deletion", "ruleset_id": 1},
 {"type": "non_fast_forward", "ruleset_id": 1},
 {"type": "pull_request", "parameters": {"required_approving_review_count": 1, "allowed_merge_methods": ["squash", "rebase"]}},
 {"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": false,
   "required_status_checks": [{"context": "…", "integration_id": 15368}]}}]
```

Ein Repo kann auch Regeln **ohne** `required_status_checks` haben (`cli/cli`: nur `copilot_code_review`). Eine
nicht leere Liste belegt also noch keine Pflicht-Prüfung, der Typ muss geprüft werden.

## Pull Requests

Abgelesen mit `gh pr list`/`gh pr view --json …` an `cli/cli` und `home-assistant/core`.

| Feld | Belegte Werte |
|---|---|
| `state` | `OPEN`, `MERGED`, `CLOSED` |
| `mergeable` | `MERGEABLE`, `CONFLICTING`, `UNKNOWN` (bei `MERGED`) |
| `mergeStateStatus` | `BLOCKED` (Pflicht noch nicht erfüllt), `CLEAN`, `UNSTABLE` (rote, nicht verpflichtende Prüfung), `DIRTY` (immer zusammen mit `CONFLICTING`), `UNKNOWN` (bei `MERGED`) |
| `mergedAt` | Zeitstempel oder `null` (auch bei `CLOSED` ohne Übernahme) |
| `isCrossRepository` | `true` beim Fork, sonst `false` |
| `headRefOid` | volle Kennung (40 Zeichen) |
| `autoMergeRequest` | `null` oder Objekt mit `mergeMethod: "MERGE"`, `enabledAt`, `enabledBy` |
| `statusCheckRollup[]` | `CheckRun` mit `name`, `workflowName`, `status`, `conclusion`, `detailsUrl`; belegt: `COMPLETED` mit `SUCCESS`, `FAILURE`, `SKIPPED`. Daneben `StatusContext` mit `state` statt `status`/`conclusion` |
| `url` | `https://github.com/{repo}/pull/{nr}` |

**Läufe gleichen Namens stehen nebeneinander** (nachgeprüft 2026-12-24 an je 25 Pull Requests von `cli/cli`,
`home-assistant/core` und `vitejs/vite`): derselbe `workflowName` und `name` mehrfach, auch mit verschiedenem Ergebnis
(`SKIPPED` und `SUCCESS`). Jeder `CheckRun` trug `startedAt`, auch `IN_PROGRESS` mit leerer `conclusion`. Das Programm
wertet deshalb je Workflow und Name nur den zuletzt gestarteten Lauf.

`statusCheckRollup` gehört zum Commit in `headRefOid`. Beide Felder müssen aus **derselben** Abfrage kommen, sonst
lässt sich ein altes rotes Ergebnis nicht vom neuen Commit trennen.

`gh pr list --head` nimmt nur den Branch-Namen, die Form `owner:branch` ist laut Hilfe nicht unterstützt. Fork-Pull-
Requests gleichen Namens kommen deshalb mit und müssen über `isCrossRepository` ausgefiltert werden.

## Schalter

- `gh pr merge`: `--auto`, `--merge`, `--match-head-commit SHA`, `--disable-auto`, `--admin` (nie verwendet), `-R OWNER/REPO`
- `gh pr create`: `--base`, `--head`, `--title`, `--body`, `-R OWNER/REPO`

## Erst in Phase 3 belegbar

- Ausgabe und Exit-Code von `gh pr create` und `gh pr merge --auto` im Erfolgsfall
- Verhalten von `--auto`, wenn die Prüfung schon grün ist (Annahme laut Hilfetext: übernimmt sofort oder merkt vor)
- Zwischenzustand `QUEUED` (`IN_PROGRESS` mit leerer `conclusion` ist inzwischen belegt, siehe oben). Das Programm wertet deshalb alles außer den bekannten roten Ergebnissen als „noch offen“
- Ob nach `gh run rerun --failed` das alte rote Ergebnis aus `statusCheckRollup` verschwindet
- Ob die Regel das eigene Admin-Konto bindet
