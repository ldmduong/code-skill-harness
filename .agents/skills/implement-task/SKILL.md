---
name: implement-task
description: Implement and verify one project task. Use a lightweight Fast-track path for small, low-risk work and the full workflow for design, formal review, or work across sessions. Use when asked to implement a task, pick up the next task, resume a project, or address review findings.
---

# Implement a Task

Handle one task and apply the review gate before initializing project records. Open only the workflow selected below.

## Review gate

Run [`scripts/review_gate.py`](../../../scripts/review_gate.py) from the harness root with Python, the task's affected workspace-relative file paths, and a `--kind` for each applicable category. Use `logic`, `api`, `data`, or `security` for changes to behavior, interfaces, data models or formats, or security controls. Classify the change from the code and diff. Use `docs` for Markdown documentation, `typo` for wording corrections, or `format` for formatting only when the change has no effect on behavior, interfaces, data, or security. Include added and removed files. Exclude unrelated changes and harness bookkeeping in the target project's records.

```sh
python scripts/review_gate.py --kind docs README.md
```

- `review` selects the full workflow and triggers the Reviewer after implementation and checks. Logic, API, data, security, and changes to two or more distinct files always require review, including a documentation-only change across multiple files. An unclassified change requires review. Use `--require-review` when the full workflow or formal review is required by the user, repository, or task state.
- `lightweight` allows Fast-track when its other conditions are met. Inspect the final change and run the appropriate checks in-session.
- `blocked` means the task has reached the limit of three submitted rounds. Record the stop reason and use the full workflow's handoff.

Run the gate on the expected scope before edits. If an implementation's affected files are still unknown, require review until the scope can be classified. Recheck when the scope changes and before closing a Fast-track task, using the actual changed files and categories. When review becomes required, switch to the full workflow and follow its candidate evidence rules.

## Fast-track

Use Fast-track for a small, low-risk task with clear acceptance criteria that can be completed in one session, including when the user asks for this mode. Use the full workflow when requested or when the task involves architecture decisions, sensitive changes such as access control or irreversible migrations, work across sessions, or a required or pending formal review. Follow any applicable repository requirements.

1. Confirm the target, read its instructions and the affected code, and use the acceptance criteria from the request or applicable plan. Consult the matching checkpoint or relevant memory entries when they can affect the work.
2. Implement directly. Inspect the final changes and run the relevant checks in the same session. Complete the task only when it meets its criteria and the required checks pass. Report the actual results and gaps.
3. Skip the Designer, separate review round and snapshot, and `handoff.md`. Use `checkpoint.md` if the task is already tracked or a lasting record of the change and checks is useful. Use `memory.md` only for a verified observation that can guide future tasks. If you write project records, use the [project records guide](references/project-records.md) and verify with `--mode fast-track` before closing. A self-contained task can finish with its results in chat.

If scope grows, a required check stays blocked, or the task needs a later session, switch to the full workflow. Carry forward the changes and test evidence. If a formal review needs a baseline, use a verifiable starting revision or saved state and record any missing evidence.

## Full workflow

Load the [full implementation workflow](references/full-workflow.md) when the gate requires review or the task needs design or work across sessions. Load the [review contract](references/review-contract.md) when preparing or reviewing a candidate.
