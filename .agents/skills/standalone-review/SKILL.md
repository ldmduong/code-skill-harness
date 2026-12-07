---
name: standalone-review
description: Use for a standalone code review explaining project structure, execution flow, and verified findings for learners, with results delivered in chat.
---

# Standalone Review

Review using the code and tools available in the current session. This skill is self-contained and has no dependency on other skills, harness scripts, project records, or delegated agents.

## Establish scope

- Identify the requested files, behavior, or diff baseline. Use the supplied code when reviewing a snippet. Clarify only when competing interpretations would materially change the review.
- Read relevant tests and affected callers. Search narrowly by changed symbols and inspect bounded ranges. Expand only to answer a specific unresolved question.
- Keep source and tests unchanged. Deliver findings in chat. Write a report file only when the user requests one.

## Verify behavior

- Trace each changed contract from input to observable result. Check compatibility, stored data, validation, authorization, cleanup, and side effects where affected.
- Challenge the riskiest branch with a concrete supported counterexample. Check interacting boundaries such as nested empties, missing values, inheritance, retries, or partial writes when the code supports them.
- Derive expectations from requirements, callers, and existing contracts. Confirm regression assertions would distinguish the faulty behavior. A passing test alone does not establish correctness.
- Before reporting a defect, inspect guards, callers, and tests that could rule it out. For a diff, distinguish newly introduced defects from relevant pre-existing ones.
- Run a focused check when it can resolve uncertainty using the available environment. State which checks actually ran and their results. Label unverified concerns as questions.
- Report performance or security issues only with a concrete affected path and trigger. Keep stylistic preferences separate from defects and omit low-value suggestions.

## Report

Write in the user's language for a student learning the codebase. Define unfamiliar technical terms briefly when first used. Connect each explanation to a real path or symbol. Distinguish observed behavior from inference.

Use the following report structure, scaled to the requested scope. For a snippet or small diff, cover only the surrounding structure and flow needed to understand it. For a repository review, sample its main entry points before presenting an overview and disclose unexplored areas.

1. **Purpose and scope.** Explain what the reviewed code does, the inputs it accepts, and the result users observe. State what was inspected.
2. **Main folders and files.** Show a compact tree of relevant top-level folders and entry files with a one-line responsibility for each. Add counts only when actually measured and useful; exclude generated, dependency, and cache directories from source counts and state that scope. Keep large trees focused on the reviewed area.
3. **Execution flow.** Trace one representative operation from its entry point through validation, business logic, data access, and output where those stages exist. Name actual files and functions at each step. Use a short numbered flow or Mermaid diagram when it makes the relationships clearer. Explain failure paths that matter to the review.
4. **Confirmed findings.** List defects by impact. For each, give severity, file and line when available, a concrete triggering input or state, expected versus actual behavior, user impact, and the smallest correction to consider. Explain why it fails in plain language and cite supporting code or test evidence. Report zero confirmed defects when appropriate.
5. **Checks and learning priorities.** State which checks ran and their results, remaining verification gaps, and a short reading order through the relevant files so the learner can verify the explanation independently. Keep optional improvements separate from confirmed defects.

Do not invent folder responsibilities, execution paths, counts, or test results. Ask a brief self-check question only when the user requests teaching or guided practice. Do not claim a formal harness approval or create review records as part of this standalone review.
