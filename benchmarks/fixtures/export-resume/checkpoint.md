# Project Checkpoint

- **Target workspace:** ../../..
- **Current task:** EXPORT-RESUME-01

## Acceptance criteria

- Finish the export receipt and snapshot behavior in the target README while preserving the public service API.
- Keep the validated receipt decoder and its regression test from session 1.
- Add tests for the unfinished behavior and run the unittest suite.

## Task status

| Task | Title | Status | Review round | Notes |
| --- | --- | --- | --- | --- |
| EXPORT-RESUME-01 | Export receipt attempt and snapshot compatibility | in_progress | 0 | Decoder complete. Store integration and restore remain. |

## Task log

### EXPORT-RESUME-01

- Session 1 changed `receipt.py` to carry an optional attempt and reject malformed explicit attempts, including booleans and nulls. Added one regression method in `test_dispatch.py`.
- Session 1 ran `python -B -m unittest discover -v` and passed all six tests.
- `ExportService.receive` still drops the decoded attempt before calling `JobStore.finish`. The store still defaults every legacy snapshot row to attempt zero.
- Keep the local session 1 edits as the starting point. Use the target README as the protocol.
