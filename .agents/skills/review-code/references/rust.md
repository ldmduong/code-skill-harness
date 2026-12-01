# Rust Review Notes

Check the crate's supported toolchain, edition, feature flags, and target platform.

- Trace who owns and releases resources on success, error, and cancellation. Check whether new clones or allocations affect a measured or frequently used path.
- Follow panic and error paths from reachable inputs. Distinguish a proven invariant from an assumption behind indexing or unwrapping. Check that the applicable features exercise the affected path.
- When code uses `unsafe` or crosses an FFI boundary, identify the invariants required by each caller and verify how they are upheld in release builds. Check bounds, initialization, lifetimes, and ownership where relevant.
