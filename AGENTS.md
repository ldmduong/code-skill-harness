# Skill-harness

## Working rules

- Keep workflows in `.agents/skills/` and records in `projects/<project>/`. Find the target in the request or active `handoff.md` and follow its `AGENTS.md` and conventions. The applicable linked plan defines scope and acceptance. A self-contained request can supply both.
- Read affected ranges and trace callers, tests, fixtures, config, exports, and stored data. Check for breakage, data loss, and exposure. Fix root causes.
- Make the smallest complete change. Prefer project code, then standard or platform APIs, then installed dependencies. Preserve unrelated work, compatibility, data formats, boundary validation, error handling, security, accessibility, and required hardware calibration.
- Update affected callers and run relevant checks. Add a focused test or assertion for new behavior they miss. Mark shortcuts as `shortcut: <limit>, <when to upgrade>`.

## Skill routing

Honor explicit skill requests. Otherwise route by outcome. Load specialists and references when needed.

| Outcome | Skill |
| --- | --- |
| Implement, fix, refactor, resume, or address findings | Start with the implementation intake below |
| Trace or explain code | `read-code` |
| Review code or a diff | `review-code` |
| Requested or required security audit | `security-review` |
| Architecture or data flow | `system-design` |
| APIs, business logic, or data | `backend` |
| Infrastructure, deployment, or CI | `devops` |
| UI design or visual theme / standalone HTML | `frontend-design` / `web-artifacts-builder` |
| Browser testing | `webapp-testing` |
| MCP server | `mcp-builder` |
| Draft docs / teach with hints | `doc-coauthoring` / `guided-learning` |
| Benchmark harness workflows | `eval-harness` |

### Implementation intake

1. Confirm acceptance and likely paths. From the harness root, run `python scripts/review_gate.py <paths> --kind <category>` before editing. Use target-relative paths and the known `--project <slug>` to check memory. Add `--resume` with that slug for continuations. Use `--self-check` for low-risk logic or API work with clear tests. Pass `--require-review` when coverage of affected core behavior or critical failures is uncertain.
2. If the result is `lightweight` with `track_records: false` and empty `memory_context`, proceed directly in one session. Use the repo map if helpful. For bugs, state a hypothesis within three initial reads or searches and run a focused reproduction before editing. Skip `implement-task` unless explicitly requested. Skip record reads, context packing, record updates, and `finish`.
3. Batch any remaining tests and final diff inspection in one shell call. If required checks pass and paths, classification, and review requirements stay the same, close untracked Lite in the final reply using that evidence. Skip separate status, confirmation, and closeout calls. Otherwise, rerun the gate with verification where practical. Open [implement-task](.agents/skills/implement-task/SKILL.md) for other gate outcomes, matching memory, tracking, or unclear classification.

## Workflow and records

- Use the Review Gate to select Lite or Full. In Lite, handle up to five ordinary files in one pass. Apply matching memory, make the change, test, and check the diff. Routine review covers affected security controls.
- Keep Lite in one session by default. In Full, use an authorized fresh Reviewer after preflight. Delegate other roles only where it helps. [Full roles](.agents/skills/implement-task/references/full-workflow.md#roles)
- Track continuations, changes to four or more files, and formal reviews. Save a handoff only for unfinished work. Add only verified, reusable memory. [Record guide](.agents/skills/implement-task/references/project-records.md)
- Reuse the context pack. Open only missing or changed ranges.

Write skills in English with matching YAML `name` and a trigger-only `description` under 35 words combined. Validate metadata and links. Report the outcome, checks, and gaps in the user's language.
