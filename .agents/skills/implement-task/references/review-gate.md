# Review gate options

Run [`scripts/harness_cli.py gate`](../../../../scripts/harness_cli.py) from the harness root. Include added, changed, and removed task paths together. Exclude unrelated changes and harness project records.

| `--kind` | Use for |
| --- | --- |
| `logic` (alias `bug`), `api` | Behavior or interface changes respectively |
| `schema` or `data` | Data model or persisted format changes |
| `architecture`, `security` | Structural design or security control changes respectively |
| `infra`, `concurrency` | Infrastructure or synchronization changes that require formal review |
| `docs`, `typo`, `format` | Markdown documentation, wording, or formatting only |

```sh
python scripts/harness_cli.py gate app.py test_app.py --kind api --self-check
```

Lite supports up to five ordinary files. The gate selects Full from six files and requires review for schema, architecture, security, infrastructure, or concurrency changes, unknown scope, unclassified changes, or logic and API work without `--self-check`. Use `--require-review` when the user, repository, or task state requires formal review.

`--project <slug>` checks saved context against the task paths and any file, module, or symbol supplied with `--keyword`. A match requires two adjacent path segments or an exact distinctive filename or symbol. Module matches rank first. Project and package names alone leave `memory_context` empty. The JSON always includes `memory_checked`, `memory_context`, and `track_records`. Use the known project slug whenever available. With no slug, `memory_checked` is false and `memory_context` is empty. Otherwise, the response includes up to two matched entries within budget and points to headings for omitted text. Tracking turns on for a continuation, four or more affected files, or formal review. Supply `--task <id>` to match an unfinished handoff by task ID or `--resume` to identify a known continuation. Formal review uses the Full Workflow review contract.

For a change to existing core behavior, Lite requires verified existing tests for the affected path and its critical failures. If coverage is missing or uncertain, pass `--require-review` regardless of file count and include focused regression results in the review. When the route changes to Full Workflow, recover a verifiable starting revision or saved state for the candidate and record missing evidence.

## Scope changes

`lightweight` results include `reuse_policy: VALID_DO_NOT_RERUN_UNLESS_FILES_GT_3_OR_NEW_MODULE` for the untracked path. Reuse the Lite decision for edits or tests in the same module and file-count band. Rerun when scope reaches four files (tracked Lite) or six files (Full), crosses modules, or changes the risk or review requirements. A change from four to five ordinary files in the same module can reuse the tracked decision.

## Optional `coding-agent-py` integration

Use this section only for runs launched with `coding-agent-py` and `agent run`. When installing into the root of a separate Git checkout, the installer registers the harness source in that checkout's local Git config for automatic discovery. Run the installer once per clone.

At completion, the runtime evaluates the actual changed paths and holds candidates that require operator review. Model-supplied classifications and review notes do not clear this check. Inspect the verified diff, then run `agent approve <run-id> <candidate-sha>` to approve that specific candidate.
