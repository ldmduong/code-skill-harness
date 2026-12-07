"""Prepare and record a fresh, read-only review of a scoped Git candidate."""

from contextlib import contextmanager
from datetime import date
from difflib import unified_diff
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
from tempfile import mkdtemp

from init_project import TEMPLATES_DIR
from prune_memory import replace_record
from verify_records import candidate_path, contains_secret, field, git, validate_records, verify_candidate


SEVERITIES = ("Critical", "High", "Medium", "Low", "Nit")
FINDING = re.compile(r"^#### (CR-\d+) · (\w+) · (\w+)(\r?\n)", re.M)


def object_schema(properties: dict) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


TEXT = {"type": "string"}
VERDICTS = ("APPROVED", "CHANGES_REQUESTED")
SCHEMA = object_schema({
    "task": TEXT, "round": {"type": "integer"}, "candidate": TEXT,
    "verdict": {"type": "string", "enum": list(VERDICTS)},
    "summary": TEXT,
    "verified_findings": {"type": "array", "items": TEXT},
    "findings": {"type": "array", "items": object_schema({
        "severity": {"type": "string", "enum": list(SEVERITIES)},
        "path": TEXT, "line": {"type": "integer"}, "issue": TEXT, "suggested_fix": TEXT,
    })},
})


class ReviewBusy(Exception):
    pass


@contextmanager
def review_lock(workspace: Path):
    if Path(os.fsdecode(git(workspace, "rev-parse", "--show-toplevel")).strip()).resolve() != workspace:
        raise ValueError("Review --workspace must be the Git checkout root")
    records = Path(os.fsdecode(git(workspace, "rev-parse", "--absolute-git-dir")).strip()) / "skill-harness-review"
    records.mkdir(exist_ok=True)
    lock = records / "review.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ReviewBusy(lock) from None
    try:
        yield records
    finally:
        lock.rmdir()


def prepare_candidate(workspace: Path, revision: str, paths: list[str]) -> tuple[bytes, str, str, list[str]]:
    base = git(workspace, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}").decode().strip()
    git(workspace, "diff", "--check", base, "--", *paths)
    entries, diff = [], []
    for relative in paths:
        target = candidate_path(workspace, relative)
        listing = git(workspace, "ls-tree", "-z", base, "--", relative)
        mode = listing.partition(b" ")[0]
        if mode not in (b"", b"100644", b"100755"):
            raise ValueError("Automated review accepts regular files. Use manual preflight for other file types.")
        before = git(workspace, "cat-file", "blob", f"{base}:{relative}") if listing else None
        try:
            info = target.lstat()
        except FileNotFoundError:
            after = None
        else:
            if not stat.S_ISREG(info.st_mode):
                raise ValueError("Automated review accepts regular files. Use manual preflight for other file types.")
            after = target.read_bytes()
        if before == after and (before is None or os.name == "nt" or
                                (mode == b"100755") == bool(info.st_mode & 0o111)):
            continue
        flags = ("deleted" if after is None else "added" if before is None else "modified")
        diff.append(f"\n### {relative} ({flags}, base mode {mode.decode() or 'absent'})\n")
        try:
            left, right = ((data or b"").decode("utf-8") for data in (before, after))
        except UnicodeDecodeError as error:
            raise ValueError("Use manual review for binary or non-UTF-8 candidates") from error
        if b"\0" in (before or b"") or b"\0" in (after or b""):
            raise ValueError("Use manual review for binary candidates")
        if "\n" in left and "\r" not in left and "\r\n" in right and "\n" not in right.replace("\r\n", ""):
            diff.append("Line endings changed from LF to CRLF; diff shown with LF.\n")
            right = right.replace("\r\n", "\n")
        diff.extend(unified_diff(left.splitlines(keepends=True), right.splitlines(keepends=True),
                                 fromfile="a/" + relative, tofile="b/" + relative))
        entry = {"path": relative, "before": {"kind": "absent", "revision": base}, "after": {"kind": "absent"}}
        if before is not None:
            entry["before"].update(kind="file", sha256=sha256(before).hexdigest(), mode=int(mode, 8) & 0o777)
        if after is not None:
            entry["after"].update(kind="file", sha256=sha256(after).hexdigest(), mode=stat.S_IMODE(info.st_mode))
        entries.append(entry)
    if not entries:
        raise ValueError("The submitted paths contain no changes against the selected base")
    patch = "".join(diff)
    if any(contains_secret(line) for line in patch.splitlines()):
        raise ValueError("Candidate diff contains a possible sensitive value")
    raw = json.dumps({"workspace": str(workspace), "files": entries}, indent=2).encode()
    return raw, patch, "sha256:" + sha256(raw).hexdigest(), [entry["path"] for entry in entries]


