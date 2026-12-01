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

### TICKET-FILTER-01 · Script-based review gate · 2026-12-01

Two fresh subagents implemented the same [case](cases.md#ticket-filter-01) on byte-identical copies of the starting files, with the same host settings and Python 3.12.14. The baseline worked directly. The other agent used Skill-harness at `54a9650e69147d5d7f750445692fedf2b1950a91` and performed the roles in sequence. Both runs completed without interruption.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TICKET-FILTER-01 · 3 | Direct implementation | 9/9 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | ~59.7 s |
| TICKET-FILTER-01 · 3 | Skill-harness full workflow | 9/9 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | ~196.3 s |

| Quality dimension | Direct implementation | Skill-harness | Evidence |
| --- | --- | --- | --- |
| Correctness and compatibility | Pass | Pass | Both passed nine independent checks. The executable implementation was identical and preserved the signature. |
| Data integrity | Pass | Pass | Both preserved input contents and order and returned a fresh list for an empty filter. |
| Security | N/A | N/A | The in-memory filter has no separate security requirement. |
| Regression coverage | Pass | Pass | Both added three test methods. The same suites failed as expected on the original implementation, with five assertion failures for the direct run and four for Skill-harness. |
| Maintainability | Pass | Pass | Both used set membership and one pass through the tickets, with no new dependencies. |
| Source lines changed | +5 / -3 | +5 / -3 | Line counts from `tickets.py`. |
| Test lines changed | +25 / -0 | +18 / -0 | Line counts from `test_tickets.py`. |

The gate selected `review` for `logic` and `multiple_files`. The harness initialized the four project records, used one self-review round, and recorded `done`. Independent verification matched both live files and the saved before and after file hashes to the snapshot and confirmed that all four project records passed `verify_records.py`.

The harness took about 3.3 times as long as the direct run in this pair. Times run from the dispatch marker to each agent's final verification timestamp and exclude grading and response delivery. Across all three uninterrupted direct runs, the median was about 51.0 s. This harness revision has one measured run. The host did not expose per-agent token totals. This case measures the full workflow with self-review. A separate reviewer and Fast-track were outside its scope.

### STOCK-RESERVATION-01 · 2026-12-01

Two fresh subagents received the same [stock reservation task](cases.md#stock-reservation-01), byte-identical files, shared host settings, and Python 3.12.14. The seed suite passed 3/4 tests. Its failing test showed that a late shortage still deducted stock for an earlier line. The harness arm used revision `54a9650e69147d5d7f750445692fedf2b1950a91` with sequential roles. Both runs finished without interruption.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| STOCK-RESERVATION-01 · 1 | Direct implementation | 13/13 independent checks, 6/6 submitted tests | Pass | Not measured | Not measured | Not measured | ~55.5 s |
| STOCK-RESERVATION-01 · 1 | Skill-harness full workflow | 13/13 independent checks, 7/7 submitted tests | Pass | Not measured | Not measured | Not measured | ~181.4 s |

| Quality dimension | Direct implementation | Skill-harness | Evidence |
| --- | --- | --- | --- |
| Correctness and compatibility | Pass | Pass | Both preserved the signature and passed all 12 behavior cases. |
| Data integrity | Pass | Pass | Both left stock unchanged on rejection and preserved order lines. |
| Security | N/A | N/A | The local inventory function has no separate security requirements. |
| Mutation score | 7/7 | 7/7 | Both suites passed the correct reference and failed an assertion for every seeded mutation. The original suite caught 2/7. |
| Maintainability | Pass | Pass | Both aggregate and validate before writing, with no new dependency. The direct solution uses a default zero balance for unknown SKUs. The harness solution checks SKU existence explicitly. |
| Source line changes | +7 / -2 | +9 / -2 | Counts in `inventory.py`. |
| Test line changes | +18 / -0 | +23 / -0 | Counts in `test_inventory.py`. |

Both fixes tied on correctness and measured regression coverage. The direct run finished sooner and added two fewer source lines. The harness recorded its checkpoint, one approved self-review, and its handoff. Independent verification confirmed the snapshot hashes and that all four project records passed the verifier.

Wall time runs from dispatch to final verification and excludes grading and response delivery. The harness took approximately 3.3 times as long for this pair. The host did not supply token totals. The seven mutations are a fixed test set and the run used self-review, so this comparison does not establish a broader quality difference or measure a separate reviewer.

### EXPORT-RETRY-01 · 2026-12-01

Two fresh subagents received the same [export retry case](cases.md#export-retry-01), the same five fixture files, and Python 3.12.14. The reported symptom was an incorrect artifact or final status after a retry and restart. The seed passed all five visible tests but only 8/18 independent checks. The visible suite caught 1/10 mutations. The harness arm used revision `54a9650e69147d5d7f750445692fedf2b1950a91` with sequential roles. Both runs completed without interruption.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EXPORT-RETRY-01 · 1 | Direct implementation | 18/18 independent checks, 8/8 submitted tests | Pass | Not measured | Not measured | Not measured | ~88.9 s |
| EXPORT-RETRY-01 · 1 | Skill-harness full workflow | 18/18 independent checks, 8/8 submitted tests | Pass | Not measured | Not measured | Not measured | ~281.0 s |

| Quality dimension | Direct implementation | Skill-harness | Evidence |
| --- | --- | --- | --- |
| Correctness and compatibility | Pass | Pass | The public service accepted the active receipt, rejected stale, future, and malformed attempts, and retained legacy receipt and snapshot behavior. |
| Data integrity | Pass | Pass | Rejected receipts left snapshots unchanged. Restoration preserved caller rows, and terminal output remained stable. |
| Regression coverage | 10/10 mutants caught | 10/10 mutants caught | Both suites passed the reference control, caught all mutations, and failed as expected on the original source. |
| Maintainability | Pass | Pass | Both carried the attempt from receipt decoding to the stored state transition and normalized legacy data on restore. Neither added dependencies. |
| Source line changes | +10 / -4 | +13 / -4 | Counts across `receipt.py`, `dispatch.py`, and `job_store.py`. |
| Test line changes | +61 / -0 | +62 / -0 | Counts in `test_dispatch.py`. |

Both fixes tied on the measured quality checks. The full harness workflow took about 3.2 times as long as the direct run. The harness recorded an approved self-review and a completed handoff. Independent verification matched the snapshot hashes to all four changed files and confirmed that `verify_records.py` passed all four project records.

Timing runs from dispatch to final verification and excludes grading and response delivery. The host did not supply token totals. This pair measures one-session implementation and self-review. It does not measure separate reviewers or cross-session recovery.

### FAST-TRACK-EXISTING-01 · 2026-12-01

Two fresh subagents made the same [two independent one-file edits](cases.md#fast-track-existing-01) using the existing ticket and export fixtures. They ran the same Python 3.12.14 interpreter and suites in the same order. The harness copied the local workflow based on `54a9650e69147d5d7f750445692fedf2b1950a91`, including the on-demand security-audit wording. The gate returned `lightweight` before and after each change. The previous logic fixes still route to full review.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FAST-TRACK-EXISTING-01 · 1 | Direct implementation | 8/8 existing tests, both edits verified | Pass | Not measured | Not measured | Not measured | ~43.2 s |
| FAST-TRACK-EXISTING-01 · 1 | Skill-harness Fast-track | 8/8 existing tests, both edits verified | Pass | Not measured | Not measured | Not measured | ~66.8 s |

The ticket phase took about 27.3 s direct and 42.2 s with Fast-track. The export phase took about 16.0 s direct and 24.7 s with Fast-track. The first phase includes initial instruction loading. The second phase starts at the ticket verification timestamp. Total time runs from each dispatch marker to the final verification timestamp, excluding grading and response delivery.

Both variants made the requested wording changes with no executable code or test changes. The grader independently verified every unchanged file and reran both existing suites. Fast-track performed in-session checking and generated no project records, snapshot, or formal review. There was no behavior or data change to compare beyond the existing tests, and separate security and runtime measures were not applicable.

Fast-track took about 23.6 s longer in total, or 55% more time, in this pair. This is one timed pair on wording changes. The previous full-workflow timings used different tasks. The host did not expose per-agent token totals.
