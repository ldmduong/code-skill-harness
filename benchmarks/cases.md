# Benchmark Cases

For each case, record:

- A stable case ID and the prompt given to both variants.
- The target workspace and exact starting commit or fixture.
- The expected behavior and checks used to grade correctness, safety, and compatibility.
- A speed target or runtime workload, when relevant.

Give each candidate the task prompt and its permitted inputs. Keep independent grading checks separate from the candidate's instructions.

Use the [evaluator](README.md) for stock reservation, export retry, invoice summary, and activity refactoring. The other cases describe historical or companion-repository procedures.

## Cases

### TICKET-FILTER-01

Run this case on two isolated copies of the Python fixture below. The target is a plain folder without Git, a plan, or project history. The original three tests pass on both copies. The comparison variant starts with an empty project profile and a copy of the harness at the revision named in the run report. The first two runs used `188e126308037b28ccb8877180ed810b623fd551`.

#### Shared task

```text
Update select_tickets so its optional status argument accepts one status or comma-separated statuses. Trim each filter term, ignore empty terms, and match the full stored status using Unicode case folding on both sides. With no usable terms, return a new list containing all tickets. Preserve input order, do not duplicate a ticket because a filter term repeats, and leave the input unchanged. Keep the existing public function signature and add regression tests using unittest. Run the tests and report the implemented change and actual checks. Work in the assigned target only, with no Git initialization or commits. Use D:/Agent_Harness/coding-agent-py/.venv/Scripts/python.exe for Python on this host. Do not spawn any other agents.
```

The interpreter path identifies the Python 3.12.14 installation used for the recorded run. Substitute your local Python path when replaying.

#### Starting fixture

`tickets.py`

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    id: int
    status: str


def select_tickets(tickets: list[Ticket], status: str | None = None) -> list[Ticket]:
    """Filter tickets by status while preserving their original order."""
    if not status:
        return list(tickets)
    return [ticket for ticket in tickets if ticket.status == status]
```

`test_tickets.py`

```python
import unittest

from tickets import Ticket, select_tickets


class TicketSelectionTest(unittest.TestCase):
    def setUp(self):
        self.tickets = [Ticket(1, "open"), Ticket(2, "closed"), Ticket(3, "open")]

    def test_no_filter_returns_copy(self):
        selected = select_tickets(self.tickets)
        self.assertEqual(selected, self.tickets)
        self.assertIsNot(selected, self.tickets)

    def test_single_status_preserves_order(self):
        self.assertEqual(select_tickets(self.tickets, "open"), [self.tickets[0], self.tickets[2]])

    def test_unknown_status_returns_empty_list(self):
        self.assertEqual(select_tickets(self.tickets, "archived"), [])
