#!/usr/bin/env python3
"""Install the local pre-commit hook for Skill-harness records."""

import argparse
from pathlib import Path
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
from verify_records import HARNESS_ROOT, git, git_root


def install() -> None:
    root = git_root()
    verifier = (HARNESS_ROOT / "scripts" / "verify_records.py").relative_to(root)
    command = f"exec {shlex.quote(Path(sys.executable).as_posix())} -B {shlex.quote(verifier.as_posix())} --staged"
    contents = f"#!/bin/sh\n{command}\n".encode("utf-8")
    try:
        git(root, "config", "--get", "core.hooksPath")
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
    else:
        raise ValueError(f"core.hooksPath is configured. Add this check to your pre-commit hook:\n{command.removeprefix('exec ')}")

    hook = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "hooks/pre-commit")
                .decode().rstrip("\r\n"))
    git_dir = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
                   .decode().rstrip("\r\n")).resolve()
    if hook.parent.resolve() != git_dir / "hooks":
        raise ValueError("The Git hooks directory points outside the default location.")
    hook.parent.mkdir(parents=True, exist_ok=True)

    try:
        with hook.open("xb") as file:
            file.write(contents)
    except FileExistsError:
        if hook.is_symlink() or not hook.is_file() or hook.read_bytes() != contents:
            raise ValueError(f"Existing pre-commit hook kept. Add this check to it:\n{command.removeprefix('exec ')}")
    hook.chmod(hook.stat().st_mode | 0o111)
    print(f"Record verification hook ready at {hook}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        install()
    except subprocess.CalledProcessError:
        parser.exit(1, "Could not find the Git repository or its hooks directory.\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
