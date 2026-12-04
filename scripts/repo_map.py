#!/usr/bin/env python3
"""Print a compact Python repository map without importing project code."""

import argparse
import ast
import os
from pathlib import Path
import re
import sys
from textwrap import shorten

sys.dont_write_bytecode = True
from init_project import PROFILES, workflow_profile
from prune_memory import read_record, replace_record
from verify_records import contains_secret


LITE_MAX_CHARS = 5_000
FULL_MIN_TOKENS = 2_000
FULL_MAX_TOKENS = 4_000
MAX_SOURCE_BYTES = 256 * 1024
SKIP_DIRS = {"__pycache__", "build", "dist", "env", "node_modules", "site-packages", "vendor", "venv"}
AUXILIARY_DIRS = {"benchmarks", "bin", "doc", "docs", "examples", "scripts", "test", "tests"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
COMMON_TERMS = {"add", "app", "bug", "change", "fix", "lib", "new", "python", "src", "test", "tests", "update"}


def python_files(workspace: Path):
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
            yield relative, path


def file_symbols(path: Path):
    try:
        with path.open("rb") as source:
            data = source.read(MAX_SOURCE_BYTES + 1)
        if len(data) <= MAX_SOURCE_BYTES:
            return [node for node in ast.parse(data).body if isinstance(node, (*FUNCTIONS, ast.ClassDef))]
    except (OSError, SyntaxError, ValueError, RecursionError):
        pass
    return []


def repo_map(workspace: Path) -> str:
    lines = ["Repo map (Python)"]
    used = len(lines[0]) + 1
    for relative, path in python_files(workspace.resolve()):
        if used + len(relative) + 7 > LITE_MAX_CHARS:
            return "\n".join([*lines, "..."]) + "\n"
        symbols = []
        for node in file_symbols(path):
            if isinstance(node, ast.ClassDef):
                methods = ", ".join(f"{item.name}()" for item in node.body if isinstance(item, FUNCTIONS))
                symbols.append(f"class {node.name}({methods})" if methods else f"class {node.name}")
            else:
                symbols.append(f"{node.name}()")
        prefix = f"- {relative}"
        width = min(300 - len(prefix) - 2, LITE_MAX_CHARS - used - len(prefix) - 7)
        if symbols and width >= 3:
            prefix += ": " + shorten(", ".join(symbols), width=width, placeholder="...")
        lines.append(prefix)
        used += len(prefix) + 1
    return "\n".join(lines) + "\n" if len(lines) > 1 else ""


def map_terms(text: str) -> set[str]:
    text = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)
    return set(re.findall(r"[^\W_]{3,}", text.casefold())) - COMMON_TERMS


def signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    arguments = node.args
    arguments.defaults = [ast.Constant(Ellipsis) for _ in arguments.defaults]
    arguments.kw_defaults = [ast.Constant(Ellipsis) if value is not None else None for value in arguments.kw_defaults]
    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    try:
        result = f"{prefix} {node.name}({ast.unparse(arguments)})"
        if node.returns:
            result += f" -> {ast.unparse(node.returns)}"
        if not contains_secret(result):
            return shorten(result, width=300, placeholder="...")
    except (RecursionError, ValueError):
        pass
    return f"{prefix} {node.name}(...)"


def estimated_tokens(text: str) -> int:
    return max((len(text.encode("utf-8")) + 3) // 4, len(re.findall(r"[^\W_]+|[^\w\s]|_", text)))


def full_repo_map(workspace: Path, hint: str, paths: list[str], max_tokens: int | None = None) -> str:
    workspace = workspace.resolve()
    targets = {path.replace("\\", "/").removeprefix("./") for path in paths}
    terms = map_terms(" ".join([hint, *paths]))
    ranked = []
    directories = set()
    for relative, path in python_files(workspace):
        score = 100 * (relative in targets) + 3 * len(terms & map_terms(relative))
        nodes = file_symbols(path) if score or terms else []
        rows = []
        symbol_matches = set()
        for node in nodes:
            methods = [item for item in node.body if isinstance(item, FUNCTIONS)] if isinstance(node, ast.ClassDef) else []
            overlap = terms & map_terms(" ".join([node.name, *(method.name for method in methods)]))
            symbol_matches.update(overlap)
            rows.append((bool(overlap), node, methods))
        if score or symbol_matches:
            details = []
            for _, node, methods in sorted(rows, key=lambda row: not row[0]):
                if isinstance(node, ast.ClassDef):
                    details.append(f"  class {node.name}")
                    for method in sorted(methods, key=lambda item: not bool(terms & map_terms(item.name))):
                        details.append(f"    {signature(method)}")
                else:
                    details.append(f"  {signature(node)}")
            ranked.append((score + 5 * len(symbol_matches), relative, details))
        else:
            directories.add(path.parent.relative_to(workspace).as_posix())

    budget = max_tokens or min(FULL_MAX_TOKENS, FULL_MIN_TOKENS + len(ranked) * 100)
    lines = ["Repo map (Python, task-ranked)"]
    used = estimated_tokens(lines[0] + "\n")
    if directories:
        lines.append("Other Python directories:")
        used += estimated_tokens(lines[-1] + "\n")
        for directory in sorted(directories):
            line = f"- {directory}/"
            cost = estimated_tokens(line + "\n")
            if used + cost > (budget // 8 if ranked else budget) - 3:
                lines.append("...")
                used += estimated_tokens("...\n")
                break
            lines.append(line)
            used += cost
    for _, relative, details in sorted(ranked, key=lambda row: (-row[0], row[1])):
        for line in [f"- {relative}", *details]:
            cost = estimated_tokens(line + "\n")
            if used + cost > budget - 3:
                return "\n".join([*lines, "..."]) + "\n"
            lines.append(line)
            used += cost
    return "\n".join(lines) + "\n" if len(lines) > 1 else ""


def cache_lite_map(workspace: Path, mapping: str) -> None:
    cache = workspace / ".agents" / "cache"
    if cache.resolve() != cache:
        raise ValueError("Repository map cache redirects outside its intended location")
    cache.mkdir(parents=True, exist_ok=True)
    ignore = cache / ".gitignore"
    skip = b"/.gitignore\n/repo_map.txt\n"
    previous = read_record(ignore)
    if not (previous or b"").endswith(skip):
        updated = (previous or b"").rstrip(b"\r\n") + (b"\n" if previous else b"") + skip
        replace_record(ignore, previous, updated, preserve_mode=True)
    path = cache / "repo_map.txt"
    previous = read_record(path)
    content = mapping.encode("utf-8")
    if content != previous:
        replace_record(path, previous, content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--profile", type=workflow_profile, choices=PROFILES)
    parser.add_argument("--keyword", action="append", default=[], help="Task or symbol search terms for Full")
    parser.add_argument("--path", action="append", default=[], help="Likely workspace-relative task path for Full")
    parser.add_argument("--max-tokens", type=int, help="Estimated Full token budget, 2000 to 4000")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        parser.error("workspace must be a directory")
    if args.max_tokens is not None and not FULL_MIN_TOKENS <= args.max_tokens <= FULL_MAX_TOKENS:
        parser.error("--max-tokens must be between 2000 and 4000")
    try:
        if workflow_profile(args.profile) == "full":
            mapping = full_repo_map(workspace, " ".join(args.keyword), args.path, args.max_tokens)
        else:
            mapping = repo_map(workspace)
            cache_lite_map(workspace, mapping)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(mapping)


if __name__ == "__main__":
    main()
