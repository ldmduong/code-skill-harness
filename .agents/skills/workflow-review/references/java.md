# Java Review Notes

Confirm the JDK and framework versions actually used by the affected module, including the build target and CI toolchain.

- Trace exception handling and resource ownership through success and failure. Check that a caller can distinguish a failed operation from success and that interrupted or timed-out work is handled as intended.
- For shared state, check the actual threads or executors that reach it. Verify cleanup and limits for queues or executors when load affects the design.
- For Spring or JPA changes, check whether the transaction boundary applies to the real call path. Confirm rollback behavior and query counts with representative data. Use the queries the code actually issues when reporting a persistence problem.
