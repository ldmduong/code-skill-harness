# JavaScript and TypeScript Review Notes

Check the affected package's runtime, module format, compiler settings, and project test commands before applying these checks.

- Trace external data to the first use that assumes its shape. Check runtime validation where trust changes, including the actual handling of missing or null values. Confirm that a cast, assertion, or type guard matches the values that can reach it.
- For async work, check who handles rejected promises and whether an older response can overwrite newer state. Verify cleanup and cancellation when the owning request or view ends.
- Follow changed imports through the compiler, bundler, and runtime that resolve them. Check that type checking, build, and behavior tests exercise the affected package where relevant.
