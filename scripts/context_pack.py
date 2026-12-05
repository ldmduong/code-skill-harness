#!/usr/bin/env python3
"""Print a compact, read-only project context block."""

import argparse
from itertools import combinations, islice
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from init_project import HARNESS_ROOT, INSTALL_DIR, PROFILES, project_directory, workflow_profile
from prune_memory import read_record
from review_gate import TRACKING_FILES
from verify_records import (
    ROLLING_HANDOFF, STATES, contains_secret, field, git, is_record_template, markdown_lines, meaningful,
    memory_notes, sections, structured_handoff,
)


DEFAULT_BUDGET = 600
LITE_BUDGET = 350
AUTO_MEMORY_BUDGET = 800
MAX_BUDGET = 1000
INLINE_LINE_LIMIT = 120
LITE_INLINE_LINE_LIMIT = 60
PAUSED_STATES = {"blocked", "in_review", "changes_requested"}
MEMORY_HEADING = re.compile(r"(Decision|Discovery|Pitfall)\s*\|\s*(.+)", re.I)
HOT_FILE = re.compile(r"\s*[-*]\s+`([^`]+)`(?:\s+L([1-9]\d*)-L([1-9]\d*))?\s*")
COMMON_WORDS = set("a an and as at by for from in into is of on or the to with task fix add update".split())
MEMORY_PATH_PARTS = {"src", "lib", "test", "tests"}
GENERIC_MEMORY_NAMES = MEMORY_PATH_PARTS | {"__init__", "__main__", "app", "base", "config", "conftest",
                                           "helpers", "index", "main", "settings", "setup", "utils"}
MEMORY_ANCHOR = re.compile(r"[\w.-]+(?:/[\w.-]+)*")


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


def memory_anchors(
    tokens: list[str], roots: set[str], ignored_names: set[str],
) -> tuple[set[tuple[str, str]], set[str]]:
    modules = set()
    names = set()
    for token in tokens:
        parts = token.casefold().strip("./-").split("/")
        if len(parts) > 1 and parts[0] in roots:
            parts = parts[1:]
        modules.update((left, right) for left, right in zip(parts, parts[1:])
                       if left and right and left not in MEMORY_PATH_PARTS and right not in MEMORY_PATH_PARTS)
        name = parts[-1]
        stem, dot, suffix = name.partition(".")
        if not stem or name in ignored_names or stem in GENERIC_MEMORY_NAMES:
            continue
        filename = dot and suffix and suffix[0].isalpha()
        symbol = ("_" in name and not name.startswith("__")) or re.search(r"[a-z][A-Z]", token.rsplit("/", 1)[-1])
        if filename or symbol:
            names.add(name)
    return modules, names


def memory_matches(memory: dict[str, list[str]], query: str, *, project: str) -> list[str]:
    query_tokens = MEMORY_ANCHOR.findall(query.replace("\\", "/"))
    roots = {token.split("/", 1)[0].casefold() for token in query_tokens if token.count("/") >= 3}
    roots.update((project.casefold(), re.split(r"[-_]", project.casefold(), maxsplit=1)[0]))
    ignored = GENERIC_MEMORY_NAMES | COMMON_WORDS | roots | keywords(project) | {project.casefold()}
    query_modules, query_names = memory_anchors(query_tokens, roots, ignored)
    if not query_modules and not query_names:
        return []

    matches = []
    for heading in memory:
        entry = MEMORY_HEADING.fullmatch(heading)
        if (
            not entry or heading.casefold().endswith("[superseded]") or contains_secret(heading)
            or any(not (char.isprintable() or char == "\t") for char in heading)
        ):
            continue
        scope = [entry[2], field(memory[heading], "Applies when"), field(memory[heading], "Evidence")]
        tokens = MEMORY_ANCHOR.findall(" ".join(value for value in scope if not contains_secret(value)).replace("\\", "/"))
        modules, names = memory_anchors(tokens, roots, ignored)
        score = (len(query_modules & modules), len(query_names & names))
        if any(score):
            matches.append((score, heading))
    return [heading for _, heading in sorted(matches, key=lambda item: item[0], reverse=True)]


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
        if flag == "??" and is_record_template(path):
            continue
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


def first_note(lines: list[str]) -> str:
    for line in lines:
        note = re.sub(r"^\s*[-*+]\s+", "", line).strip()
        if (
            meaningful(note)
            and not contains_secret(note)
            and not re.match(r"^no (?:open )?(?:blockers?|questions?)\b", note, re.I)
        ):
            return note
    return ""


def matching_handoff(project: Path, task: str) -> list[str]:
    if not task:
        return []
    lines = markdown_lines((read_record(project / "handoff.md") or b"").decode("utf-8-sig"))
    if field(lines, "Current task").casefold() != task.casefold():
        return []
    state = field(lines, "State").lower()
    if state not in STATES - {"done", "todo"}:
        return []
    return lines


