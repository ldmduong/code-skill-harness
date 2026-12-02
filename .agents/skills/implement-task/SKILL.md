---
name: implement-task
description: Use when asked to implement a project task, pick the next task, resume work, or address recorded review findings.
---

# Implement a Task

Handle one task and apply the review gate before initializing project records. Open only the workflow selected below.

For an existing project, run the [context pack](references/project-records.md#start-with-a-context-pack) once at session start. When resuming, use `--max-tokens 800` for that call to include handoff details and eligible code. Use the current request and confirm any record details needed before acting.

## Pause and resume

On a client without automatic history compaction, pause when the client reports low context while there is still room to save progress. Use the same steps when the user asks to pause.

- **Pause with work remaining.** Update `checkpoint.md` with the current task ID, target workspace, acceptance criteria, completed work, and actual check results. Follow the [session handoff rule](references/project-records.md#session-handoff) to record why work stopped and the next concrete action. Run the [record verifier](references/project-records.md#verify-project-records) with `--require-handoff`. Give the user the project slug and task ID for the new chat.
- **Resume in a new chat.** Start with the context pack and confirm the task, target, and next unfinished step. Open checkpoint or handoff sections for any acceptance criteria, checks, or decisions missing from the pack. Reuse check results that still match the code. Honor any pending review and its recorded round.

## Review gate

Run [`scripts/review_gate.py`](../../../scripts/review_gate.py) from the harness root with Python, the task's affected workspace-relative paths, and a `--kind` for each applicable category. Include added and removed files. Exclude unrelated changes and harness project records. Use `logic` for behavior and `api` for interface changes. Use `schema` (or the existing `data` category) for changes to data models or persisted formats, `architecture` for structural design changes, and `security` for changes to security controls. Use `docs`, `typo`, or `format` for changes limited to Markdown documentation, wording, or formatting.

Pass `--self-check` for a low-risk logic or API change when automated checks cover its acceptance criteria. Use the planned checks before editing and their passing results for the final gate.

Before choosing Fast-track for a change to existing core behavior, confirm that existing automated tests cover the affected path and its critical failure cases. If that coverage is missing or cannot be verified, pass `--require-review` and use Full Workflow regardless of file count. Add focused regression tests and include their results in the formal review.

```sh
python scripts/review_gate.py --kind api --self-check app.py test_app.py
```

- `review` selects Full Workflow for four or more distinct files, schema, architecture, or security changes, unknown scope, unclassified changes, or logic/API work without a confirmed self-check. Use `--require-review` when the user, repository, or task state requires Full Workflow or formal review.
- `lightweight` allows Fast-track for up to three files when its other conditions are met.
- `blocked` means both review rounds have been submitted and a new submission would exceed the limit. Stop and record the decision needed from the user in `handoff.md`.

Run the gate on the expected scope before edits. If an implementation's affected files are still unknown, require review until the scope can be classified. Recheck when the scope changes and before closing a Fast-track task, using the actual changed files and categories. When review becomes required, switch to the full workflow and follow its candidate evidence rules.

## Fast-track

Use Fast-track by default when the gate allows it and the task is low-risk, has clear acceptance criteria, and fits in one session. Use Full Workflow when the work needs to span sessions or the user or repository requires it.

1. Confirm the target, read its instructions and the affected code, and use the acceptance criteria from the request or applicable plan. Follow the context pack to relevant checkpoint details or memory entries when they can affect the work.
2. The Coder makes the change, runs the relevant tests, and checks the final diff against the acceptance criteria in the same pass. Complete the task only when the criteria and required checks pass. Report the actual results and gaps.
3. Skip the Designer, separate review round, and snapshot. Update `checkpoint.md` if the task is already tracked or its progress is worth keeping. Update `memory.md` only for a verified observation that can guide future tasks. Follow the [session handoff rule](references/project-records.md#session-handoff) when closing a resumed task. If records need an update, initialize the missing records you need, make the edits, and then run the record verifier with `--mode fast-track`. When the task needs no record edits, report the results in chat and skip record verification.

If the gate requires review, a required check stays blocked, or the task needs a later session, switch to Full Workflow. Carry forward the changes and test evidence. If the review needs a baseline, use a verifiable starting revision or saved state and record any missing evidence.

## Full workflow

Load the [full implementation workflow](references/full-workflow.md) when the gate requires review or the task needs design or work across sessions. Load the [review contract](references/review-contract.md) when preparing or reviewing a candidate.
