# Project records

Keep project records under `projects/<project>/` in Skill-harness. Identify the target repository from the request or the project checkpoint. Apply its repository instructions before editing.

### Minimal checkpoint

Use the generated template and fill the current task, workspace, acceptance criteria, and checks. For example

```markdown
# Project Checkpoint

- **Target workspace:** D:/pixelgame
- **Current task:** Fix restart
- **Test command:** python -m unittest

## Acceptance criteria

- Restart resets the score.
```

### Start with a context pack

Run [`python scripts/harness_cli.py start <project>`](../../../../scripts/harness_cli.py) once at session start. The compact view shows the open task, short Git status, and up to two matching memory headings. The expanded view adds relevant tracked module paths, a blocker from a matching unfinished handoff, and up to five memory headings. The pack includes the target workspace and acceptance criteria when they fit. Automatic mode starts at 350 for compact sessions and 600 for four or more changed files or a task that is blocked, under review, or awaiting changes. With one or two matches, it can raise the budget to 800 to include entry text while keeping the current view. The pack points to headings for entries that still fall outside the budget. Set `--max-tokens` explicitly to choose the budget. Values up to 350 use the compact view and higher values use the expanded view, capped at 1000.

Lite caps the pack at 350 UTF-8 bytes and includes code only when the combined diff and hot ranges contain fewer than 60 lines. Standard can use `--max-tokens 800` for a resumed task. Use `--workspace <path>` when the user specifies the target and `--keyword <term>` when the current request's keywords differ from the checkpoint task. When resuming, confirm the current task, workspace, and next unfinished step. Open only the missing evidence, reuse checks that still match the code, and honor any pending review round.

An expanded pack shows the completed work and next action from the matching unfinished handoff when present. It can inline the tracked diff against `HEAD` and focused source ranges when they total fewer than 120 lines. List each tracked file under `## Hot files` as a bullet with a backticked path and an optional range such as `L20-L35`. The pack keeps complete code that fits. It can shorten Git status to a changed-file count or trim an optional excerpt to fit a memory entry. Treat included entries and ranges as already read. Use a heading or line number to fetch a missing detail, or refresh a range when the underlying file changes.

Both pack sizes can show the open task's `Test command` from the checkpoint. If the full command does not fit, look it up in the checkpoint. Confirm that the command applies to the current workspace before rerunning it.

| File | Purpose | Who updates it |
| --- | --- | --- |
| Optional `plan.md` or linked plan | Tasks, dependencies, and acceptance criteria | The plan owner. This skill may update an existing status cell in the harness's local plan. |
| `checkpoint.md` | Current state, verification evidence, and task history | `implement-task` |
| `code-review.md` | Review rounds and findings | `review-code` records verdicts and closes findings. `implement-task` may mark a finding `fixed` or `disputed` and record its resolution. |
| `handoff.md` | Stop reason and next action for a paused task | `implement-task` |
| `memory.md` | Verified decisions, discoveries, and pitfalls useful across tasks | `implement-task` |

If a plan applies to the task, resolve it from the path in the request, the checkpoint's plan link, then the project's local `plan.md`. Resolve relative links from the document that contains them. Use the applicable plan as the source of truth. For a self-contained request without an applicable plan, use the request as the source of scope and acceptance criteria. When tracking a task, record its source and ID in the checkpoint and fill in `## Acceptance criteria` for the current task. Update that section when selecting another task. Use the plan's task ID if there is one. Reuse the same ID on resume.

For a new project in the full workflow, run [`scripts/init_project.py`](../../../../scripts/init_project.py) from the harness root with Python and the project slug. It creates `checkpoint.md`, `code-review.md`, and `memory.md` from the [templates](../templates/) and preserves existing records. To create only specific missing files, pass `--only` for each record, such as `--only checkpoint --only memory`. In Fast-track, run it only for the records you need to write. Use the templates to populate existing empty records when needed. Fill records with observed data only. Use the plan template only when asked for a plan scaffold. Ask for missing information when the task depends on an unavailable plan or its scope or acceptance criteria are unclear.

### Update records in place

Find the task ID or heading with `rg -n` and read the matching row or section. Apply a targeted patch and inspect the resulting diff or changed block before verifying the records.

- In `checkpoint.md`, update the current task fields, its status row, or its log entry as needed. Record the verified single-line `Test command` for the target workspace. `finish` updates `Last test result` when it runs the command. Keep detailed check evidence in the task log. Clear the latest result when changing the task or command. Update the acceptance criteria for the selected task and keep earlier task history.
- In `memory.md`, search for a matching heading and update that entry in place. Append a new entry at the end only for a verified observation that can guide future work. Use `## <Decision, Discovery, or Pitfall> | <Searchable topic>` and record the takeaway, applicable repository and conditions, and evidence. Mark an outdated entry with `[superseded]` after confirming it no longer applies. Keep progress in the checkpoint and omit secrets, raw logs, and unverified conclusions from memory.

After updating project memory, pass `--memory-updated` to `finish`. This moves explicitly superseded entries to `memory-archive.md` when `memory.md` exceeds 200 lines. Keep active entries and consult the archive only when historical context is relevant.

### Session handoff

- **When pausing unfinished work:** Update the [checkpoint](../templates/checkpoint.md) with the task, workspace, criteria, progress, and actual checks. Create the [handoff](../templates/handoff.md) with `python scripts/init_project.py <project> --only handoff` if needed. Fill the matching task and state, record why work stopped, and give one concrete next action or decision needed. Before replacing a handoff for another task, save its unresolved next action in that task's log. Run `python scripts/harness_cli.py finish <project> --records-only --require-handoff`. Add `--memory-updated` if needed. Give the user the project slug and task ID for resuming.
- **When done:** Record completion and checks in the checkpoint if the task is tracked. Leave a missing handoff absent. Clear any existing handoff that names the completed task or is an unfilled template. Preserve a handoff for another unfinished task.
- **When resuming:** Use a handoff only when it names the unfinished task being resumed and matches the current workspace. Start from the checkpoint when the handoff is missing or blank.

### Fast-track closeout

Use `python scripts/init_project.py <project> --only checkpoint` for a missing tracked checkpoint. Add `--only memory` or initialize memory alone when saving a verified, reusable observation. Fill the generated templates and patch existing records in place. Use the completion rule above for an existing handoff. Run `python scripts/harness_cli.py finish <project> --mode fast-track` after editing records. Use `--records-only` if tests already ran on the current code and `--memory-updated` if memory changed. For work with no record edits, run checks directly and report the results in chat.

### Verify project records

Use `python scripts/harness_cli.py finish <project> --summary "One sentence about the work"` to append a timestamped update to an existing checkpoint. The CLI records the test exit status when it runs tests and the tracked Git diff stat when available. Add `--require-handoff` to save the update in the matching handoff or create one if needed. Update the next action when you have a more specific resumption step.

Run [`python scripts/harness_cli.py finish <project>`](../../../../scripts/harness_cli.py) after updating the records. Confirm the recorded command is appropriate for the current task and target workspace. Use a single executable command with quoted paths as needed. Run shell pipelines or command chains separately, then pass `--records-only`. Use the same flag on pause or when checks already ran against the current candidate. Add `--mode fast-track` for Fast-track and `--require-handoff` when pausing. The default verifies Full Workflow records and accepts an absent or blank handoff. Report actual check results and fix validation errors. Keep detected sensitive values out of session messages.