def save_candidate(records: Path, raw: bytes, patch: str) -> Path:
    bundle = Path(mkdtemp(prefix="round-", dir=records)).resolve()
    manifest = bundle / "manifest.json"
    manifest.write_bytes(raw)
    (bundle / "candidate.diff").write_bytes(patch.encode())
    return manifest


def request_review(workspace: Path, bundle: Path, prompt: str) -> tuple[dict, Path]:
    executable = shutil.which("codex")
    if not executable:
        raise ValueError("Codex CLI is unavailable. The independent review remains pending.")
    schema = bundle / "verdict-schema.json"
    schema.write_bytes(json.dumps(SCHEMA).encode())
    verdict = bundle / "verdict.json"
    trace = bundle / "records" / "reviewer-trace.jsonl"
    trace.parent.mkdir()
    command = [executable, "-a", "never", "exec", "--ignore-user-config", "--ephemeral", "--json",
               "--sandbox", "read-only", "-c", 'web_search="disabled"',
               "--output-schema", str(schema), "--output-last-message", str(verdict), "-"]
    if os.name == "nt" and Path(executable).suffix.lower() in {".bat", ".cmd"} and any(
        re.search(r'[&|<>%!^"()]', argument) for argument in (executable, str(schema), str(verdict))
    ):
        raise ValueError("Use the native Codex executable for review paths with Windows batch metacharacters")
    with trace.open("xb") as output, (trace.parent / "reviewer-stderr.log").open("xb") as errors:
        with subprocess.Popen(command, cwd=workspace, stdin=subprocess.PIPE, stdout=output, stderr=errors) as reviewer:
            try:
                reviewer.communicate(prompt.encode(), timeout=600)
            except BaseException as error:
                reviewer.kill()
                reviewer.wait()
                if isinstance(error, subprocess.TimeoutExpired):
                    raise ValueError(f"Reviewer timed out. Trace: {trace}") from error
                raise
    if reviewer.returncode or not verdict.is_file() or not completed_trace(trace):
        raise ValueError(f"Reviewer did not return a completed verdict. Trace: {trace}")
    result = json.loads(verdict.read_bytes())
    if not isinstance(result, dict):
        raise ValueError("Reviewer verdict must be a JSON object")
    return result, trace


def completed_trace(path: Path) -> bool:
    with path.open(encoding="utf-8") as stream:
        return any(json.loads(line).get("type") == "turn.completed" for line in stream if line.strip())


def plain_line(value: object) -> str:
    if (not isinstance(value, str) or not value.strip() or not value.isprintable()
            or "<!--" in value or contains_secret(value)):
        raise ValueError("Reviewer fields must be printable single lines without sensitive values")
    return value.strip()


def active_findings(review: str, task: str) -> dict[str, tuple[str, str]]:
    review = review.split("## Review rounds", 1)[0]
    entries = list(FINDING.finditer(review))
    active = {}
    for index, match in enumerate(entries):
        end = entries[index + 1].start() if index + 1 < len(entries) else len(review)
        detail = review[match.end():end].strip()
        if match[3] in {"open", "fixed", "disputed"} and field(detail.splitlines(), "Task") == task:
            active[match[1]] = (match[2], detail)
    return active


