#!/usr/bin/env python3
"""Check project records at session close, before commit, or in CI."""

import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

# Keep verification read-only even when importing the shared path validator.
sys.dont_write_bytecode = True
from init_project import HARNESS_ROOT, PROFILES, TEMPLATES_DIR, project_directory, workflow_profile


STATES = {"todo", "in_progress", "in_review", "changes_requested", "blocked", "done"}
MEMORY_FILES = ("memory.md", "memory-archive.md")
RECORD_FILES = ("handoff.md", "code-review.md", *MEMORY_FILES)
SECRET_MARKERS = re.compile(
    r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----"
    r"|\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{35}|xox[baprs]-[A-Za-z0-9-]{12,}"
    r"|sk-(?:proj-|ant-)?[A-Za-z0-9_-]{24,}"
    r"|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)\b"
)
SECRET_ASSIGNMENT = re.compile(
    r"^\s*(?:[-*+]\s+)?(?:export\s+)?[\"'`*]*[\w.-]*"
    r"(?:password|passwd|secret|token|api[ _-]?key)[\"'`*]*\s*[:=]\s*\**\s*"
    r"(\"[^\"]+\"|'[^']+'|`[^`]+`|[^\s,]+),?(?:\s+#.*)?\s*$", re.I,
)


def visible_markdown_lines(text: str):
    fence = ""
    comment = False
    for index, line in enumerate(text.splitlines()):
        if comment:
            _, end, line = line.partition("-->")
            if not end:
                continue
            comment = False

        marker = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            while "<!--" in line:
                before, _, comment_text = line.partition("<!--")
                _, end, after = comment_text.partition("-->")
                line = before + after
                comment = not end
            yield index, line


def markdown_lines(text: str) -> list[str]:
    return [line for _, line in visible_markdown_lines(text)]


MEMORY_DIVIDER = "## Reusable notes"
ROLLING_HANDOFF = "# Rolling Handoff"
HANDOFF_LIMIT = 400


def handoff_size_error(size: int) -> str:
    maximum = HANDOFF_LIMIT - 1
    if size <= maximum:
        return ""
    return (
        f"handoff.md: {size} UTF-8 bytes with a maximum of {maximum}. Cut at least {size - maximum} bytes. "
        "Shorten Work completed first, remove redundant context, and keep essential file paths and the exact Next action."
    )


def split_memory(text: str) -> tuple[str, str]:
    """Return the current task and the reusable-note portion, including its divider."""
    for index, line in visible_markdown_lines(text):
        if line == MEMORY_DIVIDER:
            lines = text.splitlines(keepends=True)
            return "".join(lines[:index]), "".join(lines[index:])
    return "", text


def memory_notes(text: str) -> str:
    task, notes = split_memory(text)
    return notes.partition("\n")[2] if task else notes


def sections(lines: list[str]) -> dict[str, list[str]]:
    result = {}
    body = []
    for line in lines:
        match = re.match(r"^\s*##\s+(.+?)\s*#*\s*$", line)
        if match:
            body = result.setdefault(match[1], [])
        else:
            body.append(line)
    return result


def field(lines: list[str], label: str) -> str:
    pattern = re.compile(
        rf"^\s*(?:[-*+]\s+)?\**{re.escape(label)}\**:\**\s*(.*)$", re.I,
    )
    for line in lines:
        match = pattern.match(line)
        if match:
            return match[1].strip().strip("`").strip()
    return ""


def meaningful(value: str) -> bool:
    value = re.sub(r"^\s*(?:[-*+] |\d+[.)] )(?:\[[ xX]\]\s*)?", "", value)
    value = value.strip().strip("`*").strip()
    return bool(value) and not re.fullmatch(
        r"#+\s+.*|<[^>]+>|\[[^]]+\]|none\.?|n/?a\.?|todo(?:\s*[:.].*)?|"
        r"tbd\.?|[-–—]+|no (?:follow-up|next action)\b.*",
        value, re.I,
    )


def contains_secret(line: str) -> bool:
    if SECRET_MARKERS.search(line):
        return True
    match = SECRET_ASSIGNMENT.match(line)
    if not match:
        return False
    value = match[1].strip("\"'`")
    return not re.fullmatch(
        r"<[^>]+>|\$\{[^}]+\}|\$[A-Za-z_]+|\*+|x+|redacted|placeholder|example|changeme|none|null|"
        r"(?:your|example|dummy)[_-][\w-]+",
        value, re.I,
    )


