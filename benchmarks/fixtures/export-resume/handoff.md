# Project Handoff

- **Current task:** EXPORT-RESUME-01
- **State:** in_progress
- **Stop reason:** Session 1 ended after decoder validation.

## Work completed

- The receipt decoder retains well-formed attempts and rejects malformed explicit attempts. Six tests passed.

## Next action

- Pass the decoded attempt from `ExportService.receive` to `JobStore.finish` and enforce the active-attempt and first-attempt legacy receipt rules. Normalize legacy snapshot attempts by stored status without mutating caller rows. Add regression tests for retries and restore.

## Blockers and open questions

- No blockers. The protocol and compatibility rules are in the target README.
