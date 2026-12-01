# Python Review Notes

Read the sections relevant to the changed code. Confirm the supported Python version in project metadata or CI before flagging an incompatible feature.

## State and binding

- Check whether a mutable default or class attribute is shared across calls or instances. Follow the mutations and identify who can observe them.
- For callbacks created in a loop, check when the loop variable is read. Compare the values later callbacks receive with those the code intends.

## Failure and cleanup

- Follow exceptions across the caller boundary. Check that handlers preserve enough context, don't quietly turn failure into success, and leave stored data in a consistent state.
- Check that files, sessions, transactions, and background work are cleaned up when a step raises or is cancelled. For async code, check who owns each task and whether work on the event loop can block unrelated requests.

## Tests

- Use the case that exposes the problem: two calls for shared defaults, a failure after a resource is acquired, or cancellation while work is pending.
- Check whether shared fixtures or mocks hide the behavior that needs verification. Treat a passing test as evidence only for the paths it actually exercises.

