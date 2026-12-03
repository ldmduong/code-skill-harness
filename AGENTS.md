# Skill-harness

## Working rules

- Keep workflows in `.agents/skills/` and records in `projects/<project>/`. Find the target in the request or active `handoff.md` and follow its `AGENTS.md` and conventions. The applicable linked plan defines scope and acceptance. A self-contained request can supply both.
- Read affected ranges and trace callers, tests, fixtures, config, exports, and stored data. Check for breakage, data loss, and exposure. Fix root causes.
- Make the smallest complete change. Prefer project code, then standard or platform APIs, then installed dependencies. Preserve unrelated work, compatibility, data formats, boundary validation, error handling, security, accessibility, and required hardware calibration.
- Update affected callers and run relevant checks. Add a focused test or assertion for new behavior they miss. Mark shortcuts as `shortcut: <limit>, <when to upgrade>`.

## Skill routing

Honor explicit skill requests. Otherwise route by outcome and open `.agents/skills/<name>/SKILL.md`. Implementation starts with `implement-task`. Load specialists and reference sections when their step needs them.

| Outcome | Skill |
| --- | --- |
| Implement, fix, refactor, resume, or address findings | `implement-task` |
| Trace or explain code | `read-code` |
| Review code or a diff | `review-code` |
| Requested or required security audit | `security-review` |
| Architecture or data flow | `system-design` |
| APIs, business logic, or data | `backend` |
| Infrastructure, deployment, or CI | `devops` |
| UI design / visual theme / standalone HTML | `frontend-design` / `theme-factory` / `web-artifacts-builder` |
| Browser testing | `webapp-testing` |
| MCP server | `mcp-builder` |
| Draft docs / teach with hints | `doc-coauthoring` / `guided-learning` |
| Benchmark harness workflows | `eval-harness` |

## Workflow and records

- Use the Review Gate to select Lite or Full. In Lite, handle up to five ordinary files in one pass. Apply matching memory, make the change, test, and check the diff. Routine review covers affected security controls.
- Default to one session for up to five files unless an independent check is needed. From six files, delegate only where it helps. Use authorized subagents and pass relevant evidence. [Full roles](.agents/skills/implement-task/references/full-workflow.md#roles)
- Track continuations, changes to four or more files, and formal reviews. Save a handoff only for unfinished work. Add only verified, reusable memory. [Record guide](.agents/skills/implement-task/references/project-records.md)
- Reuse the context pack. Open only missing or changed ranges.

Write skills in English with matching YAML `name` and a trigger-only `description` under 35 words combined. Validate metadata and links. Report the outcome, checks, and gaps in the user's language.
