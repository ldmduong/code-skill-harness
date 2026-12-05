#!/usr/bin/env python3
"""Check project records at session close, before commit, or in CI."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

# Keep verification read-only even when importing the shared path validator.
sys.dont_write_bytecode = True
from init_project import HARNESS_ROOT, INSTALL_DIR, PROFILES, RECORDS, TEMPLATES_DIR, project_directory, workflow_profile


STATES = {"todo", "in_progress", "in_review", "changes_requested", "blocked", "done"}
MEMORY_FILES = ("memory.md", "memory-archive.md")
RECORD_FILES = ("handoff.md", "code-review.md", *MEMORY_FILES)
TEMPLATE_PATH = PurePosixPath(TEMPLATES_DIR.relative_to(HARNESS_ROOT).as_posix())
TEMPLATE_DIRS = (TEMPLATE_PATH, PurePosixPath(INSTALL_DIR) / TEMPLATE_PATH)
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
HANDOFF_GOAL = "1. Goal & invariants"
HANDOFF_FACTS = "2. Verified state (facts only)"
HANDOFF_DEAD_ENDS = "3. Dead ends (do not retry)"
HANDOFF_HYPOTHESIS = "4. Unverified hypothesis"
HANDOFF_NEXT = "5. Next atomic step"
LITE_HANDOFF_MAX_CHARS = 1_400
FULL_HANDOFF_MAX_CHARS = 2_000


def handoff_size_error(text: str, *, full: bool = False) -> str:
    size = len(text.replace("\r\n", "\n"))
    maximum = FULL_HANDOFF_MAX_CHARS if full else LITE_HANDOFF_MAX_CHARS
    if size <= maximum:
        return ""
    return (
        f"handoff.md: {size} characters with a maximum of {maximum}. Cut at least {size - maximum} characters. "
        "Shorten supporting detail first. Keep the goal, essential paths, and the exact next action."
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


def structured_handoff(headings: dict[str, list[str]]) -> dict | None:
    if not headings.keys() & {HANDOFF_GOAL, HANDOFF_FACTS, HANDOFF_DEAD_ENDS, HANDOFF_HYPOTHESIS, HANDOFF_NEXT}:
        return None
    goal = headings.get(HANDOFF_GOAL, [])
    facts = headings.get(HANDOFF_FACTS, [])
    next_step = headings.get(HANDOFF_NEXT, [])
    return {
        "goal": field(goal, "Task"),
        "constraints": field(goal, "Constraints"),
        "changed": field(facts, "Changed"),
        "status": field(facts, "Status"),
        "progress": field(facts, "Progress"),
        "dead_ends": [line for line in headings.get(HANDOFF_DEAD_ENDS, []) if line.strip()],
        "hypothesis": field(headings.get(HANDOFF_HYPOTHESIS, []), "Hypothesis"),
        "target": field(next_step, "Target"),
        "action": field(next_step, "Action"),
    }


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


def validate_records(texts: dict[str, str], *, require_handoff: bool = False, full: bool = False) -> list[str]:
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
            legacy_template = [ROLLING_HANDOFF, "- Current task:", "- State:", "", "## Work completed", "",
                               "## Files", "", "## Next action"]
            if text.rstrip().splitlines() in (template.rstrip().splitlines(), legacy_template):
                continue
        lines = markdown_lines(text)
        records[name] = lines
        if not lines or not re.match(r"^#\s+\S", next((line for line in lines if line.strip()), "")):
            errors.append(f"{name}: missing top-level heading")

    if "handoff.md" in records:
        lines = records["handoff.md"]
        handoff_task = field(lines, "Current task")
        state = field(lines, "State").lower()
        handoff_headings = sections(lines)
        structured = structured_handoff(handoff_headings)
        if structured is not None and (not lines or lines[0].casefold() != ROLLING_HANDOFF.casefold()):
            errors.append("handoff.md: structured handoff needs the Rolling Handoff heading")
        if structured is not None or (lines and lines[0].casefold() == ROLLING_HANDOFF.casefold()):
            size_error = handoff_size_error(texts["handoff.md"], full=full)
            if size_error:
                errors.append(size_error)
            if structured is None:
                for heading in ("Work completed", "Files", "Next action"):
                    if not any(map(meaningful, handoff_headings.get(heading, []))):
                        errors.append(f"handoff.md: add {heading}")
        if structured is not None:
            for key in ("goal", "changed", "status", "action"):
                if not meaningful(structured[key]):
                    errors.append(f"handoff.md: add a concrete {key}")
            if state != "done" and not meaningful(structured["target"]):
                errors.append("handoff.md: add a target for the next step")
            for line in structured["dead_ends"]:
                if not re.match(r"^\s*-\s+\[[xX]\]\s+\S", line):
                    errors.append("handoff.md: record dead ends as checked items with a concrete failure")
        if not meaningful(handoff_task):
            errors.append("handoff.md: missing Current task")
        if state not in STATES:
            errors.append("handoff.md: missing or invalid State")
        elif require_handoff and state == "done":
            errors.append("handoff.md: expected an unfinished State for a paused task")
        if structured is None and state != "done" and not any(map(meaningful, handoff_headings.get("Next action", []))):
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


def review_rounds(review: str, task: str) -> list[tuple[int, list[str]]]:
    rounds = "\n".join(sections(markdown_lines(review)).get("Review rounds", []))
    entries = re.split(r"^\s*###\s+(.+)$", rounds, flags=re.M)
    task_heading = re.compile(rf"Review {re.escape(task)}\s+·\s+Round ([1-9]\d*)\s+·\s+\S.*")
    return [(int(match[1]), body.splitlines()) for title, body in zip(entries[1::2], entries[2::2])
            if (match := task_heading.fullmatch(title.strip()))]


def review_closeout_error(review: str, task: str) -> str:
    if not review.strip():
        return "code-review.md: Full closeout requires a review record; save an approved review or pause the task"
    matching = review_rounds(review, task)
    if not matching or field(matching[-1][1], "Verdict") != "APPROVED":
        return "code-review.md: the latest review round for the current task must be APPROVED"
    latest = matching[-1][1]
    if field(latest, "Review mode") != "independent":
        return "code-review.md: Full closeout requires an independent review"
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
    return len(texts), errors + validate_records(texts, require_handoff=require_handoff, full=full)


def git(directory: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "--literal-pathspecs", "-C", str(directory), *args],
        capture_output=True, check=True,
    ).stdout


def candidate_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or "\\" in relative:
        raise ValueError("Use forward slashes for workspace-relative candidate paths")
    path = Path(relative)
    if path.is_absolute() or path.drive or ".." in path.parts or ".git" in path.parts or not path.parts:
        raise ValueError("Candidate paths must be workspace-relative and outside .git")
    target = root / path
    if target.parent.resolve() != target.parent:
        raise ValueError(f"Candidate path has a redirected parent: {relative}")
    return target


def verify_file_state(path: Path, expected: dict, *, saved: bool = False) -> None:
    if not isinstance(expected, dict):
        raise ValueError("Invalid snapshot file state")
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        mode = 0
    if not mode:
        actual = {"kind": "absent"}
    elif stat.S_ISLNK(mode):
        actual = {"kind": "symlink", "target": os.readlink(path)}
    elif stat.S_ISREG(mode):
        actual = {"kind": "file", "sha256": sha256(path.read_bytes()).hexdigest()}
    else:
        raise ValueError(f"Unsupported file type in snapshot: {path}")
    if any(expected.get(key) != value for key, value in actual.items()):
        raise ValueError(f"Snapshot state changed: {path}")
    if not saved and "mode" in expected and actual["kind"] != "absent":
        expected_mode = expected["mode"]
        if isinstance(expected_mode, str):
            expected_mode = int(expected_mode, 8)
        if type(expected_mode) is not int or expected_mode != stat.S_IMODE(mode):
            raise ValueError(f"Snapshot mode changed: {path}")


def is_record_template(path: str) -> bool:
    relative = PurePosixPath(path)
    return relative.parent in TEMPLATE_DIRS and relative.suffix == ".md" and relative.stem in RECORDS


def verify_candidate(workspace: Path, *, commit_range: str | None = None,
                     manifest: Path | None = None, snapshot_id: str | None = None) -> dict:
    if commit_range is not None:
        if not re.fullmatch(r"(?:[0-9a-f]{40}\.\.[0-9a-f]{40}|[0-9a-f]{64}\.\.[0-9a-f]{64})", commit_range):
            raise ValueError("Candidate requires a full base..head commit range")
        base, head = commit_range.split("..")
        for revision in (base, head):
            if git(workspace, "rev-parse", "--verify", f"{revision}^{{commit}}").decode().strip() != revision:
                raise ValueError("Candidate range endpoints must be commits")
        index_entries = git(workspace, "ls-files", "-v", "-z").split(b"\0")
        if any(entry.startswith(b"S ") or entry[:1].islower() for entry in index_entries):
            raise ValueError("Use a complete checkout without skip-worktree or assume-unchanged entries")
        if git(workspace, "rev-parse", "HEAD").decode().strip() != head:
            raise ValueError("Use a clean checkout at the candidate commit for its preflight")
        changes = git(
            workspace, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignore-submodules=none",
        ).split(b"\0")[:-1]
        if any(not change.startswith(b"?? ") or not is_record_template(os.fsdecode(change[3:]))
               for change in changes):
            raise ValueError("Use a clean checkout at the candidate commit for its preflight")
        git(workspace, "diff", "--check", commit_range, "--")
        paths = git(workspace, "diff", "--name-only", "--no-renames", "-z", commit_range, "--").split(b"\0")[:-1]
        if not paths:
            raise ValueError("Candidate range contains no changed files")
        return {"candidate": commit_range, "file_count": len(paths)}

    if manifest is None or snapshot_id is None:
        raise ValueError("Provide a snapshot manifest and its SHA-256 ID")
    raw = manifest.read_bytes()
    if snapshot_id != f"sha256:{sha256(raw).hexdigest()}":
        raise ValueError("Snapshot ID does not match the manifest")
    data = json.loads(raw)
    recorded_workspace = data.get("workspace") if isinstance(data, dict) else None
    if (not isinstance(recorded_workspace, str) or not Path(recorded_workspace).is_absolute()
            or Path(recorded_workspace).resolve() != workspace):
        raise ValueError("Snapshot manifest workspace does not match the target")
    if not isinstance(data.get("files"), list) or not data["files"]:
        raise ValueError("Snapshot manifest requires candidate files")
    seen = set()
    for entry in data["files"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("Invalid snapshot file entry")
        target = candidate_path(workspace, entry["path"])
        if target in seen:
            raise ValueError(f"Duplicate snapshot path: {entry['path']}")
        seen.add(target)
        before, after = entry.get("before"), entry.get("after")
        verify_file_state(target, after)
        for state in (before, after):
            if not isinstance(state, dict) or state.get("kind") not in ("file", "symlink", "absent"):
                raise ValueError("Invalid snapshot file state")
            if state["kind"] == "absent" and (state is after or not ("saved_file" in state or "revision" in state)):
                continue
            if "saved_file" in state:
                artifact = candidate_path(workspace, state["saved_file"])
                if not artifact.exists() and not artifact.is_symlink():
                    artifact = candidate_path(manifest.resolve().parent, state["saved_file"])
                verify_file_state(artifact, state, saved=True)
            elif state is before:
                revision = state.get("revision", "")
                if not isinstance(revision, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", revision):
                    raise ValueError(f"Snapshot baseline missing for {entry['path']}")
                listing = git(workspace, "ls-tree", "-z", revision, "--", entry["path"])
                if state["kind"] == "absent":
                    if listing:
                        raise ValueError(f"Snapshot baseline path exists in the supplied revision: {entry['path']}")
                    continue
                mode = listing.partition(b" ")[0]
                expected_modes = (b"100644", b"100755") if state["kind"] == "file" else (b"120000",)
                if mode not in expected_modes:
                    raise ValueError(f"Snapshot baseline file kind changed: {entry['path']}")
                if state["kind"] == "file" and "mode" in state:
                    recorded = state["mode"]
                    if isinstance(recorded, str):
                        recorded = int(recorded, 8)
                    if type(recorded) is not int or bool(recorded & 0o111) != (mode == b"100755"):
                        raise ValueError(f"Snapshot baseline executable bit changed: {entry['path']}")
                contents = git(workspace, "cat-file", "blob", f"{revision}:{entry['path']}")
                actual = {"file": sha256(contents).hexdigest(), "symlink": os.fsdecode(contents)}[state["kind"]]
                if actual != state.get("sha256" if state["kind"] == "file" else "target"):
                    raise ValueError(f"Snapshot baseline changed: {entry['path']}")
        if all(before.get(key) == after.get(key) for key in ("kind", "sha256", "target", "mode")):
            raise ValueError(f"Snapshot path has no change: {entry['path']}")
    return {"candidate": snapshot_id, "file_count": len(seen)}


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
    full = bool(projects) and workflow_profile() == "full"
    for project, texts in projects.items():
        prefix = str(project)
        if not prefix.isascii() or not prefix.isprintable():
            prefix = ascii(prefix)
        for error in validate_records(texts, full=full):
            errors.append(f"{prefix}/{error}")
    return count, errors


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("project", nargs="?", help="Project slug for session verification")
    parser.add_argument("--mode", type=workflow_profile, choices=PROFILES)
    parser.add_argument("--require-handoff", action="store_true", help="The session ended with unfinished work")
    git_mode = parser.add_mutually_exclusive_group()
    git_mode.add_argument("--staged", action="store_true", help="Verify changed records in the Git index")
    git_mode.add_argument("--base", help="Verify records changed from this Git revision to HEAD")


def run(args: argparse.Namespace, parser: argparse.ArgumentParser, *, root: Path = HARNESS_ROOT) -> int:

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
            project = project_directory(args.project, root=root)
            mode = "full" if "full" in (args.mode, workflow_profile(root=root)) else "lite"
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    return run(parser.parse_args(), parser)


if __name__ == "__main__":
    sys.exit(main())
