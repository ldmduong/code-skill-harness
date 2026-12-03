# Code Skill Harness

A Markdown-based workflow for Codex, Claude Code, Google Antigravity, and GitHub Copilot. It gives the agent reusable skills for design, implementation, and review, plus project records it can use to pick up work in a fresh session.

## Install into a project

With Git and Python 3 installed, clone the harness and point the installer at your project. For example, in PowerShell:

```powershell
git clone https://github.com/ldmduong/code-skill-harness.git "D:\code-skill-harness"
python "D:\code-skill-harness\scripts\install.py" "D:\pixelgame"
```

Open `D:\pixelgame` in your coding agent. Ask `Use the implement-task skill for this project. Fix the Restart button and run the relevant tests.`

| Agent | Installed entry points |
| --- | --- |
| Codex | `AGENTS.md` and `.agents/skills/`. [Documentation](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `CLAUDE.md` imports `AGENTS.md`, and `.claude/skills/` loads the skills. [Instructions](https://code.claude.com/docs/en/memory#agentsmd) · [Skills](https://code.claude.com/docs/en/skills) |
| Google Antigravity | `AGENTS.md` and `.agents/skills/`. [Documentation](https://antigravity.google/docs/customization-discovery/) |
| GitHub Copilot | `.github/copilot-instructions.md` and `.agents/skills/`. [Instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) · [Skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) |

The four agents share the same `.skill-harness/` files and keep their project records in `.skill-harness/projects/`. The installer preserves existing project instructions and skips existing skill folders with the same name. Rerunning against the same source keeps the installation in place. A different version of an existing runtime file is reported for manual reconciliation.

## Use the harness from its own checkout

Clone the harness and start Codex from its root so it can find [`AGENTS.md`](AGENTS.md) and the skills under [`.agents/skills/`](.agents/skills/).

```sh
git clone https://github.com/ldmduong/code-skill-harness.git
cd code-skill-harness
codex
```

In Codex Desktop, open the `code-skill-harness` folder as the workspace. Give Codex a project name and a target folder it can access. For example, if `my-app` is next to the harness checkout, try this prompt.

```text
Use $implement-task for project my-app. The target is ../my-app.
Return HTTP 409 when an email is already registered and add a regression test.
Leave the changes uncommitted.
```

To resume an unfinished task in a fresh session, open the harness and ask Codex to use the checkpoint and any matching handoff for `my-app`. For a standalone task, invoke the relevant skill directly, such as `$read-code` to trace a request through an unfamiliar codebase. [How Codex loads project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [How Codex loads skills](https://learn.chatgpt.com/docs/build-skills)

## Workflow

Install Lite with `python scripts/install.py D:/pixelgame --profile lite`. Commands use the installed profile by default. Use `--profile standard` on a command to override it for formal review. Lite runs tests and inspects the diff in one pass for up to five ordinary files. Auth, database schema, infrastructure, and required reviews go through Standard's Full Workflow.

For a low-risk task with fewer than four affected files that fits in one session, use pass-through. Run the review gate with `--project <slug>` for any relevant memory and use the returned `memory_context` while editing, testing, and inspecting the diff. Check `track_records` for continuations, larger changes, or formal review. [Gate options](.agents/skills/implement-task/references/review-gate.md)

Use [Fast-track](.agents/skills/implement-task/SKILL.md#fast-track) for small, low-risk tasks that can be completed in one session. You can ask for it with `Use Fast-track for this change.` The agent applies the change, inspects it, and runs the relevant checks in one pass. It uses the checkpoint for progress worth keeping and memory for verified lessons useful to later tasks.

Standard allows Fast-track for low-risk changes to up to three files. For logic or API changes with clear tests, the Coder runs the tests and checks the diff in the same pass. Standard routes four or more affected files to Full Workflow. If the second review requests changes, the task stops and the handoff records the decision needed from the user.

| Role | Responsibility |
| --- | --- |
| Orchestrator | Select one task, coordinate the other roles, and record progress, checks, and the next action. |
| Designer | Work through architecture decisions when needed and define acceptance criteria. |
| Coder | Read the relevant code, make the smallest complete change, and run the checks that cover it. |
| Reviewer | Review the exact candidate and record evidence, findings, and a verdict. |

Run the necessary roles in one session by default, including Full Workflow review. Use a subagent only for an independent cross-check or when a task with six or more affected files benefits from delegating a specific role. A self-contained request can supply its own acceptance criteria. If the task belongs to an existing plan, link the plan in the checkpoint. Review a commit range for committed changes or a file snapshot for uncommitted changes and folders without Git. [Task workflow](.agents/skills/implement-task/SKILL.md) · [Review contract](.agents/skills/implement-task/references/review-contract.md)

## Project records

Keep records for each target in its own `projects/<project>/` folder. Run this command from the harness root with Python 3 to create the checkpoint, code review, and memory templates.

```sh
python scripts/init_project.py my-app
```

The initializer preserves existing records. Use `--only checkpoint` or repeat `--only` to create just the records you need. The [project templates](.agents/skills/implement-task/templates/) show the record format.

Start a session with the [context pack](.agents/skills/implement-task/references/project-records.md#start-with-a-context-pack). It includes a short instruction for opening only records with relevant missing details.

```sh
python scripts/harness_cli.py start my-app
python scripts/harness_cli.py start my-app --max-tokens 800 --keyword invoices
```

Standard `start` can include matching memory entries and the current task's unfinished handoff when they fit within its 1000-byte ceiling. Lite uses a 350-byte ceiling and allows inline code only below 60 lines. Lite initializes checkpoint and memory when records are needed, with handoff created at a pause.

The compact pack includes the open task, short Git status, and up to two memory headings. The expanded pack includes up to five headings, tracked paths in relevant modules, and a blocker from the current task's unfinished handoff. The default budget is 350 for a compact session and 600 when at least four files have changes or the task is blocked, under review, or awaiting changes. When one or two memory entries match, the default budget can rise to 800 to include their text. Use the listed headings to look up missing entries. Set `--max-tokens 300` for an explicit compact limit or a value such as `800` for an expanded pack. The output uses a conservative UTF-8 byte limit with a hard cap of 1000.

The target comes from `--workspace`, the checkpoint's `Target workspace`, or the installed harness's parent project. Relative checkpoint paths resolve from that file. The pack searches memory using the task ID and title, or the terms passed with repeated `--keyword` flags. Module paths come from changed directories or, on a clean working tree, from tracked paths matching the search terms. In the two-character Git status, a dot marks an unchanged column.

The expanded pack includes the matching handoff's completed work and next action when available. It can inline a tracked diff and checkpoint hot-file ranges when the combined source and diff have fewer than 120 lines and fit the budget. In the checkpoint, list each path under `## Hot files`. Add a range such as `L20-L35` after its backticked path for a large file. The pack marks partial excerpts and falls back to file paths for larger changes.

Record the current task's verified `Test command` on one line in the checkpoint. The pack shows the full command when it fits and refers to the checkpoint otherwise.

Write `handoff.md` when a session ends with unfinished work. Create it with `python scripts/init_project.py my-app --only handoff` when needed. When a task is done, leave a missing handoff absent and clear an existing handoff for that task. [Session handoff rule](.agents/skills/implement-task/references/project-records.md#session-handoff)

Finish after updating the records. The command runs the checkpoint's confirmed `Test command` in the target workspace, records `Last test result`, and checks the records. Add `--records-only` when tests already ran or when pausing, `--require-handoff` to check a pause handoff, and `--memory-updated` after editing memory. The verifier reports missing fields and locations of possible secrets. [Finish options](.agents/skills/implement-task/references/project-records.md#verify-project-records)

```sh
python scripts/harness_cli.py finish my-app --mode fast-track --summary "Fixed invoice rounding"
```

Enable the pre-commit check once in each clone using Python 3.10 or newer.

```sh
python scripts/install_record_hook.py
```

In a project with the installed harness, use `python .skill-harness/scripts/install_record_hook.py`. If the project already manages Git hooks, the installer prints the command to add to its existing hook. The hook checks changed records in the Git index, so stage any corrections before retrying the commit. Newly added records can use the unedited project templates as scaffolds. The harness repository's `Verify project records` GitHub Actions workflow checks changed records on pull requests and pushes to `main`.

| File | Use it to find |
| --- | --- |
| `checkpoint.md` | The current task, scope, acceptance criteria, and verified progress. |
| `handoff.md` | The next action or the condition for resuming blocked work. |
| `code-review.md` | Review rounds, findings, and verdicts tied to a specific candidate. |
| `memory.md` | Verified decisions, discoveries, and pitfalls worth reusing on later tasks. |

Store only durable observations in memory. Search relevant headings first, then check the source against the current code before using an entry. Keep sensitive project details out of records you share.

Mark an outdated entry with `[superseded]` at the end of its heading. After memory updates, the workflow archives marked entries into `memory-archive.md` when `memory.md` exceeds 200 lines. Run it manually from the harness root or pass `--max-lines` to choose a different threshold.

```sh
python scripts/prune_memory.py my-app
```

## Skills

| Area | Available skills |
| --- | --- |
| Task workflow | [implement-task](.agents/skills/implement-task/SKILL.md), [read-code](.agents/skills/read-code/SKILL.md), [review-code](.agents/skills/review-code/SKILL.md) |
| Pre-release or focused security audit | [security-review](.agents/skills/security-review/SKILL.md) |
| Architecture and delivery | [system-design](.agents/skills/system-design/SKILL.md), [backend](.agents/skills/backend/SKILL.md), [devops](.agents/skills/devops/SKILL.md), [mcp-builder](.agents/skills/mcp-builder/SKILL.md) |
| Frontend and browser | [frontend-design](.agents/skills/frontend-design/SKILL.md), [webapp-testing](.agents/skills/webapp-testing/SKILL.md), [web-artifacts-builder](.agents/skills/web-artifacts-builder/SKILL.md), [theme-factory](.agents/skills/theme-factory/SKILL.md) |
| Writing and learning | [doc-coauthoring](.agents/skills/doc-coauthoring/SKILL.md), [guided-learning](.agents/skills/guided-learning/SKILL.md) |
| Evaluation | [eval-harness](.agents/skills/eval-harness/SKILL.md) |

For a release candidate, ask `Use $security-review to audit this release candidate.` Routine code review checks affected security controls within the change.

The core workflow is defined in Markdown. Skills with helper scripts document their own tooling requirements.

## Benchmarks

Use [`benchmarks/cases.md`](benchmarks/cases.md) to define tasks with a known starting state and acceptance checks. Compare the same cases against a baseline in fresh sessions. Record correctness, safety, code quality, token use, and wall time in [`benchmarks/results.md`](benchmarks/results.md). The repository currently provides the benchmark format and rubric.

## License and credits

Original contributions to Code Skill Harness are licensed under the [Apache License, Version 2.0](LICENSE). Third-party materials retain their upstream terms.

- **Anthropic Agent Skills.** The `frontend-design`, `mcp-builder`, `theme-factory`, `web-artifacts-builder`, and `webapp-testing` folders retain their upstream Apache 2.0 license files. The adapted `doc-coauthoring` skill has an unconfirmed upstream license and is outside the scope of this repository's license declaration. [Source repository](https://github.com/anthropics/skills) · [Upstream `doc-coauthoring` license discussion](https://github.com/anthropics/skills/issues/2274)
- **Claude-Mem.** Its approach of searching before loading detailed observations inspired the per-project memory workflow. [Claude-Mem search workflow](https://github.com/thedotmack/claude-mem/blob/main/docs/public/usage/search-tools.mdx)
- **Ponytail.** The guidance in [`AGENTS.md`](AGENTS.md) on making the smallest complete change is adapted from Ponytail. [Upstream guidance](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md) · [MIT license notice](LICENSE.ponytail)
- **awesome-skills/code-review-skill.** The PR analyzer is adapted from this review skill. [Source repository](https://github.com/awesome-skills/code-review-skill) · [MIT license notice](.agents/skills/review-code/LICENSE.upstream)
