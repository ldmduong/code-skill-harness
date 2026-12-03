#!/usr/bin/env python3
"""Start a harness session or run its final tests and record checks."""

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
from context_pack import handoff_sections, context_pack, target_workspace
from init_project import PROFILES, project_directory, workflow_profile
from prune_memory import DEFAULT_MAX_LINES, prune, read_record, replace_record
from verify_records import (
    HANDOFF_LIMIT, ROLLING_HANDOFF, contains_secret, field, markdown_lines,
    meaningful, memory_notes, sections, verify_project,
)


def test_arguments(command: str) -> list[str]:
    if contains_secret(command):
        raise ValueError("Test command contains a possible sensitive value")
    lexer = shlex.shlex(command, posix=True, punctuation_chars="&|;<>")
    lexer.whitespace_split = True
    lexer.commenters = ""
    lexer.escape = ""
    arguments = list(lexer)
    if arguments[:1] == ["&"]:
        arguments = arguments[1:]
    if (
        not arguments
        or not arguments[0]
        or any(re.fullmatch(r"[&|;<>]+", argument) for argument in arguments)
    ):
        raise ValueError("Test command must be a single executable invocation")
    return arguments


def render_handoff(task: str, state: str, note: str, files: str, next_action: str) -> bytes:
    fields = (task, note, files, next_action)
    if any(not meaningful(value) or not value.isprintable() or contains_secret(value) or "<!--" in value for value in fields):
        raise ValueError("Handoff fields must be printable single lines without secrets or Markdown comments")
    record = (
        f"{ROLLING_HANDOFF}\n- Current task: {task.strip()}\n- State: {state}\n\n"
        f"## Work completed\n- {note.strip()}\n\n## Files\n- {files.strip()}\n\n"
        f"## Next action\n- {next_action.strip()}\n"
    ).encode("utf-8")
    if len(record) >= HANDOFF_LIMIT:
        raise ValueError(f"Shorten the handoff to under {HANDOFF_LIMIT} UTF-8 bytes ({len(record)} bytes)")
    return record


def run_test(command: str, workspace: Path | None) -> int:
    if workspace is None or not workspace.is_dir():
        raise ValueError("Set Target workspace in handoff.md or pass --workspace")
    arguments = test_arguments(command)
    executable = Path(arguments[0])
    if arguments[0].lower() in {"python", "python3", "python.exe", "python3.exe"}:
        arguments[0] = sys.executable
    elif executable.name == arguments[0]:
        arguments[0] = shutil.which(arguments[0]) or arguments[0]
    elif not executable.is_absolute():
        arguments[0] = str((workspace / executable).resolve())
    if os.name == "nt" and Path(arguments[0]).suffix.lower() in {".bat", ".cmd"}:
        if any(re.search(r'[&|<>%!^"()]', value) for value in arguments):
            raise ValueError("Windows batch test commands require plain arguments")
    try:
        return subprocess.run(arguments, cwd=workspace).returncode
    except OSError as error:
        print(f"Could not start the test command: {error.strerror}", file=sys.stderr, flush=True)
        return 127


