---
name: implement-task
description: Use when asked to implement a project task, pick the next task, resume work, or address recorded review findings.
---

# Implement a Task

Handle one task under the [one-session rule](../../../AGENTS.md#roles-and-workflow).

Confirm the target and acceptance criteria from the applicable plan or request. Run the review gate before loading context or initializing records. For tracked work, load the [context pack](references/project-records.md#start-with-a-context-pack) when existing records can inform the task. Honor any pending review round.

Treat memory as read-only during ordinary work. Use the pack's inline `Hot` ranges, diff, and memory entries directly. Never reread an included range or entry, or open all of `memory.md` after the pack. Look up only missing headings or line ranges. Refresh an affected range if it changed after packing.

## Pause and resume

When asked to pause, or when a client without automatic compaction reports low context, use the [pause and handoff steps](references/project-records.md#session-handoff) while there is room to save progress.

## Review gate

From the harness root, run [`scripts/review_gate.py`](../../../scripts/review_gate.py) with Python, task paths relative to the target workspace, and `--kind` for each category, such as `docs`, `logic`, or `api`. Check planned scope before edits and actual scope when it changes or before closing Fast-track. See [gate options and examples](references/review-gate.md) for classification or escalation details.

Pass `--project <slug>` to check relevant memory on the same call. Use `--keyword` for request-specific terms, `--task` for a known task ID, and `--resume` when continuing a previous session. With no associated project, assess scope and risk directly. Use the installed profile or pass `--profile lite` on each harness command when selecting Lite for this task.

Use `--self-check` for low-risk logic or API work with clear automated checks. Use planned checks at intake and passing checks at close. For existing core behavior without verified coverage of the affected path and critical failures, pass `--require-review` and add focused regression checks.

- `lightweight` allows Fast-track for low-risk work with clear criteria that fits in one session. With `track_records: false`, use any inline `memory_context`, implement, test, inspect the diff, and report in chat. Skip `init_project.py`, `start`, record edits, and `finish`. Open a named memory section only if the gate left out a detail you need. Reuse the intake memory on the final gate check.
- `review` requires Full Workflow.
- `blocked` means a new submission would exceed two review rounds. Stop and [record the decision needed](references/project-records.md#session-handoff).

## Fast-track

Implement, inspect the final diff, and run the relevant checks in the same pass. Lite supports up to five ordinary files. When tracking is required, save a [rolling handoff](references/project-records.md#session-handoff) after the first meaningful edit and before tests or review. Use [tracked closeout](references/project-records.md#verify-project-records) after checks. Complete only when the criteria and required checks pass.

## Full workflow

Open the [full implementation workflow](references/full-workflow.md) when the gate requires formal review, the user requires it, or the task needs substantial design. Auth, database schema, infrastructure, and concurrency changes use this workflow. Use `--profile standard` on record commands when a Lite task escalates. For an otherwise Lite task that must pause, save a handoff and resume with Lite. Carry forward test evidence and open the [review contract](references/review-contract.md) when preparing a candidate.