def record_verdict(project: Path, original: bytes | None, review: str, task: str, round_number: int,
                   result: dict, manifest: Path, snapshot: str, paths: list[str], checks: list[dict],
                   trace: Path) -> str:
    verdict = result.get("verdict")
    identity = (result.get("task"), result.get("round"), result.get("candidate"))
    if type(result.get("round")) is not int or identity != (task, round_number, snapshot):
        raise ValueError("Reviewer verdict does not identify the submitted task, round, and snapshot")
    summary = plain_line(result.get("summary"))
    findings, verified = result.get("findings"), result.get("verified_findings")
    if verdict not in VERDICTS or not isinstance(findings, list) or not isinstance(verified, list):
        raise ValueError("Reviewer returned an invalid verdict or findings")
    active = active_findings(review, task)
    verified_ids = set(map(plain_line, verified))
    if verified_ids - active.keys():
        raise ValueError("Reviewer marked unknown or closed findings verified")
    next_id = max((int(match[1][3:]) for match in FINDING.finditer(review)), default=0)
    rows, entries = [], []
    for finding in findings:
        if not isinstance(finding, dict):
            raise ValueError("Reviewer findings must identify a candidate file and line")
        level, path, line = finding.get("severity"), finding.get("path"), finding.get("line")
        if level not in SEVERITIES or path not in paths or type(line) is not int or line < 1:
            raise ValueError("Reviewer findings must identify a candidate file and line")
        issue, fix = plain_line(finding.get("issue")), plain_line(finding.get("suggested_fix"))
        next_id += 1
        finding_id = f"CR-{next_id:03d}"
        active[finding_id] = (level, issue)
        rows.append(f"| {finding_id} | {task} | {level} | open | {issue.replace('|', '／')} |")
        entries.append(f"#### {finding_id} · {level} · open\n- **Task:** {task}\n"
                       f"- **File:** {path}:{line}\n- **Issue:** {issue}\n- **Suggested fix:** {fix}\n")
    for finding_id in verified_ids:
        active.pop(finding_id)
        review = re.sub(rf"^#### {finding_id} · (\w+) · \w+", rf"#### {finding_id} · \1 · verified", review, flags=re.M)
        review = re.sub(rf"^\|\s*{finding_id}\s*\|.*\r?\n", "", review, flags=re.M)
    if verdict == "APPROVED" and any(level in {"Critical", "High"} for level, _ in active.values()):
        raise ValueError("Reviewer approval leaves a Critical or High finding unresolved")
    history = review.split("## Review rounds", 1)
    if len(history) != 2 or "## Active findings" not in history[0]:
        raise ValueError("code-review.md is missing its required review sections")
    findings_section, rounds = history
    if rows:
        first_finding = FINDING.search(findings_section)
        offset = first_finding.start() if first_finding else len(findings_section)
        findings_section = (findings_section[:offset].rstrip() + "\n" + "\n".join(rows) + "\n\n"
                            + findings_section[offset:] + "\n".join(entries) + "\n")
    evidence = "; ".join(f"{check['kind']} `{check['command']}` passed" for check in checks)
    entry = (
        f"### Review {task} · Round {round_number} · {date.today().isoformat()}\n"
        f"- **Review mode:** independent\n- **Review source:** harness_cli\n"
        f"- **Snapshot ID:** {snapshot}\n- **Snapshot manifest:** {manifest}\n"
        f"- **Reviewer transcript:** {trace}\n- **Reviewer transcript SHA-256:** {sha256(trace.read_bytes()).hexdigest()}\n"
        f"- **Reviewer verdict SHA-256:** {sha256((manifest.parent / 'verdict.json').read_bytes()).hexdigest()}\n"
        f"- **Test evidence:** {evidence}\n- **Verdict:** {verdict}\n- **Summary:** {summary}\n"
        f"- **Verified findings:** {', '.join(sorted(verified_ids)) or 'None'}\n- **Reopened findings:** None\n"
    )
    # Keep unresolved findings across tasks; resolved details remain in the audit bundle.
    findings_section = re.sub(
        r"^#### CR-\d+ · \w+ · (?:verified|closed)\r?\n.*?(?=^#### |\Z)",
        "", findings_section, flags=re.M | re.S,
    )
    updated = findings_section.rstrip() + "\n\n## Review rounds\n\n" + entry
    if errors := validate_records({"code-review.md": updated}):
        raise ValueError("\n".join(errors))
    (manifest.parent / "previous-review.md").write_bytes(original or b"")
    archive_name = sha256(str(project.resolve()).encode()).hexdigest() + "-review.md"
    (manifest.parent / archive_name).write_bytes(updated.encode())
    replace_record(project / "code-review.md", original, updated.encode())
    return verdict


def check_recorded_review(lines: list[str], task: str, round_number: int, workspace: Path | None = None,
                          *, verdict: str = "APPROVED") -> None:
    manifest = Path(field(lines, "Snapshot manifest"))
    trace = Path(field(lines, "Reviewer transcript"))
    expected = field(lines, "Reviewer transcript SHA-256")
    if (not manifest.is_absolute() or trace != manifest.parent / "records/reviewer-trace.jsonl"
            or not re.fullmatch(r"[0-9a-f]{64}", expected)
            or not trace.is_file() or sha256(trace.read_bytes()).hexdigest() != expected
            or not completed_trace(trace)):
        raise ValueError("Full closeout requires the saved, unchanged Reviewer transcript")
    output = (manifest.parent / "verdict.json").read_bytes()
    if sha256(output).hexdigest() != field(lines, "Reviewer verdict SHA-256"):
        raise ValueError("Saved Reviewer verdict no longer matches the review record")
    result = json.loads(output)
    if not isinstance(result, dict) or any(
        result.get(key) != value for key, value in {
            "task": task, "round": round_number, "candidate": field(lines, "Snapshot ID"), "verdict": verdict,
        }.items()
    ):
        raise ValueError("Saved Reviewer verdict does not match the task, round, and candidate")
    data = json.loads(manifest.read_bytes())
    if not isinstance(data, dict) or not isinstance(data.get("workspace"), str) or not Path(data["workspace"]).is_absolute():
        raise ValueError("The reviewed snapshot has no valid workspace")
    saved_workspace = Path(data["workspace"]).resolve()
    if workspace is not None and workspace.resolve() != saved_workspace:
        raise ValueError("Full closeout workspace does not match the reviewed candidate")
    verify_candidate(saved_workspace, manifest=manifest, snapshot_id=field(lines, "Snapshot ID"))
