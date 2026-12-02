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
from context_pack import checkpoint_sections, context_pack, target_workspace
from init_project import project_directory
from prune_memory import read_record, replace_record
from verify_records import contains_secret, field, meaningful, visible_markdown_lines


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


def record_test_result(path: Path, original: bytes, status: int) -> None:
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


def finish(args: argparse.Namespace, project: Path) -> int:
    scripts = Path(__file__).resolve().parent
    test_status = 0
    if not args.records_only:
        checkpoint = project / "checkpoint.md"
        original = read_record(checkpoint) or b""
        metadata, _ = checkpoint_sections(original)
        command = field(metadata, "Test command")
        if meaningful(command):
            if not meaningful(field(metadata, "Current task")):
                raise ValueError("Record the current task before running its test command")
            workspace = target_workspace(project, metadata, args.workspace)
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
            record_test_result(checkpoint, original, test_status)
            print(f"Tests {'passed' if test_status == 0 else 'failed'} (exit {test_status}).", flush=True)
        else:
            print("No test command recorded.", flush=True)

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
    start.add_argument("--keyword", action="append", default=[])
    start.add_argument("--max-tokens", type=int)
    end.add_argument("--mode", choices=("full", "fast-track"), default="full")
    end.add_argument("--require-handoff", action="store_true")
    end.add_argument("--memory-updated", action="store_true")
    end.add_argument("--records-only", action="store_true", help="Verify records after tests already ran")
    args = parser.parse_args()
    if args.action == "start" and args.max_tokens is not None and args.max_tokens < 1:
        parser.error("--max-tokens must be positive")
    try:
        project = project_directory(args.project)
        if args.action == "finish":
            return finish(args, project)
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        print(context_pack(project, args.workspace, args.keyword, args.max_tokens, guide=True))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