def finish(args: argparse.Namespace, project: Path) -> int:
    originals = {"handoff.md": read_record(project / "handoff.md")}
    updates = {}
    if args.handoff is not None:
        if args.handoff.splitlines()[:1] != [ROLLING_HANDOFF]:
            raise ValueError("Pass the complete # Rolling Handoff Markdown to --handoff")
        if not meaningful(field(markdown_lines(args.handoff), "Current task")):
            raise ValueError("Set Current task in --handoff")
        updates["handoff.md"] = (args.handoff.rstrip() + "\n").encode("utf-8")
    if args.review is not None:
        if not args.review.strip():
            raise ValueError("Pass the complete review Markdown to --review")
        originals["code-review.md"] = read_record(project / "code-review.md")
        updates["code-review.md"] = (args.review.rstrip() + "\n").encode("utf-8")
    if args.memory:
        original = read_record(project / "memory.md")
        originals["memory.md"] = original
        text = (original or b"# Project Memory\n").decode("utf-8-sig")
        existing = sections(markdown_lines(memory_notes(text)))
        for note in args.memory:
            note = note.strip()
            if not re.match(r"^## (?:Decision|Discovery|Pitfall) \| .+", note):
                raise ValueError("Pass a Decision, Discovery, or Pitfall entry to --memory")
            if ("\n" + note + "\n") in ("\n" + text):
                continue
            headings = sections(markdown_lines(note))
            if headings.keys() & existing.keys():
                raise ValueError("A memory heading already exists; edit the existing entry in place")
            text = text.rstrip() + "\n\n" + note + "\n"
            existing.update(headings)
        encoding = "utf-8-sig" if original and original.startswith(b"\xef\xbb\xbf") else "utf-8"
        if text.encode(encoding) != original:
            updates["memory.md"] = text.encode(encoding)

    source = updates.get("handoff.md") or originals["handoff.md"] or b""
    metadata, headings = handoff_sections(source)
    if args.summary is not None:
        if not source.startswith(ROLLING_HANDOFF.encode()):
            raise ValueError("Save a rolling handoff before using --summary")
        files = " ".join(line.removeprefix("- ") for line in headings.get("Files", []) if line.strip())
        next_action = " ".join(line.removeprefix("- ") for line in headings.get("Next action", []) if line.strip())
        state = field(metadata, "State")
        if args.records_only and not args.require_handoff:
            state, next_action = "done", "Complete."
        updates["handoff.md"] = render_handoff(field(metadata, "Current task"), state, args.summary, files, next_action)

    full = args.mode == "full"
    count, errors = verify_project(project, full, args.require_handoff, updates=updates)
    if errors:
        raise ValueError("\n".join(errors))
    command = args.test_command or field(metadata, "Test command")
    test_status = 0
    if command and not args.records_only:
        test_status = run_test(command, target_workspace(project, metadata, args.workspace))
        print(f"Tests {'passed' if test_status == 0 else 'failed'} (exit {test_status}).", flush=True)
        if test_status:
            return test_status
    for name in updates:
        if read_record(project / name) != originals[name]:
            raise ValueError(f"{name} changed during finish; retry")
    if updates:
        project.mkdir(parents=True, exist_ok=True)
        for name, payload in updates.items():
            replace_record(project / name, originals[name], payload)
    if args.memory_updated or "memory.md" in updates:
        prune(project, DEFAULT_MAX_LINES)
    print(f"Records verified for {args.project} ({args.mode}, {count} files checked).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    start = commands.add_parser("start", help="Print startup context")
    end = commands.add_parser("finish", help="Run the recorded test command and verify records")
    roll = commands.add_parser("handoff", help="Overwrite the rolling handoff")
    roll.add_argument("project")
    roll.add_argument("--task", required=True)
    roll.add_argument("--note", required=True)
    roll.add_argument("--files", required=True)
    roll.add_argument("--next", required=True, dest="next_action")
    roll.add_argument("--state", choices=("in_progress", "blocked", "in_review", "changes_requested", "done"),
                      default="in_progress")
    for command in (start, end):
        command.add_argument("project")
        command.add_argument("--workspace", type=Path)
        command.add_argument("--profile", choices=PROFILES)
    start.add_argument("--keyword", action="append", default=[])
    start.add_argument("--max-tokens", type=int)
    end.add_argument("--mode", choices=("full", "fast-track"))
    end.add_argument("--require-handoff", action="store_true")
    end.add_argument("--memory-updated", action="store_true")
    end.add_argument("--records-only", action="store_true", help="Verify records after tests already ran")
    handoff_update = end.add_mutually_exclusive_group()
    handoff_update.add_argument("--summary", help="Update the current rolling handoff with a short summary")
    handoff_update.add_argument("--handoff", help="Complete rolling handoff Markdown")
    end.add_argument("--review", help="Complete code review Markdown, including any existing review history")
    end.add_argument("--memory", action="append", help="Append a reusable Markdown entry; repeat as needed")
    end.add_argument("--test-command", help="Run this single executable command before writing changes")
    args = parser.parse_args()
    if args.action == "finish" and args.records_only and args.test_command:
        parser.error("--test-command cannot be combined with --records-only")
    if args.action == "start" and args.max_tokens is not None and args.max_tokens < 1:
        parser.error("--max-tokens must be positive")
    try:
        project = project_directory(args.project)
        if args.action == "handoff":
            path = project / "handoff.md"
            payload = render_handoff(args.task, args.state, args.note, args.files, args.next_action)
            project.mkdir(parents=True, exist_ok=True)
            replace_record(path, read_record(path), payload)
            return 0
        profile = workflow_profile(args.profile)
        if args.action == "finish":
            args.mode = args.mode or ("fast-track" if profile == "lite" else "full")
            return finish(args, project)
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        print(context_pack(project, args.workspace, args.keyword, args.max_tokens, guide=True, profile=profile))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