def handoff_context(project: Path, task: str) -> dict[str, str]:
    lines = matching_handoff(project, task)
    state = field(lines, "State").lower()
    headings = sections(lines)
    structured = structured_handoff(headings)
    if structured is None:
        completed = first_note(headings.get("Work completed", []))
        files = first_note(headings.get("Files", []))
        next_action = first_note(headings.get("Next action", []))
    else:
        completed = first_note([structured["status"]])
        files = first_note([structured["changed"]])
        next_action = first_note([structured["action"]])
        target = first_note([structured["target"]])
        if target and next_action:
            next_action = f"{target} | {next_action}"
    stop = first_note(headings.get("Blockers and open questions", []))
    if not next_action or state == "blocked":
        stop = stop or first_note([field(lines, "Stop reason")])
    return {label: note for label, note in (("Done", completed), ("Files", files), ("Next", next_action), ("Blocker", stop)) if note}


def inline_path(path: PurePosixPath) -> bool:
    name = path.name.lower()
    return bool(path.parts) and (
        not path.is_absolute()
        and not PureWindowsPath(str(path)).drive
        and ".." not in path.parts
        and INSTALL_DIR not in path.parts
        and ".git" not in path.parts
        and not name.startswith(".env")
        and name not in {"id_rsa", "id_ed25519"}
        and path.suffix.lower() not in {".pem", ".key", ".pfx", ".p12"}
        and not contains_secret(path.as_posix())
    )


def inline_code(
    workspace: Path | None, changes: list[tuple[str, str]] | None, hot: list[str],
    *, line_limit: int = INLINE_LINE_LIMIT,
) -> list[str]:
    if workspace is None or changes is None or (not changes and not hot):
        return []
    paths = [path for flag, path in changes if flag != "??"]
    if any("R" in flag or "C" in flag for flag, _ in changes) or any(
        not inline_path(PurePosixPath(path)) for path in paths
    ):
        return []

    lines = []
    line_count = 0
    try:
        if paths:
            root = git(workspace, "rev-parse", "--show-toplevel").decode("utf-8").rstrip("\r\n")
            patch = git(Path(root), "diff", "--no-ext-diff", "--no-textconv", "--no-color",
                        "--no-prefix", "--unified=0", "HEAD", "--", *paths).decode("utf-8")
            if patch:
                diff_lines = patch.splitlines()
                line_count = len(diff_lines)
                if line_count >= line_limit:
                    return []
                lines = ["Diff:", *[line for line in diff_lines if not line.startswith(("diff --git ", "index "))]]

        workspace = workspace.resolve()
        for entry in hot:
            match = HOT_FILE.fullmatch(entry)
            if not match:
                continue
            path = PurePosixPath(match[1].replace("\\", "/"))
            if not inline_path(path):
                return []
            source = workspace / path
            if source.resolve() != source or not source.is_file():
                continue
            if not git(workspace, "ls-files", "-z", "--", str(path)):
                continue
            start, end = (int(match[2]), int(match[3])) if match[2] else (1, line_limit)
            if end < start or end - start >= line_limit:
                return []
            with source.open(encoding="utf-8") as handle:
                snippet = [line.rstrip("\n") for line in islice(handle, start - 1, end)]
            line_count += len(snippet)
            if line_count >= line_limit:
                return []
            if snippet:
                lines.extend([f"Hot {path}:{start}-{start + len(snippet) - 1}", *snippet])
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError):
        return []

    if any(
        any(not (char.isprintable() or char == "\t") for char in line)
        or contains_secret(line.removeprefix("+").removeprefix("-"))
        for line in lines
    ):
        return []
    return lines


def fit_code(lines: list[str], size: int) -> list[str]:
    if not lines:
        return []
    if len("\n".join(lines).encode("utf-8")) + 1 <= size:
        return lines
    excerpt = [f"{lines[0].rstrip(':')} excerpt:"]
    omitted = "[more code omitted]"
    size -= len(excerpt[0].encode("utf-8")) + len(omitted) + 2
    for line in lines[1:]:
        size -= len(line.encode("utf-8")) + 1
        if size < 0:
            break
        excerpt.append(line)
    if len(excerpt) >= 2 and (lines[0] != "Diff:" or any(
        line.startswith(("+", "-")) and not line.startswith(("+++ ", "--- ")) for line in excerpt[1:]
    )):
        return [*excerpt, omitted]
    return []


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


