---
name: read-code
description: Use when asked to explain existing code, trace a behavior or entry point, or verify how a code path works.
---

# Read Code

## Find the relevant path

1. Identify the question, target repository, and code snapshot. Follow applicable repository instructions. If the request specifies a commit or review range, read the relevant files at that revision. Distinguish committed code from working tree changes. For a directory without Git metadata, identify the directory you inspected.
2. Start from an error string, route, symbol, or test. Use bounded filename discovery, then read the enclosing function and affected callers. In a project without the harness CLI, scope searches to likely source directories and limit the output.
3. Trace the entry point to the decision, data access, or side effect that answers the question. Check relevant callers, registration, configuration, or tests when they determine which path actually runs. If multiple implementations share a name, confirm which one is wired up before describing its behavior. Stop once the question is answered or the next missing piece of evidence is clear.

For a requested repository or package audit, map the entry points using the project documentation, build and deployment settings, and tests. Trace the paths with the highest impact first, such as authorization, data writes, background jobs, and shared state. Record the paths you examined and the areas left unchecked.

Use `harness_cli.py inspect --find SYMBOL [module]` for tracked-file discovery. Read known files with `inspect src/app.py`, or combine exact excerpts with repeated `--range FILE START END`. Narrow the query when the 4,000-character cap is reached.

## Report what the evidence supports

- Anchor each consequential claim to a file and line in the snapshot you read. Read the surrounding conditions before drawing a conclusion from a search match. Treat comments, test cases, and examples as context and check them against the implementation.
- Separate what the code shows from what you infer or could not verify. State the assumptions behind an inference. Report runtime results only for checks you actually ran, and describe the search scope when reporting that something was not found.
- Summarize the relevant behavior first, then give the short call path and any remaining question that could change the conclusion.

## Support code review

When preparing context for `workflow-review`, return a short brief with the repository and snapshot, the code path and affected callers, and the tests or checks that cover the path. Include file and line references and turn uncertain concerns into concrete questions the reviewer can verify.

For review requests from `implement-task`, use the same submitted commit range or file snapshot and refer to the [review contract](../implement-task/references/review-contract.md). The reviewer can use this skill again to trace a disputed path or check a suspected regression. `read-code` supplies evidence. `workflow-review` evaluates the evidence and records findings and verdicts.
