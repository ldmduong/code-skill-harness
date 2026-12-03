# Rolling Handoff
- Current task: EXPORT-RESUME-01
- State: in_progress
- Target workspace: ../../..
- Test command: python -B -m unittest discover -v

## Work completed
- Decoder validates attempts. Six tests passed.

## Files
- receipt.py, test_dispatch.py

## Next action
- Pass attempts to JobStore.finish, normalize legacy snapshots per README, and test both paths.
