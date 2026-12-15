# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repository Is

This is a **Claude Code workflow toolkit** — a collection of skills, agent roles, and templates that extend Claude Code's capabilities for structured development workflows. It is not a runnable application; it contains markdown-based prompts and configuration files.

The primary language for skills and documentation is **German**. Code, file names, and technical terms remain in English.

## How This Repo Is Used

This is a **distribution repository**, not a standalone project. Users copy parts into their own projects:
- `skills/` → target project's `.claude/skills/`
- `agents/` → target project root
- `commands/` → target project's `.claude/commands/`
- `settings.json` → target project's `.claude/settings.json`

There are no build steps; the only runtime dependency of the distributed parts is Python 3 for
`skills/dtb-commit-and-push/git-pruefung.py` (shared by `commit-and-push` and the checkpoint commit;
without it both fall back to a hint, never to an unchecked commit) and for
`skills/dtb-impl-review/zweit-pruefer.py` (the optional second reviewer of `impl-review` and
`plan-review`; it also needs the Pi CLI and is off unless `zweit_pruefer.aktiv: true` — missing
pieces yield one failure line, the Claude review runs unchanged). The kit repo
itself carries one check: `python scripts/lint-skills.py` lints the frontmatter of
`skills/dtb-*/SKILL.md` against the rules in `skills/CLAUDE.md` (needs PyYAML; call it without
`-I`, which hides the user site-packages), its self-test is
`python -m unittest discover -s scripts/tests`, and the CI workflow
`.github/workflows/lint-skills.yml` runs both on every push and pull request. `scripts/` is not
distributed by `dtb:kit-sync` — in target projects `dtb:project-health` Check 8 stays the model's
view. The `context7` plugin is enabled in settings.json.

**Distribution model:** `dtb:kit-sync` installs class-A artifacts (`skills/dtb-*/SKILL.md`, `skills/dtb-*/*.py`,
`agents/*.md`, `commands/dtb-*.md`, `output-styles/dtb-*.md`) globally to `~/.claude/` and records a content hash per
file in `~/.claude/dtb-lock.json` (three-point drift detection repo ↔ lock ↔ copy; source is
this repo on GitHub). Seeds (`settings.json`, `DERIVED_STATE_RULES.md`) are
copied per project by `dtb:project-init` and never updated or counted as drift; `kit-sync check`
only reports, read-only, when the working project's `DERIVED_STATE_RULES.md` differs from the kit
version (seed hint — `settings.json` is project-owned and not compared). `dtb:project-init` writes
its CLAUDE.md block in target projects between `<!-- BEGIN dtb -->…<!-- END dtb -->` sentinel
markers (idempotent updates, user text untouched).

## DTB Skill System

The `/dtb:*` skills form a German-language workflow system for managing development sessions. Skills are the primary delivery format — they support YAML frontmatter with natural language triggers and are auto-detected by Claude Code.

### Skill Workflow Lifecycle

