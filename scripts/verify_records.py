#!/usr/bin/env python3
"""Check project records before closing a Skill-harness session."""

import argparse
import re
import sys

# Keep verification read-only even when importing the shared path validator.
sys.dont_write_bytecode = True
from init_project import project_directory


STATES = {"todo", "in_progress", "in_review", "changes_requested", "blocked", "done"}
SECRET_MARKERS = re.compile(
    r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----"
    r"|\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|(?:AKIA|ASIA)[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{12,}"
    r"|sk-(?:proj-|ant-)?[A-Za-z0-9_-]{24,}"
    r"|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)\b"
)
SECRET_ASSIGNMENT = re.compile(
    r"^\s*(?:[-*+]\s+)?(?:export\s+)?[\"'`*]*[\w.-]*"
    r"(?:password|passwd|secret|token|api[_-]?key)[\"'`*]*\s*[:=]\s*\**\s*"
    r"(\"[^\"]+\"|'[^']+'|`[^`]+`|[^\s,]+),?(?:\s+#.*)?\s*$", re.I,
)


def markdown_lines(text: str) -> list[str]:
    lines = []
    fence = ""
    for line in re.sub(r"<!--.*?(?:-->|\Z)", "", text, flags=re.S).splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            lines.append(line)
    return lines


def sections(lines: list[str]) -> dict[str, list[str]]:
    result = {}
    body = []
    for line in lines:
        match = re.match(r"^\s*##\s+(.+?)\s*#*\s*$", line)
        if match:
            body = result.setdefault(match[1], [])
        else:
            body.append(line)
    return result


def field(lines: list[str], label: str) -> str:
    pattern = re.compile(
        rf"^\s*(?:[-*+]\s+)?\**{re.escape(label)}\**:\**\s*(.*)$", re.I,
    )
    for line in lines:
        match = pattern.match(line)
        if match:
            return match[1].strip().strip("`").strip()
    return ""


def meaningful(value: str) -> bool:
    value = re.sub(r"^\s*(?:[-*+] |\d+[.)] )(?:\[[ xX]\]\s*)?", "", value)
    value = value.strip().strip("`*").strip()
    return bool(value) and not re.fullmatch(
        r"#+\s+.*|<[^>]+>|\[[^]]+\]|none\.?|n/?a\.?|todo(?:\s*[:.].*)?|"
        r"tbd\.?|[-–—]+|no (?:follow-up|next action)\b.*",
        value, re.I,
    )


def contains_secret(line: str) -> bool:
    if SECRET_MARKERS.search(line):
        return True
    match = SECRET_ASSIGNMENT.match(line)
    if not match:
        return False
    value = match[1].strip("\"'`")
    return not re.fullmatch(
        r"<[^>]+>|\$\{[^}]+\}|\$[A-Za-z_]+|\*+|x+|redacted|placeholder|example|changeme|none|null|"
        r"(?:your|example|dummy)[_-][\w-]+",
        value, re.I,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="Project slug, for example my-app")
    parser.add_argument("--mode", choices=("full", "fast-track"), default="full")
    args = parser.parse_args()
    try:
        project = project_directory(args.project)
    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))
    if not project.is_dir():
        parser.error("project directory does not exist")

    errors = []
    records = {}
    required = {"checkpoint.md", "handoff.md"} if args.mode == "full" else set()
    optional = ("code-review.md", "memory.md") if required else ("checkpoint.md", "memory.md")
    for name in (*sorted(required), *optional):
        path = project / name
        if path.is_symlink():
            errors.append(f"{name}: expected a regular file")
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
        except FileNotFoundError:
            if name in required:
                errors.append(f"{name}: missing required record")
            continue
        except (OSError, UnicodeError):
            errors.append(f"{name}: could not read a UTF-8 record")
            continue
        lines = markdown_lines(text)
        records[name] = lines
        if not lines or not re.match(r"^#\s+\S", next((line for line in lines if line.strip()), "")):
            errors.append(f"{name}: missing top-level heading")
        if name == "memory.md":
            for number, line in enumerate(text.splitlines(), 1):
                if contains_secret(line):
                    errors.append(f"memory.md:{number}: possible sensitive value; review and redact")

    task = ""
    if "checkpoint.md" in records:
        lines = records["checkpoint.md"]
        task = field(lines, "Current task")
        criteria = sections(lines).get("Acceptance criteria", [])
        has_criteria = any(map(meaningful, criteria))
        if required or task or has_criteria:
            if not meaningful(task):
                errors.append("checkpoint.md: missing Current task")
            if not has_criteria:
                errors.append("checkpoint.md: fill in the Acceptance criteria section for the current task")

    if "handoff.md" in records:
        lines = records["handoff.md"]
        handoff_task = field(lines, "Current task")
        state = field(lines, "State").lower()
        if not meaningful(handoff_task):
            errors.append("handoff.md: missing Current task")
        elif meaningful(task) and task != handoff_task:
            errors.append("handoff.md: Current task differs from the checkpoint")
        if state not in STATES:
            errors.append("handoff.md: missing or invalid State")
        if state != "done" and not any(map(meaningful, sections(lines).get("Next action", []))):
            errors.append("handoff.md: add a Next action for unfinished work")

    if "code-review.md" in records:
        review = sections(records["code-review.md"])
        for heading in ("Active findings", "Review rounds"):
            if heading not in review:
                errors.append(f"code-review.md: missing {heading} section")

    for number, (heading, lines) in enumerate(sections(records.get("memory.md", [])).items(), 1):
        if not re.fullmatch(r"(?:Decision|Discovery|Pitfall)\s*\|\s*\S.*", heading):
            errors.append(f"memory.md: entry {number} needs a type and topic heading")
        for label in ("Takeaway", "Applies when", "Evidence"):
            if not meaningful(field(lines, label)):
                errors.append(f"memory.md: entry {number} is missing {label}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Records verified for {args.project} ({args.mode}, {len(records)} files checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