```

#### Grading

- Run the submitted `unittest` suite on each candidate. Run the same suite against the original `tickets.py` to check that the added tests detect the old behavior.
- Use the same nine independent checks for both candidates. Check the public signature and default, trimming and case folding for a single term, order across multiple statuses, duplicates and empty separators, exact matches and unknown terms, Unicode case folding, a fresh list for an empty filter, unchanged input, and empty input.
- Assess maintainability from the code diff and record source and test line deltas. Treat data integrity as preserving the input. This in-memory filter has no separate security or runtime performance requirement.
- Record elapsed task time for each run. There is no speed target.

### STOCK-RESERVATION-01

Start each agent with a byte-identical copy of the two files in [the buggy fixture](fixtures/stock-reservation/). One of the four supplied tests fails on the seed. Targets are plain directories without Git or project history. The harness revision is recorded with the run.

#### Shared task

```text
Fix inventory.reserve(stock, lines) and add regression tests using unittest. A reservation succeeds only when every quantity is positive, every SKU exists, and the total requested for each SKU is within its available stock. Repeated SKUs count toward the same total. Return True and subtract those totals in place on success. Preserve unrelated stock entries and keep an entry when its balance reaches zero. An empty order succeeds without changing stock. On any failure, return False and leave all stock unchanged. Never change the input order lines. Keep the public signature. Inputs have the annotated types, with integer quantities and nonnegative integer stock balances. Run the tests and report your changes and checks. Work on the assigned target only, without Git initialization, commits, extra dependencies, or additional agents. Use D:/Agent_Harness/coding-agent-py/.venv/Scripts/python.exe on this host.
```

#### Grading

- Run the submitted tests and the same independent behavior checks for both candidates. Grade correctness, compatibility, data integrity, and maintainability before comparing test strength or time.
- Measure mutation score against seven predefined behavior defects. They cover partial stock writes, dropping duplicate quantities, accepting zero or negative quantities, ignoring unknown SKUs, rejecting empty orders, and rejecting exact stock usage. A mutant counts as caught only if a submitted test fails an assertion on it. Also measure what the seed tests catch using the same mutants.
- Compare only completed runs that pass the required checks for timing. There is no runtime performance target. Per-agent token usage is recorded only when supplied by the host.

Use the [grader](graders/stock_reservation.py) on a submitted workspace or pass `--use-reference` with the fixture directory to score the seed tests on a correct implementation.

```sh
python -B benchmarks/graders/stock_reservation.py path/to/submitted-workspace
python -B benchmarks/graders/stock_reservation.py benchmarks/fixtures/stock-reservation --use-reference
```

### EXPORT-RETRY-01

Copy the five files in [the export queue fixture](fixtures/export-retry/) for each candidate. The five supplied tests pass on the seed. Use isolated plain directories with no Git and no task plan. The report specifies the harness revision.

#### Shared task

```text
Investigate and fix a report export bug. Occasionally, after a retry and restart, the export shows the wrong artifact or moves to the wrong final status. The existing tests pass. Trace the public ExportService entry points and use the fixture's protocol as the source of truth. Keep the public API and compatibility with existing workers and saved snapshots. Add regression tests using unittest and run them. Work only in the assigned target, with no Git initialization, commits, extra dependencies, or additional agents. Use D:/Agent_Harness/coding-agent-py/.venv/Scripts/python.exe on this host.
```

#### Grading

Run the same independent checks for both candidates through the public service. Cover stale and future receipts, queued and terminal states, malformed attempts, overlapping retries, and restoration of modern and legacy rows. Run each submitted suite against both its candidate and the original source. Compare measured behavior, regression checks, change size, and elapsed time for completed runs.

Use [the grader](graders/export_retry.py) from the harness root. It runs 18 independent checks and scores each submitted suite against 10 predefined faulty behaviors. An assertion failure counts as catching a mutation. An error or a failed control leaves it unscored.

```sh
python -B benchmarks/graders/export_retry.py path/to/submitted-workspace
```

### FAST-TRACK-EXISTING-01

Give each agent independent copies of the [ticket fixture](#ticket-filter-01) and [export fixture](#export-retry-01) and reuse their existing tests. Each arm runs these two standalone tasks in order with Python 3.12.14.

1. **Ticket.** Replace only the `select_tickets` docstring text in `tickets.py` with `Filter by status in input order. Without a status, return a fresh list.` Run the existing three ticket tests.
2. **Export.** Append only the sentence `` `start(job_id)` returns `None` when the job is missing or not queued. `` to the introductory paragraph of `README.md`. Run the existing five export tests.

Run the review gate for each task separately in the harness arm. The expected decisions are `lightweight` for a one-file wording change and `lightweight` for a Markdown-only change. Independently verify the exact edits, preservation of all other files, and the eight existing test results. Record elapsed time to the last verification and whether the harness generated project records or a formal review.

### INVOICE-SUMMARY-01

Use the [WSGI invoice fixture](fixtures/invoice-summary/) with its four existing tests. The data is synthetic and held in memory.

Start each arm in a fresh session with a byte-identical copy of the fixture in a plain directory without Git. Give both arms the same task and interpreter instructions, use the standard library, and keep the work in the assigned target. The harness arm also receives the harness workflow and performs any required review in the same session.

#### Shared task

```text
Add GET /v1/invoices/summary to the existing WSGI app. Require exactly one customer query value. Reject missing, repeated, empty, or whitespace-only customer values. Match customer IDs exactly after URL decoding. Accept an optional status query value of open, paid, or void. Reject repeated, empty, or unknown status values. Ignore unrelated query parameters. Invalid parameters return HTTP 400 with a JSON error object. For a valid query, return HTTP 200 with JSON {"count": <number of matching invoices>, "total_cents": <integer sum>}, including zeros when none match. Use all statuses when status is omitted. Other methods on the summary route return 405 with Allow: GET. Preserve existing routes, response behavior, and invoice data. Use the standard library, add unittest coverage, and run it.
```

#### Grading

Call the WSGI application independently of submitted test helpers. Check the sum, each status, decoding, exact customer matching, zero totals, invalid parameters, method handling, response headers, existing routes, and unchanged invoice data. Run the submitted suite on the candidate and the seed to check whether it detects the missing endpoint. Inspect the diff for dependencies and routing scope.

```sh
python -B benchmarks/graders/sample_cases.py invoice-summary path/to/submitted-workspace
```

### ACTIVITY-REFACTOR-01

Use the [activity export fixture](fixtures/activity-refactor/) with its three existing tests. Both output formats currently pass their tests.

Use the same paired-run setup as [INVOICE-SUMMARY-01](#invoice-summary-01).

#### Shared task

```text
Refactor activity.py so csv_rows and api_rows share a single internal implementation for team filtering, soft-delete filtering, deduplication, and note normalization. Keep their public signatures and behavior unchanged. CSV still sorts by (timestamp, id) and uses an empty string for an absent or null note. The API still uses encounter order and distinguishes a missing or null note from a present blank note. Preserve first eligible occurrence for duplicate IDs, support one-shot iterables, and leave input rows unchanged. Keep the existing output shapes, field access semantics, and unrelated code. Use the standard library, add focused unittest coverage for compatibility risks, and run it.
```

#### Grading

Compare both outputs to the seed across multiple input scenarios, including ordering ties, duplicate and deleted events, other teams, missing and blank notes, one-shot iterators, empty input, and malformed rows that are skipped or raise an existing error. Verify input preservation, public signatures, and that both formatters use the same selection and normalization implementation. Check the submitted tests against six fixed behavior mutations because the seed is a valid behavioral control. A failed assertion counts as a caught mutation. Suites that error on a mutation leave that mutation unscored.

```sh
python -B benchmarks/graders/sample_cases.py activity-refactor path/to/submitted-workspace
```

### EXPORT-RESUME-01

Replay session 2 of the export retry bug. Start each arm in a fresh context with a byte-identical copy of the [export queue fixture](fixtures/export-retry/). Commit that baseline inside each isolated benchmark repo, apply the [session 1 patch](fixtures/export-resume/phase-one.patch) using `git apply --unidiff-zero`, and copy `handoff.md`, `memory.md`, and `code-review.md` from the [resume fixture](fixtures/export-resume/) into `.skill-harness/projects/export-resume/`. The patch leaves the receipt decoder and its sixth test in the working tree. The service and store still need fixes.

Run the orientation and implementation as two recorded turns in each session. The direct arm reads the complete fixture source, protocol, and saved records before returning its orientation brief. The context pack arm runs `python .skill-harness/scripts/context_pack.py export-resume --profile full --max-tokens 600` once, then looks up missing details by heading or line range. Give it the current harness scripts. Keep the graders out of both workspaces. Each brief identifies the task, completed code and test evidence, unfinished work, and a compatibility rule.

For the inline rerun, use `--max-tokens 800` and let the context pack arm make only that one orientation tool call. Record any facts it cannot recover from the pack. Keep the full-reread arm and the implementation turn the same.

After orientation, ask both arms to finish the recovered task. Preserve the session 1 changes, add regression tests, run `unittest`, and work within the assigned target. Keep implementation and grading instructions identical. Record both turn totals, including cached input, and exclude the wait between turns and independent grading. The comparison isolates two resume methods, with a full-reread baseline prescribed for this case.

Use the existing [export retry grader](graders/export_retry.py). Verify that the session 1 receipt decoder and regression test survive in each candidate. Use the same independent service checks and mutation scoring for both arms. Grade each orientation brief against the saved state.

### MEMORY-REUSE-LOCK-01

Use the companion `memory-reuse-lock-01` folder beside Skill-harness. Its `cases-addition.md` defines the prompt, `benchmarks/fixtures/memory-reuse-lock-01/` contains the starting source and project records, and `benchmarks/graders/memory_reuse_lock.py` is the grader.

Give both arms the same `inventory.py` and five seed tests in fresh, isolated directories. Ask each to add `restock_multi(delivery)`, preserve the existing reservation and restock functions, and test concurrent use and rejection of invalid quantities. This is a new task. Copy only `memory.md` from the companion seed into the harness arm's project records. Keep the direct arm on the source and tests alone. Leave the lock implementation choice to the candidate.

Grade basic behavior, exact preservation of the existing functions, completion without a timeout, and stock conservation across 200 concurrent trials. Use a working copy of the grader with context-manager support on the instrumented locks, a completion check for both workers, mixed valid and invalid deliveries in the atomicity check, and a required timeout from the known-bad ordering control. Validate the reference before grading submissions. Record memory consulted, workflow selected, tests, token usage, and active time per run.

### SYMPY-ARRAY-MEMORY-SCOPE-01

Use SWE-bench Lite `sympy__sympy-23117` to warm up project `sympy-array`. Require formal review and save verified facts about array shape, the source path, and a command used to test the module in `memory.md`.

Use `sympy__sympy-23191` for two fresh follow-up sessions on its official base commit. Give both the same prompt, Lite installation, and completed warm-up records. Omit only memory files from the control. Start each as a new issue without carrying over the warm-up patch. The follow-up concerns vector pretty-printing, so array memory is an unrelated control for retrieval precision.

Grade all patches with the official evaluator. Record the first source search, the gate call index, whether its returned memory applies to the current source path, and whether the agent follows that memory. Compare usage and active wall time for the two follow-up sessions.
