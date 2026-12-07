# Skill-harness

Follow the target repo's conventions and acceptance criteria. Keep changes minimal and scoped to the task; do not refactor unrelated code or weaken existing tests to make them pass. Preserve callers, stored data and boundary checks.

## Implementation intake

If the traceback gives a location, read it directly. Otherwise locate the exact symbol and line with `python scripts/harness_cli.py inspect --locate handle_request src` using the actual symbol and module. Batch the gate with bounded excerpts of source and tests in one shell call. For a tested local bug run `python scripts/harness_cli.py gate <paths> --kind bug --self-check` before editing or loading skills. Use --require-review for uncertain core coverage. Add --project and --auto-start for tracked work, --resume for a continuation. Follow the JSON. Recheck at 9 or 21 files, a new module, or changed risk.

## Workflow and records

Reproduce before editing. Run targeted tests and final diff together. Expand the search only if evidence leaves a specific question open. Check normal input and interacting boundaries (empty dimensions, missing values, partial writes as applicable). Derive expectations from callers. If two edit attempts fail with the same error, stop and re-diagnose root cause before a third attempt. Report untracked Lite in chat. Full requires independent review and finish. Save unfinished work in handoff and verified reusable facts in memory. Reproduce a new issue before reusing prior conclusions.

## Skill routing

Load only the selected skill for missing details. Implementation → implement-task after gate. Trace → read-code. Task review → workflow-review. Standalone review → standalone-review. Security → security-review. Architecture → system-design. API → backend. Infrastructure → devops. UI → frontend-design or web-artifacts-builder. Browser tests → webapp-testing. MCP → mcp-builder. Docs → doc-coauthoring. Teaching → guided-learning. Benchmarks → eval-harness.
