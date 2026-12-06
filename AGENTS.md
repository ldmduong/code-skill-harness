# Skill-harness

Follow the target repo's conventions and acceptance criteria. Preserve callers, stored data and boundary checks.

## Implementation intake

For unknown paths use `python scripts/harness_cli.py inspect --find handle_request src` with the actual symbol and module. Use bounded excerpts of source and tests together. Avoid broad regex alternatives. For a tested local bug run `python scripts/harness_cli.py gate <paths> --kind bug --self-check` before editing or loading skills. Use --require-review for uncertain core coverage. Add --project and --auto-start for tracked work, --resume for a continuation. Follow the JSON. Recheck at 4 or 6 files, a new module, or changed risk.

## Workflow and records

Reproduce before editing. Batch targeted tests and final diff. Check normal input and interacting boundaries (empty dimensions, missing values, partial writes as applicable). Derive expectations from callers. Report untracked Lite in chat. Full requires independent review and finish. Save unfinished work in handoff and verified reusable facts in memory. Reproduce a new issue before reusing prior conclusions.

## Skill routing

Load only the selected skill for missing details. Implementation → implement-task after gate. Trace → read-code. Review → review-code or security-review. Architecture → system-design. API → backend. Infrastructure → devops. UI → frontend-design or web-artifacts-builder. Browser tests → webapp-testing. MCP → mcp-builder. Docs → doc-coauthoring. Teaching → guided-learning. Benchmarks → eval-harness.
