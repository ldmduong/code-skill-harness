# Review gate options

Run [`scripts/review_gate.py`](../../../../scripts/review_gate.py) from the harness root. Include added, changed, and removed task paths. Exclude unrelated changes and harness project records.

| `--kind` | Use for |
| --- | --- |
| `logic`, `api` | Behavior or interface changes respectively |
| `schema` or `data` | Data model or persisted format changes |
| `architecture`, `security` | Structural design or security control changes respectively |
| `infra`, `concurrency` | Infrastructure or synchronization changes that require formal review |
| `docs`, `typo`, `format` | Markdown documentation, wording, or formatting only |

```sh
python scripts/review_gate.py --kind api --self-check app.py test_app.py
```

Lite supports up to five ordinary files. The gate selects Full from six files and requires review for schema, architecture, security, infrastructure, or concurrency changes, unknown scope, unclassified changes, or logic and API work without `--self-check`. Use `--require-review` when the user, repository, or task state requires formal review.

`--project <slug>` checks saved context against file and module terms plus any `--keyword` terms. The JSON always includes `memory_checked`, `memory_context`, and `track_records`. Use the known project slug whenever available. With no slug, `memory_checked` is false and `memory_context` is empty. Otherwise, the response includes up to two matched entries within budget and points to headings for omitted text. Tracking turns on for a continuation, four or more affected files, or formal review. Supply `--task <id>` to match an unfinished handoff by task ID or `--resume` to identify a known continuation. Formal review uses the Full Workflow review contract.

For a change to existing core behavior, Lite requires verified existing tests for the affected path and its critical failures. If coverage is missing or uncertain, pass `--require-review` regardless of file count and include focused regression results in the review. When the route changes to Full Workflow, recover a verifiable starting revision or saved state for the candidate and record missing evidence.

## Optional `coding-agent-py` integration

Use this section only for runs launched with `coding-agent-py` and `agent run`. When installing into the root of a separate Git checkout, the installer registers the harness source in that checkout's local Git config for automatic discovery. Run the installer once per clone.

At completion, the runtime evaluates the actual changed paths and holds candidates that require operator review. Model-supplied classifications and review notes do not clear this check. Inspect the verified diff, then run `agent approve <run-id> <candidate-sha>` to approve that specific candidate.
