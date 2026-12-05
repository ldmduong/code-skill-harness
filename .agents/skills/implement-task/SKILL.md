---
name: implement-task
description: Use when asked to implement a project task, pick the next task, resume work, or address recorded review findings.
---

# Implement a Task

Handle one task under the [one-session rule](../../../AGENTS.md#workflow-and-records). Confirm the target and acceptance criteria from the plan or request.

## 1. Intake and context

### Review gate

- Follow [implementation intake](../../../AGENTS.md#implementation-intake) to decide when a gate result still applies. If missing, run `python scripts/harness_cli.py gate <paths> --kind <category>` from the harness root before editing. Use target-relative paths and repeat `--kind` for each category.
- Use the [gate options](references/review-gate.md) for project memory and resume. Use `--self-check` for low-risk logic or API work with planned checks at intake and passing checks at close. Pass `--require-review` and add focused regression checks if coverage of affected core behavior or critical failures is uncertain.
- Follow the result. Use Lite for `lightweight` and Full for `review`. On `blocked`, stop and [record the decision needed](references/project-records.md#session-handoff). Honor pending review rounds.
- Use the [context pack](references/project-records.md#start-with-a-context-pack) when tracked work needs saved context you have not loaded. If you already read the handoff and relevant memory, reuse them and skip `start`. Keep memory read-only during ordinary work. Read only missing headings or ranges and refresh changed code ranges.

## 2. Lite workflow

Use Lite by default for low-risk work within five ordinary files and one session.

### Exploration budget

- Reuse intake search results. Use `rg` for missing paths or symbols.
- Limit initial reads and searches to three calls. State a concrete hypothesis, then run a focused reproduction before fixing a bug or check the acceptance criterion for other work. Record any blocker and missing evidence before further exploration.
- Reproduce with the existing test runner and fixtures when available. Use a focused test label and widen to the affected suites for final verification.

### Implementation and closeout

- Batch remaining required checks and final diff inspection in one shell call. Reuse passing checks already run against the final changes. Apply the [gate recheck rule](references/review-gate.md#scope-changes) to scope changes. Group any needed gate recheck with verification where practical.
- With `track_records: false`, reuse inline `memory_context` through closeout. Once the criteria and checks pass, report completion in the final reply. Skip separate status or confirmation calls, record initialization, `start`, record edits, and `finish`.
- With tracking, follow the [handoff update rules](references/project-records.md#session-handoff) at useful resumption points. Append [tracked closeout](references/project-records.md#verify-project-records) to the final verification call when practical.

## 3. Full workflow and pause

- Use [Full Workflow](references/full-workflow.md) when the gate or user requires it, or for substantial design, auth, database schema, infrastructure, or concurrency changes. Pass `--profile full` when requesting Full at intake or running record commands after escalation. Carry forward test evidence and use the [review contract](references/review-contract.md) to prepare the candidate.
- Follow the [handoff steps](references/project-records.md#session-handoff) when asked to pause or when context is low and the client lacks auto-compaction. Resume an otherwise Lite task in Lite.