Skills are designed to work together in a session lifecycle:
1. **Start/Resume**: `workflow-resume` derives the active feature from artifacts (PLAN `## Progress`) and reads `WORKFLOW_STATUS.md` for context
2. **Work**: Use `feature-plan` (one command from discovery to `plan.md`: writes `spec.md`, then runs `impl-plan` by reference; `nur-spec` stops after the spec), `debug-plan` for planning; small features can take the fast-track lane (`feature-fast`: one bundled pass instead of three interviews, artifacts and reviews unchanged); `implement` drives the plan phase by phase (3x3 rhythm + phase-end ritual: checkbox flips are gated by checkpoint criteria, the commit SHA is written back as verification evidence); `impl-review` checks the result across three dimensions (plan drift, craft, rules), optionally joined by a second reviewer from another model family (`zweit_pruefer`, no verdict)
3. **Save**: `workflow-checkpoint` writes a session log AND overwrites `WORKFLOW_STATUS.md` (status block generated from artifacts, context block manual); it also captures the urgent no-loss findings itself into `project-rules/lessons.md`/`INBOX-BEFUNDE.md`, following the steps of `dtb:lesson`/`dtb:idea`/`dtb:idea-triage` by reference (structure check on their section anchors, never a copy), without asking — step 0 writes directly and the confirmation lists every capture (each lesson with its shortened rule, correction via `dtb:lesson-curate`); ONE `Kontrollpunkt` at the end of step 1 asks only about possible duplicates, uncertain task matches and — per root with foreign changes — `mitnehmen?` (separate commit with the message shown in the question), and is skipped when there are none; in the main checkout step 5b then commits the checkpoint's own paths without asking (fixed message `docs(session): …`, path-limited, checked by `git-pruefung.py`) and pushes only with `auto_push: true` on the repo entry; without the check program or after a stop it falls back to `→ Weiter mit: /dtb:commit-and-push` (in a linked worktree: no commit, hand-off as before)
4. **Next session**: `workflow-resume` picks up where the progress checkboxes left off — even without a checkpoint

**Derived State principle:** Feature status is never maintained manually — it is derived
from artifact existence and `## Progress` checkboxes in `features/<slug>/plan.md` (single source of truth).
Rules live in `dtb-project/project-rules/DERIVED_STATE_RULES.md`; all read-side skills
(`workflow-next`, `workflow-status`, `workflow-resume`, `backlog-status`) reference that file.
Status fields in BACKLOG.md/`spec.md` are derived displays synced by `workflow-checkpoint`.
On conflict the artifact wins and the mismatch is reported. `IMPL_STATUS_*.md` is abolished.

### Skill Categories

Details je Skill stehen in `skills/dtb-<name>/SKILL.md`, Übersicht: `/dtb:pipeline-graph`. Neue Skills hier nur mit Namen eintragen — keine Erläuterung, kein Datum (gilt für die ganze Datei).

- **Session lifecycle**: `workflow-checkpoint`, `workflow-resume`, `workflow-next`, `workflow-status`, `session-summary`, `no-loss-check`
- **Idea management**: `idea`, `idea-review`, `idea-rank`, `idea-triage`
- **Feature workflow**: `feature-discover`, `feature-plan`, `impl-plan`, `plan-review`, `implement`, `feature-fast`
- **Bug & task workflow**: `bug-report`, `debug-plan`, `feature-start`, `task`
- **Project setup**: `project-init`, `project-health`, `project-team`, `generate-rules`
- **Greenfield**: `opportunity-map`, `greenfield-prd`, `greenfield-roadmap`
- **Maintenance**: `archive`, `kit-sync`, `migrate-change-folders`
- **Development**: `impl-review`, `backlog-status`, `repo-sync`, `build-check`, `commit-and-push`
- **Autonomous execution**: `worker`, `pane-start`
- **Knowledge management**: `docs-extract`, `lesson`, `lesson-curate`, `open-question`, `meeting-agenda`, `meeting-dump`
- **Documentation**: `pipeline-graph`, `project-dashboard`

### Agent Roles

Reusable agent definitions in `agents/` are referenced by skills (e.g. `dtb:plan-review`, which runs each active role as its own isolated parallel subagent with the role file as prompt — optional model per role via `plan_review.modelle` in `workflow.config.yaml`; optionally, via `zweit_pruefer`, a model from another family reviews alongside the roles without a verdict — `impl-review` uses the same block; whether a provider counts as internal is set per machine in `~/.claude/dtb-zweit-pruefer.json`, never in the repo; the files stay without frontmatter on purpose, see `agents/CLAUDE.md`):
- `architekt.md` — Technical reviewer (feasibility, dependencies, risks)
- `pragmatiker.md` — Scope guardian (MVP cut, effort-value, prioritization)
- `senior-dev.md` — Implementation reviewer (time estimates, test strategy, code-level feasibility)

### Personas — not hosted here

