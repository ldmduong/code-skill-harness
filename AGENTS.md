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

For implementation tasks, run the [review gate](.agents/skills/implement-task/SKILL.md#review-gate) before choosing a workflow. Use [Fast-track](.agents/skills/implement-task/SKILL.md#fast-track) by default for low-risk work in up to three files that fits in one session. For logic or API changes, the Coder runs the agreed tests and inspects the final diff in the same pass. Use Full Workflow for four or more files, schema, architecture, or security changes, or when the user, repository, or task state requires it. Submit at most two review rounds. If the second review requests changes, stop and record the findings and the decision needed from the user in `handoff.md`.

For standalone requests outside implementation, use the relevant skill directly. When delegation is available for the full workflow, assign the work to the appropriate agent. A single agent can follow the same role boundaries in sequence where permitted.

| Role | Primary skills | Supporting skills | Responsibility and output |
| --- | --- | --- | --- |
| Orchestrator | [implement-task](.agents/skills/implement-task/SKILL.md) | [read-code](.agents/skills/read-code/SKILL.md) when context needs verification | Select one task, pass work between roles, track results in `checkpoint.md`, and hand off unfinished work. |
| Designer | [system-design](.agents/skills/system-design/SKILL.md) | [read-code](.agents/skills/read-code/SKILL.md) for the existing system, [doc-coauthoring](.agents/skills/doc-coauthoring/SKILL.md) for specs, [guided-learning](.agents/skills/guided-learning/SKILL.md) for a guided design discussion | Return the design, trade-offs, scope, and acceptance criteria. Update the plan when requested. |
| Coder | [read-code](.agents/skills/read-code/SKILL.md) and the relevant specialist skill | [backend](.agents/skills/backend/SKILL.md), [frontend-design](.agents/skills/frontend-design/SKILL.md), [devops](.agents/skills/devops/SKILL.md), [mcp-builder](.agents/skills/mcp-builder/SKILL.md), [webapp-testing](.agents/skills/webapp-testing/SKILL.md), [theme-factory](.agents/skills/theme-factory/SKILL.md), or [web-artifacts-builder](.agents/skills/web-artifacts-builder/SKILL.md) | Implement the assigned task in the target repository. Return the changes, review candidate, and actual check results. |
| Reviewer | [review-code](.agents/skills/review-code/SKILL.md) | [read-code](.agents/skills/read-code/SKILL.md) to trace behavior, [webapp-testing](.agents/skills/webapp-testing/SKILL.md) for browser evidence | Independently review the exact candidate and write evidence, findings, and the verdict to `code-review.md`. |

1. The orchestrator delegates architecture decisions to the designer when needed. If the task and its acceptance criteria are clear, start with the coder.
2. The orchestrator gives the coder the target repository, scope, and acceptance criteria. When using a file snapshot, give the coder the [baseline instructions](.agents/skills/implement-task/references/review-contract.md#file-snapshots) before editing. After implementation, send the exact review candidate, criteria, and check results to the reviewer.
3. If review requests changes, give the findings to the coder and submit the updated candidate for a new review within the [task loop's stop conditions](.agents/skills/implement-task/references/full-workflow.md#task-loop-and-stop-conditions). Use the checkpoint to resume a pending round. Mark the task complete only when the current candidate has passed the required checks and has a matching approval.

Use [security-review](.agents/skills/security-review/SKILL.md) for a dedicated audit requested by the user or required by the target repository, typically before release. Routine code review checks the affected security controls within the diff.

## Track project work

In the full workflow, the orchestrator records progress and checks in `checkpoint.md`. Write `handoff.md` only when the session ends with unfinished work. Follow the [session handoff rule](.agents/skills/implement-task/references/project-records.md#session-handoff) when pausing or completing a resumed task. The reviewer owns review rounds and verdicts in `code-review.md`. When resuming, confirm that the saved notes match the current request, task, and workspace. Apply the [review contract](.agents/skills/implement-task/references/review-contract.md) to confirm that approval matches the task, round, and candidate, either a commit range or a file snapshot.

The orchestrator keeps verified decisions, discoveries, and pitfalls that can help future tasks in the project's `memory.md`. Search headings for the confirmed target repository and verify the source of any entry before applying it.

## Maintain skills and report results

- Write new or updated skill instructions in English. Open each `SKILL.md` with YAML `name` and `description`. Use the folder name as `name`. Keep both values under 35 words combined and use `description` only for when to invoke the skill. Add reference files or assets only when they have a clear use. Validate skill metadata and local links after editing.
- Reply in the user's language. Lead with the outcome and report the checks you ran.
