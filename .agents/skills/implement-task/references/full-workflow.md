# Full implementation workflow

Read the [project records guide](project-records.md) when opening or saving task records. Use the [one-session rule](../../../../AGENTS.md#roles-and-workflow) and perform only the roles the task needs. When delegating, send the target, scoped assignment, acceptance criteria, and relevant evidence.

## Roles

| Role | Primary skills | Supporting skills | Responsibility and output |
| --- | --- | --- | --- |
| Orchestrator | [implement-task](../SKILL.md) | [read-code](../../read-code/SKILL.md) when context needs verification | Select one task, pass work between roles, maintain the rolling handoff and coordinate formal review. |
| Designer | [system-design](../../system-design/SKILL.md) | [read-code](../../read-code/SKILL.md) for the existing system, [doc-coauthoring](../../doc-coauthoring/SKILL.md) for specs, [guided-learning](../../guided-learning/SKILL.md) for a guided design discussion | Return the design, trade-offs, scope, and acceptance criteria. Update the plan when requested. |
| Coder | [read-code](../../read-code/SKILL.md) and the relevant specialist skill | [backend](../../backend/SKILL.md), [frontend-design](../../frontend-design/SKILL.md), [devops](../../devops/SKILL.md), [mcp-builder](../../mcp-builder/SKILL.md), [webapp-testing](../../webapp-testing/SKILL.md), [theme-factory](../../theme-factory/SKILL.md), or [web-artifacts-builder](../../web-artifacts-builder/SKILL.md) | Implement the assigned task in the target repository. Return the changes, review candidate, and actual check results. |
| Reviewer | [review-code](../../review-code/SKILL.md) | [read-code](../../read-code/SKILL.md) to trace behavior, [webapp-testing](../../webapp-testing/SKILL.md) for browser evidence | Review the exact candidate and write evidence, findings, and the verdict to `code-review.md`. |

## Task states

```text
todo -> in_progress -> in_review -> done
                       ^     |
                       |     v
                   changes_requested

Any active state may be blocked with a reason and a condition for resuming.
```

In the full workflow, keep a task in `in_review` while a matching review is pending. Set it to `done` only after the reviewed candidate and the current task changes match, required checks pass, and the matching review is `APPROVED`. A tracked Fast-track task moves from `in_progress` to `done` after the same-session checks pass and the acceptance criteria are met.

## Task loop and stop conditions

In the full workflow, choose one goal and plan the next step. Act on that step, observe the result, verify it against the acceptance criteria, and remember the evidence in the rolling handoff. Repeat only when there is a concrete next action within scope and the run's limits allow it.

- **Complete:** The required checks pass, the approval matches the current task, review round, and candidate, and the completion rules in step 7 are met.
- **Wait for review:** Keep `in_review` while the candidate or matching verdict is pending. Record what is needed to resume.
- **Stop unfinished:** If progress is blocked, a second review requests changes, or an applicable run limit is reached, stop further implementation and record the reason and resume condition. Use `blocked` when the limit or blocker prevents further work. A pending review can remain `in_review`. Preserve the rolling handoff and write the handoff.

Record any time, token, or tool-call limits supplied for the run. Use observed usage when available and flag any limit you cannot measure. Treat limits as reasons to stop, separate from the evidence needed to mark the task done.

## Workflow

### 1. Load context

Use the plan or request for criteria and the review record for prior verdicts. Start with the current request and the [context pack](project-records.md#start-with-a-context-pack). On resume, open the matching task section, handoff, plan, or review entries for task details the pack does not supply. Confirm the task, target workspace, and current code before acting. Use the latest request and observed workspace state to resolve conflicts. Record material disagreements in the rolling handoff.

### 2. Select one task

- Honor an explicit task or finding from the user.
- Otherwise, resume the active task in the rolling handoff with its recorded scope and acceptance criteria. Continue implementation for `in_progress`, address findings for `changes_requested`, and resume from step 6 for `in_review`. Keep a pending review on the task; it does not move selection to the next `todo` item.
- When the rolling handoff points to a `blocked` task, check its recorded resume condition. If it is met, continue from the first unfinished step. Otherwise, report the blocker and use the handoff.
- When there is no active task, prioritize an open Critical or High finding tied to the current project and a real task, then the first `todo` task whose dependencies are complete.
- Record the selected task, its state, and its start or resume point in the rolling handoff. Keep a task already waiting for review in `in_review`.

### 3. Understand the change

Use the context pack's memory headings to find relevant entries. Check their repository, conditions, and evidence against the current checkout before acting. Use the current request, repository instructions, and source plan to resolve conflicts.

Read and trace the relevant code. Use [read-code](../../read-code/SKILL.md) when needed. Handle unresolved architecture decisions in the Designer role before implementation. Confirm the goal and criteria from the request or plan. Keep the handoff to the completed work, affected files, and next action. Before editing, preserve a baseline for the task files using the [review contract](review-contract.md#file-snapshots) if a commit range may be unavailable or include unrelated work. Extend the baseline before editing newly identified files. Break a large task into smaller steps there and raise any proposed plan changes in the handoff.

### 4. Implement

Stay within the selected task. Report useful out-of-scope findings separately. Follow the repository's conventions, use a task or finding ID in commit messages when committing, and overwrite the handoff after meaningful edits and before tests or review.

When the task adds or changes a deliberate `shortcut:`, record its file and line, known limit, and the condition for revisiting it in that task's log. Carry it into the handoff if it affects the next action.

### 5. Observe and verify

Use the repository's tests, lint, and type checks as relevant. Record the commands, the code state tested, and actual results, including failures and checks that could not run. If a required check fails or cannot run and you cannot resolve it within the task, mark the task `blocked`, record the reason and how to resume, and go to the handoff.

### 6. Submit or resume review

- Use the [review contract](review-contract.md) to identify the candidate as a full commit range or a file snapshot. Use a snapshot for uncommitted changes or a workspace without Git. If material needed to verify the candidate is missing, record what is needed to resume.
- When resuming an `in_review` task with a pending submission, match the round and candidate against the current task changes. If they match and a verdict is recorded, go to step 7. If they match and no verdict is recorded, keep the submission pending. If the candidate changed, rerun affected checks before submitting the replacement.
- If the reviewer is unavailable or `review-code` has no usable instructions, leave the task `in_review` and record the pending review in the handoff. An unsubmitted request does not consume a round.
- Before a new submission, run the [review gate](../SKILL.md#review-gate) with `--require-review` and `--submitted-rounds` set to the number already submitted for this task. Count distinct rounds from the review record, including pending submissions. A prepared candidate is not a submitted round. If the gate returns `blocked`, mark the task `blocked` and record the decision needed in the handoff. If it returns `review`, submit the task, candidate, files, test results, and acceptance criteria to the Reviewer role and record the round and candidate in the review record and set the handoff to in_review.
- Run [review-code](../../review-code/SKILL.md) in the same session by default and add `**Review mode:** self-review` to the review entry in `code-review.md`. Apply the one-session rule when deciding whether to delegate. If the user or repository requires independent review, or a concrete risk requires an independent cross-check, use an authorized reviewer. Keep the task pending if that review is unavailable.

Route security-sensitive diffs to `review-code` for the usual candidate review. Use the dedicated [security-review](../../security-review/SKILL.md) for an explicitly requested audit or an applicable repository requirement, typically on a release candidate. Record the results and any pending required checks if the audit is part of this task's acceptance criteria.

### 7. Act on the review

- Use a recorded verdict only if its task ID, round, and commit range or snapshot ID match the pending review. Recheck the current task files against the submitted candidate and check for task changes outside it. If the candidate or acceptance criteria changed, keep the task `in_review`, rerun affected checks, and request a fresh review.
- Set `done` when the matching verdict is `APPROVED`, the required checks pass, and no Critical or High finding for this task remains `open`, `fixed`, or `disputed`. Update the rolling handoff and any existing status cell in the local harness plan.
- For `CHANGES_REQUESTED`, close the pending round in the rolling handoff and run the review gate with the updated count before making another fix. If the gate returns `blocked`, record the blocked state, candidate, and unresolved findings in the rolling handoff, then [close the session](#8-close-the-session) with the decision needed from the user. Otherwise set the task to `changes_requested`, make the fixes, and mark findings `fixed` with evidence or `disputed` with the reason. Repeat verification and submit the next review round. Only the reviewer closes findings.

### 8. Close the session

Apply the [session handoff rule](project-records.md#session-handoff). Write a handoff when work remains at the end of the session, including when blocked, out of time or context, or waiting for review or user input. On completion, mark the current handoff done. Keep detailed candidate and test evidence in the review record.

Run the [Full Workflow closeout](project-records.md#verify-project-records) with a one-sentence summary and reuse the checks run on the candidate. Use the pause closeout while work remains.
