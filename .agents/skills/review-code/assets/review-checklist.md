# Review Checklist

- Trace each changed contract from a real caller to its observable result. Check affected permissions, compatibility, and cost.
- Challenge the riskiest branch with one counterexample from supported inputs or states. Combine boundaries where relevant (nested empties, retry after partial failure). Check retained metadata and side effects as well as the return value.
- Derive expected behavior from the contract, existing tests, or callers. Verify that a regression assertion distinguishes the old behavior. Report a concrete trigger, location, and impact. State any verification gap.
- Approve only when acceptance and required checks pass and all Critical/High findings are resolved. Otherwise request changes. Recheck active findings against this snapshot.


