#!/usr/bin/env python3
"""Summarize changed paths for a committed review candidate."""

# Adapted from awesome-skills/code-review-skill; see ../LICENSE.upstream.

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess


def parse_numstat(data: bytes) -> list[dict]:
    files = []
    records = iter(data.split(b"\0")[:-1])
    for record in records:
        added, deleted, raw_path = record.split(b"\t", 2)
        # Git puts rename paths after an empty path field.
        previous_path = None
        if not raw_path:
            previous_path = os.fsdecode(next(records))
            raw_path = next(records)
        path = PurePosixPath(os.fsdecode(raw_path))
        test_like = (
            any(part in {"test", "tests", "__tests__", "spec"} for part in path.parts[:-1])
            or path.name.startswith("test_")
            or path.stem.endswith("_test")
            or ".test." in path.name
            or ".spec." in path.name
        )
        files.append({
            "path": path.as_posix(),
            "previous_path": previous_path,
            "additions": None if added == b"-" else int(added),
            "deletions": None if deleted == b"-" else int(deleted),
            "test_like": test_like,
        })
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Target Git repository")
    parser.add_argument("--range", dest="commit_range", required=True, help="Full base SHA..head SHA")
    args = parser.parse_args()

    commits = args.commit_range.split("..")
    if len(commits) != 2 or not all(
        re.fullmatch(r"[0-9a-fA-F]{40}([0-9a-fA-F]{24})?", sha) for sha in commits
    ):
        parser.error("--range must contain two full commit SHAs separated by '..'")

    try:
        result = subprocess.run(
            [
                "git", "diff", "--numstat", "-z", "--find-renames",
                "--no-relative", "--no-ext-diff", "--no-textconv",
                *(sha + "^{commit}" for sha in commits), "--",
            ],
            cwd=args.repo, capture_output=True, check=True,
        )
    except subprocess.CalledProcessError as error:
        parser.exit(2, error.stderr.decode(errors="replace"))
    except OSError as error:
        parser.exit(2, f"Unable to run git: {error}\n")

    files = parse_numstat(result.stdout)
    print(json.dumps({
        "commit_range": args.commit_range,
        "files_changed": len(files),
        "text_additions": sum(file["additions"] or 0 for file in files),
        "text_deletions": sum(file["deletions"] or 0 for file in files),
        "files": files,
    }))


if __name__ == "__main__":
    main()
