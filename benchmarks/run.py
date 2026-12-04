#!/usr/bin/env python3
"""Run paired agent trials or independently grade submitted benchmark workspaces."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "scripts"))
from init_project import PROFILES, project_directory
from verify_records import verify_project


CASES = {
    "stock-reservation": ("STOCK-RESERVATION-01", ("stock_reservation.py",), "fail"),
    "export-retry": ("EXPORT-RETRY-01", ("export_retry.py",), "fail"),
    "invoice-summary": ("INVOICE-SUMMARY-01", ("sample_cases.py", "invoice-summary"), "fail"),
    "activity-refactor": ("ACTIVITY-REFACTOR-01", ("sample_cases.py", "activity-refactor"), "pass"),
}
VARIANTS = ("direct", "harness")


def fixture(case: str) -> Path:
    return ROOT / "fixtures" / case


def task_prompt(case: str) -> str:
    case_id = CASES[case][0]
    document = (ROOT / "cases.md").read_text(encoding="utf-8")
    section = document.split(f"### {case_id}\n", 1)[1].split("\n### ", 1)[0]
    prompt = section.split("```text\n", 1)[1].split("\n```", 1)[0]
    prompt = re.sub(r" Use D:/Agent_Harness/coding-agent-py/\.venv/Scripts/python\.exe[^.]*\.", "", prompt)
    return prompt + "\nUse the Python interpreter on this host and work only in the assigned directory.\n"


def file_hashes(target: Path) -> dict[str, str]:
    return {path.relative_to(target).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in sorted(target.rglob("*")) if path.is_file()}


def grade(case: str, target: Path, *, reference: bool = False) -> dict:
    name, *args = CASES[case][1]
    command = [sys.executable, "-I", "-B", str(ROOT / "graders" / name), *args, str(target)]
    if reference:
        command.append("--use-reference")
    started = perf_counter()
    try:
        result = subprocess.run(command, cwd=target, capture_output=True, encoding="utf-8",
                                errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"status": "error", "detail": str(error), "grade_seconds": perf_counter() - started}
    try:
        evidence = json.loads(result.stdout)
    except ValueError:
        evidence = None
    if result.returncode not in (0, 1) or not isinstance(evidence, dict):
        return {"status": "error", "detail": result.stderr[-2000:], "exit_code": result.returncode,
                "grade_seconds": perf_counter() - started}
    return {"status": "pass" if result.returncode == 0 else "fail", "grade_seconds": perf_counter() - started,
            "evidence": evidence}


def submitted(case: str, source: Path) -> dict:
    with TemporaryDirectory(prefix="skill-eval-") as directory:
        target = Path(directory) / "submission"
        try:
            shutil.copytree(source, target, symlinks=True, ignore=shutil.ignore_patterns(
                ".git", ".agents", ".claude", ".github", ".skill-harness", "__pycache__", ".venv",
            ))
        except OSError as error:
            return {"status": "error", "detail": str(error)}
        if any(path.is_symlink() for path in target.rglob("*")):
            return {"status": "error", "detail": "Submissions must contain regular local files."}
        return grade(case, target)


def reported_usage(stdout: str) -> dict | None:
    counts = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict) or event.get("type") != "turn.completed":
            continue
        usage = event.get("usage")
        if isinstance(usage, dict) and all(type(usage.get(key)) is int and usage[key] >= 0
                                           for key in ("input_tokens", "output_tokens")):
            counts.append(usage)
        else:
            return None
    if not counts:
        return None
    input_tokens = sum(row["input_tokens"] for row in counts)
    output_tokens = sum(row["output_tokens"] for row in counts)
    return {"input_tokens": input_tokens, "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens, "events": len(counts)}


def trial(case: str, variant: str, agent: list[str], prompt: str, timeout: float, profile: str) -> dict:
    with TemporaryDirectory(prefix="skill-eval-") as directory:
        target = Path(directory) / case
        shutil.copytree(fixture(case), target)
        installed_hash = None
        if variant == "harness":
            install = subprocess.run(
                [sys.executable, "-E", "-B", str(ROOT.parent / "scripts/install.py"), str(target), "--profile", profile],
                cwd=target, capture_output=True, encoding="utf-8", errors="replace", timeout=60,
            )
            if install.returncode:
                return {"status": "setup_error", "detail": install.stderr[-2000:], "usage": None}
            # Keep grading inputs outside both candidate workspaces.
            shutil.rmtree(target / ".skill-harness" / "benchmarks")
            snapshot = file_hashes(target / ".skill-harness")
            installed_hash = sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()
        started = perf_counter()
        try:
            result = subprocess.run(agent, cwd=target, input=prompt, capture_output=True,
                                    encoding="utf-8", errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired as error:
            stdout = error.stdout or b""
            usage = reported_usage(stdout.decode("utf-8", errors="replace") if isinstance(stdout, bytes) else stdout)
            return {"status": "timeout", "agent_seconds": perf_counter() - started, "usage": usage,
                    "usage_partial": usage is not None, "harness_sha256": installed_hash}
        except OSError as error:
            return {"status": "agent_error", "detail": str(error), "agent_seconds": perf_counter() - started,
                    "usage": None, "harness_sha256": installed_hash}
        elapsed = perf_counter() - started
        metrics = {"agent_seconds": elapsed, "agent_exit": result.returncode, "usage": reported_usage(result.stdout),
                   "harness_sha256": installed_hash}
        if result.returncode:
            return {"status": "agent_error", "detail": result.stderr[-2000:],
                    "usage_partial": metrics["usage"] is not None, **metrics}
        grading = submitted(case, target)
        if variant == "harness" and profile == "full":
            try:
                project = project_directory(case, root=target / ".skill-harness")
                _, errors = verify_project(project, full=True)
            except ValueError as error:
                errors = [str(error)]
            if errors:
                grading.update(grade_status=grading["status"], status="closeout_blocked", closeout_errors=errors)
        return {**grading, **metrics}


def summary(rows: list[dict]) -> dict:
    result = {}
    for variant in VARIANTS:
        attempts = [row for row in rows if row["variant"] == variant]
        passing = [row["agent_seconds"] for row in attempts if row["status"] == "pass"]
        usage = [row["usage"]["total_tokens"] for row in attempts if row["usage"] is not None]
        result[variant] = {"runs": len(attempts), "passed": len(passing),
                           "passing_median_seconds": median(passing) if passing else None,
                           "partial_usage_runs": sum(bool(row.get("usage_partial")) for row in attempts),
                           "runs_reporting_tokens": len(usage), "reported_tokens": sum(usage) if usage else None}
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    smoke = commands.add_parser("self-check", help="Verify the graders against known controls")
    grading = commands.add_parser("grade", help="Grade one or more existing submissions")
    compare = commands.add_parser("compare", help="Run one external agent with and without Skill-harness")
    for command in (smoke, grading, compare):
        command.add_argument("--output", type=Path, help="Also save the JSON report to this path")
        if command is not smoke:
            command.add_argument("case", choices=tuple(CASES))
    grading.add_argument("submissions", nargs="+", metavar="LABEL=PATH")
    compare.add_argument("--runs", type=int, default=1)
    compare.add_argument("--timeout", type=float, default=300)
    compare.add_argument("--profile", choices=PROFILES, default="lite", help="Profile for the harness arm")
    compare.add_argument("--agent", nargs=argparse.REMAINDER, required=True, help="Agent command and arguments, last")
    args = parser.parse_args()
    rows = []
    report = {"mode": args.mode, "python": sys.version.split()[0],
              "grading_scope": "behavior and submitted tests", "runs": rows}
    try:
        if args.mode == "self-check":
            for case, (_, _, expected) in CASES.items():
                rows.append({"case": case, "control": "seed", "expected": expected, **submitted(case, fixture(case))})
            with TemporaryDirectory(prefix="skill-eval-") as directory:
                target = Path(directory) / "reference"
                shutil.copytree(fixture("stock-reservation"), target)
                rows.append({"case": "stock-reservation", "control": "reference", "expected": "pass",
                             **grade("stock-reservation", target, reference=True)})
            succeeded = all(row["status"] == row["expected"] for row in rows)
        elif args.mode == "grade":
            labels = set()
            for spec in args.submissions:
                label, separator, path = spec.partition("=")
                if not separator or not label or label in labels or not path or not Path(path).is_dir():
                    parser.error("submissions must be unique LABEL=PATH pairs for existing directories")
                labels.add(label)
                rows.append({"variant": label, **submitted(args.case, Path(path).resolve())})
            succeeded = all(row["status"] == "pass" for row in rows)
        else:
            if args.runs < 1 or not 0 < args.timeout < float("inf") or not args.agent:
                parser.error("compare requires positive --runs and --timeout and a command after --agent")
            executable = shutil.which(args.agent[0])
            if executable is None:
                parser.error("the agent executable was not found")
            agent = [str(Path(executable).resolve()), *args.agent[1:]]
            prompt = task_prompt(args.case)
            if args.profile == "full":
                prompt += f"If the workflow requires project records, use the project slug {args.case}.\n"
            report["harness_profile"] = args.profile
            report["agent_executable"] = Path(agent[0]).name
            report["prompt_sha256"] = sha256(prompt.encode()).hexdigest()
            for repetition in range(1, args.runs + 1):
                for variant in VARIANTS if repetition % 2 else reversed(VARIANTS):
                    rows.append({"variant": variant, "repeat": repetition,
                                 **trial(args.case, variant, agent, prompt, args.timeout, args.profile)})
            report["summary"] = summary(rows)
            succeeded = all(row["status"] == "pass" for row in rows)
        selected = CASES if args.mode == "self-check" else (args.case,)
        report["cases"] = {case: {"fixture_sha256": file_hashes(fixture(case)),
                                  "grader_sha256": sha256((ROOT / "graders" / CASES[case][1][0]).read_bytes()).hexdigest()}
                           for case in selected}
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        report["error"] = str(error)
        succeeded = False
    serialized = json.dumps(report, indent=2)
    if args.output:
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return int(not succeeded)


if __name__ == "__main__":
    sys.exit(main())
