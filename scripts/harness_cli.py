#!/usr/bin/env python3
"""Start a harness session or run its final tests and record checks."""

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
from context_pack import checkpoint_sections, context_pack, target_workspace
from init_project import PROFILES, project_directory, workflow_profile
from prune_memory import read_record, replace_record
from verify_records import contains_secret, field, git, meaningful, visible_markdown_lines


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


def record_test_result(path: Path, original: bytes, status: int) -> bytes:
    text = original.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    raw = text.splitlines(keepends=True)
    result = f"- **Last test result:** {'passed' if status == 0 else 'failed'} (exit {status})"
    result_field = re.compile(r"^\s*(?:[-*+]\s+)?\**Last test result\**:\**", re.I)
    command_line = None
    result_line = None
    for index, line in visible_markdown_lines(text):
        if re.match(r"^\s*##\s", line):
            break
        if field([line], "Test command") and command_line is None:
            command_line = index
        if result_field.match(line):
            result_line = index
            break
    if result_line is not None:
        line = raw[result_line]
        if not result_field.match(line):
            raise ValueError("Put Last test result on its own checkpoint line")
        value, marker, comment = line.rstrip("\r\n").partition("<!--")
        spacing = value[len(value.rstrip()):] if marker else ""
        raw[result_line] = result + spacing + marker + comment + line[len(line.rstrip("\r\n")):]
    elif command_line is not None:
        line = raw[command_line]
        if line.rfind("<!--") > line.rfind("-->"):
            if not field([line], "Test command"):
                raise ValueError("Put Test command on its own checkpoint line")
            raw.insert(command_line, result + newline)
        else:
            if not line.endswith(("\n", "\r")):
                raw[command_line] += newline
            raw.insert(command_line + 1, result + newline)
    updated = "".join(raw).encode("utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8")
    if updated != original:
        replace_record(path, original, updated)
    elif read_record(path) != original:
        raise ValueError("checkpoint.md changed while tests ran; confirm the task and retry")
    return updated


def finish(args: argparse.Namespace, project: Path) -> int:
    scripts = Path(__file__).resolve().parent
    test_status = 0
    tested = False
    checkpoint = project / "checkpoint.md"
    original = (read_record(checkpoint) or b"") if args.summary is not None or not args.records_only else b""
    metadata, _ = checkpoint_sections(original)
    workspace = target_workspace(project, metadata, args.workspace)
    task = field(metadata, "Current task")
    handoff = project / "handoff.md"
    handoff_bytes = None
    if args.summary is not None:
        if not meaningful(task) or not args.summary.strip() or not args.summary.isprintable() or contains_secret(args.summary):
            raise ValueError("Use an existing task and a printable single-line summary without secrets")
        if args.require_handoff:
            handoff_bytes = read_record(handoff)
            handoff_task = field(checkpoint_sections(handoff_bytes or b"")[0], "Current task")
            if meaningful(handoff_task) and handoff_task != task:
                raise ValueError("The handoff belongs to another task")
    if not args.records_only:
        command = field(metadata, "Test command")
        if meaningful(command):
            if not meaningful(field(metadata, "Current task")):
                raise ValueError("Record the current task before running its test command")
            if workspace is None or not workspace.is_dir():
                raise ValueError("Set Target workspace in the checkpoint or pass --workspace")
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
                test_status = subprocess.run(arguments, cwd=workspace).returncode
            except OSError as error:
                print(f"Could not start the test command: {error.strerror}", file=sys.stderr, flush=True)
                test_status = 127
            original = record_test_result(checkpoint, original, test_status)
            tested = True
            print(f"Tests {'passed' if test_status == 0 else 'failed'} (exit {test_status}).", flush=True)
        else:
            print("No test command recorded.", flush=True)

    if args.summary is not None:
        stat = "unavailable"
        if workspace is not None:
            try:
                diff = git(workspace, "diff", "--stat", "HEAD").decode("utf-8", errors="replace").strip()
                if not any(contains_secret(line) for line in diff.splitlines()):
                    stat = diff or "no tracked changes"
            except (OSError, subprocess.CalledProcessError):
                pass
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        tests = f"exit {test_status}" if tested else "not run by finish"
        update = (
            f"## Session update ({timestamp})\n\n"
            f"- **Task:** {task}\n- **Summary:** {args.summary.strip()}\n- **Tests:** {tests}\n"
            "- **Git diff stat:**\n\n" + "\n".join("    " + line for line in stat.splitlines()) + "\n"
        )
        replace_record(checkpoint, original, original.rstrip(b"\r\n") + b"\n\n" + update.encode("utf-8"))
        if args.require_handoff:
            base = handoff_bytes if meaningful(handoff_task) else (
                f"# Project Handoff\n\n- **Session ended:** {timestamp}\n- **Current task:** {task}\n"
                f"- **State:** in_progress\n\n## Next action\n\n- Resume {task} using the latest checkpoint."
            ).encode("utf-8")
            replace_record(handoff, handoff_bytes, (base or b"").rstrip() + b"\n\n" + update.encode("utf-8"))

    prune_status = 0
    if args.memory_updated:
        prune_status = subprocess.run([sys.executable, "-B", str(scripts / "prune_memory.py"), args.project]).returncode
    verify = [sys.executable, "-B", str(scripts / "verify_records.py"), args.project, "--mode", args.mode]
    if args.require_handoff:
        verify.append("--require-handoff")
    verification = subprocess.run(verify).returncode
    return test_status or prune_status or verification


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    start = commands.add_parser("start", help="Print startup context")
    end = commands.add_parser("finish", help="Run the recorded test command and verify records")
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
    end.add_argument("--summary", help="Append a session update to the checkpoint and any requested handoff")
    args = parser.parse_args()
    if args.action == "start" and args.max_tokens is not None and args.max_tokens < 1:
        parser.error("--max-tokens must be positive")
    try:
        project = project_directory(args.project)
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
