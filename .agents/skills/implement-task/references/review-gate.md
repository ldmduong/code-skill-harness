# Review gate options

Run [`scripts/harness_cli.py gate`](../../../../scripts/harness_cli.py) from the harness root or `.skill-harness/scripts/harness_cli.py gate` from an installed project root. Include added, changed, and removed task paths together. Exclude unrelated changes and harness project records.

| `--kind` | Use for |
| --- | --- |
| `logic` (aliases `bug`, `bugfix`, `bug/logic`), `api` | Behavior or interface changes respectively |
| `schema` or `data` | Data model or persisted format changes |
| `architecture`, `security` | Structural design or security control changes respectively |
| `infra`, `concurrency` | Infrastructure or synchronization changes that require formal review |
| `docs`, `typo`, `format` | Markdown documentation, wording, or formatting only |

```sh
python scripts/harness_cli.py gate app.py test_app.py --kind api --self-check
```

Lite supports up to twenty ordinary files. The gate selects Full from twenty-one files and requires review for schema, architecture, security, infrastructure, or concurrency changes and unknown scope. Use `--require-review` when the user, repository, or task state requires formal review. When classification is the only missing input, the interactive gate returns `needs_kind` (exit 2). When low-risk logic or API work needs a verification choice, it returns `needs_self_check` (exit 2). Both responses skip record lookup and startup context. Identify targeted tests, then retry with `--self-check`, or choose `--require-review` when core coverage is uncertain. The runtime completion gate still requires review for unclassified changes or missing verification.

`--project <slug>` checks saved context against the task paths and any file, module, or symbol supplied with `--keyword`. A match requires two adjacent path segments or an exact distinctive filename or symbol. Module matches rank first. Project and package names alone leave `memory_context` empty. The JSON always includes `memory_checked`, `memory_context`, and `track_records`. Use the known project slug whenever available. With no slug, `memory_checked` is false and `memory_context` is empty. Otherwise, the response includes up to two matched entries within budget and points to headings for omitted text. Tracking turns on for a continuation, nine or more affected files, or formal review. Supply `--task <id>` to match an unfinished handoff by task ID or `--resume` to identify a known continuation. Formal review uses the Full Workflow review contract.

For a change to existing core behavior, Lite requires verified existing tests for the affected path and its critical failures. If coverage is missing or uncertain, pass `--require-review` regardless of file count and include focused regression results in the review. When the route changes to Full Workflow, recover a verifiable starting revision or saved state for the candidate and record missing evidence.

## Scope changes

`lightweight` results include `reuse_policy` with the upper limit of the current file-count band (eight or twenty). Reuse the Lite decision within the same module and band. Rerun when scope reaches nine files (tracked Lite) or twenty-one files (Full), crosses modules, or changes the risk or review requirements.

## Optional `coding-agent-py` integration

Use this section only for runs launched with `coding-agent-py` and `agent run`. When installing into the root of a separate Git checkout, the installer registers the harness source in that checkout's local Git config for automatic discovery. Run the installer once per clone.

At completion, the runtime evaluates the actual changed paths and holds candidates that require operator review. Model-supplied classifications and review notes do not clear this check. Inspect the verified diff, then run `agent approve <run-id> <candidate-sha>` to approve that specific candidate.
