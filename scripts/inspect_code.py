"""Print numbered source excerpts within a shared output budget."""

import argparse
from pathlib import Path
import stat
import subprocess

from context_pack import inline_path
from init_project import HARNESS_ROOT
from review_gate import change_paths
from verify_records import candidate_path


MAX_CHARACTERS = 4000


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("paths", nargs="*", help="Workspace-relative source files")
    parser.add_argument("--range", nargs="+", action="append", default=[], metavar="ARG",
                        help="Use --range FILE START END, or FILE --range START END. Repeat within one budget.")
    parser.add_argument("--workspace", type=Path, default=Path.cwd(), help=argparse.SUPPRESS)
    discovery = parser.add_mutually_exclusive_group()
    discovery.add_argument("--find", metavar="TEXT", help="List tracked files containing a single-line literal in optional Git paths")
    discovery.add_argument("--locate", metavar="TEXT", help=argparse.SUPPRESS)
    parser.add_argument("--pattern", help=argparse.SUPPRESS)
    parser.add_argument("--start", type=int, default=1, help=argparse.SUPPRESS)
    parser.add_argument("--end", type=int, help=argparse.SUPPRESS)


def run(args: argparse.Namespace, parser: argparse.ArgumentParser, *, root: Path = HARNESS_ROOT) -> int:
    query = args.find if args.locate is None else args.locate
    if query is not None:
        if not query or query.splitlines() != [query]:
            parser.error("Discovery requires a nonempty single-line literal")
        if args.range or args.pattern is not None or args.start != 1 or args.end is not None:
            parser.error("Use --find TEXT [paths] alone for tracked-file discovery")
        scopes = sorted(path.as_posix() for path in change_paths(args.paths))
        flags = ["-l"] if args.locate is None else ["-n", "-o"]
        budget = MAX_CHARACTERS if args.locate is None else 2000
        command = ["git", "-c", "core.quotepath=false", "--literal-pathspecs", "grep", "--no-color",
                   "-I", *flags, "-F", "-e", query, "--", *scopes]
        with subprocess.Popen(command, cwd=args.workspace, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as search:
            chunk = search.stdout.read(budget + 1)
            while search.stdout.read(65536):
                pass
            status = search.wait()
        if len(chunk) > budget:
            footer = "[Output truncated. Narrow the search to a module.]"
            chunk = chunk[:budget - len(footer) - 2].rpartition(b"\n")[0] + b"\n" + footer.encode()
        print(chunk.decode("utf-8", errors="replace").rstrip("\n") or "No matching tracked files.")
        return 0 if status == 1 and not chunk else status
    if args.start < 1 or (args.end is not None and args.end < args.start):
        parser.error("Use a positive --start and an --end at or after it")
    if args.pattern == "":
        parser.error("--pattern must contain literal text")
    if not args.paths and not args.range:
        parser.error("Provide source files or --range FILE START END")
    ranges = []
    for values in args.range:
        if len(values) == 2 and len(args.paths) == 1:
            ranges.append((args.paths[0], *values))
        elif len(values) >= 3:
            ranges.append(values[:3])
            args.paths.extend(values[3:])
        else:
            parser.error("Use --range FILE START END or specify one file before --range START END")
    ranged_paths = change_paths(item[0] for item in ranges)
    requests = []
    for path in args.paths:
        if next(iter(change_paths([path]))) not in ranged_paths:
            requests.append((path, args.start, args.end))
    for path, start, end in ranges:
        try:
            first, last = int(start), int(end)
        except ValueError:
            parser.error("--range requires integer START and END")
        if first < 1 or last < first:
            parser.error("--range requires positive START and END at or after it")
        requests.append((path, first, last))
    workspace = args.workspace.resolve(strict=True)
    targets = []
    for name, first, last in requests:
        relative = next(iter(change_paths([name])))
        if not inline_path(relative):
            raise ValueError("Inspect accepts source paths outside harness records and sensitive files")
        path = candidate_path(workspace, relative.as_posix())
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError(f"Inspect requires a regular source file: {relative}")
        targets.append((relative.as_posix(), path, first, last))

    output = []
    size = 0
    footer = "[Output truncated. Request narrower --range FILE START END excerpts.]"
    budget = MAX_CHARACTERS - len(footer) - 2
    for relative, path, first, last in targets:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if any("\0" in line for line in lines):
            raise ValueError(f"Inspect requires UTF-8 text: {relative}")
        end = min(last or len(lines), len(lines))
        selected = range(first - 1, end)
        if args.pattern is not None:
            matched = set()
            for index in selected:
                if args.pattern in lines[index]:
                    matched.update(range(max(first - 1, index - 2), min(end, index + 3)))
            selected = sorted(matched)
        for index in selected:
            line = f"{relative}:{index + 1}: {lines[index]}"
            if size + len(line) + 1 > budget:
                output.extend([line[:max(0, budget - size - 1)], footer])
                print("\n".join(output))
                return 0
            output.append(line)
            size += len(line) + 1
    print("\n".join(output) if output else "No matching lines in the requested files and range.")
    return 0
