---
name: implement-task
description: Use when asked to implement a project task, pick the next task, resume work, or address recorded review findings.
---

# Implement a Task

Handle one task under the [one-session rule](../../../AGENTS.md#roles-and-workflow).

For an existing project, run [`python scripts/harness_cli.py start <project>`](references/project-records.md#start-with-a-context-pack) once. Use `--max-tokens 800` on resume. Read only missing record details and honor any pending review round. Confirm the target and acceptance criteria from the applicable plan or request. Run the review gate before initializing records.

Use the pack's inline `Hot` ranges, diff, and memory entries directly. Never reread an included range or entry, or open all of `checkpoint.md` or `memory.md` after the pack. Look up only missing headings or line ranges. Refresh an affected range if it changed after packing.

## Pause and resume

When asked to pause, or when a client without automatic compaction reports low context, use the [pause and handoff steps](references/project-records.md#session-handoff) while there is room to save progress.

## Review gate

From the harness root, run [`scripts/review_gate.py`](../../../scripts/review_gate.py) with Python, task paths relative to the target workspace, and `--kind` for each category, such as `docs`, `logic`, or `api`. Check planned scope before edits and actual scope when it changes or before closing Fast-track. See [gate options and examples](references/review-gate.md) for classification or escalation details.

Use `--self-check` for low-risk logic or API work with clear automated checks. Use planned checks at intake and passing checks at close. For existing core behavior without verified coverage of the affected path and critical failures, pass `--require-review` and add focused regression checks.

- `lightweight` allows Fast-track for low-risk work with clear criteria that fits in one session.
- `review` requires Full Workflow.
- `blocked` means a new submission would exceed two review rounds. Stop and [record the decision needed](references/project-records.md#session-handoff).

## Fast-track

Implement, inspect the final diff, and run the relevant checks in the same pass. Skip the Designer, separate review, and snapshot. Complete only when the criteria and required checks pass. Use the [Fast-track closeout](references/project-records.md#fast-track-closeout) when tracking work, saving verified memory, or closing a handoff. Otherwise, report checks and gaps in chat.

## Full workflow

Open the [full implementation workflow](references/full-workflow.md) when the gate requires review, a required check remains blocked, or the task needs design or another session. Carry forward test evidence and open the [review contract](references/review-contract.md) when preparing a candidate.
