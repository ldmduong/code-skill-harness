# Review gate options

Run [`scripts/review_gate.py`](../../../../scripts/review_gate.py) from the harness root. Include added, changed, and removed task paths. Exclude unrelated changes and harness project records.

| `--kind` | Use for |
| --- | --- |
| `logic`, `api` | Behavior or interface changes respectively |
| `schema` or `data` | Data model or persisted format changes |
| `architecture`, `security` | Structural design or security control changes respectively |
| `docs`, `typo`, `format` | Markdown documentation, wording, or formatting only |

```sh
python scripts/review_gate.py --kind api --self-check app.py test_app.py
```

The gate selects `review` for four or more files, schema, architecture, or security changes, unknown scope, unclassified changes, or logic and API work without `--self-check`. Use `--require-review` when the user, repository, or task state requires formal review. When expected scope is unknown, require review until you can classify it.

For a change to existing core behavior, Fast-track requires verified existing tests for the affected path and its critical failures. If coverage is missing or uncertain, pass `--require-review` regardless of file count and include focused regression results in the review. When the route changes to Full Workflow, recover a verifiable starting revision or saved state for the candidate and record missing evidence.