The kit does **not** host personas. Personas (role definitions that work *with the human over an
event* — a pitch, a kick-off — as opposed to agent roles, which work *on a code artifact*) live in
the dedicated `oma-personas` repository. What the kit carries instead are **distillates**: e.g.
`dtb:impl-review` embeds the `principled` and `torvalds` reviewer lenses inline in its Craft
sub-agent prompt, as evaluation criteria without voice or persona identity.

### Commands

Slash-command definitions in `commands/` (`commands/dtb-<name>.md`) activate a workflow shortcut.
They use YAML frontmatter (`description`) and may pull files into context via `@`-references.
Currently the kit ships no command — the directory and the `commands/dtb-*.md` class-A pattern in
`dtb:kit-sync` remain in place, so a newly added command is distributed automatically.

### Output Locations (in target project)

- `dtb-project/project-changelog/YYYY-MM/YYYY-MM-DD.md` — Session logs (appended per session)
- `dtb-project/project-workflows/WORKFLOW_STATUS.md` — Status dashboard (overwritten each update, max 60-80 lines)
- `dtb-project/project-dashboard.html` — Project dashboard page from `dtb:project-dashboard` (local, unversioned — covered by the `dtb-project/*` ignore; created on demand, refreshed at each checkpoint once it exists)
- `dtb-project/project-workflows/features/<slug>/` — **Change-Folder-Modell:** one folder per change (kebab-case slug), fixed filenames inside — `discovery.md`, `spec.md`, `plan.md`, optional `bug.md`/`task.md` (plus the status-neutral `review.md` from `dtb:impl-review`, the transient `fast-draft.md` from `dtb:feature-fast` and the status-neutral `worker-report.md` from `dtb:worker`). Replaces the former flat `FEATURE_*.md`/`PLAN_*.md`/`DISCOVERY_*.md`/`BUG_*.md`/`TASK_*.md` files paired by name. Status is derived from files present in the folder + `## Progress` in `plan.md` (see `DERIVED_STATE_RULES.md`)
- `dtb-project/project-workflows/INBOX.md` — Idea inbox (managed by `dtb:idea` and `dtb:idea-review`); stays a flat per-project file (not a change folder)
- `dtb-project/project-workflows/INBOX-BEFUNDE.md` — **Befund-Becken:** machine-captured loss findings, written in step 0 of `dtb:workflow-checkpoint` without asking (a possible duplicate only after `nein` in its `Kontrollpunkt`). The split is structural, not a field: `dtb:idea` is `disable-model-invocation` and therefore always typed by the human (→ `INBOX.md`), the checkpoint writes machine findings (→ the basin). Shared numbering across both files plus the `#` column of the discard archive (every non-promotion exit lands there), the number survives promotion. A basin entry is **never worked on** until promoted — no worker picks it up, no work view shows it (status-neutral, `DERIVED_STATE_RULES.md` §6.4)
- `dtb-project/project-workflows/archive/INBOX-BEFUNDE-verworfen.md` — append-only log of discarded findings with their reason; the searchable ground when a topic comes back
- `dtb-project/project-workflows/archive/lessons-ausgemustert.md` — append-only log of lessons retired by `dtb:lesson-curate`: the lesson row verbatim plus retirement date and reason (restore = copy the row back without first and last column); not read by the prior readers, but counted by `dtb:lesson` for numbering
- `dtb-project/project-workflows/archive/<slug>/` — Archived changes (whole folder moved via `git mv`, or filesystem move + backup in non-git projects), plus archive log
- `dtb-project/project-rules/` — Coding-Richtlinien pro Bereich/Technologie (generiert + manuell gepflegt)
- `dtb-project/project-rules/DERIVED_STATE_RULES.md` — Zentrale Statusableitungs-Regeln (Kit-Bestandteil, von project-init verteilt; neben `lessons.md` eine der zwei versionierten Dateien in project-rules/)
- `dtb-project/project-rules/lessons.md` — Append-only Lektionen-Sammlung (versioniert, angelegt von `dtb:lesson`, auch Ziel von `dtb:workflow-checkpoint` für dringende Verlustfunde; Prior für impl-plan/debug-plan/plan-review/impl-review/implement/feature-fast; keine Coding-Rule). Append-only gilt fürs Schreiben — die Entnahme läuft nur über `dtb:lesson-curate` (ins Archiv `archive/lessons-ausgemustert.md`, mit Grund)
- `dtb-project/project-rules/UI.md` — UI-/Design-Guideline (eine der Bereichs-Regeln, generiert von `dtb:generate-rules ui`; von `dtb:impl-review` als Review-Dimension geprüft). Bei etablierter Design-Sprache die maßgebliche Referenz; ihre Token-Assets liegen in `project-design/`
- `dtb-project/project-design/` — Importierbare Design-Assets (Design-Tokens als `*.css`/`*.json`, ggf. weitere), referenziert von `project-rules/UI.md`. Assets, kein Markdown-/Regel-Bucket; von `dtb:project-init` angelegt, leer wenn das Projekt keine geteilten Design-Assets hat
- `dtb-project/project-infrastructure/input/` — Drop-Zone für Infra-Dokumente (PDFs, Configs, Exports)
- `dtb-project/project-infrastructure/*.md` — Extrahierte Infra-Fakten (UPPER_SNAKE_CASE, generiert von `dtb:docs-extract`)
- `dtb-project/project-requirements/input/` — Drop-Zone für Anforderungs-Dokumente
- `dtb-project/project-strategy/input/` — Drop-Zone für Strategie-Dokumente
- `integrations/<vendor-name>/input/` — Drop-Zone für Vendor-/Integrations-Dokumente

