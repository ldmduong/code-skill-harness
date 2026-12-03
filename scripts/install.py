#!/usr/bin/env python3
"""Install Code Skill Harness in an existing project for multiple coding agents."""

import argparse
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from init_project import PROFILES, workflow_profile


SOURCE = Path(__file__).resolve().parents[1]
INSTALL_DIR = ".skill-harness"
BEGIN = b"<!-- code-skill-harness:begin -->"
END = b"<!-- code-skill-harness:end -->"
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


def skill_adapter(skill: Path) -> bytes:
    text = skill.read_text(encoding="utf-8-sig")
    frontmatter = re.match(r"\A---\n(.*?)\n---(?:\n|\Z)", text, re.S)
    slug = skill.parent.name
    if not frontmatter or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"invalid skill frontmatter or folder name: {slug}")
    description = re.search(r"^description:[^\n]*(?:\n[ \t]+[^\n]*)*", frontmatter[1], re.M)
    if not description:
        raise ValueError(f"missing description for skill {slug}")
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
    appends = {}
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
        block = instruction_block(path, original, body)
        if block:
            if path.exists():
                appends[path] = (original, block)
            else:
                additions[path] = block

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
    for path, (original, block) in appends.items():
        with path.open("r+b") as file:
            if file.read() != original:
                raise ValueError(f"instructions changed during installation: {path}")
            file.write(block)

    for path in kept:
        print(f"Kept existing skill at {path}")
    print(f"Installed Code Skill Harness in {project}")
    print(f"Created {len(additions)} files and appended {len(appends)} instruction blocks.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Existing target project directory")
    parser.add_argument("--profile", type=workflow_profile, choices=PROFILES,
                        help="Set the default workflow on installation")
    args = parser.parse_args()
    try:
        project = args.project.resolve()
        if not project.is_dir():
            raise ValueError("project must be an existing directory")
        install(project, args.profile)
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Could not install Code Skill Harness: {error}\n")


if __name__ == "__main__":
    main()
