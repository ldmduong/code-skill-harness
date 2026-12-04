#!/usr/bin/env python3
"""Print a compact Python repository map without importing project code."""

import argparse
import ast
import os
from pathlib import Path
import sys
from textwrap import shorten


MAX_CHARS = 1_400
MAX_SOURCE_BYTES = 256 * 1024
BEGIN = b"<!-- skill-harness:repo-map:begin -->"
END = b"<!-- skill-harness:repo-map:end -->"
SKIP_DIRS = {"__pycache__", "build", "dist", "env", "node_modules", "site-packages", "vendor", "venv"}
AUXILIARY_DIRS = {"benchmarks", "bin", "doc", "docs", "examples", "scripts", "test", "tests"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def repo_map(workspace: Path) -> str:
    workspace = workspace.resolve()
    lines = ["Repo map (Python)"]
    used = len(lines[0]) + 1
    for directory, subdirs, filenames in os.walk(workspace):
        root = Path(directory)
        subdirs[:] = sorted(
            (name for name in subdirs if not name.startswith(".") and name not in SKIP_DIRS
             and not (root / name).is_symlink() and (root / name).resolve() == root / name),
            key=lambda name: (name in AUXILIARY_DIRS, name),
        )
        for name in sorted(filenames):
            path = root / name
            if (path.suffix != ".py" or name.startswith(".") or path.is_symlink()
                    or path.resolve() != path or not path.is_file()):
                continue
            relative = path.relative_to(workspace).as_posix()
            if not relative.isprintable() or any(c in relative for c in "`<>"):
                continue
            if used + len(relative) + 7 > MAX_CHARS:
                return "\n".join([*lines, "..."]) + "\n"
            symbols = []
            try:
                with path.open("rb") as source:
                    data = source.read(MAX_SOURCE_BYTES + 1)
                nodes = ast.parse(data).body if len(data) <= MAX_SOURCE_BYTES else ()
            except (OSError, SyntaxError, ValueError, RecursionError):
                nodes = ()
            for node in nodes:
                if isinstance(node, ast.ClassDef):
                    methods = ", ".join(f"{item.name}()" for item in node.body if isinstance(item, FUNCTIONS))
                    symbols.append(f"class {node.name}({methods})" if methods else f"class {node.name}")
                elif isinstance(node, FUNCTIONS):
                    symbols.append(f"{node.name}()")
            prefix = f"- {relative}"
            width = min(300 - len(prefix) - 2, MAX_CHARS - used - len(prefix) - 7)
            if symbols and width >= 3:
                prefix += ": " + shorten(", ".join(symbols), width=width, placeholder="...")
            lines.append(prefix)
            used += len(prefix) + 1
    return "\n".join(lines) + "\n" if len(lines) > 1 else ""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        parser.error("workspace must be a directory")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(repo_map(workspace))


if __name__ == "__main__":
    main()