## Conventions When Editing Skills

- Skill files are markdown with YAML frontmatter (`name`, `description`, `disable-model-invocation`, optional `argument-hint`, `allowed-tools`)
- Each skill lives in its own directory: `skills/dtb-<name>/SKILL.md`
- Templates use `[PLACEHOLDER]` syntax for values to be filled at runtime
- File paths in skills use forward slashes and are relative to the target project root
- Dates always use `YYYY-MM-DD` format, never relative terms
- WORKFLOW_STATUS.md: 1-line summaries with links only, no detail tables — details belong in session logs or test reports; status block is generated from artifacts (fixed template, placeholders only), context block is manual
- `plan.md` must contain a `## Progress` section (one checkbox per step N.M; flips are gated by the phase's checkpoint criteria, the commit SHA is written back at the phase-end commit as verification evidence) — format in `dtb-project/project-rules/DERIVED_STATE_RULES.md` §2
- Status is derived, never trusted from fields: read-side skills derive from artifacts and report conflicts (artifact wins)
- Spec size limits: `spec.md` and `plan.md` max 500 lines each (longer specs degrade AI processing quality)
- Pipeline metadata in frontmatter: `stage`, `after`, `next`, `consumes`, `produces`
- `workflow-status` reads pipeline frontmatter to auto-generate the flow visualization
- `dtb:impl-review` reads rules from `{config.paths.rules}/` as one of its three review dimensions
- Rückfragen ohne Informationsgewinn (Backlog-Eintrag, Slug, Scan-Liste, Lektion-Kandidat, Staging, Commit-Message, Nächste Phase …) are replaced by visible defaults with veto or a silent default with one display line — canon and assignment table: `skills/CLAUDE.md` → „Rueckfragen-Defaults (Veto-Form)", with the class per question point in its subsection „Drei Klassen je Frage-Stelle"; runtime text stays inline per skill. Criterion: revision cost of the consequence, not frequency of deviation
- Fach-Fragen fürs Meeting werden als `- [ ] [Fach] {Frage}` in `## Offene Punkte` erfasst (status-neutral — zählt NICHT für die Statusableitung) — Regel: `dtb-project/project-rules/DERIVED_STATE_RULES.md` §6
