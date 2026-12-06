#!/usr/bin/env python3
"""Install Code Skill Harness in an existing project for multiple coding agents."""

import argparse
from pathlib import Path
import re
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
from init_project import INSTALL_DIR, PROFILES, workflow_profile
from prune_memory import replace_record
from verify_records import git, git_root


SOURCE = Path(__file__).resolve().parents[1]
BEGIN = b"<!-- code-skill-harness:begin -->"
END = b"<!-- code-skill-harness:end -->"
MAP_BEGIN = b"<!-- skill-harness:repo-map:begin -->"
MAP_END = b"<!-- skill-harness:repo-map:end -->"
INSTRUCTIONS = {
    "AGENTS.md": (SOURCE / "AGENTS.md").read_text(encoding="utf-8").replace(
        "python scripts/", "python .skill-harness/scripts/"
    ),
    "CLAUDE.md": "@AGENTS.md",
    ".github/copilot-instructions.md": (
        "Follow the repository-root `AGENTS.md`, including its harness intake and gate result. "
        "Run shared scripts from `.skill-harness/` and load detailed workflow instructions when needed."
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
    if slug == "implement-task":
        return (
            f"---\nname: {slug}\n{description[0]}\n---\n\n"
            "Follow project-root AGENTS.md and reuse the current gate result. "
            "If missing, run `python .skill-harness/scripts/harness_cli.py gate <paths> --kind <category>`. "
            "For untracked Lite, use inline memory, reproduce, edit, then batch tests and diff inspection. "
            "Report completion in chat. For tracked or Full work, follow the startup checklist. "
            "Read `.skill-harness/.agents/skills/implement-task/SKILL.md` only for missing details.\n"
        ).encode()
    return (
        f"---\nname: {slug}\n{description[0]}\n---\n\n"
        f"Read `.skill-harness/.agents/skills/{slug}/SKILL.md` from the project root and follow it. "
        "Resolve its relative links from that file's directory. Use this project as the target workspace. "
        "Run shared scripts from `.skill-harness/`.\n"
    ).encode()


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
        content = (INSTRUCTIONS["AGENTS.md"].encode("utf-8") if source == SOURCE / "AGENTS.md"
                   else source.read_bytes())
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

    if kept:
        print(f"Preserved {len(kept)} existing skill adapters.")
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
    if args.project is None and not args.hook:
        args.project = Path.cwd()
    if args.project is None and args.profile is not None:
        parser.error("provide a project directory when combining --hook and --profile")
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
