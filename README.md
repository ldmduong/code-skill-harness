# Code Skill Harness

A Markdown-based workflow for Codex, Claude Code, Google Antigravity, and GitHub Copilot. It gives the agent reusable skills for design, implementation, and review, plus project records it can use to pick up work in a fresh session.

## Install into a project

Install once with Git and Python 3.10 or newer. This PowerShell example installs the harness into an existing project.

```powershell
git clone https://github.com/ldmduong/code-skill-harness.git "D:\code-skill-harness"
python "D:\code-skill-harness\scripts\install.py" "D:\pixelgame"
```

Add `--hook` to install the optional Git pre-commit check in the same command. Add `--profile full` to select the Full workflow.

Open the project in your coding agent. Two prompts cover everyday use.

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

The Lite installer embeds a Python repo map of up to 1,400 characters in the project root's `AGENTS.md`. Rerun the installer to refresh the managed map. On a standalone checkout, `scripts/repo_map.py` prints the map for the selected workspace.

## Project records

The agent keeps reusable lessons in memory.md and progress in a rolling handoff under 400 UTF-8 bytes. It creates a review record for formal review. [Record commands, templates, and hook setup](.agents/skills/implement-task/references/project-records.md)

When installed at the root of a Git checkout, the installer registers the trusted source in that checkout's local Git configuration. `coding-agent-py` discovers the installation automatically when you use `agent run`. The runtime checks the actual candidate before completion. Changes without a trusted classification wait for review. After inspecting the verified diff, run `agent approve <run-id> <candidate-sha>`. Registration is local to the checkout, so run the installer once on a new clone.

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

Original contributions to Code Skill Harness are licensed under the [Apache License, Version 2.0](LICENSE). Third-party materials retain their upstream terms.

- **Anthropic Agent Skills.** The `frontend-design`, `mcp-builder`, `web-artifacts-builder`, and `webapp-testing` folders retain their upstream Apache 2.0 license files. The theme presets bundled with `frontend-design` retain their [upstream license and copyright notice](.agents/skills/frontend-design/references/theme-presets-LICENSE.txt). The adapted `doc-coauthoring` skill has an unconfirmed upstream license and is outside the scope of this repository's license declaration. [Source repository](https://github.com/anthropics/skills) · [Upstream `doc-coauthoring` license discussion](https://github.com/anthropics/skills/issues/2274)
- **Claude-Mem.** Its approach of searching before loading detailed observations inspired the per-project memory workflow. [Claude-Mem search workflow](https://github.com/thedotmack/claude-mem/blob/main/docs/public/usage/search-tools.mdx)
- **Ponytail.** The guidance in [`AGENTS.md`](AGENTS.md) on making the smallest complete change is adapted from Ponytail. [Upstream guidance](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md) · [MIT license notice](LICENSE.ponytail)
- **awesome-skills/code-review-skill.** The PR analyzer is adapted from this review skill. [Source repository](https://github.com/awesome-skills/code-review-skill) · [MIT license notice](.agents/skills/review-code/LICENSE.upstream)
