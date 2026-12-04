# Automated evaluation

## SWE-bench Lite and Verified

Run the official evaluator using Linux Python, a Linux Docker engine, and `swebench==5.0.2`. On Windows, use Ubuntu WSL with Docker Desktop integration. Native Windows Python in this SWE-bench release writes shell scripts with CRLF line endings, which invalidates the test run.

```sh
python -B benchmarks/swe_eval.py gold
python -B benchmarks/swe_eval.py compare direct.jsonl harness.jsonl --dataset lite
```

`gold` checks the evaluator using the official reference patch for `sympy__sympy-20590`. Dispatch the **Benchmark controls** GitHub workflow manually to run this check in CI and collect its report. For a comparison, generate both prediction sets from the same SWE-bench instances and base commits, with the same model, prompt and budget. Store each arm in [official JSONL format](https://www.swebench.com/SWE-bench/guides/evaluation/#prediction-format). Include an empty `model_patch` when an arm produces no patch so both arms keep the same denominator.

The wrapper requires identical instance IDs in both arms and calls `swebench.harness.run_evaluation` with a fresh run ID per arm. Reports in `swebench-runs/` distinguish resolved, unresolved, empty patches, and evaluator errors. The output includes official test logs and evaluation time. Record agent generation time and tokens separately.

## Local regression controls

Run these commands from the harness checkout with Python 3.10+.

```sh
python -B benchmarks/run.py self-check
python -B benchmarks/run.py grade stock-reservation direct=path/to/direct harness=path/to/harness
```

`self-check` verifies that the graders reject known buggy seeds and accept positive behavior controls. GitHub Actions runs these checks on benchmark and harness changes and retains the JSON report. `grade` copies each submission and runs the same independent grader and submitted tests against each copy. A failed submission returns a nonzero exit code.

### Run a local paired agent benchmark

```sh
python -B benchmarks/run.py compare stock-reservation --runs 3 --output eval.json --agent codex exec --ephemeral --json --skip-git-repo-check --sandbox workspace-write -
```

The agent command runs once per arm in a fresh copy of the same fixture and receives the same prompt on stdin. The Harness arm gets the local harness installation. Both arms keep the graders outside the task workspace. Repeat order alternates between Direct and Harness. Use the same agent settings and ambient configuration for every arm.

Add `--profile full` before `--agent` to test Full. The runner checks the review record after the agent returns. If the latest review for the active task lacks approval, the report preserves the behavioral grade and marks the workflow `closeout_blocked`.

The JSON report includes grader evidence, fixture and grader hashes, the harness snapshot hash, agent and grading wall times, and usage from JSONL `turn.completed` events when available. Review counts and partial usage before comparing totals. Agent wall time excludes setup and grading.

The bundled cases cover stock reservation, export retries, an invoice endpoint, and activity refactoring. The activity grader checks behavior and test strength. Inspect its shared implementation and maintainability in the diff. Historical resume cases and companion repositories use the procedures in [cases.md](cases.md).

Run submitted code and agent commands you trust, or run the evaluator in a disposable environment. Workspace copies keep the source fixtures separate while graders execute submitted Python on the host. JSON reports are separate from [historical results](results.md).
