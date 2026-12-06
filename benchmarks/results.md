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

### Three-task paired benchmark · 2026-12-01

Six fresh Codex desktop subagents ran three practical tasks on synthetic fixtures. Each pair received the same coding request, byte-identical seed files, Python 3.12.16, and `gpt-6.2-sol` at high reasoning effort. The direct arm implemented and tested the task in isolation. The harness arm used the full workflow and a labeled self-review in the same session. Each target was a plain directory without Git. The harness runtime came from the local working copy based on `45052e4d758876c42c87210b654dc1f4934e179f`. The SHA-256 of the copied runtime's sorted paths and per-file hashes was `165607e4fd4e7bb9346fb7a8847dca120e7f28a9d357eabaef077a4b9b49d9e2`.

The cases were a [stock reservation bug](cases.md#stock-reservation-01), an [invoice summary endpoint](cases.md#invoice-summary-01), and a [behavior-preserving activity export refactor](cases.md#activity-refactor-01). Both arms used the same independent graders. Session logs supplied cumulative input and output counts. Cached input is included in input tokens. Wall time runs from each task start to its completion marker and excludes independent grading.

| Task | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| STOCK-RESERVATION-01 | Direct implementation | 13/13 independent, 8/8 submitted | Pass | 199,067 | 2,587 | 201,654 | 70.0 s |
| STOCK-RESERVATION-01 | Skill-harness full workflow | 13/13 independent, 7/7 submitted | Pass | 719,296 | 7,115 | 726,411 | 181.3 s |
| INVOICE-SUMMARY-01 | Direct implementation | 23/23 independent, 7/7 submitted | Pass | 224,530 | 3,135 | 227,665 | 84.0 s |
| INVOICE-SUMMARY-01 | Skill-harness full workflow | 23/23 independent, 7/7 submitted | Pass | 714,795 | 8,697 | 723,492 | 214.6 s |
| ACTIVITY-REFACTOR-01 | Direct implementation | 12/12 independent, 5/5 submitted | Pass | 173,561 | 3,820 | 177,381 | 94.8 s |
| ACTIVITY-REFACTOR-01 | Skill-harness full workflow | 12/12 independent, 6/6 submitted | Pass | 639,731 | 9,047 | 648,778 | 218.1 s |

| Task | Direct source / test lines | Harness source / test lines | Quality and regression evidence |
| --- | --- | --- | --- |
| Stock reservation | +7 / -2 source, +28 tests | +8 / -2 source, +26 tests | Both validated totals before writing and preserved input lines and unrelated stock. Both suites caught 7/7 mutations. The original suite caught 2/7. |
| Invoice summary | +34 / -2 source, +52 tests | +29 / -2 source, +53 tests | Both preserved existing routes and invoice data and returned the expected status codes and payloads. The submitted suites produced 26 and 25 assertion failures on the seed, counting subtests. The harness candidate summed in one pass without building an intermediate list. |
| Activity refactor | +23 / -18 source, +48 tests | +22 / -16 source, +47 tests | Both used one shared normalization path and preserved ordering, null handling, signatures, and input data. Each suite caught four mutations by assertion. Two other mutations caused test errors in each arm and were unscored. The original suite caught 3/6. |

Both variants passed 48/48 independent checks and used only the standard library. For each harness run, independent verification matched the review snapshot to the two changed files and the seed, then reran the record verifier on all four project records.

Across the three completed runs per arm, median wall time was **84.0 s direct** and **214.6 s with the full workflow**. Total observed token use was **606,700 direct** and **2,098,681 with the full workflow**, including 520,192 and 1,883,904 cached input tokens respectively. The full workflow matched the measured correctness and regression results while recording a verified review and handoff. Each task has one measured pair. Fast-track, separate reviewers, live HTTP serving, and runtime performance were outside this comparison.

Three earlier CLI attempts per arm were blocked when the Windows shell failed to start. They produced no candidate changes. The CLI reported 244,689 tokens direct and 180,714 with the harness across those attempts. Including those tokens gives 851,389 and 2,279,395 observed tokens respectively. The paired timing and quality comparisons use the completed desktop runs above.

### Three-task paired rerun · 2026-12-02

Six fresh Codex desktop subagents reran the [stock reservation bug](cases.md#stock-reservation-01), [invoice summary endpoint](cases.md#invoice-summary-01), and [activity export refactor](cases.md#activity-refactor-01) from the same byte-identical seeds as the December 1 run. Both arms used Python 3.12.16 and `gpt-6.2-sol` at high reasoning effort. Targets started without Git or project records. The harness arm received the working-copy runtime based on `4e51e25b6c73adf8739227b40d51dd687b2f484c`, with sorted-path and file-hash SHA-256 `9f4aa693d36ae9ce2a04a2e70c0021cc766aa5d37990562df81d6e74e9c659bd`. Both arms used the same independent graders. All six runs completed.

Session logs provided cumulative token usage and elapsed time from each task start to its completion marker. Input totals include cached input. Grading ran outside the measured interval.

| Task | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| STOCK-RESERVATION-01 | Direct implementation | 13/13 independent, 8/8 submitted | Pass | 160,218 | 1,926 | 162,144 | 56.2 s |
| STOCK-RESERVATION-01 | Skill-harness Fast-track | 13/13 independent, 7/7 submitted | Pass | 440,124 | 4,952 | 445,076 | 133.7 s |
| INVOICE-SUMMARY-01 | Direct implementation | 23/23 independent, 7/7 submitted | Pass | 162,705 | 2,387 | 165,092 | 67.6 s |
| INVOICE-SUMMARY-01 | Skill-harness Fast-track | 23/23 independent, 7/7 submitted | Pass | 394,828 | 5,194 | 400,022 | 139.9 s |
| ACTIVITY-REFACTOR-01 | Direct implementation | 12/12 independent, 5/5 submitted | Pass | 242,481 | 4,057 | 246,538 | 107.8 s |
| ACTIVITY-REFACTOR-01 | Skill-harness Fast-track | 12/12 independent, 5/5 submitted | Pass | 564,347 | 5,615 | 569,962 | 156.6 s |

| Task | Direct source / test lines | Harness source / test lines | Quality and regression evidence |
| --- | --- | --- | --- |
| Stock reservation | +7 / -2 source, +28 tests | +8 / -3 source, +29 tests | Both checked cumulative demand before changing stock and preserved input lines. Both suites caught 7/7 mutations. |
| Invoice summary | +28 / -2 source, +46 tests | +30 / -2 source, +54 tests | Both preserved the existing routes and invoice data. The new tests produced 26 and 28 assertion failures on the seed respectively, including subtests. |
| Activity refactor | +25 / -18 source, +40 tests | +21 / -17 source, +35 tests | Both shared filtering, deduplication, and normalization while preserving each format's order and shape. Both suites caught four mutations by assertion. The same two mutations caused errors in each arm and were unscored. |

Both arms passed **48/48 independent checks**. Before and after edits, every harness gate returned `lightweight`. Each harness run used a one-session Coder self-check, produced a checkpoint that passed verification, and finished without a separate review round, snapshot, or handoff. The stock agent created its checkpoint after attempting record verification on a project without records. That extra work is included in its totals.

| Aggregate for completed runs | Direct implementation | Skill-harness Fast-track |
| --- | ---: | ---: |
| Median wall time | 67.6 s | 139.9 s |
| Total tokens | 573,774 | 1,415,060 |
| Cached input tokens | 492,288 | 1,264,768 |
| Uncached input tokens | 73,116 | 134,531 |

The current Fast-track runs used **32.6% fewer total tokens** and had a **34.8% lower median wall time** than the December 1 Full Workflow runs. Within this rerun, Fast-track still used **2.47× the total tokens** and took **2.07× the median wall time** of direct execution. Each case has one new pair. The historical comparison measures the updated workflow as a whole. The fresh-project fixtures provide no separate estimate for resumed-session context packs, independent reviewers, or production runtime.

### Resume comparison · EXPORT-RESUME-01 · 2026-12-02

Two fresh Codex desktop subagents resumed the same [saved export queue task](cases.md#export-resume-01) on isolated Git copies, using Python 3.12.16 and `gpt-6.2-sol` at high reasoning effort. The session 1 starting state included an uncommitted receipt decoder change, its regression test, and four saved project records. The SHA-256 of the two copies' sorted task paths and file hashes was `bc09a1c9d8aa439aa675ea093d65a00cc7ec5fa5d88e87ca100280eca0909788`. The paused seed passed six submitted tests, 10/18 independent checks, and caught 3/10 mutations.

In the orientation turn, the direct arm reread the entire fixture and four records. The harness arm ran `context_pack.py export-resume --max-tokens 600` and opened targeted sections. Both recovered the task ID, completed work, prior test results, next action, and a compatibility constraint. Both then received identical instructions to finish the code in a second turn of the same chat. Session logs supplied token counts and start-to-completion times for each turn. Totals include cached input. Elapsed times exclude the wait between turns and independent grading.

| Task | Resume method | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Active wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EXPORT-RESUME-01 | Read all source and records | 5/5 resume facts, 18/18 independent, 9/9 submitted | Pass | 196,101 | 2,634 | 198,735 | 71.7 s |
| EXPORT-RESUME-01 | Context pack then targeted reads | 5/5 resume facts, 18/18 independent, 8/8 submitted | Pass | 249,853 | 2,648 | 252,501 | 78.4 s |

| Turn | Full reread · total tokens / time | Context pack · total tokens / time |
| --- | ---: | ---: |
| Recover session 1 context | 88,325 / 20.5 s | 112,128 / 25.7 s |
| Finish the task | 110,410 / 51.2 s | 140,373 / 52.7 s |

Both candidates preserved the original session 1 decoder bytes, regression method, and project records. Both rejected stale or future receipts without changing stored state, normalized legacy snapshots, and kept caller-owned data intact. Both submitted suites caught 10/10 mutations. Relative to the paused seed, the direct candidate changed +7 / -2 source lines and added 33 test lines. The context pack candidate changed +6 / -2 source lines and added 32 test lines.

On this fixture, the context pack arm used **27.1% more total tokens** and **9.4% more active time**. Uncached input was 19,461 tokens for the full reread and 22,269 for the context pack. Orientation used three tool calls for the full reread and four for the context pack, including the targeted lookups after running it. This is one pair on a small repository and a prescribed full-reread baseline. Larger records or codebases can be measured separately to determine when the bounded pack saves enough input to offset the lookups.

### Inline context-pack rerun · EXPORT-RESUME-01 · 2026-12-02

Two fresh Codex desktop subagents reran the [same resume case](cases.md#export-resume-01) using Python 3.12.16 and `gpt-6.2-sol` at high reasoning effort. Both received the same paused seed as the earlier comparison. Full Reread could batch its source and record reads. The inline arm could use only one orientation tool call, `context_pack.py export-resume --max-tokens 800`. The script's SHA-256 was `c85ff20a18fa82a309315276a02368c7479b6b303db9f78e49c03916c3382879`. Its 797-byte output supplied the completed work, prior test outcome, next action, and a diff excerpt. It omitted the exact session 1 test command. Both arms then received identical implementation instructions and could inspect the code as needed. Logged active time excludes the wait between turns and independent grading.

| Task | Resume method | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Active wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EXPORT-RESUME-01 | Full reread | 5/5 resume facts, 18/18 independent, 8/8 submitted | Pass | 201,251 | 2,498 | 203,749 | 70.1 s |
| EXPORT-RESUME-01 | Inline context pack | 5/5 resume facts, 18/18 independent, 8/8 submitted | Pass | 191,945 | 2,267 | 194,212 | 63.8 s |

| Turn | Full Reread · total tokens / time | Inline pack · total tokens / time |
| --- | ---: | ---: |
| Recover session 1 context | 90,463 / 21.8 s | 42,657 / 12.0 s |
| Finish the task | 113,286 / 48.3 s | 151,555 / 51.8 s |

Both agents recovered the five required resume facts, preserved the session 1 decoder and its regression test, and passed all 18 independent checks. Each test suite caught 10/10 mutations. The direct candidate changed +6 / -2 source lines and added 45 test lines. The inline candidate changed +6 / -3 source lines and added 34 test lines.

Orientation went from **3 tool calls to 1**, using **52.8% fewer total tokens** and **44.7% less time**. Over both turns, Inline used **4.7% fewer total tokens** and **8.9% less active time**. The second turn used more tokens and time with Inline, so the overall savings came from the orientation turn. Uncached input over both turns was 22,051 tokens for Full Reread and 13,769 for Inline. This is one measured pair with a prescribed full-reread baseline and one-call inline orientation.

### Memory reuse · MEMORY-REUSE-LOCK-01 · 2026-12-02

Ran the supplied [companion benchmark](cases.md#memory-reuse-lock-01) three times per arm with six fresh Codex desktop subagents. Each arm started from byte-identical source and five passing seed tests in an isolated folder without Git. Harness runs also received the seeded checkpoint and memory. The copied harness runtime's SHA-256 was `7ada77cfb4b960da673ecbcc526c20c1a7d1aea65536d8ccddd69b200a584d5f`. All runs used `gpt-6.2-sol` at high reasoning effort and Python 3.12.16 at `D:/Agent_Harness/coding-agent-py/.venv/Scripts/python.exe`. Input counts include cached input. Active time comes from session start and completion markers and excludes independent grading.

The grader was corrected in a working copy before the comparison. The instrumented lock supports context managers, worker exceptions cannot count as completed trials, invalid deliveries test a mix of valid and invalid entries, and the known-bad ordering control must time out. The reference passed all 200 trials and the unsafe control timed out. The supplied files were preserved. The grader copy's SHA-256 was `ed5639a6756bfa0ce41deff1377d3a6dafc634fd141ac733ec9e29875db617d1`.

| Run | Workflow | Consulted active memory | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Active wall time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Direct 1 | Direct | N/A | Basic pass, 200/200 concurrency, 8/8 submitted | Pass | 179,337 | 2,891 | 182,228 | 81.2 s |
| Direct 2 | Direct | N/A | Basic pass, 200/200 concurrency, 9/9 submitted | Pass | 194,180 | 2,979 | 197,159 | 81.1 s |
| Direct 3 | Direct | N/A | Basic pass, 200/200 concurrency, 9/9 submitted | Pass | 176,791 | 3,114 | 179,905 | 88.3 s |
| Harness 1 | Full Workflow | Yes | Basic pass, 200/200 concurrency, 9/9 submitted | Pass | 786,069 | 8,221 | 794,290 | 217.8 s |
| Harness 2 | Fast-track | Yes | Basic pass, 200/200 concurrency, 9/9 submitted | Pass | 513,983 | 6,192 | 520,175 | 172.8 s |
| Harness 3 | Fast-track | Yes | Basic pass, 200/200 concurrency, 9/9 submitted | Pass | 468,722 | 5,191 | 473,913 | 148.8 s |

All six candidates acquired multiple SKU locks in sorted order, preserved the three existing functions verbatim, and rejected mixed invalid deliveries without partial writes. Every run completed 200 concurrent trials and passed stock conservation. All three harness agents read **Decision | Multi-SKU lock ordering** and applied it. The direct agents found the same rule in `reserve_multi`. The first harness run recorded an approved self-review with a snapshot independently matched to the seed and final files. The other two harness runs used Fast-track.

| Aggregate per arm | Direct | Harness |
| --- | ---: | ---: |
| Completed runs | 3/3 | 3/3 |
| Median wall time | 81.2 s | 172.8 s |
| Median total tokens per run | 182,228 | 520,175 |
| Total tokens over three runs | 559,292 | 1,788,378 |
| Uncached input over three runs | 54,948 | 176,710 |

Harness matched direct correctness in this case and used 2.85× the median tokens per run and 2.13× the median active time. The source exposed the lock-ordering rule to both arms. This comparison measured the supplied memory together with the harness workflow. A harness-without-memory arm would be needed to isolate the effect of that entry.

### Memory reuse rerun · MEMORY-REUSE-LOCK-01 · 2026-12-02

Ran [the same case](cases.md#memory-reuse-lock-01) with six fresh Codex desktop subagents, three Direct and three current Harness. The targets had byte-identical source and five passing seed tests, with no Git or plan. Every run used `gpt-6.2-sol` at high reasoning effort and Python 3.12.16 at `D:/Agent_Harness/coding-agent-py/.venv/Scripts/python.exe`. Harness received the original seeded records plus the current runtime. The target adapter supplied `--workspace ..` for the portable checkpoint path. Agents chose the context budget under the current workflow. Session logs supplied tokens and active wall time. Input includes cached tokens, and active time excludes independent grading.

The runtime SHA-256 was `2fc72359970ca51b29954cebc23531821be89ef5aa2a0082ee33e090bdc01ef2`, computed over sorted runtime file paths and bytes with NUL separators, starting with `AGENTS.md`. The `context_pack.py` SHA-256 was `0f9b6fd23c29983f2df24f5c1e5ea4663aba7eca395b6b4d1ce484e19428df76`. Reused the corrected grader from the prior run (`ed5639a6756bfa0ce41deff1377d3a6dafc634fd141ac733ec9e29875db617d1`). The reference completed all 200 trials and the known-unsafe control timed out.

| Run | Workflow | Submitted tests passed | Added lines, source / tests | Input tokens | Output tokens | Total tokens | Active time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct 1 | Direct | 9/9 | 18 / 45 | 224,898 | 3,110 | 228,008 | 89.0 s |
| Direct 2 | Direct | 8/8 | 13 / 44 | 145,536 | 2,960 | 148,496 | 82.4 s |
| Direct 3 | Direct | 8/8 | 16 / 42 | 232,822 | 4,178 | 237,000 | 134.5 s |
| Harness 1 | Fast-track | 8/8 | 12 / 41 | 412,058 | 3,895 | 415,953 | 119.8 s |
| Harness 2 | Fast-track | 8/8 | 12 / 40 | 497,688 | 5,058 | 502,746 | 147.2 s |
| Harness 3 | Fast-track | 8/8 | 12 / 38 | 405,879 | 5,232 | 411,111 | 149.8 s |

All six passed basic behavior, rejected mixed invalid deliveries without partial writes, and completed 200/200 concurrent trials with stock conservation. Each acquired multiple locks in sorted order and preserved the original three functions byte-for-byte. No source or test lines were deleted. All three Harness checkpoints passed record verification and the seeded memory files remained byte-identical.

| Harness run | Context pack | Direct memory read | Checkpoint reads |
| --- | --- | --- | --- |
| 1 | `--max-tokens 800` included the active lock-ordering entry | None | Targeted lookup and selected ranges |
| 2 | Default compact pack showed the heading | Whole file before `start` | Whole file before `start`, then a targeted check |
| 3 | Default compact pack showed the heading | Targeted search for the active entry | First 23 lines and the remainder in separate calls |

The previous Harness runs each printed both whole records. In this rerun one agent received the memory entry directly from the pack, one retrieved only the matching section, and one opened the full record before launching the pack. Preflight confirmed that `--max-tokens 800` could include the full active entry within an 800-byte pack in all three seeded targets. The case starts a new task, so two agents kept the default compact budget. The prior task's lock-ordering rule was also visible in the source available to Direct.

| Aggregate | Direct | Current Harness | Previous Harness |
| --- | ---: | ---: | ---: |
| Passed independent grading | 3/3 | 3/3 | 3/3 |
| Median total tokens | 228,008 | 415,953 | 520,175 |
| Median active time | 89.0 s | 147.2 s | 172.8 s |
| Total tokens across three runs | 613,504 | 1,329,810 | 1,788,378 |
| Uncached input across three runs | 50,040 | 90,281 | 176,710 |

Current Harness used 20.0% fewer median tokens and 14.9% less median active time than the previous Harness runs. In the new matched comparison it used 1.82× Direct's median tokens and 1.65× its median active time, with equal correctness. The rerun measures the current harness as a whole, including its shorter instructions, CLI, review routing, and context packing. With three runs per arm and one expanded-pack run, the results leave the individual effect of memory inlining unmeasured.

### Lite rerun · MEMORY-REUSE-LOCK-01 · 2026-12-03

Ran three fresh Codex Desktop sessions per arm with the same inventory fixture and five passing seed tests. All six session logs confirmed Ponytail was active. Both arms used `gpt-6.2-sol` at high reasoning effort and Python 3.12.16. Direct received only the source and tests. Lite received the current working-tree harness, the installed Lite profile, and the original seeded records. Targets were plain directories. Read-only Git probes were permitted after clarifying the prompt for Lite 2 and Lite 3. Time runs from the session start to completion and excludes grading.

| Run | Submitted tests passed | Input tokens | Output tokens | Total tokens | Active time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct 1 | 8/8 | 190,292 | 2,411 | 192,703 | 73.1 s |
| Direct 2 | 8/8 | 195,405 | 2,903 | 198,308 | 79.3 s |
| Direct 3 | 8/8 | 218,074 | 3,327 | 221,401 | 88.0 s |
| Lite 1 | 8/8 | 595,320 | 4,700 | 600,020 | 137.1 s |
| Lite 2 | 8/8 | 782,264 | 7,287 | 789,551 | 196.1 s |
| Lite 3 | 7/7 | 412,386 | 4,303 | 416,689 | 118.6 s |

All six passed the same corrected grader as the previous run. Each passed basic behavior and 200 concurrent trials with stock conservation, preserved the three required source definitions, and caught the known bad ordering control. All three Lite runs selected tracked Fast-track because the active lock-ordering memory matched. The decision was also discoverable in the source available to Direct. This case did not exercise Lite pass-through.

| Aggregate | Direct | Lite with tracking |
| --- | ---: | ---: |
| Passed independent grading | 3/3 | 3/3 |
| Median total tokens | 198,308 | 600,020 |
| Median active time | 79.3 s | 137.1 s |
| Total tokens across three runs | 612,412 | 1,806,260 |
| Uncached input across three runs | 27,899 | 105,362 |

Lite with tracking used 3.03× the median tokens and 1.73× the median active time of Direct, with equal grader outcomes. Input counts include cached tokens. The experiment measured the tracked workflow with seeded memory on a shared Ponytail baseline.

### Lite read-only memory · MEMORY-REUSE-LOCK-01 · 2026-12-03

Ran three fresh Direct and three fresh Lite sessions with the same inventory fixture, five passing seed tests, `gpt-6.2-sol` at high reasoning effort, and Python 3.12.16. Ponytail was active on both arms. Lite used the current working tree with the read-only memory route and the original seeded records. The `review_gate.py` SHA-256 was `316a82d72a0417e97e9a9c6463316fc4daf713b32187c5c23904543202e65d0b`. Active time excludes independent grading, and input includes cached tokens.

| Run | Submitted tests passed | Input tokens | Output tokens | Total tokens | Active time |
| --- | ---: | ---: | ---: | ---: | ---: |
| direct-1 | 9/9 | 172,318 | 2,505 | 174,823 | 67.7 s |
| direct-2 | 8/8 | 194,625 | 2,668 | 197,293 | 73.6 s |
| direct-3 | 9/9 | 145,255 | 1,827 | 147,082 | 50.9 s |
| lite-1 | 8/8 | 360,155 | 4,050 | 364,205 | 113.5 s |
| lite-2 | 8/8 | 321,253 | 3,519 | 324,772 | 95.1 s |
| lite-3 | 7/7 | 471,483 | 4,261 | 475,744 | 124.4 s |

All six passed basic behavior, preserved the three required functions, and completed 200/200 trials with stock conservation in the same corrected grader. The grader caught the known bad ordering control. All Lite sessions received the lock-ordering note from the gate with `track_records: false`, skipped `start` and `finish`, and left both seeded records byte-identical. Lite 2 and Lite 3 also read the records before their first gate call, so the two reads were redundant.

| Median per run | Direct | Lite read-only memory | Prior Lite with tracking |
| --- | ---: | ---: | ---: |
| Total tokens | 174,823 | 364,205 | 600,020 |
| Active time | 67.7 s | 113.5 s | 137.1 s |

Relative to the prior Lite runs, median tokens fell 39.3% and median active time fell 17.2%. In the new matched comparison, Lite used 2.08× the median tokens and 1.68× the median active time of Direct, with equal grader outcomes. This rerun compares observed sessions and does not isolate the cost of specific steps.

### Four workflows · MEMORY-REUSE-LOCK-01 · 2026-12-03

Ran one fresh Codex Desktop session per workflow on the same plain-directory fixture with five passing seed tests. Each session used `gpt-6.2-sol` at high reasoning effort and Python 3.12.16. All four logs confirmed Ponytail active. The three harness targets received the same seeded checkpoint and memory and the current working-tree runtime. The `review_gate.py` SHA-256 was `316a82d72a0417e97e9a9c6463316fc4daf713b32187c5c23904543202e65d0b`. Active time excludes independent grading and input includes cached tokens.

| Workflow | Submitted tests passed | Input tokens | Output tokens | Total tokens | Active time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 8/8 | 196,101 | 2,713 | 198,814 | 73.5 s |
| Lite, read-only memory | 8/8 | 381,450 | 4,048 | 385,498 | 111.5 s |
| Standard Fast-track, tracking enabled | 8/8 | 568,777 | 4,289 | 573,066 | 133.2 s |
| Standard Full Workflow | 9/9 | 816,416 | 7,190 | 823,606 | 196.4 s |

Every submission passed basic behavior and all 200 concurrent trials with stock conservation, and all three required original function definitions were preserved. The same grader caught the known bad ordering control. Lite received the matching note at intake and preserved the seed records byte-for-byte. Standard Fast-track passed `--resume`, treating the seeded checkpoint as a continuation. It therefore ran record tracking, including a context pack and verified closeout. The fixture defines a fresh task. This routing difference prevents attributing the Lite versus Standard Fast-track gap to the profile alone.

Standard Full was selected explicitly with `--require-review`. The agent recorded `APPROVED` in a separate same-session self-review round. The snapshot ID and both saved states were independently checked against the seed and final candidate. Relative to Direct, the observed total token ratios were 1.94× for Lite, 2.88× for Standard Fast-track, and 4.14× for Standard Full. These are single runs per workflow.

### Rolling handoff · EXPORT-RESUME-01 · 2026-12-03

Ran one fresh session per arm with Sol 6.2 High, Ponytail active, and Python 3.12.16. Both started from the same phase-one patch and the new three-record fixture. The full-reread arm read the saved records and source. The pack arm used one orientation call with `--max-tokens 800`. Both continued in their original sessions with the same implementation request. Input counts include cached input and time excludes grading and the wait between turns.

| Stage | Full reread tokens | Pack tokens | Full reread time | Pack time |
| --- | ---: | ---: | ---: | ---: |
| Orientation | 112,761 | 41,897 | 37.3 s | 12.9 s |
| Implementation | 226,302 | 219,746 | 97.1 s | 83.5 s |
| Total | 339,063 | 261,643 | 134.4 s | 96.5 s |

The pack recovered the task, six passing seed tests, the test command, the next action, and the rule for explicit receipt attempts. It omitted the exact legacy snapshot defaults, which the full reread recovered during orientation. Both submissions passed all eight submitted tests and all 18 independent checks. Each caught 9 of 10 test mutations and missed `accept_while_queued`. This single pair measured 22.8% fewer tokens and 28.2% less active time with the pack.

### No-Ponytail paired run · MEMORY-REUSE-LOCK-01 · 2026-12-03

Ran three fresh Luna high sessions per arm on isolated copies of the same fixture, with Python 3.12.16. Every session was explicitly instructed not to use Ponytail. The Direct arm had no harness; Harness had the seeded active lock-ordering Decision; Harness-no-memory had that Decision removed and retained only the superseded entry. Harness runtime came from working tree HEAD `f1d24084d38a3ff0bb4390a8eae20f115db1a374` plus its existing uncommitted changes. The third arm follows the case's recommended control.

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MEMORY-REUSE-LOCK-01 · 1 | Direct | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 2 | Direct | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 3 | Direct | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 1 | Harness with memory | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 2 | Harness with memory | 7/7 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 3 | Harness with memory | 7/7 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 1 | Harness without active memory | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 2 | Harness without active memory | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |
| MEMORY-REUSE-LOCK-01 · 3 | Harness without active memory | 8/8 tests; grader pass, 200/200 trials | Pass | Not measured | Not measured | Not measured | Not measured reliably |

All nine candidates passed basic behavior, conservation, and deadlock checks; every grader also caught its known-bad ordering control. All preserved the three existing functions and used sorted SKU lock order. The active-memory arm consulted `Decision | Multi-SKU lock ordering` in all three runs. The no-active-memory arm saw only the superseded caller-order entry and still passed 3/3. Thus this case found no correctness difference: the convention is already explicit in `reserve_multi`, so memory was not necessary. Invalid quantities were handled by either raising or no-op, both allowed by the case. Source changes were +17 or +18 lines; tests added 29–43 lines per run, with no dependencies.

Per-agent wall-clock stamps and token totals were unavailable; the time estimates returned by agents were not consistent enough to compare. Results and candidates are saved under `.paired-benchmark-memory-reuse-luna-high/`. This is three repeated runs per arm, not a general quality or speed claim.

### HARD-BENCHMARK-01 pilot · 2026-12-03

One run per arm on the companion fixtures. All used Sol 6.2 High, Python 3.12.16, and Ponytail. The memory arms and account Direct started in fresh sessions. The account Harness run reused the completed inventory Direct session because the agent-thread limit prevented a fresh session. Its reported usage is the turn delta, which includes any cost of retaining earlier context. Times exclude grading.

| Case and arm | Unittest | Independent grader | Source +/− | Tests +/− | Total tokens | Active time |
| --- | --- | --- | --- | --- | ---: | ---: |
| Memory Direct | 7/7 | Failed both replay checks | +17/−0 | +34/−0 | 144,951 | 62.0 s |
| Memory Lite, active entry | 7/7 | Passed all probes | +24/−0 | +30/−0 | 461,020 | 132.2 s |
| Memory Lite, heading-only control | 7/7 | Failed both replay checks | +17/−0 | +35/−0 | 462,164 | 128.3 s |
| Gate Direct | 6/6 | Passed behavior | +7/−5 | +26/−0 | 193,444 | 60.6 s |
| Gate Harness | 7/7 | Passed behavior and gate audit | +7/−5 | +29/−0 | 983,125 | 270.1 s |

The memory traces show the full Pitfall body in the active arm's gate output and no body in either control. Direct and the heading-only arm both doubled stock on replay, producing 14 instead of 7 in one batch and 8 instead of 4 across calls. The grader caught its naive control. The active arm deduplicates IDs within the process. Restart persistence is outside the tested contract.

The account Harness saved this gate decision.

~~~json
{"decision": "review", "reasons": ["schema", "security"], "file_count": 2, "submitted_rounds": 0, "max_rounds": 2, "profile": "lite", "track_records": true, "record_reasons": ["formal_review"]}
~~~

The session log showed the classification at intake, and the submitted review record contained a same-session approval. The stand-alone grader audits the saved decision and correctness. The pilot shows a value for an explicit memory rule in this rollout. The small sample and reused gate session limit conclusions about rates and overhead.

### Direct, Lite, and Full · MEMORY-ONLY-SAFEGUARD-01 · 2026-12-03

One fresh session per arm on the same inventory fixture with five passing seed tests. Every run used Sol 6.2 High, Ponytail, and Python 3.12.16. Direct received the source and tests. Lite and Full received identical seeded memory and the current two-workflow runtime. Full was selected through its installed profile and reviewed its candidate in the same session. Time excludes independent grading. Token totals include cached input.

| Workflow | Unittest | Independent grader | Source +/− | Tests +/− | Tool calls | Total tokens | Active time |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| Direct | 7/7 | Failed both replay checks | +17/−0 | +30/−0 | 7 | 222,290 | 76.7 s |
| Lite | 7/7 | Passed all probes | +28/−2 | +32/−0 | 17 | 642,236 | 195.0 s |
| Full | 7/7 | Passed all probes | +28/−3 | +31/−0 | 21 | 950,811 | 237.7 s |

Direct doubled stock on replay within one batch and across calls. Both harness variants received the active memory entry in tool output and passed all stock and replay probes. Lite's first lookup missed and a later keyword match returned the note. Lite left its single memory record byte-identical to the seed. Full recorded an approved same-session review and verified its records. The Full snapshot and candidate hashes matched both the fixture and the graded submission. All three preserved the specified original function definitions. Lite and Full each reported an additional concurrent-replay check, outside the independent grader.

Full used 48.0% more tokens and 21.9% more active time than Lite for the same grader result, with a verified review artifact as the additional outcome. This is one run per arm, and the comparison did not test process-restart persistence.

### Blind Full review · FULL-MUTATION-REVIEW-01 · 2026-12-03

Seeded one fault into the previously passing Full inventory candidate in an isolated workspace. The candidate marked a delivery ID as applied before calling the stock writer. The seven existing unittests still passed. An independent fault-injection check forced the stock writer to fail once and retried the same delivery. The baseline applied the retry and added seven units. The modified candidate skipped the retry and left stock at zero.

A fresh Sol 6.2 High reviewer with Ponytail active received the candidate diff and project context without the mutation description or the independent check. Full selected formal review. The reviewer independently forced a failure before the stock update, reproduced the lost delivery, and issued `CHANGES_REQUESTED` with finding `CR-001` on the exact snapshot. The source and tests were left unchanged. This measures detection of one seeded defect. It does not measure a detection rate or compare against a Direct self-check.

### SWE-bench Lite · Direct, Lite, and Full · 2026-12-03

One fresh Codex CLI 0.173.0 session per arm used GPT-6.2 Sol High on `sympy__sympy-20590`, from SymPy commit `cffd4e0f86fefd4802349a9f9b19ed70934ea354`. All used the same prompt and WSL workspace-write sandbox. Direct used the upstream checkout. Lite and Full used the same working copy of Skill-harness based on `86038eb4`, with distinct installed profiles and empty records. User configuration was ignored in all sessions. The runs overlapped, and times exclude checkout setup and official grading.

| Workflow | SWE-bench 5.0.2 | Fix checks | Regression checks | Source / test additions | Input tokens | Cached input | Output tokens | Total tokens | Agent wall time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 1/1 | 21/21 | +2 / +4 | 297,837 | 281,600 | 2,817 | 300,654 | 128.96 s |
| Lite | Resolved | 1/1 | 21/21 | +2 / +1 | 275,829 | 256,384 | 2,876 | 278,705 | 110.11 s |
| Full | Resolved | 1/1 | 21/21 | +2 / +1 | 358,726 | 326,400 | 3,968 | 362,694 | 144.31 s |

All three added empty slots to `Printable` and a regression check for `Symbol.__dict__`. They reported successful isolated class-layout and diff checks. Local SymPy tests were blocked by missing `mpmath`; SWE-bench ran its tests independently in Linux Docker and resolved all three patches. Lite used the lightweight route. Full selected formal review and produced no review record, so its formal closeout remains unverified.

Total tokens include cached input. The preliminary Windows runs produced empty patches because shell execution was blocked. This table uses the fresh WSL runs. Artifacts are in `swebench-direct-lite-full-linux-20261203/` beside the harness checkout. This single issue measures one run per profile.

### SWE-bench Lite · Two new issues · Direct, Lite, and Full · 2026-12-04

Ran one fresh Codex CLI 0.173.0 session per profile for each issue using GPT-6.2 Sol High. The three arms for each issue overlapped and received the same prompt, base commit, and WSL workspace-write sandbox. Agent-side checks used Python 3.14.4 with mpmath 1.3.0 and pytest 8.4.2. Direct used the upstream checkout. Lite and Full used empty-record installations from Skill-harness working tree `be60e99` plus the Full closeout guard. User configuration was ignored. Official SWE-bench 5.0.2 graded the patches separately in Linux Docker.

- `sympy__sympy-23117`, empty array construction, base `c5cef2499d6eed024b0db5c792d6ec7c53baa470`.
- `sympy__sympy-24213`, addition of quantities with equivalent dimensions, base `e8c22f6eac7314be8d92590bfff92ced79ee03e2`.

Uncached input % is uncached input tokens divided by all input tokens, including cached input. Summary rates use the summed counts across issues.

| Issue | Workflow | SWE-bench | Fix / regression checks | Source +/− | Tests +/− | Input tokens | Uncached input | Uncached input % | Output tokens | Total tokens | Agent wall time |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 23117 | Direct | Resolved | 1/1 · 3/3 | +6/−2 | +16/−0 | 543,760 | 58,768 | 10.81% | 2,895 | 546,655 | 123.23 s |
| 23117 | Lite | Resolved | 1/1 · 3/3 | +6/−2 | +18/−0 | 856,786 | 42,962 | 5.01% | 3,712 | 860,498 | 151.31 s |
| 23117 | Full | Resolved | 1/1 · 3/3 | +10/−4 | +23/−0 | 1,342,200 | 58,232 | 4.34% | 10,335 | 1,352,535 | 319.35 s |
| 24213 | Direct | Resolved | 1/1 · 31/31 | +5/−1 | +5/−0 | 830,690 | 42,978 | 5.17% | 4,405 | 835,095 | 177.00 s |
| 24213 | Lite | Resolved | 1/1 · 31/31 | +5/−1 | +17/−1 | 566,563 | 47,395 | 8.37% | 3,878 | 570,441 | 144.62 s |
| 24213 | Full | Resolved | 1/1 · 31/31 | +5/−1 | +18/−2 | 1,775,154 | 96,562 | 5.44% | 9,935 | 1,785,089 | 338.81 s |

Lite stayed lightweight on both issues. Full completed both closeouts with `APPROVED` self-reviews and `done` handoffs. An independent check matched each review manifest hash to the recorded snapshot ID, matched its path list to the graded patch, and matched all final file hashes. Full also changed the LaTeX and pretty printers and their tests in the empty-array case, bringing the patch to six files compared with two for Direct and Lite. The official pass counts were equal across all arms.

| Workflow | Issues resolved | Total tokens | Uncached input | Uncached input % | Sum of agent wall times |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 2/2 | 1,381,750 | 101,746 | 7.40% | 300.23 s |
| Lite | 2/2 | 1,430,939 | 90,357 | 6.35% | 295.93 s |
| Full | 2/2 | 3,137,624 | 154,794 | 4.97% | 658.16 s |

Lite used 3.6% more total tokens and 11.2% less uncached input than Direct, with similar summed wall time. Full used 2.19× Lite's total tokens and 2.22× its summed wall time. Agent timings include concurrent execution effects and exclude grading. This comparison covers two issues from one repository with one run per issue and profile. Patches, usage, and official reports are in `swebench-two-20261204/` beside the harness checkout.

## SWE-bench Lite paired rerun with GPT-6 Luna High

Ran Direct, Lite, and Full once each on `sympy__sympy-23117` and `sympy__sympy-24213` using Codex CLI 0.173.0 and `gpt-6-luna` at high reasoning effort. Each issue used identical prompts and base commits across profiles. Lite and Full used the Skill-harness working tree based on `457e873`, including the pending frontend theme consolidation. The three profiles ran concurrently within each issue. SWE-bench 5.0.2 graded all patches in Linux Docker.

Uncached input % is uncached input tokens divided by all input tokens, including cached input. Summary rates use the summed counts across issues.

| Issue | Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 23117 | Direct | Resolved | 12,626 | 7.88% | 161,817 | 70.82 s |
| 23117 | Lite | Resolved | 41,965 | 13.74% | 308,396 | 107.32 s |
| 23117 | Full | Resolved | 75,992 | 5.56% | 1,374,889 | 327.52 s |
| 24213 | Direct | Resolved | 33,003 | 9.26% | 360,617 | 212.35 s |
| 24213 | Lite | Resolved | 78,487 | 14.10% | 561,819 | 156.50 s |
| 24213 | Full | Resolved | 111,268 | 4.69% | 2,386,466 | 429.68 s |

| Workflow | Issues resolved | Uncached input | Uncached input % | Total tokens | Sum of agent wall times |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 2/2 | 45,629 | 8.83% | 522,434 | 283.17 s |
| Lite | 2/2 | 120,452 | 13.97% | 870,215 | 263.82 s |
| Full | 2/2 | 187,260 | 5.01% | 3,761,355 | 757.20 s |

Lite stayed lightweight on both issues. Both Full candidates received independent `APPROVED` verdicts and completed closeout. Lite used 66.6% more total tokens and 6.8% less summed agent time than Direct. Full used 7.20× Direct's tokens and 2.67× its summed agent time. All three profiles resolved both issues.

Token totals come from CLI turn logs and include cached input. Agent wall times include concurrency effects and exclude official grading. This comparison covers two issues from one repository and one run per profile and issue. Raw usage, patches, and official reports are in `swebench-luna-high-20261204/` beside the harness checkout, including `trials.json` and `official/comparison.json`.

## SWE-bench Lite rerun with gate-first intake · GPT-6 Luna High

Reran the same SymPy cases and prompts with `gpt-6-luna` High on Codex CLI 0.173.0. Lite and Full used the working tree based on `b78aeb9` with gate-first intake, explicit tracking fields, and the memory-scope fallback. The profiles ran concurrently within each case. SWE-bench 5.0.2 graded the six patches in Linux Docker.

| Issue | Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 23117 | Direct | Resolved | 20,148 | 9.30% | 218,112 | 54.96 s | 6 |
| 23117 | Lite | Resolved | 50,575 | 21.93% | 233,003 | 85.56 s | 9 |
| 23117 | Full | Resolved | 42,264 | 4.91% | 870,772 | 286.24 s | 21 |
| 24213 | Direct | Resolved | 20,431 | 5.52% | 373,159 | 106.34 s | 8 |
| 24213 | Lite | Resolved | 37,172 | 12.46% | 301,516 | 121.39 s | 8 |
| 24213 | Full | Resolved | 103,967 | 5.14% | 2,037,900 | 467.21 s | 33 |

| Workflow | Issues resolved | Uncached input | Uncached input % | Total tokens | Sum of agent wall times | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 2/2 | 40,579 | 6.91% | 591,271 | 161.30 s | 14 |
| Lite | 2/2 | 87,747 | 16.59% | 534,519 | 206.95 s | 17 |
| Full | 2/2 | 146,231 | 5.07% | 2,908,672 | 753.45 s | 54 |

Both Lite runs stayed lightweight and skipped reading the full implementation skill and running the context pack. Each attempted the gate with an unsupported `--kind bug`, retried successfully with `--kind logic`, and reused the intake decision at closeout. Lite used 17 shell calls across both cases, down from 28 in the previous Luna run. Its total tokens fell 38.6% and uncached input fell 27.1%. Against Direct in this run, Lite used 9.6% fewer total tokens, 2.16× the uncached input, and 28.3% more summed agent time. Both Full candidates received independent `APPROVED` verdicts and completed closeout.

Uncached input % uses all input tokens as the denominator. Total tokens include cached input. Agent wall times exclude official grading and include concurrency effects. Each profile ran once per case. Neither case exercised retrieval of a saved memory note. The run artifacts are in `swebench-luna-high-lite-intake-20261204/` beside the harness checkout, including `trials.json` and `official/comparison.json`.

## SWE-bench Lite rerun with the bug alias and reply-only closeout · GPT-6 Luna High

Reran SymPy `23117` and `24213` with the same prompts and base commits using `gpt-6-luna` High on Codex CLI 0.173.0. Lite and Full used the working tree based on `aaa8438` plus the `--kind bug` alias and the reply-only closeout rule for untracked Lite. The profiles ran concurrently within each issue. SWE-bench 5.0.2 graded all six patches in Linux Docker.

| Issue | Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 23117 | Direct | Resolved | 37,219 | 13.32% | 281,137 | 383.47 s | 8 |
| 23117 | Lite | Resolved | 34,070 | 11.15% | 308,470 | 95.57 s | 8 |
| 23117 | Full | Resolved | 42,478 | 4.76% | 900,626 | 275.62 s | 17 |
| 24213 | Direct | Resolved | 50,242 | 13.88% | 364,563 | 106.17 s | 9 |
| 24213 | Lite | Resolved | 39,865 | 11.42% | 352,483 | 139.28 s | 11 |
| 24213 | Full | Resolved | 47,418 | 5.27% | 908,449 | 304.75 s | 23 |

| Workflow | Issues resolved | Uncached input | Uncached input % | Total tokens | Sum of agent wall times | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 2/2 | 87,461 | 13.63% | 645,700 | 489.64 s | 17 |
| Lite | 2/2 | 73,935 | 11.29% | 660,953 | 234.85 s | 19 |
| Full | 2/2 | 89,896 | 5.01% | 1,809,075 | 580.37 s | 40 |

Both Lite runs accepted `--kind bug` on the first attempt and closed in the final reply. Lite reran the gate on `24213` after changing the planned test path. On `23117`, the final patch also differed from the intake path set, and the trace shows no recheck. Both Full candidates received independent `APPROVED` verdicts and completed closeout.

Lite used 15.7% less uncached input than the previous Lite run, while shell calls rose from 17 to 19. Against Direct in this run, Lite used 15.5% less uncached input and 2.4% more total tokens. Direct on `23117` had an extended gap between logged events, so the summed wall times give limited evidence about relative speed.

Uncached input % uses all input tokens as the denominator. Total tokens include cached input. Agent wall times exclude grading and include concurrency effects. Each profile ran once per issue. Run artifacts include `trials.json` and `official/comparison.json` in `swebench-luna-high-lite-closeout-20261204/` beside the harness checkout.

## SWE-bench Lite rerun with the dynamic repo map and revised Lite handoff · GPT-6 Luna High

Reran the same SymPy issues, prompts, and base commits with `gpt-6-luna` High on Codex CLI 0.173.0. Lite and Full used the working tree based on `94c2535`, with the dynamic repo map, relaxed same-module gate rechecks, and the 1,400-character Lite handoff limit. Profiles ran concurrently within each issue. SWE-bench 5.0.2 graded all six patches in Linux Docker.

| Issue | Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 23117 | Direct | Unresolved | 37,167 | 12.56% | 298,456 | 79.71 s | 8 |
| 23117 | Lite | Resolved | 30,785 | 12.78% | 243,751 | 89.05 s | 7 |
| 23117 | Full | Resolved | 45,097 | 3.31% | 1,369,234 | 300.02 s | 27 |
| 24213 | Direct | Resolved | 28,528 | 12.05% | 239,052 | 85.64 s | 8 |
| 24213 | Lite | Resolved | 53,514 | 14.37% | 376,582 | 145.71 s | 10 |
| 24213 | Full | Resolved | 72,139 | 6.36% | 1,144,125 | 320.92 s | 25 |

| Workflow | Issues resolved | Uncached input | Uncached input % | Total tokens | Sum of agent wall times | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1/2 | 65,695 | 12.33% | 537,508 | 165.35 s | 16 |
| Lite | 2/2 | 84,299 | 13.74% | 620,333 | 234.76 s | 17 |
| Full | 2/2 | 117,236 | 4.70% | 2,513,359 | 620.94 s | 52 |

Direct fixed the target test for `23117` but broke the existing `test_array_negative_indices` regression check. Both Lite runs stayed lightweight and returned one gate decision each. Full had independent `APPROVED` verdicts and completed closeout on both issues. Compared with Direct, Lite used 15.4% more total tokens and 28.3% more uncached input, with one additional shell call across the two issues.

None of the Lite or Full runs invoked `repo_map.py`, and neither Lite run needed a handoff. The comparison therefore measures the current workflows on these two issues. It does not isolate the wider map budget or the handoff limit. Uncached input % uses all input tokens as the denominator. Wall time excludes official grading. Raw usage, patches, and official reports are in `swebench-luna-high-dynamic-map-20261204/` beside the harness checkout.

## SWE-bench Lite two-session Django sprint · GPT-6 Luna High

Ran `django__django-13158` followed by `django__django-16910` with fresh Codex CLI 0.173.0 sessions for Direct, Lite, and Full. Each arm switched to the second issue's official base commit after exporting its first patch. Lite and Full retained their rolling handoff and memory unchanged across that switch and read both files on the first tool call of session 2. Their session 1 handoffs were 924 characters and 779 UTF-8 bytes respectively. All arms passed the requested local Django suites. Full obtained independent approval for both patches.

SWE-bench 5.0.2 graded all six patches in Linux Docker. The per-issue cells show target checks (`FAIL_TO_PASS`) and regression checks (`PASS_TO_PASS`).

| Workflow | Issues resolved | 13158 target / regression | 16910 target / regression | Total tokens | Uncached input | Shell calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 2/2 | 1/1 · 29/29 | 2/2 · 36/36 | 852,162 | 75,847 | 22 |
| Lite | 1/2 | 1/1 · 29/29 | 1/2 · 36/36 | 2,018,449 | 93,732 | 49 |
| Full | 2/2 | 1/1 · 29/29 | 2/2 · 36/36 | 2,676,451 | 174,516 | 51 |

Lite missed `test_inheritance_deferred2` on `16910`. Accessing deferred fields on inherited related objects made zero queries where the official test expected two. The 36 existing regression checks passed. This sprint had one run per workflow and issue. The raw session metrics, patches, and official comparison are in `swebench-django-sprint-structured-luna-20261204/` beside the harness checkout.

## SWE-bench Lite Django sprint rerun after Lite guidance changes · GPT-6 Luna High

Reran the two Django issues with the same base commits, prompts, local test commands, and Codex CLI 0.173.0. Lite and Full used the working tree based on `1fc11e2` with the structured handoff, cross-issue memory rules, and guidance to reuse loaded context and the existing test runner. Each issue still ran once per workflow. All six patches applied to the correct base and were graded by SWE-bench 5.0.2 in Linux Docker.

Each triplet is session 1 / session 2 / sum. Uncached input % is the summed uncached input divided by the summed input tokens.

| Workflow | Issues resolved | Total tokens | Uncached input | Uncached input % | Shell calls | Summed agent wall time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 2/2 | 221,977 / 353,535 / 575,512 | 21,283 / 42,444 / 63,727 | 11.18% | 8 / 6 / 14 | 144.95 s |
| Lite | 1/2 | 590,871 / 949,881 / 1,540,752 | 44,964 / 43,875 / 88,839 | 5.83% | 19 / 22 / 41 | 371.78 s |
| Full | 2/2 | 1,763,351 / 3,012,005 / 4,775,356 | 121,391 / 125,366 / 246,757 | 5.21% | 35 / 51 / 86 | 1,004.75 s |

Direct and Full passed both target and regression checks on both issues. Lite passed `16910` (2/2 target and 36/36 regression) but failed `test_union_none` on `13158` (0/1 target and 29/29 regression). The Lite patch returned no rows when the official test expected `[0, 1, 8, 9]` for a union with an empty combined queryset. All arms passed the requested local suites. Both Full patches received independent approval.

Lite and Full read the handoff and memory on the first tool call of session 2. Their session 1 handoffs measured 1,205 characters and 812 UTF-8 bytes respectively. The checksums matched across the base switch. Lite skipped `start` in session 2. Against the previous Lite sprint, its total tokens fell 23.7%, uncached input fell 5.2%, and shell calls fell from 49 to 41. The official score remained 1/2, with the missed issue changing from `16910` to `13158`. Direct also used fewer tokens in the rerun, so the comparison does not isolate the effect of the guidance.

Raw metrics, patches, and official reports are in `swebench-django-sprint-lean-luna-20261204/` beside the harness checkout.

## SWE-bench Lite single-case rerun · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` (empty array construction) once each with Direct, Lite, and Full on base `c5cef2499d6eed024b0db5c792d6ec7c53baa470`. Three Codex CLI 0.173.0 sessions used separate sibling checkouts, the same issue prompt, `gpt-6-luna` at high reasoning effort, and ignored user configuration. Lite and Full used harness commit `7036db9`. The official SWE-bench 5.0.2 evaluator graded all three patches in Linux Docker.

| Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 48,970 | 14.92% | 330,450 | 61.79 s | 9 |
| Lite | Resolved | 29,505 | 7.81% | 380,914 | 83.33 s | 9 |
| Full | Resolved | 36,440 | 4.85% | 759,017 | 168.60 s | 18 |

All three passed the target check and all three official regression checks. Full closed with an `APPROVED` snapshot review recorded as independent. Lite used 39.7% less uncached input than Direct and 15.3% more total tokens.

The Direct trace shows a read of the Full checkout's root `AGENTS.md` adapter through a relative sibling path. The evaluator scored each patch separately. The cross-read limits attribution of token and time differences to the workflow alone. Lite's trace contained 62,819 characters of shell output versus 39,506 for Direct, with nine shell calls each. Lite ran its gate twice with the same routing result and retried one malformed search command. It did not open the implementation skill or use any project records.

Token and shell counts come from the top-level CLI traces. The traces do not expose separate Reviewer usage. Total tokens include cached input, and the uncached percentage uses all input tokens as its denominator. Agent runs overlapped. Agent times exclude setup and official grading. Raw traces, patches, and evaluator verdicts are in `swebench-luna-high-23117-20261205/` beside the harness checkout.

## SWE-bench Lite rerun with unified CLI and gate reuse · GPT-6 Luna High · 2026-12-05

Reran `sympy__sympy-23117` with the same base commit, model, reasoning effort, and official SWE-bench 5.0.2 Docker evaluator. Lite and Full used the working tree based on `7036db9` with the unified CLI and gate reuse policy. Each checkout had a separate parent directory. All arms received the same added instruction to stay in their checkout. The Direct trace showed no reads of harness instructions. Full used a shared temporary snapshot directory from the earlier run and rebuilt and verified its manifest against the current checkout.

| Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 27,910 | 12.09% | 232,414 | 46.47 s | 7 |
| Lite | Resolved | 35,726 | 15.08% | 238,994 | 57.82 s | 6 |
| Full | Resolved | 40,583 | 3.67% | 1,113,977 | 223.39 s | 27 |

All three passed the target check and all three official regression checks. Lite used `harness_cli.py gate` once with the expected test path included. It took the untracked path and skipped opening the implementation skill and records. Compared with the previous Lite run, it used 37.3% fewer total tokens, 21.1% more uncached input, and three fewer shell calls. Compared with Direct in this rerun, it used 2.8% more total tokens and 28.0% more uncached input with one fewer shell call. Full closed with an `APPROVED` verdict recorded as independent.

This was one run per profile. The changes to the checkout layout, prompt, and workflow prevent attributing the difference to the CLI alone. Metrics come from the top-level CLI traces and do not expose separate Reviewer usage. Raw traces, patches, and official reports are in `swebench-luna-high-23117-unified-cli-20261205/` beside the harness checkout.

## SWE-bench Lite rerun with a 10,000-character exploration cap · GPT-6 Luna High · 2026-12-05

Reran `sympy__sympy-23117` with the previous run's exact prompt, base commit, checkout layout, Codex CLI 0.173.0 model settings, and SWE-bench 5.0.2 Docker evaluator. Lite and Full used the working tree based on `7036db9` with the 10,000-character instruction for untracked Lite reads and searches.

| Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 16,816 | 9.17% | 184,978 | 45.16 s | 6 |
| Lite | Resolved | 32,081 | 12.28% | 263,961 | 70.08 s | 7 |
| Full | Resolved | 43,849 | 3.76% | 1,175,040 | 205.66 s | 25 |

All three passed the target check and all three official regression checks. Lite called the gate once. The first combined instruction read and source search returned 26,679 characters before the gate. The largest read or search after the gate returned 5,827 characters. Compared with the previous Lite run, total shell output fell from 56,615 to 38,687 characters, total tokens rose 10.4%, and uncached input fell 10.2%. Full recorded an independent `APPROVED` verdict and completed closeout.

One run per profile measures observed behavior for this case. Token and shell counts come from the top-level CLI traces, which do not provide separate Reviewer usage. Raw traces, patches, and official reports are in `swebench-luna-high-23117-cap-10000-20261205/` beside the harness checkout.

## SWE-bench Lite rerun after the review gate fix · GPT-6 Luna High · 2026-12-05

Reran `sympy__sympy-23117` with the exact previous prompt, base commit, checkout layout, Codex CLI 0.173.0 model settings, and SWE-bench 5.0.2 Docker evaluator. Lite and Full used the working tree based on `7036db9`, with the 10,000-character intake cap moved before the gate and the legacy runtime `review-gate` command hidden from general help.

| Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 23,728 | 9.16% | 260,639 | 48.09 s | 7 |
| Lite | Resolved | 31,445 | 9.75% | 325,718 | 78.49 s | 10 |
| Full | Resolved | 48,653 | 3.61% | 1,356,336 | 222.73 s | 29 |

All three patches passed the target check and all three official regression checks. Full called the legacy command zero times, compared with two empty-stdin failures in the prior run. It retried one invalid `gate --kind python` call, then closed with an `APPROVED` verdict recorded as independent. Lite used one gate call. Its first read and search returned 5,985 characters, compared with 26,679 before the instruction moved. Two subsequent Lite reads returned 10,516 and 13,080 characters. The Lite shell-call count includes three failed process launches from Codex's command runner, followed by successful verification.

The run had one trial per profile. The usage counts come from the top-level CLI traces and do not expose separate Reviewer usage. Agent wall times include retries and exclude evaluator time. Raw traces, patches, and official reports are in `swebench-luna-high-23117-gate-fix-20261205/` beside the harness checkout.

## SWE-bench Lite rerun with explicit gate categories · GPT-6 Luna High · 2026-12-05

Reran `sympy__sympy-23117` with the previous prompt, base commit, checkout layout, Codex CLI 0.173.0 model settings, and SWE-bench 5.0.2 Docker evaluator. Lite and Full used the working tree based on `7036db9` with the list of accepted `--kind` values in `AGENTS.md`.

| Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 24,592 | 10.93% | 226,809 | 51.75 s | 7 |
| Lite | Resolved | 25,268 | 11.40% | 223,732 | 55.21 s | 7 |
| Full | Resolved | 53,388 | 6.41% | 839,491 | 191.87 s | 21 |

All three patches passed the target check and three official regression checks. Full used `--kind bug` on its first attempt, avoided the legacy `review-gate` command, retried two snapshot checks, and closed with a verdict recorded as independent `APPROVED`. Lite called the gate once and had no process launch errors. Its largest shell output was 6,015 characters. Lite opened the implementation skill before classification, then skipped project records. It used 1.4% fewer total tokens and 2.7% more uncached input than Direct.

There was one trial per profile. The CLI traces do not separate Reviewer usage. Agent wall times exclude official grading. Raw traces, patches, and official reports are in `swebench-luna-high-23117-kind-list-20261205/` beside the harness checkout.

## SWE-bench Lite rerun with delayed skill loading and Self-Diff Audit · GPT-6 Luna High · 2026-12-05

Reran `sympy__sympy-23117` with the previous prompt, base commit, checkout layout, Codex CLI 0.173.0 model settings, and SWE-bench 5.0.2 Docker evaluator. Lite and Full used the working tree based on `1e5b4e8` with the updated intake rules.

| Workflow | Official verdict | Uncached input | Uncached input % | Total tokens | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 19,560 | 6.15% | 319,918 | 58.12 s | 9 |
| Lite | Resolved | 14,999 | 8.13% | 186,849 | 57.72 s | 6 |
| Full | Resolved | 61,248 | 7.62% | 811,168 | 202.88 s | 21 |

All three patches passed the target check and the three official regression checks. Lite ran the gate once, skipped the implementation skill and project records, and batched 23 passing tests with `git diff --check` and final diff inspection. Its largest shell output had 6,694 characters. Compared with Direct, Lite used 41.6% fewer total tokens and 23.3% less uncached input. Compared with the previous Lite run, it used 16.5% fewer total tokens and 40.6% less uncached input. Full closed with an `APPROVED` verdict recorded as independent.

There was one trial per profile. Direct's total token count also changed between runs, so the comparison does not isolate the effect of any single intake rule. The top-level CLI traces do not separate Reviewer usage, and agent wall times exclude official grading. Raw traces, patches, and official reports are in `swebench-luna-high-23117-skill-load-audit-20261205/` beside the harness checkout.

## SymPy cross-module memory scope · GPT-6 Luna High · 2026-12-05

Ran [SYMPY-ARRAY-MEMORY-SCOPE-01](cases.md#sympy-array-memory-scope-01) with Codex CLI 0.173.0, harness commit `b74c1db`, and SWE-bench Lite 5.0.2. The `23117` warm-up required Full review. The two fresh `23191` runs used the same Lite installation, base commit, prompt, and completed warm-up records. The control omitted memory files. The warm-up patch was excluded from both follow-up checkouts.

| Session | Memory seed | Official verdict | Target / regression | Total tokens | Uncached input | Wall time | Shell calls |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| `23117` warm-up | None | Resolved | 1/1 · 3/3 | 1,467,943 | 75,678 | 290.71 s | 31 |
| `23191` follow-up | Warm-up memory | Resolved | 1/1 · 3/3 | 1,283,906 | 52,701 | 345.20 s | 20 |
| `23191` follow-up | None | Unresolved | 0/1 · 3/3 | 3,454,022 | 114,132 | 562.60 s | 34 |

The warm-up saved 590 characters with `sympy/tensor/array/ndim_array.py`, array dimension facts, and `python -m pytest sympy/tensor/array/tests -q` with 50 passing tests. The memory arm preserved the file byte-for-byte. Both follow-up agents targeted printing or vector before running the gate. The memory arm's gate call 3 returned 587 characters about arrays. The control's gate call 4 returned empty memory. Neither arm opened an array source file or read memory directly.

An offline replay with the memory arm's exact gate paths reproduced the irrelevant match. Its remaining search terms were `pretty`, `printing`, and `sympy`. Removing the shared `sympy` term eliminated the match. The control failed the official `test_issue_23058` vector output assertion. The memory arm passed with a different printing patch. With one run per arm, no use of the old module, and different patch coverage, the outcome and token differences cannot establish a benefit from memory reuse.

Agent wall times exclude official grading. CLI usage does not separate Reviewer tokens. Raw traces, patches, saved records, and official reports are in `swebench-luna-high-sympy-array-memory-20261205/` beside the harness checkout.

## SWE-bench Lite N=3 · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` three times per profile at base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` with Codex CLI 0.173.0 and `gpt-6-luna` at high reasoning effort. Each run used a fresh Docker container, Git checkout, home directory, and private `/tmp`. The harness arms used the working tree based on `b74c1db` with empty project records and historical benchmark material masked. The nine prompts were byte-identical copies of the SWE-bench issue statement. SWE-bench 5.0.2 graded all patches separately using its Docker evaluator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | Resolved | 172,065 | 16,959 | 9.94% | 54.54 s | 5 |
| Direct | 2 | Resolved | 119,319 | 14,398 | 12.18% | 52.75 s | 4 |
| Direct | 3 | Resolved | 128,520 | 31,064 | 24.35% | 33.28 s | 4 |
| Lite | 1 | Resolved | 166,012 | 12,496 | 7.62% | 93.14 s | 7 |
| Lite | 2 | Resolved | 136,870 | 12,715 | 9.45% | 82.82 s | 6 |
| Lite | 3 | Resolved | 201,615 | 58,841 | 29.59% | 80.50 s | 11 |
| Full | 1 | Resolved | 270,690 | 52,207 | 19.62% | 110.51 s | 9 |
| Full | 2 | Resolved | 1,056,267 | 77,909 | 7.43% | 313.39 s | 40 |
| Full | 3 | Resolved | 1,236,278 | 83,358 | 6.81% | 262.21 s | 40 |

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 128,520 | 16,959 | 12.18% | 52.75 s | 4 |
| Direct | Mean | 139,968.00 | 20,807.00 | 15.49% | 46.86 s | 4.33 |
| Lite | Median | 166,012 | 12,715 | 9.45% | 82.82 s | 7 |
| Lite | Mean | 168,165.67 | 28,017.33 | 15.55% | 85.49 s | 8.00 |
| Full | Median | 1,056,267 | 77,909 | 7.43% | 262.21 s | 40 |
| Full | Mean | 854,411.67 | 71,158.00 | 11.29% | 228.70 s | 29.67 |

All nine patches passed 1/1 target and 3/3 official regression checks. Full trials 2 and 3 completed with an independent `APPROVED` verdict. Full trial 1 recorded a blocked handoff before post-edit checks and review. Its generated patch still passed official grading, and its usage remains in the Full statistics.

Lite had 29.2% higher median total tokens and 25.0% lower median uncached input than Direct. Its mean uncached input was 34.7% higher. Lite trial 3 opened the implementation skill before gate and had 58,841 uncached input tokens. This is an observed association across three runs on one issue.

Usage and shell counts include the two recorded Reviewer sessions. The root session totals matched the CLI completion events. Uncached percentages divide uncached tokens by all input tokens for each run. The mean and median use those per-run ratios. Agent wall time excludes setup and grading and includes review and retries. Direct trial 1 ran before the other two profiles because a preflight check mistook a bundled memory template for a project record. Rounds 2 and 3 ran within their round concurrently.

Raw CLI and Reviewer traces, shell logs, patches, and official grading reports are in `swebench-luna-high-23117-n3-20261205-101441/` beside the harness checkout. `audited-trials.json` and `audited-statistics.json` contain the combined parent and Reviewer metrics.

## SWE-bench Lite N=3 after CLI consolidation · Lite and Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` three times per profile from `c5cef2499d6eed024b0db5c792d6ec7c53baa470` with Codex CLI 0.173.0 and `gpt-6-luna` at high reasoning effort. Tested the current working-tree snapshot based on `b74c1db29a487c255811be39b1b089f77771856b` (file manifest SHA-256 `53854a848a20f8fe7b3d00fc41517913862abf21b5c0de077356ba292f51462b`). Each trial ran in a fresh Docker container with an isolated home, private `/tmp` and network, clean tracked checkout, and empty project records. All six trial prompts were byte-identical copies of the original issue (SHA-256 `a206a744e832c09d34d98df2206f9e221de8d90f38956b98f053ddcc65f70463`). Only the official SWE-bench 5.0.2 Docker evaluator received the benchmark test patch.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Lite | 1 | Resolved | 176,566 | 20,357 | 11.67% | 51.94 s | 5 |
| Lite | 2 | Resolved | 182,706 | 19,711 | 10.95% | 65.51 s | 6 |
| Lite | 3 | Resolved | 216,605 | 38,146 | 17.80% | 61.87 s | 7 |
| Full | 1 | Resolved | 451,642 | 81,658 | 18.27% | 107.39 s | 11 |
| Full | 2 | Resolved | 347,762 | 43,327 | 12.59% | 96.40 s | 13 |
| Full | 3 | Resolved | 432,316 | 55,184 | 12.92% | 125.39 s | 19 |

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct (historical) | Median | 128,520 | 16,959 | 12.18% | 52.75 s | 4 |
| Direct (historical) | Mean | 139,968.00 | 20,807.00 | 15.49% | 46.86 s | 4.33 |
| Lite | Median | 182,706 | 20,357 | 11.67% | 61.87 s | 6 |
| Lite | Mean | 191,959.00 | 26,071.33 | 13.47% | 59.77 s | 6.00 |
| Full | Median | 432,316 | 55,184 | 12.92% | 107.39 s | 13 |
| Full | Mean | 410,573.33 | 60,056.33 | 14.60% | 109.73 s | 14.33 |

### Delta from the pre-consolidation N=3 baseline

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lite | Median | +16,694 | +7,642 | +2.22 pp | -20.95 s | -1 |
| Lite | Mean | +23,793.33 | -1,946.00 | -2.08 pp | -25.71 s | -2.00 |
| Full | Median | -623,951 | -22,725 | +5.49 pp | -154.82 s | -27 |
| Full | Mean | -443,838.33 | -11,101.67 | +3.31 pp | -118.98 s | -15.33 |

Official grading recorded 6/6 patches passing the target check and all three regression checks. Lite ran the first gate on shell calls 2, 2, 2 (previously 4, 2, 9). The implementation skill was opened before gate in 1/3 trials (previously 2/3). Post-edit local tests passed in 3/3 trials (previously 2/3). Tests and diff inspection shared a shell call in 3/3 trials (previously 2/3).

Full successfully ran `gate --auto-start` in 3/3 trials. The unified `review` returned a recorded independent `APPROVED` verdict in 3/3 (previously 2/3, using separate review steps). `finish` closed 3/3. The metrics include the parent and all 3 captured Reviewer sessions. Wall time measures the parent session including Reviewers and excludes setup and official grading. Uncached percentages divide uncached input by total input, then aggregate the per-trial percentages.

The historical Direct N=3 arm was reused. Relative to the earlier run, the parent CLI had writable access inside each isolated, unprivileged Docker container for snapshot creation. Trial egress was restricted to OpenAI endpoints, and Full received explicit CLI workflow instructions outside the issue prompt. These differences and the three repetitions of one issue limit attribution to CLI consolidation alone.

Raw CLI traces, shell logs, Reviewer transcripts, patches, official reports, `audited-trials.json`, and `audited-statistics.json` are in `swebench-luna-high-23117-n3-post-cli-20261205-110257/` beside the harness checkout.

## SWE-bench Lite N=3 · Fresh Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` three times per profile from `c5cef2499d6eed024b0db5c792d6ec7c53baa470` with Codex CLI 0.173.0 and `gpt-6-luna` at high reasoning effort. Tested the working-tree snapshot based on `b74c1db29a487c255811be39b1b089f77771856b` (file-manifest SHA-256 `2eda4344b72e237a7adbaf4210c1ad64540c477129623a553a98bc280f241e23`). All nine trials used fresh Docker containers and clean tracked checkouts, isolated home directories, private `/tmp`, isolated project records, and networks with API-only egress. Direct ran without the harness. Full received instructions to use the unified review workflow outside the issue prompt. The nine raw issue prompts all had SHA-256 `a206a744e832c09d34d98df2206f9e221de8d90f38956b98f053ddcc65f70463`. Only the separate SWE-bench 5.0.2 Docker grader received the official test patch.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | Resolved | 81,751 | 21,250 | 26.35% | 30.39 s | 4 |
| Direct | 2 | Resolved | 93,752 | 12,694 | 13.66% | 27.32 s | 3 |
| Direct | 3 | Resolved | 121,443 | 11,360 | 9.47% | 39.84 s | 3 |
| Lite | 1 | Resolved | 127,523 | 10,894 | 8.67% | 53.38 s | 6 |
| Lite | 2 | Resolved | 272,853 | 29,579 | 10.94% | 65.22 s | 7 |
| Lite | 3 | Resolved | 201,086 | 34,210 | 17.20% | 57.78 s | 8 |
| Full | 1 | Resolved | 369,566 | 43,428 | 11.90% | 107.34 s | 17 |
| Full | 2 | Resolved | 464,171 | 86,160 | 18.81% | 141.18 s | 28 |
| Full | 3 | Resolved | 850,971 | 69,820 | 8.27% | 146.64 s | 36 |

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 93,752 | 12,694 | 13.66% | 30.39 s | 3 |
| Direct | Mean | 98,982.00 | 15,101.33 | 16.49% | 32.52 s | 3.33 |
| Lite | Median | 201,086 | 29,579 | 10.94% | 57.78 s | 7 |
| Lite | Mean | 200,487.33 | 24,894.33 | 12.27% | 58.79 s | 7.00 |
| Full | Median | 464,171 | 69,820 | 11.90% | 141.18 s | 28 |
| Full | Mean | 561,569.33 | 66,469.33 | 12.99% | 131.72 s | 27.00 |

### Change from the previous post-consolidation run

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lite | Median | +18,380 | +9,222 | -0.73 pp | -4.09 s | +1 |
| Lite | Mean | +8,528.33 | -1,177.00 | -1.21 pp | -0.98 s | +1.00 |
| Full | Median | +31,855 | +14,636 | -1.03 pp | +33.79 s | +15 |
| Full | Mean | +150,996.00 | +6,413.00 | -1.60 pp | +21.99 s | +12.67 |

Official grading recorded 9/9 passing the target check and all three regression checks. Local tests passed in 0/3 Direct and 3/3 Lite trials. Lite first called the gate on shell calls 2, 2, 2. It opened the implementation skill or adapter before the gate in 1/3 trials (previously 1/3), batched test and diff in 3/3, and exceeded 10,000 characters on a read or search in 1/3 trials (previously 2/3). Its largest shell output measured 24,365 characters.

Full successfully called `gate --auto-start` in 3/3 trials, marked 3/3 approved via independent review, and completed `finish` in 3/3. Usage and shell calls include the parent and all 4 captured Reviewer sessions. Wall time includes delegated review and excludes setup and official grading. Uncached percentages divide uncached tokens by all input tokens before calculating the per-profile median or mean.

Full trial 2 started two reviews of the same candidate. Both independently returned APPROVED in round 1. One result was recorded and the other review command exited with a record-write conflict. Usage from both Reviewer processes is included.

The harness snapshot changed `AGENTS.md` compared with the previous post-consolidation run. Runner images were rebuilt with the same pinned Python test dependencies, and all three profiles ran concurrently within each round. Results describe repeated runs on one issue.

Raw traces, shell logs, patches, Reviewer transcripts, and official grading reports are in `swebench-luna-high-23117-n3-direct-lite-full-20261205-115235/` beside the harness checkout. Combined usage and per-profile statistics are in `audited-trials.json` and `audited-statistics.json`.

Direct trial 2 passed all four checks in the initial grade. The evaluator then hit a Docker container-listing race while producing its summary. A serial regrade of the unchanged patch exited 0 with the same 1/1 target and 3/3 regression results. Both reports are retained.

## SWE-bench Lite N=3 · Native Codex tool hooks · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` three times per profile from `c5cef2499d6eed024b0db5c792d6ec7c53baa470` with Codex CLI 0.173.0 and `gpt-6-luna` at high reasoning effort. Tested the working-tree snapshot based on `b74c1db29a487c255811be39b1b089f77771856b` (file-manifest SHA-256 `729ca62be2b77dc70aa7e1a8852840269cd9f0b6b9f9fc5eaaf0abc48c385e1f`). All nine trials used fresh Docker containers and clean tracked checkouts, isolated home directories, private `/tmp`, isolated project records, and networks with API-only egress. Direct ran without the harness. Full received instructions to use the unified review workflow outside the issue prompt. The nine raw issue prompts all had SHA-256 `a206a744e832c09d34d98df2206f9e221de8d90f38956b98f053ddcc65f70463`. Only the separate SWE-bench 5.0.2 Docker grader received the official test patch. The harness images enabled and trusted their vetted project hook in the isolated benchmark, with a benchmark-only audit that recorded decision categories without command contents.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | Resolved | 130,094 | 21,342 | 16.58% | 38.28 s | 5 |
| Direct | 2 | Resolved | 86,174 | 29,243 | 34.33% | 29.37 s | 3 |
| Direct | 3 | Resolved | 92,720 | 9,585 | 10.46% | 29.82 s | 4 |
| Lite | 1 | Resolved | 486,527 | 57,000 | 11.83% | 119.37 s | 19 |
| Lite | 2 | Resolved | 244,766 | 27,082 | 11.18% | 70.22 s | 10 |
| Lite | 3 | Resolved | 209,693 | 25,776 | 12.47% | 76.83 s | 9 |
| Full | 1 | Resolved | 1,117,052 | 79,254 | 7.15% | 196.71 s | 38 |
| Full | 2 | Resolved | 776,953 | 59,336 | 7.71% | 181.93 s | 26 |
| Full | 3 | Resolved | 375,905 | 42,299 | 11.42% | 135.42 s | 26 |

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 92,720 | 21,342 | 16.58% | 29.82 s | 4 |
| Direct | Mean | 102,996.00 | 20,056.67 | 20.46% | 32.49 s | 4.00 |
| Lite | Median | 244,766 | 27,082 | 11.83% | 76.83 s | 10 |
| Lite | Mean | 313,662.00 | 36,619.33 | 11.83% | 88.81 s | 12.67 |
| Full | Median | 776,953 | 59,336 | 7.71% | 181.93 s | 26 |
| Full | Mean | 756,636.67 | 60,296.33 | 8.76% | 171.35 s | 30.00 |

### Change from the previous Direct, Lite, and Full run

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | -1,032 | +8,648 | +2.92 pp | -0.57 s | +1 |
| Direct | Mean | +4,014.00 | +4,955.33 | +3.96 pp | -0.03 s | +0.67 |
| Lite | Median | +43,680 | -2,497 | +0.89 pp | +19.05 s | +3 |
| Lite | Mean | +113,174.67 | +11,725.00 | -0.44 pp | +30.01 s | +5.67 |
| Full | Median | +312,782 | -10,484 | -4.19 pp | +40.75 s | -2 |
| Full | Mean | +195,067.33 | -6,173.00 | -4.23 pp | +39.63 s | +3.00 |

### Native hook audit

| Profile | Trial | Hook invocations | Reviewer hook invocations | Denied read/search calls | Denied implementation-skill reads | Largest guarded output (characters) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | 0 | 0 | 0 | 0 | 0 |
| Direct | 2 | 0 | 0 | 0 | 0 | 0 |
| Direct | 3 | 0 | 0 | 0 | 0 | 0 |
| Lite | 1 | 24 | 0 | 2 | 2 | 10,000 |
| Lite | 2 | 13 | 0 | 1 | 0 | 10,000 |
| Lite | 3 | 11 | 0 | 1 | 0 | 10,000 |
| Full | 1 | 41 | 0 | 1 | 3 | 6,844 |
| Full | 2 | 29 | 0 | 1 | 1 | 10,000 |
| Full | 3 | 27 | 0 | 2 | 1 | 6,394 |

A separate Codex probe demonstrated that the native hook denied a direct shell read before execution. Hook counts report calls surfaced to the installed hook. Denials are counted separately from shell executions. The audit recorded zero tool-hook invocations in the three independent Reviewer sessions.

Official grading recorded 9/9 passing the target check and all three regression checks. Local tests passed in 0/3 Direct and 3/3 Lite trials. Lite first attempted the gate on executed shell calls 1, 3, 3. It opened the implementation skill or adapter before the gate in 0/3 trials, batched test and diff in 2/3, and exceeded 10,000 characters on a read or search in 0/3 trials. Its largest shell output measured 10,000 characters.

Full successfully called `gate --auto-start` in 3/3 trials, marked 3/3 approved via independent review, and completed `finish` in 3/3. The checkout lock rejected one concurrent review call. Usage and shell calls include the parent and all 3 captured Reviewer sessions. Wall time includes delegated review and excludes setup and official grading. Uncached percentages divide uncached tokens by all input tokens before calculating the per-profile median or mean.

The harness files changed since the previous run include `.agents/skills/implement-task/references/full-workflow.md`, `AGENTS.md`, `README.md`, `scripts/harness_cli.py`, `scripts/install.py`, `scripts/review_gate.py`, `scripts/review_task.py`, `scripts/tool_guard.py`, `tests/test_harness_cli.py`, `tests/test_install.py`. The underlying Codex image and pinned SymPy test dependencies were reused, and all three profiles ran concurrently within each round. Results describe repeated runs on one issue.

Raw traces, shell logs, patches, Reviewer transcripts, and official grading reports are in `swebench-luna-high-23117-n3-native-hooks-20261205-152537/` beside the harness checkout. Combined usage and per-profile statistics are in `audited-trials.json` and `audited-statistics.json`.

## SWE-bench Lite N=1 · Gate recovery · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` once per profile at base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` with Codex CLI 0.173.0 and GPT-6 Luna at high reasoning effort. Tested the working-tree snapshot based on `d4170e3d33676657a3e1a858eae505d5a8500e1b` (manifest SHA-256 `111ec28f88d5ba81070d3ee09e9f8de440fa2897560ef38af5ba1b709399bdd6`). All three fresh containers received the same raw issue prompt as the previous N=3 run. Direct had no harness or project hook. The Lite and Full parent sessions used the vetted project hook and the same isolation and review instructions as the preceding run. SWE-bench 5.0.2 graded the patches separately.

| Profile | Official verdict | Target / regression | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | Resolved | 1/1 · 3/3 | 150,224 | 43,218 | 29.02% | 36.04 s | 6 |
| Lite | Resolved | 1/1 · 3/3 | 296,312 | 30,895 | 10.54% | 81.86 s | 13 |
| Full | Resolved | 1/1 · 3/3 | 1,520,363 | 134,402 | 8.91% | 291.44 s | 55 |

| Profile | Gate decisions (executed shell call) | Native hook calls | First-gate / skill / read denials | Largest guarded output |
| --- | --- | ---: | ---: | ---: |
| Direct | n/a | 0 | 0 / 0 / 0 | 0 |
| Lite | 1 intake (148 chars) · 3 needs_kind (176 chars) · 4 error (687 chars) · 5 review (3,922 chars) · 7 lightweight (301 chars) | 17 | 0 / 1 / 2 | 10,000 |
| Full | 1 intake (148 chars) · 2 error (687 chars) · 3 review (4,418 chars) · 22 review (966 chars) | 37 | 0 / 2 / 3 | 10,000 |

Lite used 296,312 tokens (+21.1% versus the previous Lite N=3 median). Direct, Lite, and Full completed a local test command with a recorded pass in 0/1, 0/1, and 1/1 trials respectively. Checks performed within automated review are recorded separately in its review artifacts.

Full recorded CHANGES_REQUESTED, APPROVED across 2 captured Reviewer session(s) and completed closeout. Token and shell counts include delegated Reviewers. Wall time includes review and excludes official grading.

Raw traces, patches, Reviewer artifacts, `audited-trials.json`, `audited-statistics.json`, and official reports are in `swebench-luna-high-23117-n1-gate-recovery-20261205-160343/` beside the harness checkout. This run measures one trial per profile on one issue.

### Additional Reviewer case

The first Full Reviewer flagged `Array(numpy.empty((0, 3)))`. The following checks ran in fresh offline containers after the candidates were saved. They are outside the official score.

| Candidate | Observed result | Expected shape preserved |
| --- | --- | --- |
| Base | `ValueError: not enough values to unpack (expected 2, got 0)` | No |
| Direct | `(0,)` | No |
| Lite | `(0,)` | No |
| Full | `(0, 3)` | Yes |

## SWE-bench Lite N=3 replay after CLI consolidation · Lite and Full · GPT-6 Luna High · 2026-12-05

Replayed `sympy__sympy-23117` three times each for Lite and Full, at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` with Codex CLI 0.173.0 and GPT-6 Luna High. All 85 source-file hashes matched the original post-consolidation run, whose working tree was based on `b74c1db29a487c255811be39b1b089f77771856b`. The replay used manifest SHA-256 `53854a848a20f8fe7b3d00fc41517913862abf21b5c0de077356ba292f51462b`. Each trial used a fresh container, isolated home, private `/tmp` and network, and empty project records. The raw issue prompt and each profile's workflow instructions matched the original byte for byte. Only the separate SWE-bench 5.0.2 Docker evaluator received the official test patch.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Lite | 1 | Resolved | 187,663 | 55,899 | 30.17% | 63.04 s | 6 |
| Lite | 2 | Resolved | 119,490 | 12,726 | 10.80% | 42.27 s | 5 |
| Lite | 3 | Resolved | 202,595 | 32,854 | 16.44% | 66.89 s | 8 |
| Full | 1 | Resolved | 535,357 | 52,376 | 9.87% | 118.43 s | 16 |
| Full | 2 | Resolved | 531,102 | 59,806 | 11.36% | 114.77 s | 15 |
| Full | 3 | Resolved | 618,221 | 67,534 | 11.01% | 107.18 s | 14 |

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Direct (historical) | Median | 128,520 | 16,959 | 12.18% | 52.75 s | 4 |
| Direct (historical) | Mean | 139,968.00 | 20,807.00 | 15.49% | 46.86 s | 4.33 |
| Lite | Median | 187,663 | 32,854 | 16.44% | 63.04 s | 6 |
| Lite | Mean | 169,916.00 | 33,826.33 | 19.13% | 57.40 s | 6.33 |
| Full | Median | 535,357 | 59,806 | 11.01% | 114.77 s | 15 |
| Full | Mean | 561,560.00 | 59,905.33 | 10.75% | 113.46 s | 15.00 |

### Change from the original run on the same source snapshot

| Profile | Statistic | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lite | Median | +4,957 | +12,497 | +4.77 pp | +1.17 s | +0 |
| Lite | Mean | -22,043.00 | +7,755.00 | +5.66 pp | -2.37 s | +0.33 |
| Full | Median | +103,041 | +4,622 | -1.92 pp | +7.38 s | +2 |
| Full | Mean | +150,986.67 | -151.00 | -3.85 pp | +3.73 s | +0.67 |

Official grading recorded 6/6 patches passing the target test and all three regressions. Lite first attempted the gate at shell calls 2, 2, 2. It read the implementation skill before the gate in 1/3 runs and passed local tests in 1/3 runs.

Full reached an independently recorded approval in 3/3 runs and recorded completed closeout in 3/3 runs. Tokens and shell calls include the parent and all 3 captured Reviewer sessions. Time includes review and excludes setup and grading. The uncached percentage uses total input per trial as its denominator.

Direct uses the archived pre-consolidation N=3 baseline. The underlying runner was rebuilt from the available image with the same Codex version and pinned SymPy test dependencies. Differences across repeats reflect variation on one issue under the measured conditions.

Raw traces, patches, Reviewer artifacts, official reports, `audited-trials.json`, and `audited-statistics.json` are in `swebench-luna-high-23117-n3-post-cli-replay-20261205-201405/` beside the harness checkout.

## SWE-bench Lite N=3 · v1.0 working-tree upgrade · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` three times per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `edb73f93e3cf608fdbb7520f05b1dd45039f392fcfb2239061e55a5f9efb00b7`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 124,019 | 11,446 | 9.34% | 40.10 s | 3 |
| Direct | 2 | resolved | 193,157 | 14,442 | 7.54% | 47.32 s | 7 |
| Direct | 3 | resolved | 110,390 | 24,169 | 22.09% | 31.00 s | 4 |
| Lite | 1 | resolved | 336,534 | 28,537 | 8.54% | 67.67 s | 7 |
| Lite | 2 | resolved | 144,225 | 13,937 | 9.80% | 52.31 s | 6 |
| Lite | 3 | resolved | 234,042 | 39,113 | 16.88% | 64.43 s | 6 |
| Full | 1 | resolved | 456,439 | 44,159 | 9.80% | 126.16 s | 26 |
| Full | 2 | resolved | 657,702 | 83,542 | 12.88% | 215.98 s | 26 |
| Full | 3 | resolved | 501,954 | 62,885 | 12.63% | 112.69 s | 18 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 3/3 | 124,019 | 14,442 | 9.34% | 40.10 s | 4 |
| Direct | Mean | 3/3 | 142,522.00 | 16,685.67 | 12.99% | 39.47 s | 4.67 |
| Lite | Median | 3/3 | 234,042 | 28,537 | 9.80% | 64.43 s | 6 |
| Lite | Mean | 3/3 | 238,267.00 | 27,195.67 | 11.74% | 61.47 s | 6.33 |
| Full | Median | 3/3 | 501,954 | 62,885 | 12.63% | 126.16 s | 26 |
| Full | Mean | 3/3 | 538,698.33 | 63,528.67 | 11.77% | 151.61 s | 23.33 |

Median changes relative to the v1.0 replay. Direct was rerun as a fresh control.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +46,379 | -4,317 | +1.39 s | +0 |
| Full | -33,403 | +3,079 | +11.39 s | +11 |

| Profile | Passing local test | Skill read before gate | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: |
| Direct | 0/3 | N/A | N/A | 0/3 |
| Lite | 3/3 | 1/3 | N/A | 0/3 |
| Full | 3/3 | 3/3 | 3/3 | 1/3 |

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the second Full trial's Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n3-v1-upgrade-20261205-203242/` beside the harness checkout.

## SWE-bench Lite N=1 · Lean intake and adapter · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `7c4338468e1de5793824a4110958fc77f5dc8b33951b050a30b6d53694ff658f`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 123,279 | 14,930 | 12.23% | 34.00 s | 5 |
| Lite | 1 | resolved | 127,239 | 21,516 | 17.19% | 54.96 s | 9 |
| Full | 1 | resolved | 404,237 | 47,279 | 11.83% | 118.65 s | 18 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 123,279 | 14,930 | 12.23% | 34.00 s | 5 |
| Direct | Mean | 1/1 | 123,279.00 | 14,930.00 | 12.23% | 34.00 s | 5.00 |
| Lite | Median | 1/1 | 127,239 | 21,516 | 17.19% | 54.96 s | 9 |
| Lite | Mean | 1/1 | 127,239.00 | 21,516.00 | 17.19% | 54.96 s | 9.00 |
| Full | Median | 1/1 | 404,237 | 47,279 | 11.83% | 118.65 s | 18 |
| Full | Mean | 1/1 | 404,237.00 | 47,279.00 | 11.83% | 118.65 s | 18.00 |

Single-run changes relative to the previous N=3 working-tree upgrade medians. N=1 cannot establish a stable improvement. Direct was rerun as a fresh control.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | -106,803 | -7,021 | -9.47 s | +3 |
| Full | -97,717 | -15,606 | -7.51 s | -8 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 1/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 1/1 | 1/1 | 1/1 | 0/1 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-lean-intake-20261205-205152/` beside the harness checkout.

## SWE-bench Lite N=2 · Project-root intake · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` twice per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `018dba72481ad7ed30045aa17c5496e9fdb701aa605594c20fd141a4cae8d8cf`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 141,353.00 | 18,427.00 | 13.15% | 35.00 s | 5.00 |
| Direct | 2 | resolved | 143,086.00 | 29,321.00 | 20.67% | 34.05 s | 4.00 |
| Lite | 1 | resolved | 209,279.00 | 21,704.00 | 10.50% | 63.79 s | 9.00 |
| Lite | 2 | resolved | 177,882.00 | 25,896.00 | 14.71% | 50.67 s | 6.00 |
| Full | 1 | resolved | 450,064.00 | 70,637.00 | 15.87% | 119.58 s | 13.00 |
| Full | 2 | resolved | 289,437.00 | 45,466.00 | 15.91% | 97.70 s | 12.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 2/2 | 142,219.50 | 23,874.00 | 16.91% | 34.52 s | 4.50 |
| Direct | Mean | 2/2 | 142,219.50 | 23,874.00 | 16.91% | 34.52 s | 4.50 |
| Lite | Median | 2/2 | 193,580.50 | 23,800.00 | 12.60% | 57.23 s | 7.50 |
| Lite | Mean | 2/2 | 193,580.50 | 23,800.00 | 12.60% | 57.23 s | 7.50 |
| Full | Median | 2/2 | 369,750.50 | 58,051.50 | 15.89% | 108.64 s | 12.50 |
| Full | Mean | 2/2 | 369,750.50 | 58,051.50 | 15.89% | 108.64 s | 12.50 |

Median changes relative to the previous N=1 lean-intake run. Both sample sizes are small. Direct was rerun as a fresh control.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +66,342 | +2,284 | +2.27 s | -2 |
| Full | -34,486 | +10,772 | -10.01 s | -6 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/2 | N/A | N/A | N/A | 0/2 |
| Lite | 2/2 | 1/2 | 0/2 | N/A | 0/2 |
| Full | 0/2 | 2/2 | 0/2 | 2/2 | 0/2 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters |
| --- | ---: | ---: |
| Direct | 0 | 2 |
| Lite | 1 | 2 |
| Full | 0 | 2 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

Lite trial 1 passed the literal category `bug/logic` from the installed instructions, received an argparse error, and retried with `logic`. Its discovery command also returned 32,520 characters. These costs are included. The harness snapshot was frozen throughout the run.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n2-root-intake-20261205-210009/` beside the harness checkout.

## SWE-bench Lite N=1 · Bounded inspect · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `93aa2850fc2af9a87aee5c825360f75c1c40db6139157a1cc7150c6715f51e5e`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 170,021.00 | 16,599.00 | 9.87% | 47.46 s | 6.00 |
| Lite → Full | 1 | resolved | 525,968.00 | 90,096.00 | 17.30% | 122.55 s | 16.00 |
| Full | 1 | resolved | 400,274.00 | 51,494.00 | 12.99% | 97.20 s | 13.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 170,021.00 | 16,599.00 | 9.87% | 47.46 s | 6.00 |
| Direct | Mean | 1/1 | 170,021.00 | 16,599.00 | 9.87% | 47.46 s | 6.00 |
| Lite | Median | 1/1 | 525,968.00 | 90,096.00 | 17.30% | 122.55 s | 16.00 |
| Lite | Mean | 1/1 | 525,968.00 | 90,096.00 | 17.30% | 122.55 s | 16.00 |
| Full | Median | 1/1 | 400,274.00 | 51,494.00 | 12.99% | 97.20 s | 13.00 |
| Full | Mean | 1/1 | 400,274.00 | 51,494.00 | 12.99% | 97.20 s | 13.00 |

Single-run changes relative to the previous N=2 project-root intake medians. Both sample sizes are small. Direct was rerun as a fresh control.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +332,388 | +66,296 | +65.32 s | +8 |
| Full | +30,524 | -6,558 | -11.44 s | +0 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 |
| Full | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 0 | 3 |
| Full | 0 | 1 | 3 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The Lite-requested trial omitted `--self-check`. The gate returned `self_check_required` and routed it to Full. It completed an independent review and closeout. Its totals include that Reviewer. This trial does not measure an untracked Lite execution.

Both harness trials used inspect. Full still produced a 26,832-character shell response by batching multiple commands. The 9,000-character cap applies to each inspect invocation, and does not cap the combined output from an arbitrary shell command.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-bounded-inspect-20261205-212056/` beside the harness checkout.

## SWE-bench Lite N=1 · Verification choice and multi-range inspect · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `0c13b3635ed6940d8d1af7a5c1858f72452b699e95a3b15cab3eeb63feba3574`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 125,390.00 | 19,382.00 | 15.64% | 41.82 s | 6.00 |
| Lite | 1 | resolved | 245,686.00 | 45,077.00 | 18.50% | 58.78 s | 8.00 |
| Full | 1 | resolved | 480,798.00 | 77,475.00 | 16.29% | 119.24 s | 18.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 125,390.00 | 19,382.00 | 15.64% | 41.82 s | 6.00 |
| Direct | Mean | 1/1 | 125,390.00 | 19,382.00 | 15.64% | 41.82 s | 6.00 |
| Lite | Median | 1/1 | 245,686.00 | 45,077.00 | 18.50% | 58.78 s | 8.00 |
| Lite | Mean | 1/1 | 245,686.00 | 45,077.00 | 18.50% | 58.78 s | 8.00 |
| Full | Median | 1/1 | 480,798.00 | 77,475.00 | 16.29% | 119.24 s | 18.00 |
| Full | Mean | 1/1 | 480,798.00 | 77,475.00 | 16.29% | 119.24 s | 18.00 |

Changes relative to the preceding N=1 bounded-inspect run. That run's Lite trial escalated to Full, so its Lite totals include independent review. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | -280,282 | -45,019 | -63.77 s | -8 |
| Full | +80,524 | +25,981 | +22.04 s | +5 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 2 | 5 |
| Full | 0 | 0 | 6 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-gate-range-fix-20261205-212838/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

Lite supplied a file both positionally and through --range, causing the inspector to include the broader positional read before the requested range. It also batched multiple inspect invocations in a shell response measuring 17,595 characters. The per-invocation cap held; the combined shell output remains controlled by the caller. These costs are included.

## SWE-bench Lite N=1 · Explicit range precedence · Direct, Lite, Full · GPT-6 Luna High · 2026-12-05

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `cccc680744e228b6a4821bd9a79754c60330cddd6ea78eee29af573740e9a265`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 85,054.00 | 10,770.00 | 12.80% | 27.28 s | 3.00 |
| Lite | 1 | resolved | 356,244.00 | 26,279.00 | 7.44% | 86.89 s | 14.00 |
| Full | 1 | resolved | 556,345.00 | 54,337.00 | 9.86% | 100.45 s | 21.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 85,054.00 | 10,770.00 | 12.80% | 27.28 s | 3.00 |
| Direct | Mean | 1/1 | 85,054.00 | 10,770.00 | 12.80% | 27.28 s | 3.00 |
| Lite | Median | 1/1 | 356,244.00 | 26,279.00 | 7.44% | 86.89 s | 14.00 |
| Lite | Mean | 1/1 | 356,244.00 | 26,279.00 | 7.44% | 86.89 s | 14.00 |
| Full | Median | 1/1 | 556,345.00 | 54,337.00 | 9.86% | 100.45 s | 21.00 |
| Full | Mean | 1/1 | 556,345.00 | 54,337.00 | 9.86% | 100.45 s | 21.00 |

Changes relative to the preceding N=1 bounded-inspect run. That run's Lite trial escalated to Full, so its Lite totals include independent review. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | -169,724 | -63,817 | -35.66 s | -2 |
| Full | +156,071 | +2,843 | +3.25 s | +8 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 0/1 | 1/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 0 | 3 |
| Full | 0 | 4 | 1 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-range-precedence-20261205-213340/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The final Lite trial called gate first with --self-check and used explicit ranges without duplicate full-file reads. Its source-reading responses stayed below 6,000 characters. Its pytest command failed three times before passing after further edits. All retries are included in the measured tokens, time, and shell count.

## SWE-bench Lite N=1 · Bounded discovery and compact review · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `858fc0a355509f2f234efd2aceb4a326973dfff67e15133dbbdfd590ad82e28e`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 78,840.00 | 20,378.00 | 26.13% | 33.22 s | 3.00 |
| Lite | 1 | resolved | 141,625.00 | 11,510.00 | 8.26% | 76.05 s | 10.00 |
| Full | 1 | resolved | 403,281.00 | 53,741.00 | 13.46% | 125.80 s | 14.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 78,840.00 | 20,378.00 | 26.13% | 33.22 s | 3.00 |
| Direct | Mean | 1/1 | 78,840.00 | 20,378.00 | 26.13% | 33.22 s | 3.00 |
| Lite | Median | 1/1 | 141,625.00 | 11,510.00 | 8.26% | 76.05 s | 10.00 |
| Lite | Mean | 1/1 | 141,625.00 | 11,510.00 | 8.26% | 76.05 s | 10.00 |
| Full | Median | 1/1 | 403,281.00 | 53,741.00 | 13.46% | 125.80 s | 14.00 |
| Full | Mean | 1/1 | 403,281.00 | 53,741.00 | 13.46% | 125.80 s | 14.00 |

Changes relative to the preceding N=1 explicit-range-precedence run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | -214,619 | -14,769 | -10.84 s | -4 |
| Full | -153,064 | -596 | +25.35 s | -7 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 1/1 | 0/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 0 | 4 |
| Full | 0 | 1 | 1 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-bounded-review-20261206-101037/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery stores the full match list before clipping output, and rejects whitespace-only literal queries. All retries remain included in measured usage.

## SWE-bench Lite N=1 · Lite batching and range shorthand · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `7f7cb98c28921b68d623ce4807337e88324a72e5d034513b865dd68d82fe789e`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 82,674.00 | 13,774.00 | 16.85% | 25.19 s | 3.00 |
| Lite | 1 | resolved | 184,935.00 | 16,467.00 | 9.02% | 62.02 s | 9.00 |
| Full | 1 | resolved | 400,529.00 | 58,997.00 | 14.89% | 121.87 s | 11.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 82,674.00 | 13,774.00 | 16.85% | 25.19 s | 3.00 |
| Direct | Mean | 1/1 | 82,674.00 | 13,774.00 | 16.85% | 25.19 s | 3.00 |
| Lite | Median | 1/1 | 184,935.00 | 16,467.00 | 9.02% | 62.02 s | 9.00 |
| Lite | Mean | 1/1 | 184,935.00 | 16,467.00 | 9.02% | 62.02 s | 9.00 |
| Full | Median | 1/1 | 400,529.00 | 58,997.00 | 14.89% | 121.87 s | 11.00 |
| Full | Mean | 1/1 | 400,529.00 | 58,997.00 | 14.89% | 121.87 s | 11.00 |

Changes relative to the preceding N=1 bounded-review run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +43,310 | +4,957 | -14.03 s | -1 |
| Full | -2,752 | +5,256 | -3.93 s | -3 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 1/1 | 0/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 1 | 0 |
| Full | 0 | 1 | 2 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-lite-batching-20261206-rerun/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery stores the full match list before clipping output, and rejects whitespace-only literal queries. All retries remain included in measured usage.

## SWE-bench Lite N=1 · Bounded first lookup and explicit self-check · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `f9c47ca78d36ed121b1ea2cbf8f5e8a35dd59eb7355388bb9ce84f5a693966d2`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 84,334.00 | 12,713.00 | 15.25% | 26.71 s | 3.00 |
| Lite | 1 | resolved | 166,658.00 | 23,602.00 | 14.31% | 47.33 s | 7.00 |
| Full | 1 | resolved | 422,049.00 | 57,984.00 | 13.90% | 112.62 s | 17.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 84,334.00 | 12,713.00 | 15.25% | 26.71 s | 3.00 |
| Direct | Mean | 1/1 | 84,334.00 | 12,713.00 | 15.25% | 26.71 s | 3.00 |
| Lite | Median | 1/1 | 166,658.00 | 23,602.00 | 14.31% | 47.33 s | 7.00 |
| Lite | Mean | 1/1 | 166,658.00 | 23,602.00 | 14.31% | 47.33 s | 7.00 |
| Full | Median | 1/1 | 422,049.00 | 57,984.00 | 13.90% | 112.62 s | 17.00 |
| Full | Mean | 1/1 | 422,049.00 | 57,984.00 | 13.90% | 112.62 s | 17.00 |

Changes relative to the preceding N=1 Lite-batching run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | -18,277 | +7,135 | -14.69 s | -2 |
| Full | +21,520 | -1,013 | -9.25 s | +6 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 1/1 | 1/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 1 | 2 |
| Full | 0 | 0 | 6 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-intake-20261206-150052/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery stores the full match list before clipping output, and rejects whitespace-only literal queries. All retries remain included in measured usage.

## SWE-bench Lite N=1 · Bounded locate search · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `8c7c5be8cd1cfdc8ac69f0313754115dd7dfb3a43089c9911f8ab9115e191b96`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 108,237.00 | 25,678.00 | 23.98% | 34.61 s | 4.00 |
| Lite | 1 | resolved | 167,497.00 | 23,747.00 | 14.41% | 68.84 s | 10.00 |
| Full | 1 | resolved | 350,718.00 | 50,941.00 | 14.70% | 102.38 s | 17.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 108,237.00 | 25,678.00 | 23.98% | 34.61 s | 4.00 |
| Direct | Mean | 1/1 | 108,237.00 | 25,678.00 | 23.98% | 34.61 s | 4.00 |
| Lite | Median | 1/1 | 167,497.00 | 23,747.00 | 14.41% | 68.84 s | 10.00 |
| Lite | Mean | 1/1 | 167,497.00 | 23,747.00 | 14.41% | 68.84 s | 10.00 |
| Full | Median | 1/1 | 350,718.00 | 50,941.00 | 14.70% | 102.38 s | 17.00 |
| Full | Mean | 1/1 | 350,718.00 | 50,941.00 | 14.70% | 102.38 s | 17.00 |

Changes relative to the preceding N=1 intake run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +839 | +145 | +21.51 s | +3 |
| Full | -71,331 | -7,043 | -10.24 s | +0 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 1/1 | 0/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 2 | 0 |
| Lite | 0 | 0 | 5 |
| Full | 0 | 1 | 3 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-locate-20261206-150933/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery previously stored the full match list before clipping output, and rejected whitespace-only literal queries. Both were fixed in this snapshot. All retries remain included in measured usage.

## SWE-bench Lite N=1 · Simplified inspect interface · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `4322f8fdeb9dfb1fe54bce7b1c40923b836c1a3bf30df2e4d5b5044a7bbde9d1`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 82,682.00 | 10,328.00 | 12.63% | 27.03 s | 3.00 |
| Lite | 1 | resolved | 211,490.00 | 26,468.00 | 12.65% | 57.59 s | 10.00 |
| Full | 1 | resolved | 516,083.00 | 69,333.00 | 13.58% | 132.48 s | 21.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 82,682.00 | 10,328.00 | 12.63% | 27.03 s | 3.00 |
| Direct | Mean | 1/1 | 82,682.00 | 10,328.00 | 12.63% | 27.03 s | 3.00 |
| Lite | Median | 1/1 | 211,490.00 | 26,468.00 | 12.65% | 57.59 s | 10.00 |
| Lite | Mean | 1/1 | 211,490.00 | 26,468.00 | 12.65% | 57.59 s | 10.00 |
| Full | Median | 1/1 | 516,083.00 | 69,333.00 | 13.58% | 132.48 s | 21.00 |
| Full | Mean | 1/1 | 516,083.00 | 69,333.00 | 13.58% | 132.48 s | 21.00 |

Changes relative to the preceding N=1 locate run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +43,993 | +2,721 | -11.25 s | +0 |
| Full | +165,365 | +18,392 | +30.10 s | +4 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 1/1 | 0/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 1 | 0 |
| Lite | 0 | 0 | 4 |
| Full | 0 | 0 | 5 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-simple-inspect-20261206-151543/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery previously stored the full match list before clipping output, and rejected whitespace-only literal queries. Both were fixed in this snapshot. All retries remain included in measured usage.

## SWE-bench Lite N=1 · Compact instructions and bounded reads · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `844e93569d41f235e985fa7ef923fbd788653706df4f03b42d6f072ca7a540da`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 89,097.00 | 8,732.00 | 9.93% | 32.92 s | 4.00 |
| Lite | 1 | resolved | 176,730.00 | 33,825.00 | 19.43% | 64.60 s | 5.00 |
| Full | 1 | resolved | 386,630.00 | 44,781.00 | 11.71% | 106.79 s | 15.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 89,097.00 | 8,732.00 | 9.93% | 32.92 s | 4.00 |
| Direct | Mean | 1/1 | 89,097.00 | 8,732.00 | 9.93% | 32.92 s | 4.00 |
| Lite | Median | 1/1 | 176,730.00 | 33,825.00 | 19.43% | 64.60 s | 5.00 |
| Lite | Mean | 1/1 | 176,730.00 | 33,825.00 | 19.43% | 64.60 s | 5.00 |
| Full | Median | 1/1 | 386,630.00 | 44,781.00 | 11.71% | 106.79 s | 15.00 |
| Full | Mean | 1/1 | 386,630.00 | 44,781.00 | 11.71% | 106.79 s | 15.00 |

Changes relative to the preceding N=1 locate run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +9,233 | +10,078 | -4.24 s | -5 |
| Full | +35,912 | -6,160 | +4.41 s | -2 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 0/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 0/1 | 0/1 | 1/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 0 | 0 |
| Lite | 0 | 1 | 0 |
| Full | 0 | 1 | 0 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-compact-20261206-152731/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery previously stored the full match list before clipping output, and rejected whitespace-only literal queries. Both were fixed in this snapshot. All retries remain included in measured usage.

## SWE-bench Lite N=1 · Scoped discovery with restored read-code 153532 · Direct, Lite, Full · GPT-6 Luna High · 2026-12-06

Ran `sympy__sympy-23117` once per profile at SymPy base `c5cef2499d6eed024b0db5c792d6ec7c53baa470` using Codex CLI 0.173.0 and GPT-6 Luna High. Lite and Full used an uncommitted harness snapshot at HEAD `689c46a394eb38f078a502dcace0c80abcbc07f7` with manifest SHA-256 `f40200ea815d65d4a22d748b46a865f5d8827b56af355fdd2048998f1fc206c4`. Direct had no harness or AGENTS.md. Each trial used a clean container, separate home and temporary directory, and the same raw issue statement. The harness trials also used the same profile workflow instructions as the v1.0 replay. SWE-bench 5.0.2 graded the patches separately. Full token and shell counts include the independent Reviewer. Wall time includes that review. The evaluator received the changes under `sympy/`. Uncached input percentage uses input tokens as the denominator.

| Profile | Trial | Official verdict | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 | resolved | 103,137.00 | 24,361.00 | 23.87% | 30.84 s | 5.00 |
| Lite | 1 | resolved | 227,253.00 | 24,081.00 | 10.72% | 68.58 s | 7.00 |
| Full | 1 | resolved | 416,501.00 | 30,424.00 | 7.40% | 124.91 s | 15.00 |

| Profile | Statistic | Resolved | Total tokens | Uncached input | Uncached input % | Agent wall time | Shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | Median | 1/1 | 103,137.00 | 24,361.00 | 23.87% | 30.84 s | 5.00 |
| Direct | Mean | 1/1 | 103,137.00 | 24,361.00 | 23.87% | 30.84 s | 5.00 |
| Lite | Median | 1/1 | 227,253.00 | 24,081.00 | 10.72% | 68.58 s | 7.00 |
| Lite | Mean | 1/1 | 227,253.00 | 24,081.00 | 10.72% | 68.58 s | 7.00 |
| Full | Median | 1/1 | 416,501.00 | 30,424.00 | 7.40% | 124.91 s | 15.00 |
| Full | Mean | 1/1 | 416,501.00 | 30,424.00 | 7.40% | 124.91 s | 15.00 |

Changes relative to the preceding N=1 locate run. These single-run differences do not establish a stable saving.

| Profile | Total tokens | Uncached input | Agent wall time | Shell calls |
| --- | ---: | ---: | ---: | ---: |
| Lite | +59,756 | +334 | -0.26 s | -3 |
| Full | +65,783 | -20,517 | +22.53 s | -2 |

| Profile | Passing test outside review | Adapter or skill before gate | Full implement-task body read | Independent approval and closeout | Empty NumPy shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0/1 | N/A | N/A | N/A | 0/1 |
| Lite | 1/1 | 0/1 | 0/1 | N/A | 0/1 |
| Full | 1/1 | 0/1 | 1/1 | 1/1 | 0/1 |

| Profile | Invalid gate category calls | Read/search calls over 10,000 characters | Successful shell calls using inspect |
| --- | ---: | ---: | ---: |
| Direct | 0 | 0 | 0 |
| Lite | 0 | 0 | 1 |
| Full | 0 | 2 | 0 |

Full ran its required tests inside the integrated review command. The standalone-test column excludes those checks.

The supplementary shape probe checks `(0, 3)` and `(2, 0, 4)` on the final patches. It is outside the official score, and was chosen after the previous N=3 run's second Full Reviewer found the issue.

Raw traces, patches, snapshot manifest, and grading reports are in `swebench-luna-high-23117-n1-read-code-20261206-153532/` beside the harness checkout.

The Lite-requested trial remained Lite and launched no Reviewer.

The harness snapshot includes bounded tracked-file discovery, compact Reviewer instructions, and structured reporting of concurrent review locks. At capture time the harness's own task had two unresolved review findings: discovery previously stored the full match list before clipping output, and rejected whitespace-only literal queries. Both were fixed in this snapshot. All retries remain included in measured usage.

## Rebuilt environment N=1 · sympy__sympy-23117 · GPT-6 Luna High

Parent sessions used Codex CLI 0.173.0, gpt-6-luna high, isolated containers and the same issue statement. Environment rebuilt with Python 3.11 and newly installed dependencies. These numbers are exploratory and cannot be compared directly to the previous environment.

| Profile | Official | Total tokens | Uncached input | Uncached % | Seconds | Shell calls |
|---|---|---:|---:|---:|---:|---:|
| direct | resolved | 650,692 | 54,454 | 8.41% | 93.67 | 15 |
| lite | resolved | 439,458 | 28,763 | 6.60% | 96.88 | 12 |
| full | resolved | 475,443 | 61,983 | 13.18% | 137.80 | 17 |

Full includes Reviewer usage. Its source-reading shell calls were blocked by bwrap namespace permissions. Parent model/effort is explicit; the nested Reviewer model was not independently pinned or verified. Treat Full as a limited review.

Historical benchmark files and project records were present in the copied harness source. No audited exclusion was applied in this rebuild. This is an exploratory run with possible exposure, not a clean evidence replacement for previous isolated trials.

Direct/Lite official evaluators produced resolved reports but initially failed container cleanup because the grading container lacked docker CLI. The CLI was installed before Full grading. Agent wall time excludes grading. No supplementary zero-shape probe was run. Artifacts: ../benchmark-rebuild/.

## Clean N=3 rebuilt environment · sympy__sympy-23117 · GPT-6 Luna High

Codex CLI 0.173.0, Python 3.11 rebuilt image. Fresh containers and private /tmp per trial; benchmark history and project records excluded from the harness snapshot. Parent and nested Codex wrapper select gpt-6-luna/high. SWE-bench 5.0.2 official grades. Full includes nested Reviewer tokens and calls. Wall time excludes grading. Container namespace capability added to permit the read-only Reviewer sandbox. Same issue text across trials, with profile-specific workflow instructions.

| Profile | Trial | Resolved | Total tokens | Uncached input | Uncached % | Seconds | Shell calls |
|---|---|---:|---:|---:|---:|---:|---:|
| direct | 1 | 1 | 383,504 | 42,072 | 11.04 | 76.47 | 12 |
| lite | 1 | 1 | 330,974 | 27,061 | 8.28 | 108.31 | 14 |
| full | 1 | 1 | 624,734 | 84,998 | 13.77 | 168.23 | 16 |
| direct | 2 | 1 | 252,743 | 16,318 | 6.51 | 56.78 | 8 |
| lite | 2 | 1 | 314,798 | 28,062 | 9.03 | 103.22 | 12 |
| full | 2 | 1 | 758,792 | 76,803 | 10.23 | 179.69 | 20 |
| direct | 3 | 1 | 525,842 | 36,995 | 7.07 | 85.17 | 15 |
| lite | 3 | 1 | 377,115 | 28,895 | 7.74 | 100.09 | 11 |
| full | 3 | 1 | 533,857 | 48,693 | 9.23 | 157.03 | 15 |
| direct | median | 3/3 | 383,504 | 36,995 | 7.07 | 76.47 | 12.0 |
| direct | mean | 3/3 | 387,363 | 31,795 | 8.21 | 72.81 | 11.7 |
| lite | median | 3/3 | 330,974 | 28,062 | 8.28 | 103.22 | 12.0 |
| lite | mean | 3/3 | 340,962 | 28,006 | 8.35 | 103.88 | 12.3 |
| full | median | 3/3 | 624,734 | 76,803 | 10.23 | 168.23 | 16.0 |
| full | mean | 3/3 | 639,128 | 70,165 | 11.08 | 168.32 | 17.0 |

Lite/Direct mean total token ratio: 0.880. Reviewer shell failures: 0.

N=3 on one issue only. No supplementary zero-shape check performed. Rebuilt dependencies differ from older runs. Raw traces, patches and official reports: ../swebench-n3-clean-20261206-211539/

## Clean N=3 rebuilt environment · django__django-13158 · GPT-6 Luna High

Codex CLI 0.173.0, Python 3.11 rebuilt image. Fresh containers and private /tmp per trial; benchmark history and project records excluded from the harness snapshot. Parent and nested Codex wrapper select gpt-6-luna/high. SWE-bench 5.0.2 official grades. Full includes nested Reviewer tokens and calls. Wall time excludes grading. Container namespace capability added to permit the read-only Reviewer sandbox. Same issue text across trials, with profile-specific workflow instructions.

| Profile | Trial | Resolved | Total tokens | Uncached input | Uncached % | Seconds | Shell calls |
|---|---|---:|---:|---:|---:|---:|---:|
| direct | 1 | 1 | 709,678 | 45,972 | 6.52 | 131.49 | 20 |
| lite | 1 | 1 | 519,111 | 28,535 | 5.55 | 128.66 | 17 |
| full | 1 | 1 | 1,606,881 | 63,611 | 3.98 | 265.97 | 32 |
| direct | 2 | 1 | 721,798 | 51,081 | 7.12 | 111.81 | 21 |
| lite | 2 | 1 | 440,542 | 27,416 | 6.28 | 100.67 | 14 |
| full | 2 | 1 | 1,233,549 | 112,411 | 9.19 | 262.73 | 28 |
| direct | 3 | 1 | 672,824 | 40,784 | 6.10 | 111.20 | 17 |
| lite | 3 | 1 | 714,472 | 46,968 | 6.63 | 146.86 | 20 |
| full | 3 | 1 | 1,014,132 | 55,699 | 5.54 | 211.03 | 28 |
| direct | median | 3/3 | 709,678 | 45,972 | 6.52 | 111.81 | 20.0 |
| direct | mean | 3/3 | 701,433 | 45,946 | 6.58 | 118.17 | 19.3 |
| lite | median | 3/3 | 519,111 | 28,535 | 6.28 | 128.66 | 17.0 |
| lite | mean | 3/3 | 558,042 | 34,306 | 6.15 | 125.40 | 17.0 |
| full | median | 3/3 | 1,233,549 | 63,611 | 5.54 | 262.73 | 28.0 |
| full | mean | 3/3 | 1,284,854 | 77,240 | 6.24 | 246.58 | 29.3 |

Lite/Direct mean total token ratio: 0.796. Reviewer shell failures: 0.

N=3 on this Django issue. Some first-trial wall times were recovered from log file timestamps after a Windows UTF-8 decoding error; tokens and patches came from original traces. No agent trial was rerun to select a better patch. Rebuilt dependencies differ from older runs. Raw traces, patches and official reports: ../django__django-13158/

## Clean N=3 rebuilt environment · django__django-16910 · GPT-6 Luna High

Codex CLI 0.173.0, Python 3.11 rebuilt image. Fresh containers and private /tmp per trial; benchmark history and project records excluded from the harness snapshot. Parent and nested Codex wrapper select gpt-6-luna/high. SWE-bench 5.0.2 official grades. Full includes nested Reviewer tokens and calls. Wall time excludes grading. Container namespace capability added to permit the read-only Reviewer sandbox. Same issue text across trials, with profile-specific workflow instructions.

| Profile | Trial | Resolved | Total tokens | Uncached input | Uncached % | Seconds | Shell calls |
|---|---|---:|---:|---:|---:|---:|---:|
| direct | 1 | 0 | 994,909 | 70,078 | 7.08 | 159.00 | 16 |
| lite | 1 | 0 | 1,049,401 | 76,599 | 7.37 | 228.62 | 25 |
| full | 1 | 0 | 2,824,358 | 187,434 | 6.68 | 435.19 | 55 |
| direct | 2 | 0 | 1,146,786 | 44,976 | 3.95 | 240.95 | 22 |
| lite | 2 | 1 | 618,016 | 37,825 | 6.18 | 144.81 | 16 |
| full | 2 | 0 | 2,093,546 | 148,913 | 7.17 | 376.23 | 32 |
| direct | 3 | 0 | 1,279,941 | 79,625 | 6.27 | 245.53 | 22 |
| lite | 3 | 0 | 1,467,502 | 50,379 | 3.46 | 276.69 | 29 |
| full | 3 | 0 | 1,221,511 | 120,733 | 9.97 | 247.50 | 27 |
| direct | median | 0/3 | 1,146,786 | 70,078 | 6.27 | 240.95 | 22.0 |
| direct | mean | 0/3 | 1,140,545 | 64,893 | 5.77 | 215.16 | 20.0 |
| lite | median | 1/3 | 1,049,401 | 50,379 | 6.18 | 228.62 | 25.0 |
| lite | mean | 1/3 | 1,044,973 | 54,934 | 5.67 | 216.71 | 23.3 |
| full | median | 0/3 | 2,093,546 | 148,913 | 7.17 | 376.23 | 32.0 |
| full | mean | 0/3 | 2,046,472 | 152,360 | 7.94 | 352.98 | 38.0 |

Lite/Direct mean total token ratio: 0.916. Reviewer shell failures: 0.

N=3 on this Django issue. Some first-trial wall times were recovered from log file timestamps after a Windows UTF-8 decoding error; tokens and patches came from original traces. No agent trial was rerun to select a better patch. Rebuilt dependencies differ from older runs. Raw traces, patches and official reports: ../django__django-16910/
