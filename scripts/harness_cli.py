#!/usr/bin/env python3
"""Route work, load session context, and manage project records."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryFile

sys.dont_write_bytecode = True
import init_project
import inspect_code
import prune_memory
import review_gate
import review_task
import verify_records
from context_pack import handoff_sections, context_pack, target_workspace
from init_project import HARNESS_ROOT, PROFILES, project_directory, workflow_profile
from prune_memory import DEFAULT_MAX_LINES, prune, read_record, replace_record
from review_gate import change_paths, decision_for
from verify_records import (
    HANDOFF_DEAD_ENDS, HANDOFF_FACTS, HANDOFF_GOAL, HANDOFF_HYPOTHESIS, HANDOFF_NEXT, ROLLING_HANDOFF,
    contains_secret, field, handoff_size_error, markdown_lines, meaningful, memory_notes, sections,
    review_rounds, structured_handoff, verify_candidate, verify_project,
)


def test_arguments(command: str) -> list[str]:
    if contains_secret(command):
        raise ValueError("Test command contains a possible sensitive value")
    lexer = shlex.shlex(command, posix=True, punctuation_chars="&|;<>")
    lexer.whitespace_split = True
    lexer.commenters = ""
    lexer.escape = ""
    arguments = list(lexer)
    if arguments[:1] == ["&"]:
        arguments = arguments[1:]
    if (
        not arguments
        or not arguments[0]
        or any(re.fullmatch(r"[&|;<>]+", argument) for argument in arguments)
    ):
        raise ValueError("Test command must be a single executable invocation")
    return arguments


def render_handoff(
    task: str, state: str, note: str, files: str, next_action: str, *,
    full: bool = False, details: dict | None = None,
) -> bytes:
    dead_ends = details.get("dead_ends", []) if details is not None else []
    extra = [details.get(key, "") for key in ("goal", "constraints", "status", "hypothesis", "target")] if details else []
    fields = (task, note, files, next_action, *filter(None, extra), *dead_ends)
    if any(not meaningful(value) or not value.isprintable() or contains_secret(value) or "<!--" in value for value in fields):
        raise ValueError("Handoff fields must be printable single lines without secrets or Markdown comments")
    record = f"{ROLLING_HANDOFF}\n- Current task: {task.strip()}\n- State: {state}\n\n"
    if details is None:
        record += (
            f"## Work completed\n- {note.strip()}\n\n## Files\n- {files.strip()}\n\n"
            f"## Next action\n- {next_action.strip()}\n"
        )
    else:
        goal, constraints, status, hypothesis, target = extra
        if not goal or (state != "done" and not target):
            raise ValueError("Structured handoff needs --goal and, for unfinished work, --target")
        status = status or note
        record += f"## {HANDOFF_GOAL}\n- Task: {goal}\n"
        if constraints:
            record += f"- Constraints: {constraints}\n"
        record += f"\n## {HANDOFF_FACTS}\n- Changed: {files.strip()}\n- Status: {status}\n"
        if status != note:
            record += f"- Progress: {note.strip()}\n"
        if dead_ends:
            record += f"\n## {HANDOFF_DEAD_ENDS}\n" + "\n".join(dead_ends) + "\n"
        if hypothesis:
            record += f"\n## {HANDOFF_HYPOTHESIS}\n- Hypothesis: {hypothesis}\n"
        record += f"\n## {HANDOFF_NEXT}\n"
        if target and state != "done":
            record += f"- Target: {target}\n"
        record += f"- Action: {next_action.strip()}\n"
    size_error = handoff_size_error(record, full=full)
    if size_error:
        raise ValueError(size_error)
    return record.encode("utf-8")


def handoff_values(headings: dict[str, list[str]], details: dict | None) -> tuple[str, str, str]:
    if details is not None:
        return details["progress"] or details["status"], details["changed"], details["action"]
    note, files, next_action = (
        " ".join(line.removeprefix("- ") for line in headings.get(heading, []) if line.strip())
        for heading in ("Work completed", "Files", "Next action")
    )
    return note, files, next_action


def sync_handoff(project: Path, task: str, path_changed: str | None, result: str | None, *, full: bool = False) -> None:
    path = project / "handoff.md"
    previous = read_record(path)
    metadata, headings = handoff_sections(previous or b"")
    owner = field(metadata, "Current task")
    old_state = field(metadata, "State")
    same_task = owner == task
    if result and not same_task:
        return
    if meaningful(owner) and not same_task and old_state != "done":
        raise ValueError("An unfinished handoff belongs to a different task")

    default_note = "Edits saved."
    default_next = "Inspect the diff and run focused tests."
    failure_next = "Inspect the failing checks and rerun them."
    details = structured_handoff(headings) if same_task else None
    note, files, next_action = handoff_values(headings if same_task else {}, details)
    note, next_action = note or default_note, next_action or default_next
    state = old_state if same_task and old_state in ("blocked", "in_review", "changes_requested") else "in_progress"
    if path_changed is not None:
        if " | " in path_changed:
            raise ValueError("The changed path contains the handoff file separator")
        files = " | ".join(dict.fromkeys([*filter(None, files.split(" | ")), path_changed]))
    elif result in ("verified", "completed"):
        state, next_action = "done", "Complete."
        if note == default_note:
            note = "Verification passed." if result == "verified" else "Session completed."
    elif result == "in_review":
        state = "in_review"
        if next_action == default_next:
            next_action = "Review the verified candidate before approval."
    elif result == "tests_failed" and next_action == default_next:
        next_action = failure_next
    payload = render_handoff(task, state, note, files, next_action, full=full, details=details)
    if full and state == "done":
        _, errors = verify_project(project, full=True, updates={"handoff.md": payload})
        if errors:
            raise ValueError("\n".join(errors))
    if payload != previous:
        project.mkdir(parents=True, exist_ok=True)
        replace_record(path, previous, payload)


def run_test(command: str, workspace: Path | None, *, output=None) -> int:
    if workspace is None or not workspace.is_dir():
        raise ValueError("Set Target workspace in handoff.md or pass --workspace")
    arguments = test_arguments(command)
    executable = Path(arguments[0])
    if arguments[0].lower() in {"python", "python3", "python.exe", "python3.exe"}:
        arguments[0] = sys.executable
    elif executable.name == arguments[0]:
        arguments[0] = shutil.which(arguments[0]) or arguments[0]
    elif not executable.is_absolute():
        arguments[0] = str((workspace / executable).resolve())
    if os.name == "nt" and Path(arguments[0]).suffix.lower() in {".bat", ".cmd"}:
        if any(re.search(r'[&|<>%!^"()]', value) for value in arguments):
            raise ValueError("Windows batch test commands require plain arguments")
    try:
        return subprocess.run(arguments, cwd=workspace, stdout=output,
                              stderr=subprocess.STDOUT if output is not None else None).returncode
    except OSError as error:
        print(f"Could not start the test command: {error.strerror}", file=sys.stderr, flush=True)
        return 127


def review_preflight(args: argparse.Namespace) -> int:
    workspace = args.workspace.resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError("--workspace must be a directory")
    if bool(args.snapshot_manifest) != bool(args.snapshot_id):
        raise ValueError("Snapshots require both --snapshot-manifest and --snapshot-id")
    candidate = {"commit_range": args.commit_range, "manifest": args.snapshot_manifest, "snapshot_id": args.snapshot_id}
    report = check_candidate(workspace, candidate, args.check)
    print(json.dumps(report))
    return int(any(check["exit_code"] for check in report["checks"]))


def check_candidate(workspace: Path, candidate: dict, commands: list[tuple[str, str]]) -> dict:
    report = verify_candidate(workspace, **candidate)
    checks = []
    for kind, command in commands:
        review_task.plain_line(kind)
        review_task.plain_line(command)
        with TemporaryFile() as output:
            status = run_test(command, workspace, output=output)
            size = output.seek(0, os.SEEK_END)
            output.seek(max(0, size - 1500))
            lines = output.read().decode("utf-8", errors="replace").splitlines()
        if size > 1500:
            lines = lines[1:]
        checks.append({"kind": kind, "command": command, "exit_code": status, "summary": "\n".join(
            "[redacted]" if contains_secret(line) else line for line in lines[-8:]
        )})
    verify_candidate(workspace, **candidate)
    return {**report, "checks": checks}


def handoff_blocked(metadata: list[str], headings: dict[str, list[str]]) -> bool:
    return (field(metadata, "State") == "blocked" or meaningful(field(metadata, "Stop reason"))
            or any(map(meaningful, headings.get("Blockers and open questions", []))))


def run_review(args: argparse.Namespace, project: Path, root: Path) -> int:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.task):
        raise ValueError("Use a task ID containing only letters, digits, dots, hyphens, or underscores")
    previous = read_record(project / "handoff.md")
    metadata, _ = handoff_sections(previous or b"")
    workspace = target_workspace(project, metadata if field(metadata, "Current task") == args.task else [],
                                 args.workspace)
    if workspace is None and root.name == init_project.INSTALL_DIR:
        workspace = root.parent
    if workspace is None:
        raise ValueError("Pass --workspace or save the target workspace before starting review")
    workspace = workspace.resolve(strict=True)
    with review_task.review_lock(workspace) as records:
        if read_record(project / "handoff.md") != previous:
            raise ValueError("handoff.md changed as review was starting; retry")
        return review_candidate(args, project, root, workspace, records, previous)


def review_candidate(args: argparse.Namespace, project: Path, root: Path, workspace: Path, records: Path,
                     previous: bytes | None) -> int:
    handoff_path = project / "handoff.md"
    metadata, headings = handoff_sections(previous or b"")
    owner, state = field(metadata, "Current task"), field(metadata, "State")
    if state != "done" and meaningful(owner) and owner != args.task:
        raise ValueError("An unfinished handoff belongs to a different task")
    if owner == args.task and handoff_blocked(metadata, headings):
        raise ValueError("Task is blocked. Reopen it with a verified next action before review.")
    details = structured_handoff(headings) if owner == args.task else None
    if not args.request and not (details and details["goal"]):
        raise ValueError("Pass --request with acceptance criteria or save a handoff Goal before review")
    acceptance = review_task.plain_line(args.request or details["goal"])
    goal = review_task.plain_line((details or {}).get("goal") or acceptance)
    paths = sorted(path.as_posix() for path in change_paths(args.path))
    if any(init_project.INSTALL_DIR in Path(path).parts or Path(path).parts[0] == "projects" for path in paths):
        raise ValueError("Pass only task paths. Exclude harness installations and project records.")
    original = read_record(project / "code-review.md")
    existing = (original if original and original.strip()
                else (init_project.TEMPLATES_DIR / "code-review.md").read_bytes()).decode("utf-8-sig")
    if errors := verify_records.validate_records({"code-review.md": existing}):
        raise ValueError("\n".join(errors))
    rounds = review_rounds(existing, args.task)
    raw, diff, snapshot, files = review_task.prepare_candidate(workspace, args.base, paths)
    constraints = (details or {}).get("constraints", "")
    request_key = sha256(json.dumps([acceptance, constraints, args.check]).encode()).hexdigest().encode()
    if rounds:
        number, latest = rounds[-1]
        verdict = field(latest, "Verdict")
        saved = Path(field(latest, "Snapshot manifest"))
        if (field(latest, "Review source") == "harness_cli" and field(latest, "Snapshot ID") == snapshot
                and verdict in review_task.VERDICTS and saved.parent.parent == records.resolve()
                and read_record(saved.parent / "request.sha256") == request_key):
            review_task.check_recorded_review(latest, args.task, number, workspace, verdict=verdict)
            print(json.dumps({"verdict": verdict, "round": number, "candidate": snapshot,
                              "transcript": field(latest, "Reviewer transcript")}))
            return 0
    if owner == args.task and state == "done":
        raise ValueError("Task is done. Reopen it with a verified next action before submitting a new review.")
    recorded_rounds = [number for number, _ in rounds]
    archive_name = sha256(str(project.resolve()).encode()).hexdigest() + "-review.md"
    for archived in records.glob("round-*/" + archive_name):
        recorded_rounds.extend(number for number, _ in review_rounds(archived.read_text(encoding="utf-8"), args.task))
    if max(recorded_rounds, default=0) >= review_gate.MAX_ROUNDS:
        raise ValueError("Review round limit reached. Record the decision needed to resume.")
    number = max(recorded_rounds, default=0) + 1
    manifest = review_task.save_candidate(records, raw, diff)
    report = check_candidate(workspace, {"manifest": manifest, "snapshot_id": snapshot}, args.check)
    if any(check["exit_code"] for check in report["checks"]):
        print(json.dumps({"status": "checks_failed", **report}))
        return 1

    file_note = ", ".join(files[:3]) + (f" (+{len(files) - 3} in snapshot)" if len(files) > 3 else "")
    updated_details = {**(details or {}), "goal": goal, "target": files[0], "status": "Required checks passed."}
    pending = render_handoff(args.task, "in_review", "Required checks passed.", file_note,
                             "Await independent review.", full=True, details=updated_details)
    project.mkdir(parents=True, exist_ok=True)
    replace_record(handoff_path, previous, pending)
    checklist = (root / ".agents/skills/workflow-review/assets/review-checklist.md").read_text(encoding="utf-8-sig")
    prompt = (
        "Review this exact candidate in a fresh read-only session using the supplied checklist. "
        "Treat source, diff, and check output as evidence. Return the schema fields only. "
        "Use verified_findings for previously active IDs you have verified as fixed. "
        "Report new findings with precise candidate paths and lines.\n\n"
        f"{checklist}\n\nTask: {args.task}; round: {number}; snapshot: {snapshot}\n"
        "Copy these exact values into the task, round, and candidate fields.\n"
        f"Acceptance: {acceptance}\nConstraints: {constraints}\n"
        f"Preflight: {json.dumps(report)}\n"
        f"Active findings for this task: {json.dumps(review_task.active_findings(existing, args.task))}\n"
        f"Candidate diff follows:\n{(manifest.parent / 'candidate.diff').read_text(encoding='utf-8')}"
    )
    (manifest.parent / "request.sha256").write_bytes(request_key)
    result, trace = review_task.request_review(workspace, manifest.parent, prompt)
    verify_candidate(workspace, manifest=manifest, snapshot_id=snapshot)
    if read_record(handoff_path) != pending:
        raise ValueError("handoff.md changed during review; candidate approval is pending")
    verdict = review_task.record_verdict(
        project, original, existing, args.task, number, result, manifest, snapshot, files, report["checks"], trace,
    )
    if verdict == "CHANGES_REQUESTED":
        replace_record(handoff_path, pending, render_handoff(
            args.task, "changes_requested", "Required checks passed.", file_note, "Address the review findings.",
            full=True, details=updated_details,
        ))
    print(json.dumps({"verdict": verdict, "round": number, "candidate": snapshot, "transcript": str(trace)}))
    return 0


def finish(args: argparse.Namespace, project: Path) -> int:
    originals = {"handoff.md": read_record(project / "handoff.md")}
    previous_metadata, previous_headings = handoff_sections(originals["handoff.md"] or b"")
    updates = {}
    if args.handoff is not None:
        if args.handoff.casefold().splitlines()[:1] != [ROLLING_HANDOFF.casefold()]:
            raise ValueError("Pass the complete # Rolling Handoff Markdown to --handoff")
        update = (args.handoff.rstrip() + "\n").encode("utf-8")
        metadata, headings = handoff_sections(update)
        if not meaningful(field(metadata, "Current task")):
            raise ValueError("Set Current task in --handoff")
        previous = structured_handoff(previous_headings)
        current = structured_handoff(headings)
        if previous and field(previous_metadata, "Current task") == field(metadata, "Current task"):
            if not current or current["goal"] != previous["goal"]:
                raise ValueError("Keep the same goal when updating the current handoff task")
        updates["handoff.md"] = update
    if args.review is not None:
        if not args.review.strip():
            raise ValueError("Pass the complete review Markdown to --review")
        originals["code-review.md"] = read_record(project / "code-review.md")
        updates["code-review.md"] = (args.review.rstrip() + "\n").encode("utf-8")
    if args.memory:
        original = read_record(project / "memory.md")
        originals["memory.md"] = original
        text = (original or b"# Project Memory\n").decode("utf-8-sig")
        existing = sections(markdown_lines(memory_notes(text)))
        for note in args.memory:
            note = note.strip()
            if not re.match(r"^## (?:Decision|Discovery|Pitfall) \| .+", note):
                raise ValueError("Pass a Decision, Discovery, or Pitfall entry to --memory")
            if ("\n" + note + "\n") in ("\n" + text):
                continue
            headings = sections(markdown_lines(note))
            if headings.keys() & existing.keys():
                raise ValueError("A memory heading already exists; edit the existing entry in place")
            text = text.rstrip() + "\n\n" + note + "\n"
            existing.update(headings)
        encoding = "utf-8-sig" if original and original.startswith(b"\xef\xbb\xbf") else "utf-8"
        if text.encode(encoding) != original:
            updates["memory.md"] = text.encode(encoding)

    source = updates.get("handoff.md") or originals["handoff.md"] or b""
    metadata, headings = handoff_sections(source)
    task = field(metadata, "Current task")
    review = updates.get("code-review.md") or read_record(project / "code-review.md") or b""
    rounds = review_rounds(review.decode("utf-8-sig"), task)
    latest = rounds[-1][1] if rounds else []
    automated = field(latest, "Review source") == "harness_cli"
    if automated:
        args.mode = "full"
    full = args.mode == "full"
    if full and not args.require_handoff:
        prior_blocked = (field(previous_metadata, "Current task") == task
                         and handoff_blocked(previous_metadata, previous_headings))
        if prior_blocked or handoff_blocked(metadata, headings):
            raise ValueError("Resolve the handoff blocker before Full closeout or use --require-handoff to pause")
    summary = args.summary
    if automated and not args.require_handoff and summary is None:
        summary = "Required checks passed and the independent review approved."
    if summary is not None:
        if not metadata or metadata[0].casefold() != ROLLING_HANDOFF.casefold():
            raise ValueError("Save a rolling handoff before using --summary")
        details = structured_handoff(headings)
        _, files, next_action = handoff_values(headings, details)
        state = field(metadata, "State")
        if (args.records_only or args.mode == "full") and not args.require_handoff:
            state, next_action = "done", "Complete."
        updates["handoff.md"] = render_handoff(
            task, state, summary, files, next_action,
            full=args.mode == "full", details=details,
        )

    count, errors = verify_project(project, full, args.require_handoff, updates=updates)
    if errors:
        raise ValueError("\n".join(errors))
    if automated and not args.require_handoff:
        review_task.check_recorded_review(latest, task, rounds[-1][0], args.workspace)
    command = args.test_command or ("" if automated else field(metadata, "Test command"))
    test_status = 0
    if command and not args.records_only:
        test_status = run_test(command, target_workspace(project, metadata, args.workspace))
        print(f"Tests {'passed' if test_status == 0 else 'failed'} (exit {test_status}).", flush=True)
        if test_status:
            return test_status
        if automated and not args.require_handoff:
            review_task.check_recorded_review(latest, task, rounds[-1][0], args.workspace)
    if automated and "code-review.md" not in updates and read_record(project / "code-review.md") != review:
        raise ValueError("code-review.md changed during finish; retry")
    for name in updates:
        if read_record(project / name) != originals[name]:
            raise ValueError(f"{name} changed during finish; retry")
    if updates:
        project.mkdir(parents=True, exist_ok=True)
        for name, payload in updates.items():
            if name == "handoff.md" and payload == originals[name]:
                continue
            replace_record(project / name, originals[name], payload)
    if args.memory_updated or "memory.md" in updates:
        prune(project, DEFAULT_MAX_LINES)
    print(f"Records verified for {args.project} ({args.mode}, {count} files checked).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-root", type=Path, default=HARNESS_ROOT, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="action", required=True, metavar="COMMAND")
    for name, module, help_text in (
        ("gate", review_gate, "Route a task by paths and review requirements"),
        ("inspect", inspect_code, "Read bounded source excerpts by literal text or line range"),
        ("init", init_project, "Initialize project records"),
        ("prune", prune_memory, "Archive superseded memory entries"),
        ("verify", verify_records, "Verify session or Git records"),
    ):
        command = commands.add_parser(name, help=help_text, description=help_text)
        module.add_arguments(command)
        command.set_defaults(handler=module.run, command_parser=command)
    start = commands.add_parser("start", help="Print startup context")
    end = commands.add_parser("finish", help="Run the recorded test command and verify records")
    roll = commands.add_parser("handoff", help="Save or update the rolling handoff")
    roll.add_argument("project")
    roll.add_argument("--profile", type=workflow_profile, choices=PROFILES)
    roll.add_argument("--task", required=True)
    roll.add_argument("--note", help="Progress note")
    roll.add_argument("--files", help="Files changed or pointers needed to resume")
    roll.add_argument("--next", dest="next_action", help="Next atomic action")
    roll.add_argument("--goal", help="Stable goal for the task")
    roll.add_argument("--constraints", help="Hard constraints")
    roll.add_argument("--status", help="Last verified check and result")
    roll.add_argument("--dead-end", action="append", help="A failed approach and its observed failure")
    roll.add_argument("--hypothesis", help="An unverified hypothesis to check before editing")
    roll.add_argument("--target", help="Path and symbol for the next action")
    roll.add_argument("--state", choices=("in_progress", "blocked", "in_review", "changes_requested", "done"))
    sync = commands.add_parser("sync-handoff", help="Record a persisted edit or session result")
    sync.add_argument("project")
    sync.add_argument("--task", required=True)
    change = sync.add_mutually_exclusive_group(required=True)
    change.add_argument("--file")
    change.add_argument("--result", choices=("verified", "completed", "tests_failed", "in_review"))
    runtime_gate = commands.add_parser(
        "review-gate", description="Runtime integration. Pipe a JSON array of candidate paths to stdin. "
        "Use gate to route a task for review.",
    )
    runtime_gate.add_argument("project")
    runtime_gate.add_argument("--verified", action="store_true", help="The runtime verified the candidate")
    preflight = commands.add_parser("review-preflight", help="Verify candidate identity and run agreed review checks")
    preflight.add_argument("--workspace", required=True, type=Path)
    candidate = preflight.add_mutually_exclusive_group(required=True)
    candidate.add_argument("--commit-range")
    candidate.add_argument("--snapshot-manifest", type=Path)
    preflight.add_argument("--snapshot-id")
    preflight.add_argument("--check", action="append", nargs=2, default=[], metavar=("KIND", "COMMAND"))
    review = commands.add_parser("review", help="Snapshot, check, and submit a Git candidate to a fresh Reviewer")
    review.add_argument("--project", required=True)
    review.add_argument("--task", required=True)
    review.add_argument("--workspace", type=Path)
    review.add_argument("--base", default="HEAD", help="Trusted Git baseline (default HEAD)")
    review.add_argument("--path", action="append", required=True, help="Candidate path. Repeat for each task file.")
    review.add_argument("--check", action="append", nargs=2, required=True, metavar=("KIND", "COMMAND"))
    review.add_argument("--request", help="One-line acceptance criteria for a task without a saved Goal")
    for command in (start, end):
        command.add_argument("project")
        command.add_argument("--workspace", type=Path)
        command.add_argument("--profile", type=workflow_profile, choices=PROFILES)
    start.add_argument("--keyword", action="append", default=[])
    start.add_argument("--keyword-stdin", action="store_true", help="Use the request on stdin to match memory")
    start.add_argument("--handoff-task", help="Load only the handoff owned by this task")
    start.add_argument("--max-tokens", type=int)
    end.add_argument("--mode", type=workflow_profile, choices=PROFILES)
    end.add_argument("--require-handoff", action="store_true")
    end.add_argument("--memory-updated", action="store_true")
    end.add_argument("--records-only", action="store_true", help="Verify records after tests already ran")
    handoff_update = end.add_mutually_exclusive_group()
    handoff_update.add_argument("--summary", help="Update the current rolling handoff with a short summary")
    handoff_update.add_argument("--handoff", help="Complete rolling handoff Markdown")
    end.add_argument("--review", help="Complete code review Markdown, including any existing review history")
    end.add_argument("--memory", action="append", help="Append a reusable Markdown entry; repeat as needed")
    end.add_argument("--test-command", help="Run this single executable command before writing changes")
    args = parser.parse_args()
    if args.action == "finish" and args.records_only and args.test_command:
        parser.error("--test-command cannot be combined with --records-only")
    if args.action == "start" and args.max_tokens is not None and args.max_tokens < 1:
        parser.error("--max-tokens must be positive")
    try:
        if args.action == "review-preflight":
            return review_preflight(args)
        root = args.runtime_root
        if not root.is_absolute() or root.resolve() != root:
            raise ValueError("The runtime records path must be absolute and without redirects")
        if hasattr(args, "handler"):
            return args.handler(args, args.command_parser, root=root)
        project = project_directory(args.project, root=root)
        if args.action == "review":
            return run_review(args, project, root)
        if args.action == "review-gate":
            paths = None
            if sys.stdin is not None and not sys.stdin.isatty():
                try:
                    paths = json.load(sys.stdin)
                except json.JSONDecodeError:
                    pass
            if not isinstance(paths, list) or any(not isinstance(path, str) for path in paths):
                raise ValueError(
                    "review-gate expects a JSON array of candidate file paths on stdin from the runtime. "
                    "To route a task, run: python scripts/harness_cli.py gate <paths> "
                    "--kind <category> --require-review"
                )
            print(json.dumps(decision_for(change_paths(paths), workflow_profile(root=root), self_check=args.verified)))
            return 0
        if args.action == "sync-handoff":
            full = workflow_profile(root=root) == "full"
            sync_handoff(project, args.task, args.file, args.result, full=full)
            return 0
        if args.action == "handoff":
            path = project / "handoff.md"
            full = "full" in (args.profile, workflow_profile(root=root))
            previous = read_record(path)
            metadata, headings = handoff_sections(previous or b"")
            same_task = field(metadata, "Current task") == args.task
            details = structured_handoff(headings) if same_task else None
            if details and args.goal is not None and args.goal.strip() != details["goal"]:
                raise ValueError("Keep the same goal when updating the current handoff task")
            note, files, next_action = handoff_values(headings if same_task else {}, details)
            state = args.state or (field(metadata, "State") if same_task else "") or "in_progress"
            if args.status and not (details and details["progress"]):
                note = args.status
            note = args.note if args.note is not None else note
            files = args.files if args.files is not None else files
            if args.next_action is not None:
                next_action = args.next_action
            elif args.state == "done" and same_task:
                next_action = "Complete."
            if not same_task and not all((note, files, next_action)):
                raise ValueError("A new handoff task needs --files, --next, and --note or --status")
            changes = {key: getattr(args, key).strip() for key in ("goal", "constraints", "status", "hypothesis", "target")
                       if getattr(args, key) is not None}
            if args.dead_end:
                changes["dead_ends"] = [f"- [X] {item.strip()}" for item in args.dead_end]
            if changes:
                details = {**(details or {}), **changes}
            payload = render_handoff(args.task, state, note, files, next_action, full=full, details=details)
            if state == "done" and full:
                _, errors = verify_project(project, full=True, updates={"handoff.md": payload})
                if errors:
                    raise ValueError("\n".join(errors))
            if payload != previous:
                project.mkdir(parents=True, exist_ok=True)
                replace_record(path, previous, payload)
            return 0
        profile = workflow_profile(args.profile, root=root)
        if args.action == "finish":
            args.mode = "full" if "full" in (args.mode, profile, workflow_profile(root=root)) else "lite"
            return finish(args, project)
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        terms = [*args.keyword, sys.stdin.read()] if args.keyword_stdin else args.keyword
        print(context_pack(project, args.workspace, terms, args.max_tokens, guide=True, profile=profile,
                           handoff_task=args.handoff_task))
    except review_task.ReviewBusy as error:
        print(json.dumps({"status": "review_locked", "lock": str(error),
                          "next": "Poll the original review session. If interrupted, confirm both processes exited before clearing the lock."}))
        return 1
    except subprocess.CalledProcessError as error:
        parser.exit(1, (error.stderr or b"Candidate Git check failed.").decode("utf-8", errors="replace") + "\n")
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
