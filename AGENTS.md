# Skill-harness

## Working rules

- Keep workflows in `.agents/skills/` and records in `projects/<project>/`. Find the target in the request or active `handoff.md` and follow its `AGENTS.md` and conventions. The applicable linked plan defines scope and acceptance. A self-contained request can supply both.
- Read affected ranges and trace callers, tests, fixtures, config, exports, and stored data. Check for breakage, data loss, and exposure. Fix root causes.
- Make the smallest complete change. Prefer project code, then standard or platform APIs, then installed dependencies. Preserve unrelated work, compatibility, data formats, boundary validation, error handling, security, accessibility, and required hardware calibration.
- Update affected callers and run relevant checks. Add a focused test or assertion for new behavior they miss. Mark shortcuts as `shortcut: <limit>, <when to upgrade>`.

## Skill routing

For implementation work, **run the gate before opening `implement-task`, its adapter, or its references**. For other work, honor explicit skill requests and route by outcome. Load specialists and references when needed.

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

On installed projects, use `python .skill-harness/scripts/tool_guard.py read PATH [START [END]]` or `python .skill-harness/scripts/tool_guard.py run -- rg ARGS` for bounded reads and searches. Use the implementation instructions returned by the gate when present.

1. **From the first intake read or search, cap combined output at 10,000 characters per read/search tool call across the session**, even when batching commands. Narrow paths, symbols, or line ranges before running the call. Confirm acceptance and identify target-relative paths, including likely tests in the same module. From the harness root, run `python scripts/harness_cli.py gate <paths> --kind <logic|bug|api|data|schema|architecture|security|infra|concurrency|docs|typo|format>` **once within your first 1–3 intake calls** before editing, choosing a kind of change. Use `--project <slug>` when known and add `--resume` for continuations. Use `--self-check` for low-risk logic or API work with clear tests, or `--require-review` if core coverage is uncertain.
2. Use `--auto-start` with a known project and reuse the returned startup checklist. Load `implement-task` only after a non-lightweight or tracked result when the checklist leaves missing details. For untracked Lite, use inline `memory_context`, stay in one session, keep the intake output cap, and skip project records. For bugs, form a hypothesis within three reads or searches and run a focused reproduction before editing.
3. Use the gate's routing. Ordinary changes can use **untracked Lite for 1–3 files**, **tracked Lite for 4–5 files**, and **Full for 6 or more files**. Continuations may require tracking at any size. Formal review requirements select Full at any size. Reuse the Lite decision within the same module and file-count band. Rerun when scope reaches 4 or 6 files, crosses modules, or changes the risk or review requirements.
4. **Lite Self-Diff Audit:** Batch relevant tests and final `git diff` in one shell call. Use that output to check one valid case and one relevant edge case per changed behavior, such as empty, missing, or reversed input. Compare expected behavior with the changed branches and test assertions. Fix mismatches before closing. **Make no separate shell call for the audit.** Report untracked completion in chat.

## Workflow and records

- Routine review covers affected security controls.
- Keep Lite in one session by default. In Full, use `harness_cli.py review` for a scoped Git candidate and `finish` after approval. Delegate other roles only where it helps.
- Save a handoff only for unfinished work. Save verified, reusable invariants in memory. Trace the current task's entry point before using a saved path or symbol.
- For a new issue, carry forward only file or module pointers. Use memory for architecture orientation. Reproduce the new bug and read its relevant tests and edge cases before applying an earlier pattern.
- Reuse the context pack. Open only missing or changed ranges.
