#!/usr/bin/env python3
"""Decide whether a task needs formal review or has reached its review limit."""

import argparse
from collections.abc import Iterable
import json
import shlex
from pathlib import Path, PurePosixPath, PureWindowsPath
import sys

sys.dont_write_bytecode = True
from init_project import HARNESS_ROOT, INSTALL_DIR, PROFILES, project_directory, workflow_profile


MAX_ROUNDS = 2
MAX_LITE_FILES = 20
TRACKING_FILES = 9
REQUIRED_KINDS = ("data", "schema", "architecture", "security", "infra", "concurrency")
SELF_CHECK_KINDS = ("logic", "api")
LIGHTWEIGHT_KINDS = ("docs", "typo", "format")


def project_context(
    project: Path, paths: set[PurePosixPath], terms: list[str], resume: bool, task: str,
) -> tuple[list[str], str]:
    from context_pack import (
        AUTO_MEMORY_BUDGET, inline_memory, matching_handoff, memory_matches, memory_outline,
    )
    from prune_memory import read_record
    from verify_records import markdown_lines, memory_notes, sections

    query = " ".join([*terms, *(path.as_posix() for path in paths)])
    text = (read_record(project / "memory.md") or b"").decode("utf-8-sig") if query else ""
    memory = sections(markdown_lines(memory_notes(text)))
    matches = memory_matches(memory, query, project=project.name)
    context = ""
    if matches:
        suffix = f"\n+{len(matches) - 2} additional matches in memory.md" if len(matches) > 2 else ""
        context = inline_memory(matches[:2], memory, AUTO_MEMORY_BUDGET - len(suffix))
        context = context + suffix if context else memory_outline(matches, AUTO_MEMORY_BUDGET, 2)
    reasons = []
    if resume or matching_handoff(project, task):
        reasons.append("resume")
    return reasons, context


def decision_for(
    paths: set[PurePosixPath], profile: str, kinds: Iterable[str] = (), *, self_check: bool = False,
    require_review: bool = False, submitted_rounds: int = 0,
) -> dict:
    kinds = set(kinds)
    reasons = [kind for kind in REQUIRED_KINDS if kind in kinds]
    if len(paths) > MAX_LITE_FILES:
        reasons.append("multiple_files")
    if profile == "full" or require_review or submitted_rounds:
        reasons.append("formal_review_required")

    if not reasons:
        if not paths:
            reasons.append("unknown_scope")
        elif not kinds:
            reasons.append("unclassified_change")
        elif kinds.intersection(SELF_CHECK_KINDS) and not self_check:
            reasons.append("self_check_required")
        elif kinds <= set(LIGHTWEIGHT_KINDS) and "docs" in kinds and any(
            path.suffix.lower() != ".md" for path in paths
        ):
            reasons.append("change_not_confirmed_cosmetic")

    if reasons and submitted_rounds >= MAX_ROUNDS:
        decision = "blocked"
        reasons.append("round_limit_reached")
    else:
        decision = "review" if reasons else "lightweight"
    result = {
        "decision": decision,
        "workflow": "lite" if decision == "lightweight" else "full",
        "reasons": reasons,
        "file_count": len(paths),
        "submitted_rounds": submitted_rounds,
        "max_rounds": MAX_ROUNDS,
    }
    if decision == "lightweight":
        last_file = TRACKING_FILES - 1 if len(paths) < TRACKING_FILES else MAX_LITE_FILES
        result["reuse_policy"] = f"VALID_DO_NOT_RERUN_UNLESS_FILES_GT_{last_file}_OR_NEW_MODULE"
    return result


def change_paths(values: Iterable[str]) -> set[PurePosixPath]:
    paths = {PurePosixPath(path.replace("\\", "/")) for path in values}
    if any(path.is_absolute() or PureWindowsPath(path).drive or ".." in path.parts or not path.parts for path in paths):
        raise ValueError("use workspace-relative file paths without parent references")
    return paths


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("paths", nargs="*", help="Workspace-relative paths changed by the task")
    parser.add_argument("--profile", type=workflow_profile, choices=PROFILES)
    parser.add_argument("--project", help="Check whether the task needs project records")
    parser.add_argument("--keyword", action="append", default=[], help="Current task or module terms")
    parser.add_argument("--resume", action="store_true", help="Resume the same task from a previous session")
    parser.add_argument("--task", default="", help="Current task ID for matching an existing handoff")
    parser.add_argument(
        "--kind", choices=REQUIRED_KINDS + SELF_CHECK_KINDS + LIGHTWEIGHT_KINDS,
        type=lambda kind: "logic" if kind in ("bug", "bugfix", "bug/logic") else kind, action="append", default=[],
        help="Change category. Repeat when more than one applies. bug, bugfix, and bug/logic are aliases for logic.",
    )
    parser.add_argument("--self-check", action="store_true", help="The task has clear automated checks")
    parser.add_argument("--require-review", action="store_true", help="Require a formal review")
    parser.add_argument("--auto-start", action="store_true", help="Return compact startup context for tracked work")
    parser.add_argument("--workspace", type=Path, help="Target workspace for startup context")
    parser.add_argument(
        "--submitted-rounds", type=int, default=0, help="Rounds already submitted for this task",
    )