def inline_memory(matches: list[str], memory: dict[str, list[str]], size: int) -> str:
    if not 1 <= len(matches) <= 2:
        return ""
    bodies = {}
    for heading in matches:
        body = memory[heading]
        if not any(line.strip() for line in body) or any(
            contains_secret(line) or any(not (char.isprintable() or char == "\t") for char in line)
            for line in body
        ):
            continue
        bodies[heading] = f"## {heading}\n" + "\n".join(body).strip("\n")
    for count in range(len(bodies), 0, -1):
        for included in combinations(bodies, count):
            candidate = "Memory entries:\n" + "\n\n".join(
                bodies[heading] if heading in included else f"See memory.md: {heading}" for heading in matches
            )
            if len(candidate.encode("utf-8")) <= size:
                return candidate
    return ""


def handoff_sections(handoff: bytes) -> tuple[list[str], dict[str, list[str]]]:
    lines = markdown_lines(handoff.decode("utf-8-sig"))
    metadata_end = next((i for i, line in enumerate(lines) if re.match(r"^\s*##\s", line)), len(lines))
    return lines[:metadata_end], sections(lines)


def target_workspace(project: Path, metadata: list[str], workspace: Path | None) -> Path | None:
    if workspace is not None:
        return workspace
    recorded = field(metadata, "Target workspace")
    if meaningful(recorded):
        return project / Path(recorded).expanduser()
    if HARNESS_ROOT.name == INSTALL_DIR:
        return HARNESS_ROOT.parent
    return None


