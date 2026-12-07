<!-- Add this section to the workflow-review skill when wiring it to implement-task. -->

## Work with implement-task

When the review request includes a task ID, round, and candidate, follow the contract at `../implement-task/references/review-contract.md` relative to the workflow-review skill directory.

1. Read the acceptance criteria supplied in the request and this task's prior findings. Consult the source plan when more context is needed.
2. Review the exact submitted commit range or file snapshot against the acceptance criteria. Check the test evidence and the connected code.
3. Verify prior `fixed` findings and resolve `disputed` findings using the contract's transitions.
4. Append a review round and any new findings to `code-review.md`. Record the task ID, round, and exact commit range or snapshot ID from the request with the verdict. Update the active findings summary.
5. Return the verdict and new or reopened finding IDs to `implement-task`. Keep changes confined to the review record.
