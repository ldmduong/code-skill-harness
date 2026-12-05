#!/usr/bin/env python3
"""Install Code Skill Harness in an existing project for multiple coding agents."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
from init_project import INSTALL_DIR, PROFILES, workflow_profile
from prune_memory import replace_record
from tool_guard import SCRIPT
from verify_records import git, git_root


SOURCE = Path(__file__).resolve().parents[1]
BEGIN = b"<!-- code-skill-harness:begin -->"
END = b"<!-- code-skill-harness:end -->"
MAP_BEGIN = b"<!-- skill-harness:repo-map:begin -->"
MAP_END = b"<!-- skill-harness:repo-map:end -->"
TOOL_HOOKS = {
    ".codex/hooks.json": "codex",
    ".claude/settings.json": "claude",
    ".github/hooks/skill-harness.json": "copilot",
    ".agents/hooks.json": "antigravity",
}
TOOL_HOOK_MODULE = "_skill_harness_tool_hook"
INSTRUCTIONS = {
    "AGENTS.md": (
        "For harness tasks, read `.skill-harness/AGENTS.md` from the project root. "
        "Use this project as the target workspace. Run shared scripts from `.skill-harness/` "
        "and keep harness records in `.skill-harness/projects/`."
    ),
    "CLAUDE.md": "@AGENTS.md",
    ".github/copilot-instructions.md": (
        "Follow the project rules in the repository-root `AGENTS.md`. When using Code Skill Harness, "
        "read `.skill-harness/AGENTS.md` and use this project as the target workspace. "
        "Run shared scripts from `.skill-harness/`."
    ),
}


def destination(project: Path, relative: Path) -> Path:
    path = project / relative
    if path.resolve() != path:
        raise ValueError(f"installation path redirects outside its intended location: {relative}")
    for parent in path.parents:
        if parent == project:
            break
        if parent.exists() and not parent.is_dir():
            raise ValueError(f"expected a directory at {parent}")
    return path


def runtime_paths(source: Path):
    yield from (source / name for name in ("AGENTS.md", "README.md", "LICENSE", "LICENSE.ponytail"))
    for directory in (".agents/skills", "scripts", "benchmarks"):
        root = source / directory
        for path in sorted(root.rglob("*")):
            parts = path.relative_to(root).parts
            if path.is_file() and "__pycache__" not in parts and not any(p.startswith(".") for p in parts):
                yield path


def instruction_block(path: Path, original: bytes, body: str) -> bytes:
    if path.name == "CLAUDE.md" and re.search(rb"^\s*@(?:\./)?AGENTS\.md\s*$", original, re.M):
        if BEGIN not in original and END not in original:
            return b""

    newline = b"\r\n" if b"\r\n" in original else b"\n"
    block = newline.join((BEGIN, body.encode(), END, b""))
    if block in original:
        return b""
    if BEGIN in original or END in original:
        raise ValueError(f"existing harness instruction block differs in {path}")
    return (newline * 2 if original else b"") + block


def remove_legacy_repo_map(instructions: bytes) -> bytes:
    if MAP_BEGIN not in instructions and MAP_END not in instructions:
        return instructions
    pattern = rb"^" + re.escape(MAP_BEGIN) + rb"\r?\n.*?^" + re.escape(MAP_END) + rb"(?:\r?\n|$)"
    match = re.search(pattern, instructions, re.M | re.S)
    if match is None or instructions.count(MAP_BEGIN) != 1 or instructions.count(MAP_END) != 1:
        raise ValueError("existing repository map markers differ in AGENTS.md")
    return instructions[:match.start()] + instructions[match.end():]


def skill_adapter(skill: Path) -> bytes:
    text = skill.read_text(encoding="utf-8-sig")
    frontmatter = re.match(r"\A---\n(.*?)\n---(?:\n|\Z)", text, re.S)
    slug = skill.parent.name
    if not frontmatter or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"invalid skill frontmatter or folder name: {slug}")
    description = re.search(r"^description:[^\n]*(?:\n[ \t]+[^\n]*)*", frontmatter[1], re.M)
    if not description:
        raise ValueError(f"missing description for skill {slug}")
    header = f"---\nname: {slug}\n{description[0]}\n---\n\n"
    if slug == "implement-task":
        return (header + "Run the installed harness gate with the task paths. Use the implementation "
                "workflow from its result when the task requires tracking.\n").encode()
    return (header +
        f"Read `.skill-harness/.agents/skills/{slug}/SKILL.md` from the project root and follow it. "
        "Resolve its relative links from that file's directory. Use this project as the target workspace. "
        "Run shared scripts from `.skill-harness/`.\n"
    ).encode()


def tool_hook_config(original: bytes, client: str) -> bytes:
    config = json.loads(original.decode("utf-8-sig")) if original.strip() else {}
    if not isinstance(config, dict):
        raise ValueError(f"{client} hook configuration must be a JSON object")
    initial = json.dumps(config)
    digest = sha256((SOURCE / "scripts/tool_guard.py").read_bytes()).hexdigest()
    bootstrap = (
        "import hashlib,json,sys; from pathlib import Path; p=json.load(sys.stdin); "
        "d=Path(p.get('cwd') or '.').resolve(); "
        "roots=(d, *d.parents, *(Path(x) for x in p.get('workspacePaths', []))); "
        f"files=(r/'{SCRIPT}' for r in roots); expected='{digest}'; "
        "code=next(((f,b) for f in files if f.is_file() if hashlib.sha256(b:=f.read_bytes()).hexdigest()==expected), None); "
        f"m={{'__name__':'{TOOL_HOOK_MODULE}'}}; "
        "sys.exit(2) if code is None else exec(compile(code[1], str(code[0]), 'exec'), m); "
        "m['hook'](p, *sys.argv[1:])"
    )
    if client == "antigravity":
        events = config.setdefault("skill-harness-tool-guards", {})
    else:
        if client == "copilot" and config.setdefault("version", 1) != 1:
            raise ValueError("Copilot tool hooks require configuration version 1")
        events = config.setdefault("hooks", {})
    if not isinstance(events, dict):
        raise ValueError(f"{client} hook events must be an object")
    for event in ("pre", "post") if client in ("claude", "copilot") else ("pre",):
        name = event.title() + "ToolUse"
        arguments = f'-B -c "{bootstrap}" {client} {event}'
        posix = f"python3 {arguments}"
        windows = f"python {arguments}"
        handler = {"type": "command", "command": windows if os.name == "nt" else posix}
        if client == "copilot":
            name = name[0].lower() + name[1:]
            group = {"type": "command", "bash": posix, "powershell": windows, "cwd": ".", "timeoutSec": 10}
        else:
            if client == "codex":
                handler.update(command=posix, commandWindows=windows)
            if client == "claude" and event == "pre":
                handler["onFailure"] = "block"
            group = {"hooks": [handler]}
            if client == "antigravity":
                group["matcher"] = "*"
        groups = events.setdefault(name, [])
        if not isinstance(groups, list):
            raise ValueError(f"{client} {name} hooks must be an array")
        if group not in groups:
            for index, existing in enumerate(groups):
                if not isinstance(existing, dict):
                    continue
                handlers = existing.get("hooks", [existing])
                if (isinstance(handlers, list) and len(handlers) == 1 and isinstance(handlers[0], dict)
                        and TOOL_HOOK_MODULE in str(handlers[0].get("command") or handlers[0].get("bash") or "")):
                    groups[index] = group
                    break
            else:
                groups.append(group)
    return original if json.dumps(config) == initial else (json.dumps(config, indent=2) + "\n").encode()


def install(project: Path, profile: str | None = None) -> None:
    installed_root = project / INSTALL_DIR
    if project == SOURCE or SOURCE in installed_root.parents:
        raise ValueError("use a target project outside the harness source")
    if installed_root == SOURCE:
        payload = []
    else:
        payload = list(runtime_paths(SOURCE))

    additions = {}
    instruction_updates = {}
    marker = destination(project, Path(INSTALL_DIR) / "profile")
    if profile is not None and not marker.exists():
        additions[marker] = f"{profile}\n".encode("utf-8")
    elif profile is not None and workflow_profile(marker.read_text(encoding="utf-8").strip()) != profile:
        raise ValueError(f"Project already has a workflow. Use --profile {profile} on task commands.")
    for source in payload:
        relative = Path(INSTALL_DIR) / source.relative_to(SOURCE)
        path = destination(project, relative)
        content = source.read_bytes()
        if not path.exists():
            additions[path] = content
        elif path.read_bytes() != content:
            raise ValueError(f"installed file differs from the source: {relative}")

    for name, body in INSTRUCTIONS.items():
        path = destination(project, Path(name))
        original = path.read_bytes() if path.exists() else b""
        updated = original + instruction_block(path, original, body)
        if name == "AGENTS.md":
            updated = remove_legacy_repo_map(updated)
        if updated != original:
            if path.exists():
                instruction_updates[path] = (original, updated)
            else:
                additions[path] = updated

    for name, client in TOOL_HOOKS.items():
        path = destination(project, Path(name))
        original = path.read_bytes() if path.exists() else b""
        updated = tool_hook_config(original, client)
        if updated != original:
            if path.exists():
                instruction_updates[path] = (original, updated)
            else:
                additions[path] = updated
    guards = destination(project, Path(INSTALL_DIR) / "tool-guards")
    if not guards.exists():
        additions[guards] = b"1\n"

    kept = []
    for skill in sorted((SOURCE / ".agents/skills").glob("*/SKILL.md")):
        adapter = skill_adapter(skill)
        for loader in (".agents", ".claude"):
            relative = Path(loader) / "skills" / skill.parent.name / "SKILL.md"
            path = destination(project, relative)
            if not path.parent.exists() or not any(path.parent.iterdir()):
                additions[path] = adapter
            elif not path.is_file() or path.read_bytes() != adapter:
                kept.append(relative)

    for path, content in additions.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        file = path.open("xb")
        try:
            with file:
                file.write(content)
        except OSError:
            path.unlink(missing_ok=True)
            raise
    for path, (original, updated) in instruction_updates.items():
        replace_record(path, original, updated, preserve_mode=True)

    for path in kept:
        print(f"Kept existing skill at {path}")
    print(f"Installed Code Skill Harness in {project}")
    print(f"Created {len(additions)} files and updated {len(instruction_updates)} instruction files.")


def register_runtime(project: Path) -> None:
    try:
        root = git_root(project)
    except (FileNotFoundError, subprocess.CalledProcessError):
        return
    if root != project or SOURCE.is_relative_to(project):
        return
    git(root, "config", "--local", "--replace-all", "skillharness.source", SOURCE.as_posix())
    print("Registered Skill-harness for automatic runtime discovery in this Git checkout.")


def record_hook(harness: Path, directory: Path) -> tuple[Path, str, bytes]:
    root = git_root(directory)
    verifier = (harness / "scripts" / "verify_records.py").relative_to(root)
    command = f"{shlex.quote(Path(sys.executable).as_posix())} -B {shlex.quote(verifier.as_posix())} --staged"
    try:
        git(root, "config", "--get", "core.hooksPath")
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
    else:
        raise ValueError(f"core.hooksPath is configured. Add this check to your pre-commit hook:\n{command}")

    hook = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "hooks/pre-commit")
                .decode().rstrip("\r\n"))
    git_dir = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
                   .decode().rstrip("\r\n")).resolve()
    if hook.parent.resolve() != git_dir / "hooks":
        raise ValueError("The Git hooks directory points outside the default location.")
    contents = f"#!/bin/sh\nexec {command}\n".encode("utf-8")
    if hook.is_symlink() or (hook.exists() and (not hook.is_file() or hook.read_bytes() != contents)):
        raise ValueError(f"Existing pre-commit hook kept. Add this check to it:\n{command}")
    return hook, command, contents


def install_record_hook(hook: Path, command: str, contents: bytes) -> None:
    hook.parent.mkdir(parents=True, exist_ok=True)
    try:
        with hook.open("xb") as file:
            file.write(contents)
    except FileExistsError:
        if hook.is_symlink() or not hook.is_file() or hook.read_bytes() != contents:
            raise ValueError(f"Existing pre-commit hook kept. Add this check to it:\n{command}")
    hook.chmod(hook.stat().st_mode | 0o111)
    print(f"Record verification hook ready at {hook}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", help="Existing target project directory")
    parser.add_argument("--profile", type=workflow_profile, choices=PROFILES,
                        help="Set the default workflow on installation")
    parser.add_argument("--hook", action="store_true",
                        help="Install the optional pre-commit hook. Omit the project to add only the hook here.")
    args = parser.parse_args()
    if args.project is None and (not args.hook or args.profile is not None):
        parser.error("provide a project directory or use --hook on its own")
    try:
        project = args.project.resolve() if args.project is not None else None
        if project is not None and not project.is_dir():
            raise ValueError("project must be an existing directory")
        hook = None
        if args.hook:
            harness = project / INSTALL_DIR if project is not None else SOURCE
            hook = record_hook(harness, project or SOURCE)
        if project is not None:
            install(project, args.profile)
            register_runtime(project)
        if hook is not None:
            install_record_hook(*hook)
    except subprocess.CalledProcessError:
        parser.exit(1, "Could not find the Git repository or its hooks directory.\n")
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Could not install Code Skill Harness: {error}\n")


if __name__ == "__main__":
    main()
