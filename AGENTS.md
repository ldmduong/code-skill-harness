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
| Set up, run, grade, or report a benchmark | `eval-harness` |

### Implementation intake

1. **From the first intake read or search, cap combined output at 10,000 characters per tool call**, even when batching commands. Narrow paths, symbols, or line ranges before running the call. Confirm acceptance and identify target-relative paths, including likely tests in the same module. From the harness root, run `python scripts/harness_cli.py gate <paths> --kind <logic|bug|api|data|schema|architecture|security|infra|concurrency|docs|typo|format>` **once** before editing, choosing a kind of change. Use `--project <slug>` when known and add `--resume` for continuations. Use `--self-check` for low-risk logic or API work with clear tests, or `--require-review` if core coverage is uncertain.
2. If the gate returns `lightweight` with `track_records: false` and empty `memory_context`, stay in one session, keep the intake output cap, and **do not** open `implement-task` or project records. Otherwise open [implement-task](.agents/skills/implement-task/SKILL.md). For bugs, form a hypothesis within three reads or searches and run a focused reproduction before editing.
3. **Do not rerun the Lite gate** for edits or tests in the same module within three ordinary files. Rerun only if a fourth file is added, a module boundary is crossed, or a change to sensitive config, core runtime, or review requirements invalidates the decision.

## Workflow and records

- Use the Review Gate to select Lite or Full. In Lite, handle up to five ordinary files in one pass. Apply matching memory and batch tests and final diff inspection in one call. Check an edge case and a valid case per changed behavior. For untracked work, report in chat and skip record commands. Routine review covers affected security controls.
- Keep Lite in one session by default. In Full, use an authorized fresh Reviewer after preflight. Delegate other roles only where it helps. [Full roles](.agents/skills/implement-task/references/full-workflow.md#roles)
- Track continuations, changes to four or more files, and formal reviews. Save a handoff only for unfinished work. Save verified, reusable invariants in memory. Trace the current task's entry point before using a saved path or symbol. [Record guide](.agents/skills/implement-task/references/project-records.md)
- For a new issue, carry forward only file or module pointers. Use memory for architecture orientation. Reproduce the new bug and read its relevant tests and edge cases before applying an earlier pattern. [Cross-issue handoff](.agents/skills/implement-task/references/project-records.md#starting-a-new-issue)
- Reuse the context pack. Open only missing or changed ranges.

Write skills in English with matching YAML `name` and a trigger-only `description` under 35 words combined. Validate metadata and links. Report the outcome, checks, and gaps in the user's language.
