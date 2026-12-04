---
name: implement-task
description: Use when asked to implement a project task, pick the next task, resume work, or address recorded review findings.
---

# Implement a Task

Handle one task under the [one-session rule](../../../AGENTS.md#workflow-and-records). Confirm the target and acceptance criteria from the plan or request.

## 1. Intake and context

### Review gate

- Run `python scripts/review_gate.py <paths> --kind <category>` from the harness root before loading task context, creating records, or editing. Use target-relative paths and repeat `--kind` for each category. Recheck when scope changes and before closing Lite.
- Use the [gate options](references/review-gate.md) for project memory and resume. Use `--self-check` for low-risk logic or API work with planned checks at intake and passing checks at close. Pass `--require-review` and add focused regression checks if coverage of affected core behavior or critical failures is uncertain.
- Follow the result. Use Lite for `lightweight` and Full for `review`. On `blocked`, stop and [record the decision needed](references/project-records.md#session-handoff). Honor pending review rounds.
- Load the [context pack](references/project-records.md#start-with-a-context-pack) when tracked work needs saved context. Reuse inline code, diff, and memory. Keep memory read-only during ordinary work. Read only missing headings or ranges and refresh changed code ranges.

## 2. Lite workflow

Use Lite by default for low-risk work within five ordinary files and one session.

### Exploration budget

- Start with the repo map in `AGENTS.md`. If it is missing and Python discovery is needed, run `python scripts/repo_map.py <workspace>` once.
- Limit initial reads and searches to three calls. State a concrete hypothesis, then run a focused reproduction before fixing a bug or check the acceptance criterion for other work. Record any blocker and missing evidence before further exploration.

### Implementation and closeout

- Implement, run relevant checks, and inspect the final diff in one pass. Complete only when the criteria and required checks pass.
- With `track_records: false`, reuse inline `memory_context` through closeout. Skip record initialization, `start`, record edits, and `finish`. Report in chat.
- With tracking, save a [rolling handoff](references/project-records.md#session-handoff) after the first meaningful edit and before tests or review. Run [tracked closeout](references/project-records.md#verify-project-records) after checks.

## 3. Full workflow and pause

- Use [Full Workflow](references/full-workflow.md) when the gate or user requires it, or for substantial design, auth, database schema, infrastructure, or concurrency changes. Pass `--profile full` when requesting Full at intake or running record commands after escalation. Carry forward test evidence and use the [review contract](references/review-contract.md) to prepare the candidate.
- Follow the [handoff steps](references/project-records.md#session-handoff) when asked to pause or when context is low and the client lacks auto-compaction. Resume an otherwise Lite task in Lite.
