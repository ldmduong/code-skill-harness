# Code Skill Harness

A Markdown-based workflow for Codex, Claude Code, Google Antigravity, and GitHub Copilot. It gives the agent reusable skills for design, implementation, and review, plus project records it can use to pick up work in a fresh session.

## Install into a project

Install once with Git and Python 3.10 or newer. This PowerShell example installs the harness into an existing project.

```powershell
git clone https://github.com/ldmduong/code-skill-harness.git "D:\code-skill-harness"
python "D:\code-skill-harness\scripts\install.py" "D:\pixelgame"
```

Add `--hook` to install the optional Git pre-commit check in the same command. Add `--profile full` to select the Full workflow.

### Runtime tool guards

Installation registers project hooks for Codex CLI, Claude Code, GitHub Copilot CLI, and Antigravity. Enable or trust the project hooks in the host if prompted. Keep `python` on PATH on Windows or `python3` on PATH on Linux and macOS. Existing hook entries are preserved.

Use these commands from the project root. Substitute `python3` when using that launcher. Each returns at most 10,000 characters, including a truncation notice. `run` captures stdout and stderr together and preserves the program's exit status.

```sh
python .skill-harness/scripts/tool_guard.py read src/app.py 20 80
python .skill-harness/scripts/tool_guard.py run -- rg -n load_config src
```

The hooks route recognized read and search tools to these commands and reject direct reads of the installed `implement-task` skill. The existing `harness_cli.py gate` returns the skill for tracked work. Untracked Lite keeps the small decision JSON. Claude Code and Copilot CLI also cap supported shell tool results through their post-tool hooks.

Coverage depends on the host having project hooks enabled and surfacing the tool call. Unmediated tools, files loaded internally by the host, and arbitrary shell programs that read files dynamically require host permissions or a controlled runner for strict enforcement.

Open the project in Codex, Claude Code, Antigravity, or GitHub Copilot and prompt it directly. Both Lite and Full work this way.

- **Start work.** “Fix the Restart button and run the relevant tests.”
- **Resume work.** “Continue the unfinished task in project pixelgame.”

The agent selects the workflow and runs the record commands when needed. Include the task ID if the project has several unfinished tasks.

<details>
<summary>Agent entry points and standalone checkout</summary>

| Agent | Installed entry points |
| --- | --- |
| Codex | `AGENTS.md` and `.agents/skills/`. [Skills documentation](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `CLAUDE.md` imports `AGENTS.md`, and `.claude/skills/` loads the skills. [Instructions](https://code.claude.com/docs/en/memory#agentsmd) · [Skills](https://code.claude.com/docs/en/skills) |
| Google Antigravity | `AGENTS.md` and `.agents/skills/`. [Documentation](https://antigravity.google/docs/customization-discovery/) |
| GitHub Copilot | `.github/copilot-instructions.md` and `.agents/skills/`. [Instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) · [Skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) |

The installer preserves existing project instructions and skill folders. If an installed runtime file differs from the source, it asks for manual reconciliation.

You can also open the harness checkout as your workspace. Include the project name and target path in either prompt, for example “Fix the Restart button for pixelgame in ../pixelgame and run the relevant tests.”

</details>

## Workflow

Lite is the default and handles ordinary work in one pass. Small tasks can use a matching memory note and finish with tests and a diff check. The agent uses the rolling handoff for tracked work and escalates to Full when the change needs formal review. [Task workflow](.agents/skills/implement-task/SKILL.md) · [Review Gate](.agents/skills/implement-task/references/review-gate.md)

Ask for **Full** when you need formal review for a task, or install with `--profile full` to make it the project default.

For manual checks, run `python scripts/harness_cli.py --help` from the harness root. Use `gate --project <slug> --auto-start` with task paths and a category to route work and load tracked context. For Full Git work, `review` verifies the candidate and runs a fresh Codex Reviewer, then `finish` validates the verdict and closes the task. [Full Workflow commands](.agents/skills/implement-task/references/full-workflow.md#automated-git-workflow)

## Project records

The agent keeps reusable lessons in memory.md and points to unfinished work in a rolling handoff. The handoff allows up to 1,400 characters in Lite and 2,000 characters in Full. It creates a review record for formal review. [Record commands, templates, and hook setup](.agents/skills/implement-task/references/project-records.md)

## Skills

| Area | Available skills |
| --- | --- |
| Task workflow | [implement-task](.agents/skills/implement-task/SKILL.md), [read-code](.agents/skills/read-code/SKILL.md), [review-code](.agents/skills/review-code/SKILL.md) |
| Pre-release or focused security audit | [security-review](.agents/skills/security-review/SKILL.md) |
| Architecture and delivery | [system-design](.agents/skills/system-design/SKILL.md), [backend](.agents/skills/backend/SKILL.md), [devops](.agents/skills/devops/SKILL.md), [mcp-builder](.agents/skills/mcp-builder/SKILL.md) |
| Frontend and browser | [frontend-design](.agents/skills/frontend-design/SKILL.md), [webapp-testing](.agents/skills/webapp-testing/SKILL.md), [web-artifacts-builder](.agents/skills/web-artifacts-builder/SKILL.md) |
| Writing and learning | [doc-coauthoring](.agents/skills/doc-coauthoring/SKILL.md), [guided-learning](.agents/skills/guided-learning/SKILL.md) |
| Evaluation | [eval-harness](.agents/skills/eval-harness/SKILL.md) |

For a release candidate, ask `Use $security-review to audit this release candidate.` Routine code review checks affected security controls within the change.

The core workflow is defined in Markdown. Skills with helper scripts document their own tooling requirements.

## Benchmarks

Use the official SWE-bench evaluator to compare Direct and Harness predictions on the same real issues. Run `python -B benchmarks/run.py self-check` for local regression controls. [Benchmark commands and grading scope](benchmarks/README.md) · [Historical results](benchmarks/results.md)

## License and credits

Original Code Skill Harness contributions are licensed under [Apache-2.0](LICENSE), including the current `doc-coauthoring` skill. Bundled third-party material retains the terms and notices listed below.

| Material | Origin | License and notice |
| --- | --- | --- |
| `frontend-design`, `mcp-builder`, `web-artifacts-builder`, `webapp-testing` | [Anthropic Agent Skills](https://github.com/anthropics/skills) | Apache-2.0. See [frontend-design](.agents/skills/frontend-design/LICENSE.txt), [mcp-builder](.agents/skills/mcp-builder/LICENSE.txt), [web-artifacts-builder](.agents/skills/web-artifacts-builder/LICENSE.txt), and [webapp-testing](.agents/skills/webapp-testing/LICENSE.txt). |
| Theme presets and showcase in `frontend-design/references/` | [Anthropic Theme Factory](https://github.com/anthropics/skills/tree/main/skills/theme-factory) | [Apache-2.0 and upstream copyright notice](.agents/skills/frontend-design/references/theme-presets-LICENSE.txt) |
| Small-change guidance in `AGENTS.md` | [Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md) | [MIT notice](LICENSE.ponytail) |
| PR analyzer in `review-code` | [awesome-skills/code-review-skill](https://github.com/awesome-skills/code-review-skill) | [MIT notice](.agents/skills/review-code/LICENSE.upstream) |

The per-project memory workflow was inspired by [Claude-Mem's search workflow](https://github.com/thedotmack/claude-mem/blob/main/docs/public/usage/search-tools.mdx).
