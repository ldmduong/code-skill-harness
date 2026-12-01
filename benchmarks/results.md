# Benchmark Results

Append each measured comparison using the [eval-harness report format](../.agents/skills/eval-harness/SKILL.md).

## Runs

### TICKET-FILTER-01 · 2026-12-01

Two fresh subagents used the same task prompt, byte-identical copies of the [starting fixture](cases.md#ticket-filter-01), inherited model settings, and Python 3.12.14. The baseline implemented the task directly. The comparison used the harness's `implement-task`, `read-code`, and `review-code` workflow with one agent performing the roles in sequence. Neither target had Git or a task plan.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TICKET-FILTER-01 · 1 | Direct implementation | 9/9 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | ~50.3 s |
| TICKET-FILTER-01 · 1 | Skill-harness | 9/9 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | Interrupted and resumed |

| Quality dimension | Direct implementation | Skill-harness | Evidence |
| --- | --- | --- | --- |
| Correctness and compatibility | Pass | Pass | Both preserved the signature and passed the same nine checks, including Unicode matching and empty-filter behavior. |
| Data integrity | Pass | Pass | Both preserved input contents and order and returned a fresh list without a filter. |
| Security | N/A | N/A | The in-memory filter has no separate security requirements. |
| Regression coverage | Pass | Pass | Both added three test methods. Running each submitted suite against the original code produced three expected failed assertions for the direct implementation and four for the harness run. |
| Maintainability | Pass | Pass | Both used set membership and a single pass through the tickets, with no new dependencies. |
| Source lines changed | +5 / -3 | +5 / -3 | Line counts from `tickets.py`, excluding test code. |
| Test lines changed | +26 / -0 | +24 / -0 | Line counts from `test_tickets.py`. |

Both implementations passed the same checks with the same source line count. A usage limit interrupted the harness run before the verdict. The agent resumed from the checkpoint, completed a self-review of the recorded snapshot, and wrote the handoff. Independent grading also verified the manifest hash and both candidate files against the snapshot cited in the verdict. The baseline finished in its first session, so this run establishes that the harness could resume this task.

The direct-run time is measured from the dispatch marker to the agent's final verification timestamp, excluding grading and response delivery. The interruption prevents a comparable harness duration. The host exposed no per-subagent token totals for either run. With one pair, no runtime target, and a self-review in the harness arm, the results do not establish a speed, token, or quality advantage.

### TICKET-FILTER-01 · Repeat · 2026-12-01

Two new subagents ran the same [case](cases.md#ticket-filter-01) from byte-identical copies of the original fixture. The task prompt, harness revision, Python 3.12.14 interpreter, and independent checks were the same as in run 1. Both agents finished without interruption. The harness agent used the same sequential role workflow and conducted its own review.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TICKET-FILTER-01 · 2 | Direct implementation | 9/9 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | ~51.0 s |
| TICKET-FILTER-01 · 2 | Skill-harness | 9/9 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | ~157.5 s |

| Quality dimension | Direct implementation | Skill-harness | Evidence |
| --- | --- | --- | --- |
| Correctness and compatibility | Pass | Pass | Both passed the same nine checks with the public signature intact. The executable implementations were identical. |
| Data integrity | Pass | Pass | Both preserved the input and returned a fresh list for an empty filter. |
| Security | N/A | N/A | The in-memory filter has no separate security requirements. |
| Regression coverage | Pass | Pass | Each run added three methods. Both submitted suites produced four expected assertion failures on the original code. |
| Maintainability | Pass | Pass | Both used the same set membership approach with no new dependencies. |
| Source lines changed | +5 / -3 | +5 / -3 | Line counts from `tickets.py`. |
| Test lines changed | +21 / -0 | +23 / -0 | Line counts from `test_tickets.py`. |

The harness run took about 106.5 seconds longer, or 3.1 times as long, on this task. It added a checkpoint, snapshot verification, a self-review with a second test run, and a handoff. Independent verification matched the before and after file hashes, working files, and review and handoff records to the submitted snapshot.

Times run from the dispatch marker to each agent's final verification timestamp. They exclude grading and response delivery. Across the two trials, the direct-run median was about 50.7 s (two uninterrupted runs). The harness has one uninterrupted measurement at 157.5 s, so the second run is the only comparable timed pair. Per-subagent token usage was available for 0/2 direct and 0/2 harness runs. This case shows a timing difference for a small isolated change and provides no evidence of a code quality difference.
