# Project records

Keep project records under `projects/<project>/` in Skill-harness. Identify the target repository from the request or the project checkpoint. Apply its repository instructions before editing.

### Start with a context pack

Run [`scripts/context_pack.py`](../../../../scripts/context_pack.py) with the existing project slug at session start. The compact view shows the open task, short Git status, and up to two matching memory headings. The expanded view adds relevant tracked module paths, a blocker from a matching unfinished handoff, and up to five memory headings. Automatic mode uses up to 350 for compact sessions and 600 for four or more changed files or a task that is blocked, under review, or awaiting changes. Set `--max-tokens` explicitly to choose the budget. Values up to 350 use the compact view and higher values use the expanded view, capped at 1000.

Use `--max-tokens 800` for a resumed task. Use `--workspace <path>` when the user specifies the target and `--keyword <term>` for a more relevant memory term. Open the referenced headings and record sections when the pack lacks the evidence you need.

An expanded pack shows the completed work and next action from the matching unfinished handoff when present. It can inline the tracked diff against `HEAD` and focused source ranges when they total fewer than 120 lines. List each tracked file under `## Hot files` as a bullet with a backticked path and an optional range such as `L20-L35`. The output labels excerpts and uses paths when inline code exceeds its budget. Consult the source only for details missing from the pack.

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

- In `checkpoint.md`, update the current task fields, its status row, or its log entry as needed. Record the single-line `Test command` you ran from the target workspace and keep its result in the task log. Clear or replace that command when selecting another task. Update the acceptance criteria when they change or you select a new task. Keep earlier task history.
- In `memory.md`, search for a matching heading and update that entry in place. Append a new entry at the end only for a verified observation that can guide future work. Use `## <Decision, Discovery, or Pitfall> | <Searchable topic>` and record the takeaway, applicable repository and conditions, and evidence. Mark an outdated entry with `[superseded]` after confirming it no longer applies. Keep progress in the checkpoint and omit secrets, raw logs, and unverified conclusions from memory.

After updating project memory, run [`scripts/prune_memory.py`](../../../../scripts/prune_memory.py) with the project slug before running the record verifier. It moves explicitly superseded entries to `memory-archive.md` when `memory.md` exceeds 200 lines. Keep active entries in `memory.md` and consult the archive only when historical context is relevant. If memory remains above the threshold, use current evidence to identify superseded entries. Retain observations that still apply.

### Session handoff

- **When pausing unfinished work:** Create the record with `scripts/init_project.py <project> --only handoff` if needed. Record the task and state, stop reason, branch or review candidate when known, and one concrete next action or a decision needed from the user. Keep test evidence in the checkpoint. Before replacing a handoff for another task, save its unresolved next action in that task's log.
- **When done:** Record completion and checks in the checkpoint if the task is tracked. Leave a missing handoff absent. Clear any existing handoff that names the completed task or is an unfilled template. Preserve a handoff for another unfinished task.
- **When resuming:** Use a handoff only when it names the unfinished task being resumed and matches the current workspace. Start from the checkpoint when the handoff is missing or blank.

### Verify project records

Run [`scripts/verify_records.py`](../../../../scripts/verify_records.py) with Python and the project slug after the final record edits and before ending the session. The default checks the full workflow and accepts a missing or blank handoff. Pass `--require-handoff` when pausing to check for a nonempty handoff that matches the checkpoint and has an unfinished state and next action. In Fast-track, run the verifier with `--mode fast-track` after editing records. With no records, this mode reports that there is nothing to verify. Fix reported issues and rerun the verifier. Keep detected sensitive values out of session messages.
