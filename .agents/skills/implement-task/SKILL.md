---
name: implement-task
description: Implement one project task, verify its acceptance criteria, and track its checkpoint, review, and handoff. Use when asked to implement a task, pick up the next task, resume a project, or address review findings.
---

# Implement a Task

Each run handles one task or one group of findings for the same task. Keep enough evidence for the next session to resume.

## Project records

Keep project records under `projects/<project>/` in Skill-harness. Identify the target repository from the request or the project checkpoint. Apply its repository instructions before editing.

| File | Purpose | Who updates it |
| --- | --- | --- |
| Optional `plan.md` or linked plan | Tasks, dependencies, and acceptance criteria | The plan owner. This skill may update an existing status cell in the harness's local plan. |
| `checkpoint.md` | Current state, verification evidence, and task history | `implement-task` |
| `code-review.md` | Review rounds and findings | `review-code` records verdicts and closes findings. `implement-task` may mark a finding `fixed` or `disputed` and record its resolution. |
| `handoff.md` | The latest session summary and next action | `implement-task` |
| `memory.md` | Verified decisions, discoveries, and pitfalls useful across tasks | `implement-task` |

If a plan applies to the task, resolve it from the path in the request, the checkpoint's plan link, then the project's local `plan.md`. Resolve relative links from the document that contains them. Use the applicable plan as the source of truth and record the task ID or source section in the checkpoint. For a self-contained request without an applicable plan, use the request as the source of scope and acceptance criteria. Record the source and criteria in the checkpoint and assign a local task ID if needed. Reuse the same ID on resume.

Initialize missing or empty checkpoint, review, and handoff records from the [templates](templates/) when needed. Fill them with observed data only. Use the plan template only when asked for a plan scaffold. Ask for missing information when the task depends on an unavailable plan or its scope or acceptance criteria are unclear.

## Task states

```text
todo -> in_progress -> in_review -> done
                       ^     |
                       |     v
                   changes_requested

Any active state may be blocked with a reason and a condition for resuming.
```

Keep a task in `in_review` while a matching review is pending. Set it to `done` only after the reviewed candidate and the current task changes match, required checks pass, and the matching review is `APPROVED`.

## Task loop and stop conditions

Choose one goal and plan the next step. Act on that step, observe the result, verify it against the acceptance criteria, and remember the evidence in the checkpoint. Repeat only when there is a concrete next action within scope and the run's limits allow it.

- **Complete:** The required checks pass, the approval matches the current task, review round, and candidate, and the completion rules in step 7 are met.
- **Wait for review:** Keep `in_review` while the candidate or matching verdict is pending. Record what is needed to resume.
- **Stop unfinished:** If progress is blocked, another review would exceed the three-round limit, or an applicable run limit is reached, stop further implementation and record the reason and resume condition. Use `blocked` when the limit or blocker prevents further work. A pending review can remain `in_review`. Preserve the checkpoint and write the handoff.

Record any time, token, or tool-call limits supplied for the run. Use observed usage when available and flag any limit you cannot measure. Treat limits as reasons to stop, separate from the evidence needed to mark the task done.

## Workflow

### 1. Load context

Read the current request, handoff, checkpoint, relevant review entries, and the applicable plan section if present. Confirm the task, target workspace, and current code before acting. Use the latest request and observed workspace state to resolve conflicts. Record material disagreements in the handoff.

### 2. Select one task

- Honor an explicit task or finding from the user.
- Otherwise, resume the active task in the checkpoint with its recorded scope and acceptance criteria. Continue implementation for `in_progress`, address findings for `changes_requested`, and resume from step 6 for `in_review`. Keep a pending review on the task; it does not move selection to the next `todo` item.
- When the checkpoint points to a `blocked` task, check its recorded resume condition. If it is met, continue from the first unfinished step. Otherwise, report the blocker and use the handoff.
- When there is no active task, prioritize an open Critical or High finding tied to the current project and a real task, then the first `todo` task whose dependencies are complete.
- Record the selected task, its state, and its start or resume point in the checkpoint. Keep a task already waiting for review in `in_review`.

