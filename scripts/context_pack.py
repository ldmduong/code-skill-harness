#!/usr/bin/env python3
"""Print a compact, read-only project context block."""

import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from init_project import HARNESS_ROOT, project_directory
from install import INSTALL_DIR
from prune_memory import read_record
from review_gate import MAX_FAST_TRACK_FILES
from verify_records import STATES, contains_secret, field, git, markdown_lines, meaningful, sections


DEFAULT_BUDGET = 600
FAST_TRACK_BUDGET = 350
MAX_BUDGET = 1000
PAUSED_STATES = {"blocked", "in_review", "changes_requested"}
MEMORY_HEADING = re.compile(r"(Decision|Discovery|Pitfall)\s*\|\s*(.+)", re.I)
COMMON_WORDS = set("a an and as at by for from in into is of on or the to with task fix add update".split())


def keywords(text: str) -> set[str]:
    return set(re.findall(r"[^\W_]+", text.casefold()))


def active_task(task: str, rows: list[str]) -> tuple[str, str]:
    if not meaningful(task):
        return "", ""
    for row in rows:
        cells = re.split(r"(?<!\\)\|", row.strip().strip("|"))
        cells = [cell.strip(" `*").replace(r"\|", "|") for cell in cells]
        if len(cells) < 3 or cells[0].casefold() != task.casefold():
            continue
        title, state = cells[1], cells[2].lower()
        if state == "done":
            return "", ""
        title = title if meaningful(title) and title != task else ""
        description = " - ".join(part for part in (task, title) if part)
        return description, state if state in STATES else ""
    return task, ""


def memory_matches(lines: list[str], terms: set[str]) -> list[str]:
    matches = []
    for heading in sections(lines):
        entry = MEMORY_HEADING.fullmatch(heading)
        if not entry or heading.casefold().endswith("[superseded]") or contains_secret(heading):
            continue
        overlap = len(terms & keywords(entry[2]))
        if overlap:
            matches.append((overlap, heading))
    return [heading for _, heading in sorted(matches, key=lambda item: -item[0])]


