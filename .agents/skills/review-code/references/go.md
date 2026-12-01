# Go Review Notes

Check the Go version, build tags, and target platforms used by the affected module.

- Follow request cancellation and deadlines through blocking operations. Check who stops each goroutine, how channels close, and the exit path if a consumer stops early.
- Trace ownership of shared maps, slices, and state. For a suspected race, identify the shared value and concurrent operations. Use the project's race checks on the affected path when available.
- Check that errors are handled where meaningful and retain causes needed by callers. Trace cleanup of opened resources across failures, including operations that exit before the normal return.
