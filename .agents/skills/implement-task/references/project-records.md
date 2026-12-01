# Project records

Keep project records under `projects/<project>/` in Skill-harness. Identify the target repository from the request or the project checkpoint. Apply its repository instructions before editing.

| File | Purpose | Who updates it |
| --- | --- | --- |
| Optional `plan.md` or linked plan | Tasks, dependencies, and acceptance criteria | The plan owner. This skill may update an existing status cell in the harness's local plan. |
| `checkpoint.md` | Current state, verification evidence, and task history | `implement-task` |
| `code-review.md` | Review rounds and findings | `review-code` records verdicts and closes findings. `implement-task` may mark a finding `fixed` or `disputed` and record its resolution. |
| `handoff.md` | The latest session summary and next action | `implement-task` |
| `memory.md` | Verified decisions, discoveries, and pitfalls useful across tasks | `implement-task` |

If a plan applies to the task, resolve it from the path in the request, the checkpoint's plan link, then the project's local `plan.md`. Resolve relative links from the document that contains them. Use the applicable plan as the source of truth. For a self-contained request without an applicable plan, use the request as the source of scope and acceptance criteria. When tracking a task, record its source and ID in the checkpoint and fill in `## Acceptance criteria` for the current task. Update that section when selecting another task. Use the plan's task ID if there is one. Reuse the same ID on resume.

For a new project in the full workflow, run [`scripts/init_project.py`](../../../../scripts/init_project.py) from the harness root with Python and the project slug. It creates `checkpoint.md`, `handoff.md`, `code-review.md`, and `memory.md` from the [templates](../templates/) and preserves all existing records. To create only specific missing files, pass `--only` for each record, such as `--only checkpoint --only memory`. In Fast-track, run it only for the records you need to write. Use the templates to populate existing empty records when needed. Fill records with observed data only. Use the plan template only when asked for a plan scaffold. Ask for missing information when the task depends on an unavailable plan or its scope or acceptance criteria are unclear.

After verification in either mode, save an observation in `memory.md` only when it can guide a future task. Use `## <Decision, Discovery, or Pitfall> | <Searchable topic>` and record the takeaway, applicable repository and conditions, and evidence such as a file and revision, test, or recorded decision. Create the file if needed for the first entry. Update a matching entry in place or append `[superseded]` to its heading after verifying that it no longer applies. Keep task progress in the checkpoint and omit secrets, raw logs, and unverified conclusions from memory.

After updating project memory, run [`scripts/prune_memory.py`](../../../../scripts/prune_memory.py) with the project slug before running the record verifier. It moves explicitly superseded entries to `memory-archive.md` when `memory.md` exceeds 200 lines. Keep active entries in `memory.md` and consult the archive only when historical context is relevant. If memory remains above the threshold, use current evidence to identify superseded entries. Retain observations that still apply.

### Verify project records

Run [`scripts/verify_records.py`](../../../../scripts/verify_records.py) with Python and the project slug after the final record edits and before ending the session. The default checks the full workflow. Use `--mode fast-track` to check any existing checkpoint, memory, and memory archive. Fix reported issues and rerun the verifier before reporting completion. It checks structure, required fields, and common secret patterns. Keep detected values out of session messages.
