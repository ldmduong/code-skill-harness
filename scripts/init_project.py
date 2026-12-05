#!/usr/bin/env python3
"""Initialize Skill-harness project records from their templates."""

import argparse
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True


HARNESS_ROOT = Path(__file__).resolve().parents[1]
INSTALL_DIR = ".skill-harness"
TEMPLATES_DIR = HARNESS_ROOT / ".agents" / "skills" / "implement-task" / "templates"
RECORDS = ("memory", "code-review", "handoff")
PROFILES = ("lite", "full")


def workflow_profile(requested: str | None = None, *, root: Path = HARNESS_ROOT) -> str:
    if requested is None:
        marker = root / "profile"
        try:
            requested = marker.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            return "lite"
    profile = {"standard": "full", "fast-track": "lite"}.get(requested, requested)
    if profile not in PROFILES:
        raise ValueError("Choose the lite or full workflow")
    return profile


def project_directory(slug: str, *, root: Path = HARNESS_ROOT) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", slug):
        raise ValueError(
            "project must start with a lowercase letter or digit and use only "
            "lowercase letters, digits, hyphens, or underscores"
        )
    if re.fullmatch(r"con|prn|aux|nul|com[0-9]|lpt[0-9]", slug):
        raise ValueError("project uses a reserved Windows name")

    project_dir = root / "projects" / slug
    if project_dir.resolve() != project_dir:
        raise ValueError("the project path must stay under projects/ without redirects")
    return project_dir


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("project", help="Project slug, for example my-app")
    parser.add_argument("--profile", type=workflow_profile, choices=PROFILES)
    parser.add_argument(
        "--only", choices=RECORDS, action="append",
        help="Initialize just this record. Repeat for more records.",
    )


def run(args: argparse.Namespace, parser: argparse.ArgumentParser, *, root: Path = HARNESS_ROOT) -> int:
    try:
        project_dir = project_directory(args.project, root=root)
        names = dict.fromkeys(args.only or ("memory",))
        templates = {
            f"{name}.md": (TEMPLATES_DIR / f"{name}.md").read_bytes()
            for name in names
        }
        project_dir.mkdir(parents=True, exist_ok=True)

        for filename, contents in templates.items():
            target = project_dir / filename
            try:
                record = target.open("xb")
            except FileExistsError:
                if target.is_symlink() or not target.is_file():
                    parser.error(f"expected a regular file at {target}")
                print(f"Kept {target}")
                continue

            try:
                with record:
                    record.write(contents)
            except OSError:
                target.unlink(missing_ok=True)
                raise
            print(f"Created {target}")
    except ValueError as error:
        parser.error(str(error))
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"Could not initialize project {args.project}: {error}\n")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    return run(parser.parse_args(), parser)


if __name__ == "__main__":
    sys.exit(main())
