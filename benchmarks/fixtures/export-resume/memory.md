# Project Memory

## Pitfall | Export receipt attempt validation

- **Takeaway:** A boolean passes an integer isinstance check. Decode explicit attempts with an exact integer check and distinguish a missing value from an explicit null.
- **Applies when:** Validating worker receipt payloads.
- **Evidence:** The decoder and its session 1 malformed-attempt regression in `test_dispatch.py`.

## Decision | Export snapshot attempt defaults

- **Takeaway:** A missing attempt means zero for legacy queued rows and one for legacy running or terminal rows. Preserve an explicit attempt and the caller's input mapping.
- **Applies when:** Restoring snapshots that may predate attempt numbering.
- **Evidence:** The target README specifies both formats.

## Discovery | Terminal artifact stability

- **Takeaway:** A duplicate receipt must leave the output of a completed job unchanged.
- **Applies when:** Handling worker response retries.
- **Evidence:** `test_terminal_result_is_unchanged_by_duplicate`.

## Discovery | Queue dispatch result shape

- **Takeaway:** The dispatch response contains a job ID and integer attempt.
- **Applies when:** Working with the worker dispatch integration.
- **Evidence:** `test_first_dispatch_accepts_result`.
