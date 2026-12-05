# Project records

Keep records under `projects/<project>/`. Use the request and the target repository's instructions to establish scope. Reuse a linked plan when it applies.

| File | Use |
| --- | --- |
| `memory.md` | Verified architecture decisions, constraints, and pitfalls that will help future tasks. Read by default. |
| `handoff.md` | Stable goal, verified state, useful failed attempts, and one next action. Overwrite it at each useful resumption point. |
| `code-review.md` | Candidate, test evidence, findings, and verdict when the gate calls for formal review. |

### Start with a context pack

Prefer `gate --project <project> --auto-start` for the handoff summary, inline memory, and checklist in one call. Run [`python scripts/harness_cli.py start <project> --handoff-task <task-id>`](../../../../scripts/harness_cli.py) only when a tracked task still needs saved context. A completed rolling handoff cannot resume a task. Read missing details by heading or line range. Pass `--workspace` when targeting an external repository. Lite caps its pack at 350 UTF-8 bytes and inlines fewer than 60 code lines. Full can use `--max-tokens 800` on resume.

### Session handoff

Save a [rolling handoff](../templates/handoff.md) when tracked work reaches a resumption point. Save before lengthy tests or review if progress has no durable record. Update it when pausing or when a blocker, verified result, review state, or next action changes what the next session should do. Batch the write with the related command when practical. Skip interim retries and unchanged state.

- **Verified state:** Record the affected `path:symbol` and last check with its exit code and result. If no check ran, write `Not run yet`. Keep detailed output in the original log.
- **Dead ends:** Omit errors already resolved, including CLI retries and test setup fixes. Record a failed approach only if it still affects the next action or a later session could repeat it. Omit this section when empty.
- **Hypothesis:** Keep it separate from verified facts. Verify it against the current checkout before editing.
- **Next atomic step:** Give one target and action. Confirm that the target is on the current call path before making the change.

The writer replaces the previous record atomically. Lite allows up to 1,400 characters. Full allows up to 2,000 characters. Both limits include headings and line breaks. On escalation, use `--profile full`. Shorten supporting detail first if the record exceeds its limit. Preserve the goal, hard constraints, and next action. The CLI reports how much to cut and preserves the previous record.

```sh
python scripts/harness_cli.py handoff my-app --task RESTART --goal "Restore restart behavior." --constraints "Keep the save format." --files "src/game.py:restart" --note "Not run yet" --target "tests/test_game.py:test_restart" --next "Run the focused test."
```

For the same task ID, pass only changed fields and reuse the saved goal and state. For example, run `python scripts/harness_cli.py handoff my-app --task RESTART --next "Inspect the failing assertion."`. The CLI leaves identical records untouched.

Use `--state blocked` for an explicit blocker or `--state in_review` for a pending formal review. Record the next decision or action in `--next`. On completion after checks pass, use `--state done` with `--next "Complete."`, or the closeout below. For a blocker before any edit, use a descriptive file value such as `"No files touched."`.

#### Starting a new issue

Use a new task ID and derive its goal and constraints from the new request. Carry forward only file or module locations from the previous issue. Leave the earlier patch, test results, dead ends, and proposed fix in that issue's records. Set the first action to reproduce the new bug or inspect the tests needed to reproduce it.

Use memory to locate current boundaries and entry points. Reproduce the new failure on the active checkout. Read the tests covering the affected path and relevant variants, such as inheritance or deferred fields, before reusing an earlier implementation pattern. If you cannot reproduce it, record the blocker and missing evidence. Carry forward hypotheses and dead ends only when resuming the same issue.

### Verify project records

Run tests directly against the target repository. For a finished tracked Lite task, use `python scripts/harness_cli.py finish <project> --mode lite --records-only --summary "Restart fixed and tests passed."`. For formal review use `--mode full`. The CLI overwrites the completed handoff with the latest summary and marks it done. At a pause, use `--records-only --require-handoff` to verify the unfinished handoff after saving it. Add `--memory-updated` only when you saved reusable notes. A pass-through task reports in chat and skips record commands.

Full closeout requires `code-review.md` with an `APPROVED` latest round for the current handoff task, `Review mode: independent`, a candidate ID, and test evidence. The installed Full profile enforces this check even when a command requests Lite. Use the pause closeout while review is pending.

For a verdict recorded by `harness_cli.py review`, run `finish <project>` directly after approval. Finish verifies the saved Reviewer transcript and candidate, checks for an unresolved handoff blocker, and marks the task done. Run separate `verify` only when you need a standalone check.

To write records together, run `python scripts/harness_cli.py finish <project> --records-only --handoff "$handoff" --review "$review" --memory "$note"`, passing Markdown text in each variable. Pass the full rolling handoff and full review document, including existing findings and rounds. Pass a new reusable note to `--memory`, which appends it and can be repeated. The command validates the proposed records before writing them. Use `--test-command "python -m unittest"` in place of `--records-only` when finish should run the tests.

### Reusable memory

Create a missing file with `python scripts/harness_cli.py init <project> --only memory` only when saving a verified lesson. Keep only the title and actual entries in `memory.md`. Use `## Decision | Topic` for a durable choice, `## Discovery | Topic` for verified behavior, or `## Pitfall | Topic` for a failure to avoid. Give each entry **Takeaway**, **Applies when**, and **Evidence**. Mark outdated entries `[superseded]`. Run `python scripts/harness_cli.py prune <project>` to move them to `memory-archive.md` when notes exceed 200 lines. Keep task state and test logs in the handoff or review contract.

- Name the component and observable behavior or symptom. Include a concrete module path, filename, or symbol in the heading, Applies when, or Evidence so the gate and start command can match it. Write one short sentence per field. Save the stable constraint, the conditions that make it relevant, and one verifiable evidence pointer. Keep the previous fix, call sequence, and investigation history out of memory.
- Start from the current request and reproduce or trace the current behavior in the active checkout. Use matching memory to check a hypothesis. Treat old paths and symbols as evidence pointers. Set the entry aside if the current call path or conditions differ.

For older projects, copy the current next action from historical records into a rolling handoff before resuming. Keep archived records for reference.

### Optional Git hook

To install the hook alongside the harness, run `python scripts/install.py <target-project> --hook` from the harness checkout. To add the hook to the checkout itself, run `python scripts/install.py --hook`. For an already-installed project, run `python .skill-harness/scripts/install.py --hook` from the project root. The hook checks staged record changes. Stage corrected records before retrying the commit.
