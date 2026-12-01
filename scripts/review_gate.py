#!/usr/bin/env python3
"""Decide whether a task needs formal review or has reached its review limit."""

import argparse
import json
from pathlib import PurePosixPath, PureWindowsPath


MAX_ROUNDS = 3
REQUIRED_KINDS = ("logic", "api", "data", "security")
LIGHTWEIGHT_KINDS = ("docs", "typo", "format")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", help="Workspace-relative paths changed by the task")
    parser.add_argument(
        "--kind", choices=REQUIRED_KINDS + LIGHTWEIGHT_KINDS, action="append", default=[],
        help="Change category confirmed by inspection. Repeat when more than one applies.",
    )
    parser.add_argument("--require-review", action="store_true", help="Require a formal review")
    parser.add_argument(
        "--submitted-rounds", type=int, default=0, help="Rounds already submitted for this task",
    )
    args = parser.parse_intermixed_args()
    if args.submitted_rounds < 0:
        parser.error("--submitted-rounds must be non-negative")

    paths = {PurePosixPath(path.replace("\\", "/")) for path in args.paths}
    if any(
        path.is_absolute() or PureWindowsPath(path).drive or ".." in path.parts or not path.parts
        for path in paths
    ):
        parser.error("use workspace-relative file paths without parent references")

    kinds = set(args.kind)
    reasons = [kind for kind in REQUIRED_KINDS if kind in kinds]
    if len(paths) >= 2:
        reasons.append("multiple_files")
    if args.require_review or args.submitted_rounds:
        reasons.append("formal_review_required")

    confirmed_lightweight = bool(kinds) and kinds <= set(LIGHTWEIGHT_KINDS)
    if "docs" in kinds:
        confirmed_lightweight = confirmed_lightweight and all(
            path.suffix.lower() == ".md" for path in paths
        )
    if paths and not reasons and not confirmed_lightweight:
        reasons.append("change_not_confirmed_cosmetic")

    if reasons and args.submitted_rounds >= MAX_ROUNDS:
        decision = "blocked"
        reasons.append("round_limit_reached")
    else:
        decision = "review" if reasons else "lightweight"
    print(json.dumps({
        "decision": decision,
        "reasons": reasons,
        "file_count": len(paths),
        "submitted_rounds": args.submitted_rounds,
        "max_rounds": MAX_ROUNDS,
    }))
    return 1 if decision == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
