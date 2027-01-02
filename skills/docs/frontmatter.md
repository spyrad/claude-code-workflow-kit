## Frontmatter (Pflichtfelder)

Every skill file must have YAML frontmatter with these fields:

```yaml
---
name: dtb:<skill-name>
description: >-
  Use when: "<trigger phrases>". <English summary of what the skill does>.
  [Use proactively when <condition>.] [Not for <neighbouring case> (that is dtb:<other-skill>).]
disable-model-invocation: true
allowed-tools: Read, Write, Glob, Grep, Bash   # subset as needed
pipeline:
  stage: idea | capture | planning | implementation | execution | development | session | monitoring | setup | greenfield
  after: [dtb:<predecessor>]  # list, or null if entry point
  next: [dtb:<successor>]     # list, or null if terminal
  consumes: [features/*/spec.md]   # artifacts read by this skill (features/*/{spec,plan,bug,task}.md, etc.)
  produces: [features/*/plan.md]   # artifacts written by this skill
---
```

### Field details

- **name**: `dtb:<kebab-case-name>` — must match directory name without `dtb-` prefix
- **description**: starts with `Use when:` trigger phrases (German), followed by one English sentence on what the skill does; optionally one `Use proactively when …` sentence for skills the model should start unprompted; if the skill overlaps a neighbouring skill, add one `Not for … (that is dtb:X).` sentence — a case no kit skill covers is named without the parenthesis. Details that do not distinguish the skill from a neighbour (modes, columns, output layout) belong in the body, not here. For skills with `disable-model-invocation: false` the description is at most 350 characters, measured on the folded text (line breaks and indentation count as one space) — these descriptions load into every session of every target project; 350 is a kit measure, not a platform limit. Whoever switches `disable-model-invocation` to `false` checks the length in the same change.
- **disable-model-invocation**: `true` unless the skill should be auto-triggered by the model
- **allowed-tools**: comma-separated list of tools the skill is permitted to use
- **pipeline**: declares where the skill sits in the workflow pipeline (see below)

**Machine check:** `scripts/lint-skills.py` is the checking instance for the unambiguous rules of
this section — required fields, `name` = directory, `Use when:` prefix, `after`/`next` as list or
null, edge targets exist, counter-edges, `stage` in the enum, description length, and `Bash` in
`allowed-tools` whenever the body has a ```` ```bash ```` block or a worktree guard anchor
(`## Worktree-Guard`, `**Teil-Guard (Worktree):**`), and no `$0`–`$9` in the body: Claude Code replaces
them with the words of the skill's arguments, even in code blocks. Write `$(2)` in awk and `${1}` in
Bash; a backslash only protects the loaded text, not the file read by reference. CI
(`.github/workflows/lint-skills.yml`) runs
it with its self-test on pull requests and on pushes to `master`; the job name `lint` is the
required check on GitHub and must not be renamed. **Counter-edges are a rule:** every `next`
entry needs the matching `after` entry in the target skill and vice versa; a deliberately one-way
edge goes into `EDGE_EXCEPTIONS` in the script, with a reason. **Part files** (`*.md` next to
`SKILL.md`): a link without file, a relative `.md` link in any other form than `(name.md)`, a file that no links
lead to from `SKILL.md`, and frontmatter in a part are errors; the
`Bash` rule reads `SKILL.md` and parts together, `$0`–`$9` only `SKILL.md` (see „Skill aufteilen"). **Author guide**
(`skills/CLAUDE.md` and the pages in `skills/docs/`): an entry above its size limit (`GUIDE_MAX_BYTES`, counted without
CR), an `@` import of a `.md` file in the entry, a link to a missing page, a relative `.md` link in any other form than `(docs/name.md)` in the entry or `(name.md)`
on a page, a page the entry does not link directly, and pages without the entry are errors. Whoever changes a rule in this
section changes the script and its self-test (`scripts/tests/`) in the same change.

**Couplings between skills:** the same script keeps two registers. `ANCHORS` lists every text a skill
looks up in another skill at runtime before it follows that skill's rules by reference (its structure
check): reader, target, sharpness (`zeile`, `anfang` or `text`, as the reader searches; `feature-fast`
searches unanchored, its entries are deliberately stricter), anchor, reason.
A missing anchor is an error at the target; an entry whose reader no longer names the anchor is a
warning. The target is the `SKILL.md`; an entry may name a part file instead (`dtb:name/teil.md`) and then
counts only there. A reader's part files count as its text. `BLOCKS` lists the blocks that must be identical in several files (worktree guard including the
template in [parallele-sessions.md](parallele-sessions.md), "In Worktrees") and compares each with its reference. **A new structure check needs one
`ANCHORS` entry per anchor in the same change.** The lint recognises a structure check by the text
„Anker fehlt" and reports a skill that has one but no entry at all; it does not notice an additional
anchor in a skill that is already listed. Existence and equality only — whether the text below an anchor
still fits its reader stays manual work („Kopplungs-Hinweise" in [mechanik-regeln.md](mechanik-regeln.md)).

### Pipeline block

| Field | Type | Description |
|-------|------|-------------|
| `stage` | enum | Workflow phase: `idea`, `capture`, `planning`, `implementation`, `execution`, `development`, `session`, `monitoring`, `setup`, `greenfield` |
| `after` | list/null | Predecessor skills (`[dtb:<name>, …]`) or `null` if entry point — a **list** even with a single element (`dtb:project-health` lints every element) |
| `next` | list/null | Successor skills (`[dtb:<name>, …]`) or `null` if terminal — same list rule |
| `consumes` | list | Artifact patterns this skill reads (e.g. `features/*/spec.md`, `INBOX.md`) |
| `produces` | list | Artifact patterns this skill writes (e.g. `features/*/plan.md`) |

### Artifact status values (Derived State)

Status is **derived from artifacts**, not maintained in fields — rules in
`dtb-project/project-rules/DERIVED_STATE_RULES.md` (single source; read-side skills must
reference it instead of implementing their own logic). Status fields/columns are derived
displays synced by `dtb:workflow-checkpoint`. `IMPL_STATUS_*.md` is abolished.

Changes live in `features/<slug>/` folders (kebab-case slug, fixed filenames). Status derives from
which files are present + `plan.md` `## Progress` (see `DERIVED_STATE_RULES.md`).

| File in `features/<slug>/` | Status values (derivation source) |
|----------------------------|-----------------------------------|
| `spec.md` | Derived: Spezifiziert, Geplant, In Arbeit, Fertig zum Testen (from `plan.md` `## Progress` checkboxes). Explicit only: Abgenommen, Abgeschlossen, Pausiert |
| `plan.md` | Head status field = **review evidence only**, exactly two values `Entwurf`/`Reviewed`, defined as the `**Status:**` line within the first 10 lines; sole writer is `dtb:plan-review` (writes on every verdict; manual flip needs an `(manuell {date}: …)` note) — canon in `DERIVED_STATE_RULES.md` §7. Progress via mandatory `## Progress` section (one checkbox per step N.M; flips gated by checkpoint criteria, SHA written back at phase-end commit — verification evidence, §2) |
| `bug.md` | Derived from `## Fix-Schritte` checklist: Offen, Analysiert, In Arbeit, Behoben. Explicit only: Pausiert, Abgenommen (§1.2/§1.5) |
| `task.md` | Derived from `## Schritte` checklist: Offen, In Arbeit, Erledigt. Explicit only: Pausiert, Abgenommen (§1.2/§1.5) |
| `INBOX.md` entries | Offen, In Arbeit, Ausgearbeitet, Verworfen (maintained by idea skills) |