def status(workspace: Path | None) -> list[tuple[str, str]] | None:
    if workspace is None:
        return None
    try:
        output = git(workspace, "--no-optional-locks", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", ".")
    except (OSError, subprocess.CalledProcessError):
        return None
    paths = iter(output.decode("utf-8", errors="replace").split("\0")[:-1])
    changes = []
    for entry in paths:
        flag, path = entry[:2], entry[3:]
        if "R" in flag or "C" in flag:
            next(paths, None)
        if INSTALL_DIR not in PurePosixPath(path).parts:
            changes.append((flag.replace(" ", "."), path))
    return changes


def module_files(workspace: Path | None, changes: list[tuple[str, str]], terms: set[str]) -> list[str]:
    if workspace is None or (not changes and not terms):
        return []
    modules = set()
    for _, path in changes:
        if not contains_secret(path):
            parent = PurePosixPath(path).parent
            modules.add(path if parent == PurePosixPath(".") else parent.as_posix())
    if changes and not modules:
        return []
    try:
        if modules:
            root = git(workspace, "rev-parse", "--show-toplevel").decode("utf-8").rstrip("\r\n")
            output = git(Path(root), "ls-files", "--full-name", "-z", "--", *sorted(modules))
        else:
            output = git(workspace, "ls-files", "--full-name", "-z", "--", ".")
    except (OSError, UnicodeError, subprocess.CalledProcessError):
        return []
    paths = dict.fromkeys(output.decode("utf-8", errors="replace").split("\0")[:-1])
    changed = {path for _, path in changes}
    scores = {
        path: len(keywords(path) & terms) for path in paths
        if INSTALL_DIR not in PurePosixPath(path).parts and not contains_secret(path)
    }
    return sorted(
        (path for path, score in scores.items() if changes or score),
        key=lambda path: (path not in changed, -scores[path], path),
    )


def blocker(project: Path, task: str) -> str:
    if not task:
        return ""
    lines = markdown_lines((read_record(project / "handoff.md") or b"").decode("utf-8-sig"))
    if field(lines, "Current task").casefold() != task.casefold():
        return ""
    state = field(lines, "State").lower()
    if state not in STATES - {"done", "todo"}:
        return ""
    notes = sections(lines).get("Blockers and open questions", [])
    for line in (*notes, field(lines, "Stop reason")):
        note = line.strip(" -*")
        if (
            meaningful(note)
            and not contains_secret(note)
            and not re.match(r"^no (?:open )?(?:blockers?|questions?)\b", note, re.I)
        ):
            return note
    return ""


def limit(text: str, size: int) -> str:
    safe = " ".join("".join(char if char.isprintable() else " " for char in text).split())
    data = safe.encode("utf-8")
    if len(data) <= size:
        return safe
    if size < 4:
        return data[:max(0, size)].decode("utf-8", errors="ignore")
    return data[:size - 3].decode("utf-8", errors="ignore").rstrip() + "..."


def memory_outline(matches: list[str], size: int, maximum: int) -> str:
    if not matches:
        return limit("Memory: no matching headings", size)
    for count in range(min(maximum, len(matches)), 0, -1):
        remaining = len(matches) - count
        suffix = f"; +{remaining} in memory.md" if remaining else ""
        outline = "Memory: " + "; ".join(matches[:count])
        if len((outline + suffix).encode("utf-8")) <= size:
            return limit(outline, size - len(suffix)) + suffix
    suffix = f"; +{len(matches) - 1} in memory.md" if len(matches) > 1 else ""
    if size < len(suffix) + len("Memory: …".encode("utf-8")):
        return limit(f"Memory: see {len(matches)} in memory.md", size)
    return limit("Memory: " + matches[0], size - len(suffix)) + suffix


def context_pack(
    project: Path, workspace: Path | None, terms: list[str], max_tokens: int | None = None,
) -> str:
    checkpoint = markdown_lines((read_record(project / "checkpoint.md") or b"").decode("utf-8-sig"))
    metadata_end = next((i for i, line in enumerate(checkpoint) if re.match(r"^\s*##\s", line)), len(checkpoint))
    metadata = checkpoint[:metadata_end]
    task_id = field(metadata, "Current task")
    task, state = active_task(task_id, sections(checkpoint).get("Task status", []))
    search = keywords(" ".join(terms)) if terms else keywords(task) - COMMON_WORDS
    if contains_secret(task):
        task, task_id = "redacted", ""
        if not terms:
            search.clear()

    if workspace is None:
        recorded = field(metadata, "Target workspace")
        if meaningful(recorded):
            workspace = project / Path(recorded).expanduser()
        elif HARNESS_ROOT.name == INSTALL_DIR:
            workspace = HARNESS_ROOT.parent

    changes = status(workspace)
    pending = state in PAUSED_STATES
    budget = min(MAX_BUDGET, max_tokens if max_tokens is not None else DEFAULT_BUDGET)
    expanded = budget > FAST_TRACK_BUDGET and (
        max_tokens is not None or pending or len(changes or ()) > MAX_FAST_TRACK_FILES
    )
    if not expanded:
        budget = min(budget, FAST_TRACK_BUDGET)

    memory = markdown_lines((read_record(project / "memory.md") or b"").decode("utf-8-sig"))
    matches = memory_matches(memory, search)
    task_line = f"Task: {task or 'none open'}" + (f" [{state}]" if state else "")
    if changes is None:
        status_line = "Git status: " + ("unavailable" if workspace else "target workspace unknown")
    elif not changes:
        status_line = "Git status: clean"
    else:
        entries = [f"{flag} {path if not contains_secret(path) else '[redacted]'}" for flag, path in changes]
        status_line = f"Git status: {len(entries)} changed - " + "; ".join(entries)
    lines = [limit(task_line, budget // 5), limit(status_line, budget // 5)]
    if expanded:
        if stop := blocker(project, task_id if task else ""):
            lines.append(limit("Blocker: " + stop, budget // 7))
        if files := module_files(workspace, changes or [], search):
            lines.append(limit("Module files: " + "; ".join(files), budget // 6))
    # A UTF-8 byte ceiling is conservative on byte-level tokenizers.
    remaining = budget - 1 - sum(len(line.encode("utf-8")) + 1 for line in lines)
    lines.append(memory_outline(matches, remaining, 5 if expanded else 2))
    return limit("\n".join(lines), budget - 1) if remaining < 1 else "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="Project slug, for example my-app")
    parser.add_argument("--workspace", type=Path, help="Override the target workspace")
    parser.add_argument("--keyword", action="append", default=[], help="Override memory search terms (repeatable)")
    parser.add_argument(
        "--max-tokens", type=int,
        help="Output budget (default: 600 in automatic mode, hard cap: 1000)",
    )
    args = parser.parse_args()
    if args.max_tokens is not None and args.max_tokens < 1:
        parser.error("--max-tokens must be positive")
    try:
        project = project_directory(args.project)
        if not project.is_dir():
            raise ValueError("project directory does not exist")
        summary = context_pack(project, args.workspace, args.keyword, args.max_tokens)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"Could not read context: {error}\n")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(summary)


if __name__ == "__main__":
    main()
