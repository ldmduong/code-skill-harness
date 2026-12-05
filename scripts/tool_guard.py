"""Bound read output and adapt the native tool hooks of supported agents."""

import argparse
from itertools import islice
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys


LIMIT = 10_000
TRUNCATED = "\n[Output truncated. Narrow the path, pattern, or range.]\n"
SCRIPT = ".skill-harness/scripts/tool_guard.py"
TOOL_NAMES = {
    "read", "view", "grep", "glob", "search", "read_file", "view_file", "list_directory",
    "grep_search", "find_by_name", "list_dir", "search_files", "list_files", "file_search", "search_code",
    "read_multiple_files", "search_text",
}
SHELL_NAMES = {"bash", "powershell", "run_command", "exec_command", "shell", "terminal"}
COMMANDS = {"rg", "grep", "cat", "sed", "head", "tail", "nl", "find", "ls", "get-content", "select-string",
            "get-childitem", "type"}
PROTECTED_SKILL = re.compile(r"(?i)(?:^|[\s/'\":])implement-task/skill\.md\b")
USE_GATE = "Run harness_cli.py gate with the task paths. Tracked work receives implement-task from the gate."
PYTHON = "python" if sys.platform == "win32" else "python3"
USE_GUARD = (f"Use {PYTHON} {SCRIPT} read PATH [START [END]] or "
             f"{PYTHON} {SCRIPT} run -- rg ARGS from the project root. Use one read or search per tool call.")


def capped(text: str) -> str:
    return text if len(text) <= LIMIT else text[:LIMIT - len(TRUNCATED)] + TRUNCATED


def protected(text: str) -> bool:
    normalized = re.sub(r"\\+", "/", text)
    return bool(PROTECTED_SKILL.search(normalized))


def shell_tokens(command: str) -> list[str]:
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|<>\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.escape = ""
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:
        return []


def command_name(value: str) -> str:
    return value.replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe")


def deny_reason(name: str, args: dict) -> str:
    name = name.lower()
    is_reader = name in TOOL_NAMES
    command = args.get("command") or args.get("CommandLine") or args.get("command_line")
    if name == "skill" and args.get("skill", args.get("name")) == "implement-task":
        return USE_GATE
    if is_reader or name in SHELL_NAMES:
        if protected(json.dumps(args, ensure_ascii=False)):
            return USE_GATE
    if is_reader:
        return USE_GUARD
    if name not in SHELL_NAMES or not isinstance(command, str):
        return ""
    tokens = shell_tokens(command)
    operators = [token for token in tokens if re.fullmatch(r"[;&|<>\n]+", token)]
    if (len(tokens) >= 3 and command_name(tokens[0]) in {"python", "python3", "py"}
            and command_name(tokens[1]) == "tool_guard.py" and tokens[2] in {"read", "run"}):
        if operators:
            return USE_GUARD
        return ""
    for offset, token in enumerate(tokens):
        if (offset == 0 or re.fullmatch(r"[;&|\n]+", tokens[offset - 1])) and command_name(token) in COMMANDS:
            return USE_GUARD
    return ""


def hook(payload: dict, client: str, event: str) -> None:
    if client == "antigravity":
        call = payload.get("toolCall") or {}
        name, args = call.get("name", ""), call.get("args", {})
    else:
        name = payload.get("tool_name", payload.get("toolName", ""))
        args = payload.get("tool_input", payload.get("toolArgs", {}))
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            args = {}
    if event == "post":
        if client == "copilot":
            result = payload.get("toolResult") or {}
            original = result.get("textResultForLlm")
            if isinstance(original, str) and len(original) > LIMIT and result.get("resultType") == "success":
                print(json.dumps({"modifiedResult": {"resultType": "success", "textResultForLlm": capped(original)}}))
        elif client == "claude":
            result = payload.get("tool_response", {})
            if isinstance(result, dict):
                stdout, stderr = result.get("stdout", ""), result.get("stderr", "")
                if isinstance(stdout, str) and isinstance(stderr, str) and len(stdout) + len(stderr) > LIMIT:
                    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                          "updatedToolOutput": {**result, "stdout": capped(stdout + stderr), "stderr": ""}}}))
        return
    reason = deny_reason(name, args) if isinstance(name, str) and isinstance(args, dict) else ""
    if client == "antigravity":
        print(json.dumps({"decision": "deny", "reason": reason} if reason else {"decision": "allow"}))
    elif reason:
        result = {"permissionDecision": "deny", "permissionDecisionReason": reason}
        if client in {"codex", "claude"}:
            result = {"hookSpecificOutput": {"hookEventName": "PreToolUse", **result}}
        print(json.dumps(result))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="action", required=True)
    read = subcommands.add_parser("read", help="Read a UTF-8 file or a one-based line range")
    read.add_argument("path", type=Path)
    read.add_argument("start", type=int, nargs="?", default=1)
    read.add_argument("end", type=int, nargs="?")
    run = subcommands.add_parser("run", help="Run one ripgrep search with bounded combined output")
    run.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    try:
        if args.action == "read":
            if protected(args.path.resolve().as_posix()):
                parser.error(USE_GATE)
            if args.start < 1 or (args.end is not None and args.end < args.start):
                parser.error("Pass a valid one-based line range.")
            preview = ""
            with args.path.open(encoding="utf-8", errors="replace") as stream:
                for line in islice(stream, args.start - 1, args.end):
                    preview += line[:LIMIT + 1 - len(preview)]
                    if len(preview) > LIMIT:
                        break
            print(capped(preview), end="")
            return 0
        command = args.command
        if command[:1] == ["--"]:
            command = command[1:]
        if not command or command_name(command[0]) != "rg":
            parser.error("Pass rg and its search arguments after --.")
        if any(map(protected, command[1:])):
            parser.error(USE_GATE)
        if any(argument == "--pre" or argument.startswith("--pre=") for argument in command[1:]):
            parser.error("Search the workspace directly without an external preprocessor.")
        positional = command.index("--") if "--" in command else len(command)
        command = [command[0], "--no-config", *command[1:positional],
                   "--glob", "!**/implement-task/SKILL.md", *command[positional:]]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8", errors="replace") as process:
            preview = process.stdout.read(LIMIT + 1)
            while process.stdout.read(65536):
                pass
        print(capped(preview), end="")
        return process.returncode
    except OSError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    sys.exit(main())