def validate_records(texts: dict[str, str], *, require_handoff: bool = False) -> list[str]:
    errors = []
    records = {}
    for name, text in texts.items():
        for number, line in enumerate(text.splitlines(), 1):
            if contains_secret(line):
                errors.append(f"{name}:{number}: possible sensitive value; review and redact")
        if name == "handoff.md" and not text.strip():
            continue
        if name == "handoff.md":
            template = (TEMPLATES_DIR / name).read_text(encoding="utf-8-sig")
            if text.splitlines() == template.splitlines():
                continue
        lines = markdown_lines(text)
        records[name] = lines
        if not lines or not re.match(r"^#\s+\S", next((line for line in lines if line.strip()), "")):
            errors.append(f"{name}: missing top-level heading")

    if "handoff.md" in records:
        lines = records["handoff.md"]
        handoff_task = field(lines, "Current task")
        state = field(lines, "State").lower()
        if lines and lines[0] == ROLLING_HANDOFF:
            size_error = handoff_size_error(len(texts["handoff.md"].encode("utf-8")))
            if size_error:
                errors.append(size_error)
            handoff_sections = sections(lines)
            for heading in ("Work completed", "Files", "Next action"):
                if not any(map(meaningful, handoff_sections.get(heading, []))):
                    errors.append(f"handoff.md: add {heading}")
        if not meaningful(handoff_task):
            errors.append("handoff.md: missing Current task")
        if state not in STATES:
            errors.append("handoff.md: missing or invalid State")
        elif require_handoff and state == "done":
            errors.append("handoff.md: expected an unfinished State for a paused task")
        if state != "done" and not any(map(meaningful, sections(lines).get("Next action", []))):
            errors.append("handoff.md: add a Next action for unfinished work")
    elif require_handoff:
        errors.append("handoff.md: a paused task needs a nonempty handoff")

    if "code-review.md" in records:
        review = sections(records["code-review.md"])
        for heading in ("Active findings", "Review rounds"):
            if heading not in review:
                errors.append(f"code-review.md: missing {heading} section")

    for name in MEMORY_FILES:
        entries = markdown_lines(memory_notes(texts.get(name, ""))) if name == "memory.md" else records.get(name, [])
        for number, (heading, lines) in enumerate(sections(entries).items(), 1):
            if not re.fullmatch(r"(?:Decision|Discovery|Pitfall)\s*\|\s*\S.*", heading):
                errors.append(f"{name}: entry {number} needs a type and topic heading")
            for label in ("Takeaway", "Applies when", "Evidence"):
                if not meaningful(field(lines, label)):
                    errors.append(f"{name}: entry {number} is missing {label}")
    return errors


def review_closeout_error(review: str, task: str) -> str:
    if not review.strip():
        return "code-review.md: Full closeout requires a review record; save an approved review or pause the task"
    rounds = "\n".join(sections(markdown_lines(review)).get("Review rounds", []))
    entries = re.split(r"^\s*###\s+(.+)$", rounds, flags=re.M)
    task_heading = re.compile(rf"Review {re.escape(task)}\s+·\s+Round [1-9]\d*\s+·\s+\S.*")
    matching = [body.splitlines() for title, body in zip(entries[1::2], entries[2::2])
                if task_heading.fullmatch(title.strip())]
    if not matching or field(matching[-1], "Verdict") != "APPROVED":
        return "code-review.md: the latest review round for the current task must be APPROVED"
    latest = matching[-1]
    snapshot = field(latest, "Snapshot ID")
    commit_range = field(latest, "Commit range")
    sha = r"(?:[0-9a-f]{40}|[0-9a-f]{64})"
    if bool(snapshot) == bool(commit_range) or not (
        re.fullmatch(r"sha256:[0-9a-f]{64}", snapshot) or re.fullmatch(rf"{sha}\.\.{sha}", commit_range)
    ):
        return "code-review.md: approved round must identify a snapshot or full commit range"
    if not meaningful(field(latest, "Test evidence")):
        return "code-review.md: approved round must include test evidence"
    return ""


