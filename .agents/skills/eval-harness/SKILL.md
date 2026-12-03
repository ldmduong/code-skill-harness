---
name: eval-harness
description: Use when benchmarking a Skill-harness workflow or comparing harness variants on matched coding tasks.
---

# Evaluate the Harness

## Define a fair comparison

Choose a small set of representative tasks and write down the expected behavior, required safety or compatibility checks, and starting repository state for each. Use the same acceptance checks for both variants. Keep any independent grading checks outside the candidate's instructions.

Record the cases in [benchmarks/cases.md](../../../benchmarks/cases.md).

Compare the current skill or workflow with its previous version or a baseline without it. State which instructions differ. Keep the prompt, starting code, model, reasoning settings, tools, and budget the same where possible.

## Run and grade

Run each variant in a fresh context on an isolated copy of the same starting state. Repeat cases if variation could change the conclusion. If fresh runs are unavailable, score only comparable recorded results and label missing runs.

Use the [official SWE-bench evaluator](../../../benchmarks/README.md#swe-bench-lite-and-verified) for matched predictions on real issues. Use the local runner for fixture regressions. Keep generated JSON as the evidence for any summarized result.

Grade correctness and safety first. Record passing, failing, blocked, and unrun checks separately. For review tasks, distinguish verified findings from false positives and missed issues.

## Measure each run

- **Token usage:** Record observed input, output, and total tokens for the full run, including worker calls when their usage is available. Use the reported total if it already includes workers or token categories. Mark totals as partial when known calls are missing. Use `Not measured` when usage is unavailable.
- **Code quality:** Use the same rubric for both variants. Check correctness and compatibility, security and data integrity, test coverage for changed behavior, and maintainability within the existing project structure. Mark each dimension `Pass`, `Fail`, `Unverified`, or `N/A`, with evidence for each material rating or gap. Record changed source lines as a separate measure.
- **Task speed:** Measure wall time from sending the task to receiving the final output, including tool and worker time. Exclude the separate grading phase. Use a time target if the task has one and record it before running. Compare speed among runs that pass the same required checks.
- **Code performance:** When runtime speed matters to the task, define a workload and a target such as response time or throughput before running. Use the same inputs and environment for both variants. Report these results separately from task speed.

## Report

State the baseline, comparison variant, and shared settings. Use one row per run:

| Task and run | Variant | Required checks | Code quality | Input tokens | Output tokens | Total tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |

Include failed runs in the token totals for each variant. Label partial totals and give the number of runs with usage data. For repeated runs, show the median wall time and token use per task and variant where comparable. Summarize quality and safety differences before discussing savings. Report missing measurements and conditions that limit the comparison. Base claims on measured results from this benchmark.

Append measured reports to [benchmarks/results.md](../../../benchmarks/results.md) and preserve earlier comparisons.
