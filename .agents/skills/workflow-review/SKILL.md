---
name: workflow-review
description: Use when an agent requests a formal task candidate review within the harness workflow, with verdicts and findings recorded through the review contract.
---

# Workflow Review

## Establish the review scope

- Identify the repository, the code snapshot, and what the user expects to work. For a diff, inspect the requested base and candidate. For a current-code review, start with the requested area or behavior and record the scope you covered.
- For an `implement-task` request, read the [review contract](../implement-task/references/review-contract.md). Review the submitted commit range or verified file snapshot using the task ID, review round, acceptance criteria, test evidence, and prior findings. If you cannot verify the candidate, explain what is missing and leave the review pending.
- For a fresh Full review, start with the supplied criteria, candidate diff, and preflight result. Use the script evidence for routine checks. Ask for a specific missing range or targeted check when needed to verify a finding. Return the verdict and findings to the Orchestrator for recording.
- If the diff spans several components, group files by behavior or ownership. Start with the groups most likely to affect users, shared contracts, or stored data.
- For a large or unfamiliar committed diff, use [pr-analyzer.py](scripts/pr-analyzer.py) to list changed paths and line counts for the exact range. It uses Git and Python's standard library. Run it with `--help` for usage. Treat its test path labels as navigation hints; verify coverage in the tests.
- For an explicitly requested repository or package audit, use the audit guidance in [read-code](../read-code/SKILL.md). Review the paths with the greatest user or data impact first and report which areas you did not inspect.

## Inspect the change

Read relevant tests early to see which outcomes they assert. For a bug fix, check whether the test would fail if the old behavior returned. Use the [read-code workflow](../read-code/SKILL.md) and any existing brief to trace the code and its callers.

Check the dimensions that matter to the change:

- **Correctness:** Compare behavior with the requirements. Check boundary cases, failures, and compatibility with callers and existing data.
- **Readability:** Flag control flow or indirection that hides a rule or makes safe changes harder.
- **Architecture:** Check ownership and dependency direction. For a structural finding, suggest the smallest concrete change. When proposing reuse, name the existing helper and its path and confirm it handles the same cases.
- **Security:** Check whether the diff weakens affected permissions, trust boundaries, or sensitive data handling. Record any confirmed regression as a finding.
- **Performance:** Check whether work grows with inputs or adds cost on a frequently used path. For claims about load or concurrency, state the expected workload and use documented targets, deployment configuration, or measurements when available. Tie the finding to an affected path and identify any unverified load assumption.

For dependency changes, check the manifest, lockfile, and release notes that affect the APIs the project uses.

For language or framework questions, identify the runtime and dependency versions of the affected package from its configuration, manifests, lockfiles, or CI. Load only the notes relevant to the paths being reviewed.

| Language | Review notes |
| --- | --- |
| Python | [State, cleanup, and tests](references/python.md) |
| JavaScript and TypeScript | [Runtime boundaries, modules, and async behavior](references/typescript.md) |
| Go | [Cancellation, concurrency, and resource ownership](references/go.md) |
| Rust | [Ownership, panic paths, and safety invariants](references/rust.md) |
| Java | [Failure paths, transactions, and persistence](references/java.md) |
| C# and .NET | [Cancellation, dependency lifetimes, and data access](references/csharp.md) |

For other stacks, read only the relevant sections of the [upstream review guides](https://github.com/awesome-skills/code-review-skill/blob/main/SKILL.md#language-specific-guides). Treat language notes as leads. Verify version-dependent claims against the code and official documentation before reporting a defect.

Use the [review checklist](assets/review-checklist.md) when a change spans several components or when a review needs a coverage summary.

## Verify findings

- Before reporting a finding, check the callers, guards, and tests that might rule it out. For a diff, confirm whether it introduces the problem and label relevant issues already present in the base.
- Before declaring code unused, look for references in tests, fixtures, configuration, registries, and dynamic call sites relevant to the project.
- When running your own checks, record the state tested. Use a clean checkout of a committed candidate or a workspace that matches the submitted snapshot for the task paths and any relevant dependencies. Confirm the relevant state before and after testing. If you cannot establish it, report that limit. Keep your results separate from implementer evidence and use that evidence only when it applies to the candidate.
- Record severity, file and line, trigger, concrete impact, and a suggested correction. Keep uncertain concerns as questions or verification gaps. Treat stylistic preferences as optional, and report zero findings when no issue is confirmed.
- Use the repository's formatter and linter for routine style checks. Summarize a failed required check once and focus individual comments on issues that need engineering judgment.

## Record the review

Use the [report template](../implement-task/templates/code-review.md) for review records. In a delegated Full review, return the entry to the Orchestrator. For reviews you own directly, keep edits confined to the review record.

- **For `implement-task`:** Recheck the supplied `fixed` and `disputed` findings and apply the contract's status transitions. Include the exact task ID, round, and commit range or snapshot ID in the result. The Orchestrator appends it under **Review rounds**, updates **Active findings**, and preserves earlier entries. Issue `APPROVED` only if the criteria are met, required checks pass, and every Critical or High finding for the task is resolved. Otherwise, issue `CHANGES_REQUESTED` and identify what must be fixed or verified. Return the verdict and any new or reopened finding IDs.
- **For standalone reviews:** Return findings in order of impact and state the scope and verification limits, including when no findings were confirmed. For a known harness project, append the scope, snapshot, findings, and checks under **Standalone reviews** in `code-review.md`. Keep task verdicts and finding statuses tied to their original review rounds.
- When the user asks for a shareable PR review draft, use the [PR review template](assets/pr-review-template.md). Keep the harness's task verdict and finding records in their existing contract format.
