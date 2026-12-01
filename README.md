# Code Skill Harness

A Markdown-based workflow for using Codex across coding projects. It gives the agent reusable skills for design, implementation, and review, plus project records it can use to pick up work in a fresh session.

## Quick start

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

To pick it up in a fresh session, open the harness again and ask Codex to resume `my-app` from its checkpoint and handoff. For a standalone task, invoke the relevant skill directly, such as `$read-code` to trace a request through an unfamiliar codebase. [How Codex loads project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [How Codex loads skills](https://learn.chatgpt.com/docs/build-skills)

## Workflow

| Role | Responsibility |
| --- | --- |
| Orchestrator | Select one task, coordinate the other roles, and record progress, checks, and the next action. |
| Designer | Work through architecture decisions when needed and define acceptance criteria. |
| Coder | Read the relevant code, make the smallest complete change, and run the checks that cover it. |
| Reviewer | Review the exact candidate and record evidence, findings, and a verdict. |

These roles can run in sequence within one session or be delegated when subagents are available. A self-contained request can supply its own acceptance criteria. If the task belongs to an existing plan, link the plan in the checkpoint. Review a commit range for committed changes or a file snapshot for uncommitted changes and folders without Git. [Task workflow](.agents/skills/implement-task/SKILL.md) · [Review contract](.agents/skills/implement-task/references/review-contract.md)

## Project records

Keep records for each target in its own `projects/<project>/` folder. The task workflow initializes missing records as needed. [`projects/coding-agent/`](projects/coding-agent/) shows the layout.

| File | Use it to find |
| --- | --- |
| `checkpoint.md` | The current task, scope, acceptance criteria, and verified progress. |
| `handoff.md` | The next action or the condition for resuming blocked work. |
| `code-review.md` | Review rounds, findings, and verdicts tied to a specific candidate. |
| `memory.md` | Verified decisions, discoveries, and pitfalls worth reusing on later tasks. |

Store only durable observations in memory. Search relevant headings first, then check the source against the current code before using an entry. Keep sensitive project details out of records you share.

## Skills

| Area | Available skills |
| --- | --- |
| Task workflow | [implement-task](.agents/skills/implement-task/SKILL.md), [read-code](.agents/skills/read-code/SKILL.md), [review-code](.agents/skills/review-code/SKILL.md), [security-review](.agents/skills/security-review/SKILL.md) |
| Architecture and delivery | [system-design](.agents/skills/system-design/SKILL.md), [backend](.agents/skills/backend/SKILL.md), [devops](.agents/skills/devops/SKILL.md), [mcp-builder](.agents/skills/mcp-builder/SKILL.md) |
| Frontend and browser | [frontend-design](.agents/skills/frontend-design/SKILL.md), [webapp-testing](.agents/skills/webapp-testing/SKILL.md), [web-artifacts-builder](.agents/skills/web-artifacts-builder/SKILL.md), [theme-factory](.agents/skills/theme-factory/SKILL.md) |
| Writing and learning | [doc-coauthoring](.agents/skills/doc-coauthoring/SKILL.md), [guided-learning](.agents/skills/guided-learning/SKILL.md) |
| Evaluation | [eval-harness](.agents/skills/eval-harness/SKILL.md) |

The core workflow is defined in Markdown. Skills with helper scripts document their own tooling requirements.

## Benchmarks

Use [`benchmarks/cases.md`](benchmarks/cases.md) to define tasks with a known starting state and acceptance checks. Compare the same cases against a baseline in fresh sessions. Record correctness, safety, code quality, token use, and wall time in [`benchmarks/results.md`](benchmarks/results.md). The repository currently provides the benchmark format and rubric.

## Credits

This harness uses and adapts skills from [Anthropic's Agent Skills repository](https://github.com/anthropics/skills). The PR analyzer draws on [awesome-skills/code-review-skill](https://github.com/awesome-skills/code-review-skill). Memory retrieval draws on [Claude-Mem's search workflow](https://github.com/thedotmack/claude-mem/blob/main/docs/public/usage/search-tools.mdx). See the license notices in the individual skill folders.
