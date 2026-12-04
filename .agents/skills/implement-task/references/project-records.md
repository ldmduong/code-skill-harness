# Project records

Keep records under `projects/<project>/`. Use the request and the target repository's instructions to establish scope. Reuse a linked plan when it applies.

| File | Use |
| --- | --- |
| `memory.md` | Verified architecture decisions, constraints, and pitfalls that will help future tasks. Read by default. |
| `handoff.md` | Current task, work completed, files touched, and exact next action. Overwrite it at each useful resumption point. |
| `code-review.md` | Candidate, test evidence, findings, and verdict when the gate calls for formal review. |

### Start with a context pack

Run [`python scripts/harness_cli.py start <project>`](../../../../scripts/harness_cli.py) only when a tracked task needs saved context. Confirm that the handoff matches the task before using it. A completed rolling handoff cannot resume a task. Read missing details by heading or line range. Pass `--workspace` when targeting an external repository. Lite caps its pack at 350 UTF-8 bytes and inlines fewer than 60 code lines. Full can use `--max-tokens 800` on resume. The gate can supply matching memory directly for small tasks.

### Session handoff

Save a rolling handoff after making the first meaningful changes and **before** starting tests or review. Save again when the next action changes or when pausing. Record the task ID and state, one sentence of progress, the exact file paths or references needed to resume, and the next action. Keep detailed context in its source, such as the plan, diff, review record, or a named memory entry.

The writer replaces the previous record atomically. Lite allows up to 1,400 characters, including headings and line breaks. Full allows up to 399 UTF-8 bytes. If Lite escalates to Full, write the new handoff with `--profile full`. When a handoff exceeds its limit, shorten **Work completed** first and keep the essential pointers and exact **Next action**. The CLI reports how much to cut and preserves the previous record.

```sh
python scripts/harness_cli.py handoff my-app --task RESTART --note "Restart handler is fixed." --files "src/game.py, tests/test_game.py" --next "Run the restart tests and inspect the diff."
```

Use `--state blocked` for an explicit blocker or `--state in_review` for a pending formal review. Record the next decision or action in `--next`. On completion after checks pass, use `--state done` with `--next "Complete."`, or the closeout below. For a blocker before any edit, use a descriptive file value such as `"No files touched."`.

### Verify project records

Run tests directly against the target repository. For a finished tracked Lite task, use `python scripts/harness_cli.py finish <project> --mode lite --records-only --summary "Restart fixed and tests passed."`. For formal review use `--mode full`. The CLI overwrites the completed handoff with the latest summary and marks it done. At a pause, use `--records-only --require-handoff` to verify the unfinished handoff after saving it. Add `--memory-updated` only when you saved reusable notes. A pass-through task reports in chat and skips record commands.

Full closeout requires `code-review.md` with an `APPROVED` latest round for the current handoff task, `Review mode: independent`, a candidate ID, and test evidence. The installed Full profile enforces this check even when a command requests Lite. Use the pause closeout while review is pending.

To write records together, run `python scripts/harness_cli.py finish <project> --records-only --handoff "$handoff" --review "$review" --memory "$note"`, passing Markdown text in each variable. Pass the full rolling handoff and full review document, including existing findings and rounds. Pass a new reusable note to `--memory`, which appends it and can be repeated. The command validates the proposed records before writing them. Use `--test-command "python -m unittest"` in place of `--records-only` when finish should run the tests.

### Reusable memory

Create a missing file with `python scripts/init_project.py <project> --only memory` only when saving a verified lesson. Use `## Decision | Topic`, `## Discovery | Topic`, or `## Pitfall | Topic` with **Takeaway**, **Applies when**, and **Evidence**. Mark outdated entries `[superseded]`. The optional `prune_memory.py` moves them to `memory-archive.md` when the notes exceed 200 lines. Keep task state and test logs in the handoff or review contract.

For older projects, copy the current next action from historical records into a rolling handoff before resuming. Keep archived records for reference.

### Optional Git hook

To install the hook alongside the harness, run `python scripts/install.py <target-project> --hook` from the harness checkout. To add the hook to the checkout itself, run `python scripts/install.py --hook`. For an already-installed project, run `python .skill-harness/scripts/install.py --hook` from the project root. The hook checks staged record changes. Stage corrected records before retrying the commit.