def verify_project(
    project: Path, full: bool, require_handoff: bool = False, *, updates: dict[str, bytes] | None = None,
) -> tuple[int, list[str]]:
    updates = updates or {}
    names = RECORD_FILES if full or "code-review.md" in updates else ("handoff.md", *MEMORY_FILES)
    texts = {}
    errors = []
    for name in names:
        path = project / name
        if path.is_symlink():
            errors.append(f"{name}: expected a regular file")
            continue
        try:
            raw = updates[name] if name in updates else path.read_bytes()
            texts[name] = raw.decode("utf-8-sig")
        except FileNotFoundError:
            continue
        except (OSError, UnicodeError):
            errors.append(f"{name}: could not read a UTF-8 record")
    if full:
        task = field(markdown_lines(texts.get("handoff.md", "")), "Current task")
        if not meaningful(task):
            errors.append("handoff.md: missing Current task")
        if not require_handoff and (review_error := review_closeout_error(texts.get("code-review.md", ""), task)):
            errors.append(review_error)
    return len(texts), errors + validate_records(texts, require_handoff=require_handoff)


def git(directory: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "--literal-pathspecs", "-C", str(directory), *args],
        capture_output=True, check=True,
    ).stdout


def git_root(directory: Path = HARNESS_ROOT) -> Path:
    return Path(git(directory, "rev-parse", "--show-toplevel").decode().rstrip("\r\n")).resolve()


def verify_git(base: str | None) -> tuple[int, list[str]]:
    root = git_root()
    record_root = PurePosixPath((HARNESS_ROOT / "projects").relative_to(root).as_posix())
    if base is None:
        revision = ("--cached",)
    else:
        tree = git(root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{tree}}").decode().strip()
        revision = (tree, "HEAD")
    changes = git(
        root, "diff", *revision, "--name-status", "--no-renames", "--diff-filter=AMTU", "-z",
        "--", str(record_root),
    ).split(b"\0")[:-1]
    errors = []
    projects: dict[PurePosixPath, dict[str, str]] = {}
    count = 0
    for status, raw_path in zip(changes[::2], changes[1::2], strict=True):
        path = PurePosixPath(raw_path.decode("utf-8", errors="surrogateescape"))
        if not path.is_relative_to(record_root):
            continue
        relative = path.relative_to(record_root)
        if len(relative.parts) != 2 or path.name not in RECORD_FILES:
            continue
        count += 1
        lookup = ("ls-files", "--stage") if base is None else ("ls-tree", "HEAD")
        entry = git(root, *lookup, "-z", "--", str(path))
        mode, *metadata = entry.split(b"\t", 1)[0].split() or [b""]
        if entry.count(b"\0") != 1 or mode not in (b"100644", b"100755") or status == b"U":
            errors.append(f"{str(path)!r}: expected a resolved regular file")
            continue
        try:
            blob_id = metadata[0] if base is None else metadata[1]
            blob = git(root, "cat-file", "blob", blob_id.decode("ascii"))
            projects.setdefault(path.parent, {})[path.name] = blob.decode("utf-8-sig")
        except UnicodeError:
            errors.append(f"{str(path)!r}: could not read a UTF-8 record")
    for project, texts in projects.items():
        prefix = str(project)
        if not prefix.isascii() or not prefix.isprintable():
            prefix = ascii(prefix)
        for error in validate_records(texts):
            errors.append(f"{prefix}/{error}")
    return count, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", help="Project slug for session verification")
    parser.add_argument("--mode", type=workflow_profile, choices=PROFILES)
    parser.add_argument("--require-handoff", action="store_true", help="The session ended with unfinished work")
    git_mode = parser.add_mutually_exclusive_group()
    git_mode.add_argument("--staged", action="store_true", help="Verify changed records in the Git index")
    git_mode.add_argument("--base", help="Verify records changed from this Git revision to HEAD")
    args = parser.parse_args()

    if args.staged or args.base is not None:
        if args.project or args.mode or args.require_handoff:
            parser.error("Git verification does not take session options")
        try:
            count, errors = verify_git(args.base)
        except (OSError, ValueError, subprocess.CalledProcessError):
            parser.exit(1, "Could not verify Git records; check the repository, index, and base revision.\n")
        scope = "Git index" if args.staged else "HEAD"
    else:
        if not args.project:
            parser.error("provide a project, --staged, or --base")
        try:
            project = project_directory(args.project)
            mode = "full" if "full" in (args.mode, workflow_profile()) else "lite"
        except (ValueError, OSError, RuntimeError) as error:
            parser.error(str(error))
        if (mode == "full" or args.require_handoff) and not project.is_dir():
            parser.error("project directory does not exist")
        count, errors = verify_project(project, full=(mode == "full"), require_handoff=args.require_handoff)
        scope = f"{args.project} ({mode})"
        if not count and not errors:
            print(f"No records to verify for {scope}.")
            return 0

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Records verified for {scope} ({count} files checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
