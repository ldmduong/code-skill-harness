# Full implementation workflow

For a scoped Git text candidate, follow the gate's startup checklist or jump to [automated Git workflow](#automated-git-workflow). Read the manual workflow and [review contract](review-contract.md) for unsupported candidates or missing details. Open the [record guide](project-records.md) when a pause or record update needs it. Use the [one-session rule](../../../../AGENTS.md#workflow-and-records).

## Roles

| Role | Primary skills | Supporting skills | Responsibility and output |
| --- | --- | --- | --- |
| Orchestrator | [implement-task](../SKILL.md) | [read-code](../../read-code/SKILL.md) when context needs verification | Select one task, pass work between roles, maintain the rolling handoff and coordinate formal review. |
| Designer | [system-design](../../system-design/SKILL.md) | [read-code](../../read-code/SKILL.md) for the existing system, [doc-coauthoring](../../doc-coauthoring/SKILL.md) for specs, [guided-learning](../../guided-learning/SKILL.md) for a guided design discussion | Return the design, trade-offs, scope, and acceptance criteria. Update the plan when requested. |
| Coder | [read-code](../../read-code/SKILL.md) and the relevant specialist skill | [backend](../../backend/SKILL.md), [frontend-design](../../frontend-design/SKILL.md), [devops](../../devops/SKILL.md), [mcp-builder](../../mcp-builder/SKILL.md), [webapp-testing](../../webapp-testing/SKILL.md), or [web-artifacts-builder](../../web-artifacts-builder/SKILL.md) | Implement the assigned task in the target repository. Return the changes, review candidate, and actual check results. |
| Reviewer | [workflow-review](../../workflow-review/SKILL.md) | [read-code](../../read-code/SKILL.md) for missing targeted evidence | Return findings and a verdict for the exact candidate from a fresh context. The Orchestrator records the result in `code-review.md`. |

## Task states

```text
todo -> in_progress -> in_review -> done
                       ^     |
                       |     v
                   changes_requested

Any active state may be blocked with a reason and a condition for resuming.
```

In the full workflow, keep a task in `in_review` while a matching review is pending. Set it to `done` only after the reviewed candidate and the current task changes match, required checks pass, and the matching review is `APPROVED`. A tracked Lite task moves from `in_progress` to `done` after the same-session checks pass and the acceptance criteria are met.

## Task loop and stop conditions

