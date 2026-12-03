# Skill-harness

### Before you write

Keep reusable workflows in `.agents/skills/` and project records in `projects/<project>/`. Identify the target from the request or matching checkpoint and follow that repository's `AGENTS.md` and conventions. Use an applicable linked plan as the source of truth. A self-contained request can supply its own acceptance criteria.

Read affected symbols and relevant ranges first. Trace callers, tests, fixtures, configuration, exports, and stored formats the change touches. Check for broken callers, data loss, and exposure. For bugs, find all callers and fix the root cause once.

### Make the smallest complete change

- Reuse project code, then standard library or platform features, then installed dependencies. Prefer deletion and the smallest readable change that covers the requested behavior and edge cases. Add dependencies and abstractions only when required.
- Preserve unrelated work, existing interfaces, data formats, trust-boundary validation, error handling, security, accessibility, and required hardware calibration. Update affected callers and checks.
- Run the repository's checks. Add a focused test or assertion for new nontrivial behavior that existing checks miss. Document known shortcuts as `shortcut: <the limit>, <when to upgrade>`.

## Roles and workflow

Use [implement-task](.agents/skills/implement-task/SKILL.md) for implementation and its review gate to select Fast-track or Full Workflow. For standalone requests, use the relevant skill directly. Open only the skills and references the task calls for. The [Full Workflow role map](.agents/skills/implement-task/references/full-workflow.md#roles) covers the Orchestrator, Designer, Coder, and Reviewer.

- For a small, low-risk task, use any memory returned by the gate, edit, test, inspect the diff, and report in chat.
- With the Lite profile, use one pass for up to five ordinary files. Track work for a continuation, at least four files, or formal review. See the [checkpoint example](.agents/skills/implement-task/references/project-records.md#minimal-checkpoint) when tracking.

Default to one session. For up to five affected files, the main agent handles all roles unless an independent cross-check is needed. From six files, delegate only a role that benefits from separate work. Use authorized subagents and pass only relevant scope and evidence.

Use [security-review](.agents/skills/security-review/SKILL.md) for a dedicated audit requested by the user or required by the repository. Routine review checks the affected security controls in the diff.

## Track project work

Open the [project records guide](.agents/skills/implement-task/references/project-records.md) when saving or verifying records. Write a handoff only for unfinished work and store only verified, reusable observations in memory.

Reuse code, diffs, and memory entries already in the current context pack. Never repeat a read of an included range or entry, or open all of `checkpoint.md` or `memory.md` after the pack. Read only specific missing sections or lines. Refresh the affected range if its source changed since the pack.

## Maintain skills and report results

- Write skill instructions in English. Start each `SKILL.md` with YAML `name` matching its folder and a trigger-only `description`, under 35 words combined. Validate metadata and local links after edits.
- Reply in the user's language. Lead with the outcome, actual checks, and material gaps.