def run(args: argparse.Namespace, parser: argparse.ArgumentParser, *, root: Path = HARNESS_ROOT) -> int:
    if args.submitted_rounds < 0:
        parser.error("--submitted-rounds must be non-negative")
    if (args.keyword or args.resume or args.task) and not args.project:
        parser.error("--keyword, --task, and --resume require --project")

    try:
        paths = change_paths(args.paths)
        profile = workflow_profile(args.profile, root=root)
        project = project_directory(args.project, root=root) if args.project else None
        result = decision_for(paths, profile, args.kind, self_check=args.self_check,
                              require_review=args.require_review, submitted_rounds=args.submitted_rounds)
        if result["reasons"] in (["unclassified_change"], ["self_check_required"]):
            missing_kind = result["reasons"] == ["unclassified_change"]
            print(json.dumps({
                "decision": "needs_kind" if missing_kind else "needs_self_check",
                "track_records": False,
                "memory_checked": False,
                "memory_context": "",
                "next": ("Rerun gate with --kind <category>. For a bug, use --kind bug."
                         if missing_kind else
                         "Identify targeted tests, then rerun with --self-check for low-risk work. "
                         "Use --require-review if core coverage is uncertain."),
            }))
            return 2
        tracking, memory = (
            project_context(project, paths, args.keyword, args.resume, args.task) if project else ([], "")
        )
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    if len(paths) >= TRACKING_FILES:
        tracking.append("multiple_files")
    if result["decision"] != "lightweight":
        tracking.append("formal_review")
    result.update(profile=profile, track_records=bool(tracking), record_reasons=tracking,
                  memory_checked=bool(args.project), memory_context=memory)
    if result["decision"] == "lightweight" and not tracking:
        result["next"] = (
            "Skip skill reads and records. Reproduce and edit. Run the focused test and inspect the final scoped diff together once. "
            "Check normal input and an interacting boundary against the caller's contract."
        )
    if args.auto_start and tracking and result["decision"] != "blocked":
        from context_pack import handoff_context, handoff_sections, limit, target_workspace
        from prune_memory import read_record
        from verify_records import field

        if project is None:
            parser.error("Tracked --auto-start requires --project")
        try:
            metadata, _ = handoff_sections(read_record(project / "handoff.md") or b"")
            task = args.task or (field(metadata, "Current task") if args.resume else "")
            workspace = target_workspace(project, metadata if task else [], args.workspace)
            if workspace is None and root.name == INSTALL_DIR:
                workspace = root.parent
            full = result["decision"] == "review"
            cli = shlex.join(["python", str(root / "scripts/harness_cli.py")])
            review = shlex.join(["--project", args.project, "--task", task or "<task-id>"])
            result["startup"] = {
                "workspace": str(workspace.resolve()) if workspace else None,
                "handoff_path": str(project / "handoff.md"),
                "handoff": {key: limit(value, 180) for key, value in handoff_context(project, task).items()},
                "checklist": [
                    "Reproduce, edit, and inspect the diff. Use review for final required checks in Full.",
                    (f'Run {cli} review {review} --request "<criteria>" '
                     '--path <file> --check <kind> "<command>". Repeat paths and required checks. '
                     "Poll a running command using its original session handle. Use --base for a different baseline. "
                     f"After APPROVED use the same CLI: finish {shlex.quote(args.project)}."
                     if full else "Batch tests and diff inspection. Save a handoff if pausing and run finish."),
                ],
            }
        except (OSError, ValueError, RuntimeError) as error:
            parser.error(str(error))
    print(json.dumps(result))
    return 1 if result["decision"] == "blocked" else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    return run(parser.parse_intermixed_args(), parser)


if __name__ == "__main__":
    raise SystemExit(main())
