# C# and .NET Review Notes

Check the target framework, language version, and nullable settings in the affected project and shared build settings.

- Trace tasks to their completion, failure, or cancellation. Check where a request's cancellation token is propagated and whether a caller blocks while waiting for async work.
- Check that dependency lifetimes fit the owning request or background worker. Verify that scoped dependencies and disposable resources are used and released within the lifetime they require.
- For EF Core or other data access, check when queries execute and how much data they return. Use representative results to verify suspected repeated queries or unbounded reads, and trace transaction behavior on partial failure.
