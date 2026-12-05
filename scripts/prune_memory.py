#!/usr/bin/env python3
"""Archive explicitly superseded project notes when active memory grows."""

import argparse
import codecs
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

sys.dont_write_bytecode = True
from init_project import HARNESS_ROOT, project_directory
from verify_records import contains_secret, split_memory, visible_markdown_lines


DEFAULT_MAX_LINES = 200
HEADING = re.compile(r"^ {0,3}#{1,2}[ \t]+\S")
SUPERSEDED = re.compile(
    r"^ {0,3}##[ \t]+(?:Decision|Discovery|Pitfall)[ \t]*\|[ \t]*\S.*"
    r"[ \t]+\[superseded\](?:[ \t]+#+)?[ \t]*$",
    re.I,
)


def blocks(text: str) -> list[str]:
    lines = text.splitlines(keepends=True)
    starts = [0]
    for index, line in visible_markdown_lines(text):
        if index and HEADING.match(line) and HEADING.match(lines[index]):
            starts.append(index)
    return ["".join(lines[start:end]) for start, end in zip(starts, starts[1:] + [len(lines)])]


def read_record(path: Path) -> bytes | None:
    if path.resolve() != path:
        raise ValueError(f"expected a regular file at {path.name}")
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def replace_record(path: Path, previous: bytes | None, contents: bytes, *, preserve_mode: bool = False) -> None:
    pending = NamedTemporaryFile(dir=path.parent, delete=False)
    staged = Path(pending.name)
    try:
        with pending:
            pending.write(contents)
        if read_record(path) != previous:
            raise ValueError(f"{path.name} changed during pruning; retry")
        if preserve_mode and previous is not None:
            staged.chmod(path.stat().st_mode)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def prune(project: Path, maximum: int) -> None:
    memory = project / "memory.md"
    original = read_record(memory)
    if original is None:
        print("No memory.md to prune.")
        return
    text = original.decode("utf-8-sig")
    task, notes = split_memory(text)
    line_count = len(notes.splitlines())
    if line_count <= maximum:
        print(f"memory.md has {line_count} lines (limit {maximum}).")
        return

    active = []
    superseded = []
    for block in blocks(notes):
        heading = block.splitlines()[0] if block else ""
        (superseded if SUPERSEDED.fullmatch(heading) else active).append(block)
    if not superseded:
        print(f"memory.md exceeds {maximum} lines and has no entries marked [superseded].")
        return

    archive = project / "memory-archive.md"
    saved = read_record(archive)
    archived = (saved or b"").decode("utf-8-sig") or "# Project Memory Archive\n"
    for path, contents in ((memory, text), (archive, archived)):
        for number, line in enumerate(contents.splitlines(), 1):
            if contains_secret(line):
                raise ValueError(f"{path.name}:{number}: possible sensitive value; redact before pruning")

    seen = {tuple(block.rstrip("\r\n").splitlines()) for block in blocks(archived)}
    additions = []
    for block in superseded:
        entry = block.rstrip("\r\n")
        key = tuple(entry.splitlines())
        if key not in seen:
            additions.append(entry)
            seen.add(key)

    persisted_archive = saved
    if additions:
        newline = "\r\n" if "\r\n" in (archived if saved else text) else "\n"
        separator = newline * 2
        merged = separator.join((archived.rstrip("\r\n"), *additions)) + newline
        prefix = codecs.BOM_UTF8 if saved and saved.startswith(codecs.BOM_UTF8) else b""
        persisted_archive = prefix + merged.encode()
        replace_record(archive, saved, persisted_archive)

    # Archive first so an interrupted run can safely retry the active-file edit.
    if read_record(archive) != persisted_archive:
        raise ValueError(f"{archive.name} changed during pruning; retry")
    remaining = "".join(active)
    prefix = codecs.BOM_UTF8 if original.startswith(codecs.BOM_UTF8) else b""
    replace_record(memory, original, prefix + (task + remaining).encode())
    print(f"Moved {len(superseded)} superseded entries to {archive.name}. "
          f"memory.md now has {len(remaining.splitlines())} lines (limit {maximum}).")


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("project", help="Project slug, for example my-app")
    parser.add_argument(
        "--max-lines", type=int, default=DEFAULT_MAX_LINES,
        help=f"Prune above this line count (default {DEFAULT_MAX_LINES})",
    )


def run(args: argparse.Namespace, parser: argparse.ArgumentParser, *, root: Path = HARNESS_ROOT) -> int:
    if args.max_lines < 1:
        parser.error("--max-lines must be positive")
    try:
        project = project_directory(args.project, root=root)
        if not project.is_dir():
            raise ValueError("project directory does not exist")
        prune(project, args.max_lines)
    except UnicodeError:
        parser.exit(1, "Could not prune project memory: expected UTF-8 records.\n")
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Could not prune project memory: {error}\n")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    return run(parser.parse_args(), parser)


if __name__ == "__main__":
    sys.exit(main())