def context_pack(
    project: Path, workspace: Path | None, terms: list[str], max_tokens: int | None = None,
    *, guide: bool = False, profile: str | None = None, handoff_task: str | None = None,
) -> str:
    lite = workflow_profile(profile) == "lite"
    if lite:
        max_tokens = min(max_tokens or LITE_BUDGET, LITE_BUDGET)
    saved_memory = (read_record(project / "memory.md") or b"").decode("utf-8-sig")
    rolling = read_record(project / "handoff.md") or b""
    metadata, headings = handoff_sections(rolling)
    is_rolling = bool(metadata) and metadata[0].casefold() == ROLLING_HANDOFF.casefold()
    task_id = field(metadata, "Current task")
    if handoff_task is not None and task_id != handoff_task:
        metadata, headings, task_id, is_rolling = [], {}, "", False
    task, state = active_task(task_id, headings.get("Task status", []))
    if is_rolling:
        state = field(metadata, "State")
        if state == "done":
            task, state = "", ""
    search = keywords(" ".join(terms)) if terms else keywords(task) - COMMON_WORDS
    if contains_secret(task):
        task, task_id = "redacted", ""
        if not terms:
            search.clear()

    workspace = target_workspace(project, metadata, workspace)
    changes = status(workspace)
    pending = state in PAUSED_STATES
    budget = min(MAX_BUDGET, max_tokens if max_tokens is not None else DEFAULT_BUDGET)
    expanded = budget > LITE_BUDGET and (
        max_tokens is not None or pending or len(changes or ()) >= TRACKING_FILES
    )
    if not expanded:
        budget = min(budget, LITE_BUDGET)
    guidance = "Read records only for missing details.\n"
    if guide and budget > len(guidance) + 60:
        budget -= len(guidance)
    else:
        guidance = ""

    handoff = handoff_context(project, task_id if task else "") if expanded or lite or is_rolling else {}
    memory_query = " ".join(terms) if terms else f"{task} {handoff.get('Files', '')}"
    memory = sections(markdown_lines(memory_notes(saved_memory)))
    matches = memory_matches(memory, memory_query, project=project.name)
    task_line = f"Task: {task or 'none open'}" + (f" [{state}]" if state else "")
    if changes is None:
        status_line = "Git status: " + ("unavailable" if workspace else "target workspace unknown")
    elif not changes:
        status_line = "Git status: clean"
    else:
        entries = [f"{flag} {path if not contains_secret(path) else '[redacted]'}" for flag, path in changes]
        status_line = f"Git status: {len(entries)} changed - " + "; ".join(entries)
    lines = [limit(task_line, budget // 5), limit(status_line, budget // 5)]
    divisors = {"Done": 5, "Files": 6, "Next": 3, "Blocker": 7}
    for label, note in handoff.items():
        lines.append(limit(f"{label}: {note}", budget // divisors[label]))

    reserve = 55 if matches else 30
    available = budget - sum(len(line.encode("utf-8")) + 1 for line in lines)
    if guidance and workspace is not None:
        entry = f"Workspace: {workspace.resolve()}"
        if entry.isprintable() and not contains_secret(entry) and len(entry.encode("utf-8")) + 1 <= available - reserve:
            lines.append(entry)
            available -= len(entry.encode("utf-8")) + 1
    command = field(metadata, "Test command") if task and task_id else ""
    if (
        meaningful(command)
        and not contains_secret(command)
        and all(char.isprintable() or char == "\t" for char in command)
    ):
        entry = f"Test command: {command}"
        if len(entry.encode("utf-8")) + 1 > available - reserve:
            entry = "Test command: see handoff.md"
        size = len(entry.encode("utf-8")) + 1
        if size <= available - reserve:
            lines.insert(3 if "Done" in handoff else 2, entry)
            available -= size

    hot = headings.get("Hot files", []) if task_id and task else []
    line_limit = LITE_INLINE_LINE_LIMIT if lite else INLINE_LINE_LIMIT
    code = inline_code(workspace, changes, hot, line_limit=line_limit) if expanded or lite else []
    code_size = sum(len(line.encode("utf-8")) + 1 for line in code)
    # Keep complete code when it fits. A partial excerpt can yield room to a complete memory entry.
    inline_space = available - 1 - (code_size if code_size <= available - reserve else 0)
    auto_room = AUTO_MEMORY_BUDGET - budget - len(guidance) if max_tokens is None else 0
    memory_summary = inline_memory(matches, memory, inline_space + auto_room)
    if not memory_summary and changes and 1 <= len(matches) <= 2:
        short_status = f"Git status: {len(changes)} changed"
        saved = len(lines[1].encode("utf-8")) - len(short_status)
        if saved > 0:
            memory_summary = inline_memory(matches, memory, inline_space + auto_room + saved)
            if memory_summary:
                lines[1] = short_status
                available += saved
                inline_space += saved
    if memory_summary:
        reserve = len(memory_summary.encode("utf-8")) + 1
        if reserve > inline_space + 1:
            budget += auto_room
            available += auto_room

    if expanded or lite:
        snippet = fit_code(code, available - reserve)
        if snippet:
            lines.extend(snippet)
        elif expanded:
            files = [match[1] for entry in hot if (match := HOT_FILE.fullmatch(entry)) and
                     inline_path(PurePosixPath(match[1].replace("\\", "/")))]
            files.extend(path for path in module_files(workspace, changes or [], search) if path not in files)
            if files and available > reserve + 1:
                lines.append(limit("Module files: " + "; ".join(files), min(budget // 6, available - reserve - 1)))
    if guidance and task:
        criteria = "; ".join(
            line.strip() for line in headings.get("Acceptance criteria", [])
            if meaningful(line) and not contains_secret(line)
        )
        if criteria:
            space = budget - reserve - sum(len(line.encode("utf-8")) + 1 for line in lines)
            entry = f"Criteria: {criteria}"
            if len(entry.encode("utf-8")) + 1 > space:
                entry = "Criteria: see handoff.md"
            if len(entry.encode("utf-8")) + 1 <= space:
                lines.append(limit(entry, space - 1))
    # A UTF-8 byte ceiling is conservative on byte-level tokenizers.
    remaining = budget - 1 - sum(len(line.encode("utf-8")) + 1 for line in lines)
    lines.append(memory_summary or memory_outline(matches, remaining, 5 if expanded else 2))
    summary = limit("\n".join(lines), budget - 1) if remaining < 1 else "\n".join(lines)
    if guide and max_tokens is None:
        notes = [
            f"## {heading}\n" + "\n".join(memory[heading]).strip()
            for heading in matches
            if any(line.strip() for line in memory[heading])
            and not any(contains_secret(line) or any(not (c.isprintable() or c == "\t") for c in line)
                        for line in memory[heading])
        ]
        if notes:
            candidate = summary.removesuffix("\n" + lines[-1]) + "\n\nMemory entries:\n" + "\n\n".join(notes)
            if len(notes) == len(matches):
                candidate += "\nAll matching memory is above. Open memory.md only to record a new lesson."
            else:
                candidate += "\nSome matching entries were withheld by the content filter."
            if len((guidance + candidate).encode("utf-8")) < MAX_BUDGET:
                summary = candidate
        handoff_lines = matching_handoff(project, task_id if task else "")
        if handoff_lines and not any(contains_secret(line) for line in handoff_lines):
            candidate = summary + "\n\nMatching handoff:\n" + "\n".join(handoff_lines).strip()
            if len((guidance + candidate).encode("utf-8")) < MAX_BUDGET:
                summary = candidate
    return guidance + summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="Project slug, for example my-app")
    parser.add_argument("--profile", type=workflow_profile, choices=PROFILES)
    parser.add_argument("--workspace", type=Path, help="Override the target workspace")
    parser.add_argument("--keyword", action="append", default=[], help="Override memory search terms (repeatable)")
    parser.add_argument(
        "--max-tokens", type=int,
        help="Output budget (automatic mode: 350 or 600, up to 800 for matching memory, hard cap: 1000)",
    )
    args = parser.parse_args()
    if args.max_tokens is not None and args.max_tokens < 1:
        parser.error("--max-tokens must be positive")
    try:
        project = project_directory(args.project)
        if not project.is_dir():
            raise ValueError("project directory does not exist")
        summary = context_pack(project, args.workspace, args.keyword, args.max_tokens, profile=args.profile)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"Could not read context: {error}\n")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(summary)


if __name__ == "__main__":
    main()