In the full workflow, choose one goal and plan the next step. Act, verify the result against the acceptance criteria, and save resumable progress when an event warrants a [handoff update](project-records.md#session-handoff). Repeat only while a concrete next action remains within scope and the run's limits allow it.

- **Complete:** The required checks pass, the approval matches the current task, review round, and candidate, and the completion rules in step 7 are met.
- **Wait for review:** Keep `in_review` while the candidate or matching verdict is pending. Record what is needed to resume.
- **Stop unfinished:** If progress is blocked, a second review requests changes, or an applicable run limit is reached, stop further implementation and record the reason and resume condition. Use `blocked` when the limit or blocker prevents further work. A pending review can remain `in_review`. Preserve the rolling handoff and write the handoff.

Record any time, token, or tool-call limits supplied for the run. Use observed usage when available and flag any limit you cannot measure. Treat limits as reasons to stop, separate from the evidence needed to mark the task done.

## Automated Git workflow

Use the startup checklist returned by `gate --project <slug> --auto-start`. Preserve the starting revision and task paths. For scoped text files, submit and verify the candidate in one command.

```sh
python scripts/harness_cli.py review --project my-app --task FIX-1 --workspace /path/to/repo \
  --request "Restore restart and preserve saved files." --base HEAD \
  --path src/app.py --path tests/test_app.py --check pytest "python -m pytest tests/test_app.py"
python scripts/harness_cli.py finish my-app
```

Use `HEAD` only when it represents the starting state on the submitted paths. Repeat `--path` and `--check` as needed. Use the applicable plan or request for acceptance criteria. A saved Goal supplies criteria when `--request` is omitted. Supplied checks run against the snapshot before launching a fresh read-only Codex Reviewer. The CLI stores the snapshot, diff, and Reviewer trace in the checkout's local Git metadata and appends the verdict to the project review record. On approval, `finish` validates the records, transcript, and candidate and marks the handoff done in one call. If review is pending or the task is blocked, pause with `finish --records-only --require-handoff`.

One automated review may run per checkout. If the shell returns a session handle, poll that session until it exits. Retrying the latest recorded snapshot with the same criteria, constraints, and checks returns its verified verdict and transcript. If a forced termination leaves the checkout locked, confirm that the review command and Reviewer have exited before removing the empty `review.lock` directory at the path reported by the CLI.

Use the manual workflow below for non-Git candidates, binary files, or a task baseline unavailable as a Git revision.

## Manual workflow

### 1. Load context

Use the plan or request for criteria and the review record for prior verdicts. Start with the current request and the [context pack](project-records.md#start-with-a-context-pack). On resume, open the matching task section, handoff, plan, or review entries for task details the pack does not supply. Confirm the task, target workspace, and current code before acting. Use the latest request and observed workspace state to resolve conflicts. Record material disagreements in the rolling handoff.

### 2. Select one task

- Honor an explicit task or finding from the user.
- Otherwise, resume the active task in the rolling handoff with its recorded scope and acceptance criteria. Continue implementation for `in_progress`, address findings for `changes_requested`, and resume from step 6 for `in_review`. Keep a pending review on the task; it does not move selection to the next `todo` item.
- When the rolling handoff points to a `blocked` task, check its recorded resume condition. If it is met, continue from the first unfinished step. Otherwise, report the blocker and use the handoff.
- When there is no active task, prioritize an open Critical or High finding tied to the current project and a real task, then the first `todo` task whose dependencies are complete.
- Reuse a matching rolling handoff. Keep a task already waiting for review in `in_review`.

### 3. Understand the change

Use the context pack's memory headings to find relevant entries. Check their repository, conditions, and evidence against the current checkout before acting. Use the current request, repository instructions, and source plan to resolve conflicts.

Read and trace the relevant code. Use [read-code](../../read-code/SKILL.md) when needed. Handle unresolved architecture decisions in the Designer role before implementation. Confirm the goal and criteria from the request or plan. Keep the handoff to the completed work, affected files, and next action. Before editing, preserve a baseline for the task files using the [review contract](review-contract.md#file-snapshots) if a commit range may be unavailable or include unrelated work. Extend the baseline before editing newly identified files. Break a large task into smaller steps there and raise any proposed plan changes in the handoff.

### 4. Implement

Stay within the selected task. Report useful out-of-scope findings separately. Follow the repository's conventions and use a task or finding ID in commit messages when committing. Save progress at the [handoff events](project-records.md#session-handoff).

When the task adds or changes a deliberate `shortcut:`, record its file and line, known limit, and the condition for revisiting it in that task's log. Carry it into the handoff if it affects the next action.

### 5. Observe and verify

Run the [candidate preflight](review-contract.md#candidate-preflight) with the required repository tests, lint, coverage, and type checks. Record the commands and actual results. Resolve failed required checks before submitting review. If a required check cannot be completed, mark the task `blocked` and save the reason and resume condition in the handoff.

### 6. Submit or resume review

- Use the [review contract](review-contract.md) to identify the candidate as a full commit range or a file snapshot. Use a snapshot for uncommitted changes or a workspace without Git. If material needed to verify the candidate is missing, record what is needed to resume.
- When resuming an `in_review` task with a pending submission, match the round and candidate against the current task changes. If they match and a verdict is recorded, go to step 7. If they match and no verdict is recorded, keep the submission pending. If the candidate changed, rerun affected checks before submitting the replacement.
- If the reviewer is unavailable or `workflow-review` has no usable instructions, leave the task `in_review` and record the pending review in the handoff. An unsubmitted request does not consume a round.
- Before a new submission, run `python scripts/harness_cli.py gate <paths> --kind <category> --require-review --submitted-rounds <count>` from the harness root. Count distinct submitted rounds for this task, including pending submissions. A prepared candidate is not a submitted round. If the gate returns `blocked`, mark the task `blocked` and record the decision needed in the handoff. If it returns `review`, submit the task, candidate, files, test results, and acceptance criteria to the Reviewer role and record the round and candidate in the review record and set the handoff to in_review.
- For each Full round, start an authorized [workflow-review](../../workflow-review/SKILL.md) subagent with a fresh context. Use no history fork where supported. Send the task criteria, exact candidate diff, compact preflight results, and the task, round, and candidate identifiers. Include unresolved finding IDs on a retry. Supply additional context only for a specific verification request.
- Ask the Reviewer to return the verdict and findings without editing the candidate or shared records. Save the result in `code-review.md` with `**Review mode:** independent`. If an authorized fresh session is unavailable, leave the review pending and save the next action in the handoff.

Route security-sensitive diffs to `workflow-review` for the usual candidate review. Use the dedicated [security-review](../../security-review/SKILL.md) for an explicitly requested audit or an applicable repository requirement, typically on a release candidate. Record the results and any pending required checks if the audit is part of this task's acceptance criteria.

### 7. Act on the review

- Use a recorded verdict only if its task ID, round, and commit range or snapshot ID match the pending review. Rerun preflight without check commands to revalidate identity, and check for task changes outside the submission. If the candidate or acceptance criteria changed, rerun affected checks and request a fresh review.
- Set `done` when the matching verdict is `APPROVED`, the required checks pass, and no Critical or High finding for this task remains `open`, `fixed`, or `disputed`. Update the rolling handoff and any existing status cell in the local harness plan.
- For `CHANGES_REQUESTED`, close the pending round in the rolling handoff and run the review gate with the updated count before making another fix. If the gate returns `blocked`, record the blocked state, candidate, and unresolved findings in the rolling handoff, then [close the session](#8-close-the-session) with the decision needed from the user. Otherwise set the task to `changes_requested`, make the fixes, and mark findings `fixed` with evidence or `disputed` with the reason. Repeat verification and submit the next review round. Only the reviewer closes findings.

### 8. Close the session

Apply the [session handoff rule](project-records.md#session-handoff). Write a handoff when work remains at the end of the session, including when blocked, out of time or context, or waiting for review or user input. On completion, mark the current handoff done. Keep detailed candidate and test evidence in the review record.

Run the [Full Workflow closeout](project-records.md#verify-project-records) with a one-sentence summary and reuse the checks run on the candidate. Use the pause closeout while work remains.
