---
name: implement-task
description: Use after the implementation gate selects tracked or Full work, or when resuming an unfinished tracked task.
---

# Implement a Task

Follow the gate's startup checklist. Confirm target and acceptance criteria from the request or linked plan.

## Intake

- Reuse the current gate. If absent, follow Implementation intake in the harness AGENTS.md. Read [gate options](references/review-gate.md) only for unresolved routing questions.
- Reuse inline memory and handoff. Read missing headings or changed source ranges. Keep each intake output below 10,000 characters combined. Form a hypothesis within three searches or reads, then reproduce the bug with the existing test runner.
- Escalate uncertain core coverage with `--require-review`. On `blocked`, [save the decision needed](references/project-records.md#session-handoff). Honor the two-round review limit.

## Lite

- Edit and batch final tests with diff inspection. Audit one valid case and a relevant edge case. Reuse passing checks for unchanged code.
- For `track_records: false`, report completion in chat. For tracked work, use the [record guide](references/project-records.md) to save resumable state and finish. Rerun the gate only when the scope band, module, or risk changes.

## Full

- For scoped Git text changes, use the startup `review` command. It runs required checks, snapshots the candidate, launches the independent Reviewer, and writes the review record. Include all task paths and the trusted starting revision. Poll a running review until completion.
- On `CHANGES_REQUESTED`, verify findings and fix within the two-round limit. After `APPROVED`, run `finish`. Reuse approval only while the candidate and checks match.
- Read [automated Git workflow](references/full-workflow.md#automated-git-workflow) for missing command details. Use the [manual review contract](references/review-contract.md) for non-Git, binary, or unsupported candidates.
- Save a [handoff](references/project-records.md#session-handoff) when pausing, blocked, or nearing context exhaustion. Use `--profile full` for record commands after escalation from Lite.