### 3. Understand the change

If the project has a `memory.md`, search its headings by component, symbol, or symptom. Open only matching entries, then check their repository and conditions. Skip superseded entries and check the source against the current checkout before acting. Use the current request, repository instructions, and source plan to resolve conflicts.

Read and trace the relevant code. Use `read-code` if available. Record the goal, task source, acceptance criteria, and likely affected files in the checkpoint. Before editing, preserve a baseline for the task files using the [review contract](references/review-contract.md#file-snapshots) if a commit range may be unavailable or include unrelated work. Extend the baseline before editing newly identified files. Break a large task into smaller steps there and raise any proposed plan changes in the handoff.

### 4. Implement

Stay within the selected task. Record useful out-of-scope findings separately in the checkpoint. Follow the repository's conventions, use a task or finding ID in commit messages when committing, and update the checkpoint after meaningful progress so the next session can resume.

When the task adds or changes a deliberate `shortcut:`, record its file and line, known limit, and the condition for revisiting it in that task's checkpoint. Carry it into the handoff if it affects the next action.

### 5. Observe and verify

Use the repository's tests, lint, and type checks as relevant. Record the commands, the code state tested, and actual results, including failures and checks that could not run. If a required check fails or cannot run and you cannot resolve it within the task, mark the task `blocked`, record the reason and how to resume, and go to the handoff.

### 6. Submit or resume review

- Use the [review contract](references/review-contract.md) to identify the candidate as a full commit range or a file snapshot. Use a snapshot for uncommitted changes or a workspace without Git. If material needed to verify the candidate is missing, record what is needed to resume.
- When resuming an `in_review` task with a pending submission, match the round and candidate against the current task changes. If they match and a verdict is recorded, go to step 7. If they match and no verdict is recorded, keep the submission pending. If the candidate changed, rerun affected checks before submitting the replacement.
- If the reviewer is unavailable or `review-code` has no usable instructions, leave the task `in_review` and record the pending review in the handoff. An unsubmitted request does not consume a round.
- Before a new submission, check the number of rounds already submitted. If a fourth round would be needed, mark the task `blocked` and record the decision needed in the handoff. Otherwise, record the task, round, candidate, changed files, and test results in the checkpoint. Send them to `review-code` with the acceptance criteria. For changes to authentication, untrusted input, secrets, or file or network access, use `security-review` if available and record any required security check that is still pending.

### 7. Act on the review

- Use a recorded verdict only if its task ID, round, and commit range or snapshot ID match the pending review. Recheck the current task files against the submitted candidate and check for task changes outside it. If the candidate or acceptance criteria changed, keep the task `in_review`, rerun affected checks, and request a fresh review.
- Set `done` when the matching verdict is `APPROVED`, the required checks pass, and no Critical or High finding for this task remains `open`, `fixed`, or `disputed`. Update the checkpoint and any existing status cell in the local harness plan.
- For `CHANGES_REQUESTED`, close the pending round in the checkpoint and set the task to `changes_requested`. Mark resolved findings `fixed` with evidence, or `disputed` with the reason. Repeat verification and submit a new review round. Only the reviewer closes findings.

### 8. Remember and write the handoff

Refresh `handoff.md` at the end of the session, including when blocked or waiting for review. Record the task and state, branch or candidate if known, what changed, why work stopped, and one concrete next action if work remains. Include unresolved blockers or plan questions. Keep detailed history and test evidence in the checkpoint.

After verification, save an observation in `memory.md` only when it can guide a future task. Use `## <Decision, Discovery, or Pitfall> | <Searchable topic>` and record the takeaway, applicable repository and conditions, and evidence such as a file and revision, test, or recorded decision. Create the file if needed for the first entry. Update a matching entry in place or mark it superseded if its history matters. Keep task progress in the checkpoint and omit secrets, raw logs, and unverified conclusions from memory.
