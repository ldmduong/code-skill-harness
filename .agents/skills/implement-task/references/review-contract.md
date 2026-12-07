# Review contract between implement-task and workflow-review

Both skills use this contract when exchanging review requests and findings through the project's `code-review.md`.

## 1. Review request

The example below shows the fields and placeholder values. Populate them from the actual candidate and test results.

```yaml
project: project-id
target_workspace: confirmed workspace path
task: task-id
round: 1
acceptance_criteria:
  - Criterion from the applicable plan or user request
commit_range: full-base-commit..full-head-commit
changed_files: []
test_results: Results from the actual checks
fixed_findings: []
disputed_findings: []
security_sensitive: false
```

Use one candidate type. For committed changes, use the full base and head commit IDs in `commit_range`. For a file snapshot, replace `commit_range` with `snapshot_id` and `snapshot_manifest` as described below. Record any test failure or check that could not run as such.

Set `security_sensitive` to flag controls affected by the diff for the code reviewer. A dedicated security audit is a separate request or repository requirement.

### File snapshots

1. Preserve the starting state before editing each task path. Record absent paths for additions. Use original file copies or an existing revision when it matches the actual starting state. Preserve pre-existing local changes in the baseline. If the baseline is missing, recover it from reliable evidence before submitting a diff.
2. Save the before and after versions for all task changes in an authorized local location available to both roles and on resume. Capture new files, deletions, and both paths of a rename. Exclude unrelated changes. Use the working tree for a working-tree deliverable. If a separately staged version is part of the deliverable, record it separately. Keep snapshot material out of shared or tracked records.
3. Save a UTF-8 JSON manifest with the workspace and workspace-relative task paths in sorted order. Verify that paths stay within the target workspace. For each path, record the before and after file kind, SHA-256 of regular file bytes or the link target for a symbolic link, and any changed permission bits relevant to the task. Record absence explicitly. Associate each state with its saved file or original revision. Use the SHA-256 of the saved manifest bytes as `snapshot_id` in the form `sha256:<hex>`. Record the manifest's location as `snapshot_manifest`. Keep submitted artifacts fixed for that round.
4. Before review, verify the manifest hash and saved file states, then compare the submitted before and after versions. Before accepting the verdict, verify the same manifest and compare its after states with the current task files, including additions and deletions. Check for task changes outside the manifest. If the evidence is missing or any state differs, leave the verdict pending or submit a new candidate after rerunning affected checks. Use test evidence only when it applies to the reviewed after state.

### Candidate preflight

Run preflight before opening a Reviewer session. For a working-tree candidate, pass the snapshot manifest and its ID.

```sh
python scripts/harness_cli.py review-preflight --workspace "$workspace" \
  --snapshot-manifest "$manifest" --snapshot-id "$snapshot_id" \
  --check pytest "python -m pytest -q"
```

For a committed candidate, use `--commit-range "$base..$head"` in a clean checkout at the head commit. The clean check ignores untracked harness record templates. Use forward slashes in snapshot paths. Resolve saved-file paths from the target workspace or from the manifest directory for external snapshots. Repeat `--check KIND "COMMAND"` for the required checks, including the project's lint and coverage commands when applicable. Pass trusted single commands and use the repository's coverage thresholds. Preflight verifies candidate identity before and after the checks, counts changed files, and returns compact JSON with exit codes. A nonzero exit keeps the candidate pending. Omitting check commands verifies identity only.

For additions, record the base revision when available so preflight can confirm the path was absent. For a workspace without Git, record absence during baseline capture before editing.

## 2. Review entry

Keep only the latest verdict in **Review rounds** and unresolved findings in `code-review.md`. The review CLI archives prior records with the candidate artifacts and preserves the round limit. Replace the report only after validating the new verdict; retain the previous report if review fails.

```markdown
### Review [task ID] · Round [number] · [date and time]
- **Review mode:** independent
- **Commit range:** [exact submitted range]
- **Test evidence:** [actual results]
- **Verdict:** APPROVED or CHANGES_REQUESTED
- **Summary:** [one to three sentences]
- **Verified findings:** [IDs]
- **Reopened findings:** [IDs and reasons]
```

For a file snapshot, use `**Snapshot ID:**` in place of `**Commit range:**`. Copy the submitted range or snapshot ID verbatim. A verdict applies only to the task, round, and candidate it identifies. Existing commit-range requests and verdicts keep their format.

## 3. Finding entry

```markdown
#### [finding ID] · [severity] · [status]
- **Task:** [task ID]
- **File:** [path and line]
- **Issue:** [specific, reproducible problem]
- **Suggested fix:** [proposed change]
- **Resolution:** [filled when fixed or disputed]
```

- Assign each finding a unique, increasing `CR-` ID within the project.
- Use `Critical` for data loss, security vulnerabilities, or a crash on a primary path.
- Use `High` for an unmet acceptance criterion, a likely bug, or missing coverage of core behavior.
- Use `Medium` for a material design or maintenance issue, and `Low` or `Nit` for smaller suggestions.

## 4. Finding lifecycle

| Transition | Owner |
| --- | --- |
| Create `open` | `workflow-review` |
| `open` to `fixed` or `disputed` | `implement-task` records the resolution and evidence or reason. |
| `fixed` to `verified` or `open` | `workflow-review` verifies or reopens with a reason. |
| `disputed` to `wontfix` or `open` | `workflow-review` or the project owner resolves the dispute. |
| `open` to `wontfix` | `workflow-review` withdraws the finding with a reason. |

Preserve all findings. Update the heading and the corresponding summary row when changing a finding's status.

## 5. Verdict

- Issue `APPROVED` only when all acceptance criteria are met, the required checks pass, and no Critical or High finding for this task remains `open`, `fixed`, or `disputed`.
- Issue `CHANGES_REQUESTED` for missing required verification evidence. Record a High finding that identifies the missing check.
- Medium and lower findings may remain open on approval. Include them in the handoff as follow-up work.

## 6. Summary

Keep findings with status `open`, `fixed`, or `disputed` in **Active findings**. When `implement-task` changes a status to `fixed` or `disputed`, update the summary row as well.
