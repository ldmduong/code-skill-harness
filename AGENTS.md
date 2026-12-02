# Skill-harness

### Before you write

Keep reusable workflows in `.agents/skills/` and project records in `projects/<project>/`. Identify the target repository from the user's request or the matching checkpoint. Follow the target repository's applicable `AGENTS.md` and conventions when working there. Use an applicable linked plan when one exists. A self-contained request can supply its own acceptance criteria.

Read the request and locate the affected symbols before opening source files. Start with the relevant line ranges. Identify every caller, test, fixture, configuration file, export, or stored format the change must reach. Check which callers might stop working and which data could be lost or exposed. Keep the scope to what the request requires. For a bug, search for all callers before changing shared code and fix the root cause once.

### Make the smallest complete change

Take the first option that fully meets the request:

1. Check whether the change needs to exist. For an open-ended request, deliver the smallest version that does the core job.
2. Reuse the project's existing helper, component, service, or pattern when it fits.
3. Use a standard library or platform feature when the project has no suitable convention.
4. Reuse an installed dependency when needed.
5. Use one clear line when the reader can understand it at a glance.
6. Otherwise, write the least code that handles the relevant cases.

- Finish every affected caller, test, fixture, and setting. Preserve unrelated work, existing interfaces, and data formats. Keep validation and error handling when moving or merging code.
- Prefer deleting unnecessary code. Add wrappers, conversions, abstractions, options, boilerplate, or dependencies only when the task requires them. Between similarly small changes, choose the one that handles edge cases correctly.
- Comment on constraints that the code cannot show. For a shortcut with a known limit, use `shortcut: <the limit>, <when to upgrade>`.
- Use the target repository's checks. Add one focused test or an assert-based self-check for new nontrivial behavior that existing checks would miss. Trivial changes need no new test. Record actual results and material gaps.
- Preserve trust-boundary validation, error handling that prevents data loss, security, accessibility, required hardware calibration, and every requested behavior.

## Roles and workflow

Open linked skills and references only when the task or selected workflow calls for them.

For implementation, use [implement-task](.agents/skills/implement-task/SKILL.md) and run its [review gate](.agents/skills/implement-task/SKILL.md#review-gate) to select Fast-track or Full Workflow. For standalone requests, use the relevant skill directly.

| Role | Primary skills | Supporting skills | Responsibility and output |
| --- | --- | --- | --- |
| Orchestrator | [implement-task](.agents/skills/implement-task/SKILL.md) | [read-code](.agents/skills/read-code/SKILL.md) when context needs verification | Select one task, pass work between roles, track results in `checkpoint.md`, and hand off unfinished work. |
| Designer | [system-design](.agents/skills/system-design/SKILL.md) | [read-code](.agents/skills/read-code/SKILL.md) for the existing system, [doc-coauthoring](.agents/skills/doc-coauthoring/SKILL.md) for specs, [guided-learning](.agents/skills/guided-learning/SKILL.md) for a guided design discussion | Return the design, trade-offs, scope, and acceptance criteria. Update the plan when requested. |
| Coder | [read-code](.agents/skills/read-code/SKILL.md) and the relevant specialist skill | [backend](.agents/skills/backend/SKILL.md), [frontend-design](.agents/skills/frontend-design/SKILL.md), [devops](.agents/skills/devops/SKILL.md), [mcp-builder](.agents/skills/mcp-builder/SKILL.md), [webapp-testing](.agents/skills/webapp-testing/SKILL.md), [theme-factory](.agents/skills/theme-factory/SKILL.md), or [web-artifacts-builder](.agents/skills/web-artifacts-builder/SKILL.md) | Implement the assigned task in the target repository. Return the changes, review candidate, and actual check results. |
| Reviewer | [review-code](.agents/skills/review-code/SKILL.md) | [read-code](.agents/skills/read-code/SKILL.md) to trace behavior, [webapp-testing](.agents/skills/webapp-testing/SKILL.md) for browser evidence | Independently review the exact candidate and write evidence, findings, and the verdict to `code-review.md`. |

Follow [Full Workflow](.agents/skills/implement-task/references/full-workflow.md#workflow) for role handoffs, review evidence, and stop conditions. Delegate where authorized or follow the role boundaries in sequence where permitted.

Use [security-review](.agents/skills/security-review/SKILL.md) for a dedicated audit requested by the user or required by the target repository, typically before release. Routine code review checks the affected security controls within the diff.

## Track project work

Use the [project records guide](.agents/skills/implement-task/references/project-records.md) for `checkpoint.md`, `code-review.md`, `handoff.md`, and `memory.md`. Keep progress and checks in the checkpoint and review verdicts in the review record. Write a handoff only for unfinished work. Save verified, reusable observations in memory. On resume, match saved notes to the current task and workspace.

## Maintain skills and report results

- Write new or updated skill instructions in English. Open each `SKILL.md` with YAML `name` and `description`. Use the folder name as `name`. Keep both values under 35 words combined and use `description` only for when to invoke the skill. Add reference files or assets only when they have a clear use. Validate skill metadata and local links after editing.
- Reply in the user's language. Lead with the outcome and report the checks you ran.
