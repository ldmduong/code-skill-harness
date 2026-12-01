# Export queue protocol

`ExportService` in `dispatch.py` is the public entry point. It dispatches a queued job with a positive integer `attempt`. Workers copy this value into the final receipt. Receipts may arrive out of order, including after a retry or a process restart.

- A receipt can finish only a running job, and only for its active attempt. Older and future attempts, receipts for unknown jobs, and repeats after completion are ignored. Ignoring a receipt returns `False` and leaves the stored state unchanged.
- Current workers send `job_id`, `ok`, and `attempt`. Successful receipts also provide a string `output`. Failed receipts finish the job with `output` set to `None`. A present `attempt` must be a positive integer. Booleans, strings, and `null` are invalid.
- Legacy workers omit `attempt`. Their receipts are accepted for the first active attempt only. A missing attempt is never accepted after the job has been started a second time.
- Retrying a running or failed job requeues it. It keeps the last attempt number, and starting it again increments that number. Already successful jobs are final.
- Modern snapshots include the last attempt number. A legacy snapshot row without `attempt` represents attempt zero if queued and attempt one if running, failed, or succeeded. Restoring must preserve the caller's snapshot data and emit the normalized attempt number in subsequent snapshots.
