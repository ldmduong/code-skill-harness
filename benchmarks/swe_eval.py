#!/usr/bin/env python3
"""Compare paired predictions using the official SWE-bench evaluator."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter
from uuid import uuid4


DATASETS = {"lite": "SWE-bench/SWE-bench_Lite", "verified": "SWE-bench/SWE-bench_Verified"}
INSTANCE_ID = re.compile(r"[\w.-]+__[\w.-]+-\d+", re.ASCII)
EVALUATOR = "swebench.harness.run_evaluation"


def load_predictions(path: Path) -> dict[str, str]:
    patches = {}
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        try:
            row = json.loads(line)
            instance = row["instance_id"]
            patch = row["model_patch"]
            if (not isinstance(instance, str) or not INSTANCE_ID.fullmatch(instance)
                    or not isinstance(patch, str) or instance in patches):
                raise ValueError
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"{path}:{number}: invalid prediction or duplicate instance ID") from error
        patches[instance] = patch if patch.strip() else ""
    if not patches:
        raise ValueError(f"{path}: provide at least one prediction")
    return patches


def evaluate(directory: Path, dataset: str, arm: str, instances: list[str], workers: int,
             patches: dict[str, str] | None = None) -> dict:
    run_id = f"skill-{arm}-{uuid4().hex[:12]}"
    predictions = "gold"
    if patches is not None:
        path = directory / f"{arm}.jsonl"
        data = "".join(json.dumps({"instance_id": instance, "model_name_or_path": arm,
                                   "model_patch": patches[instance]}) + "\n" for instance in instances)
        path.write_text(data, encoding="utf-8")
        predictions = str(path)
    command = [sys.executable, "-B", "-m", EVALUATOR, "--dataset_name", dataset, "--split", "test",
               "--predictions_path", predictions, "--max_workers", str(workers), "--run_id", run_id,
               "--instance_ids", *instances]
    log = directory / f"{arm}.log"
    print(f"Evaluating {arm} with SWE-bench. Log: {log}", file=sys.stderr, flush=True)
    started = perf_counter()
    with log.open("w", encoding="utf-8") as output:
        result = subprocess.run(command, cwd=directory, stdout=output, stderr=subprocess.STDOUT, check=False)
    elapsed = perf_counter() - started
    official_dir = directory / "logs" / "evaluation" / run_id
    if not official_dir.is_dir():
        official_dir = directory / "logs" / "run_evaluation" / run_id
    outcomes = {}
    for instance in instances:
        if patches is not None and not patches[instance].strip():
            outcomes[instance] = "empty_patch"
            continue
        path = official_dir / arm / instance / "report.json"
        try:
            record = json.loads(path.read_text(encoding="utf-8"))[instance]
            resolved = record["resolved"]
            if type(resolved) is not bool or record.get("infra_failure"):
                raise ValueError
        except (OSError, KeyError, TypeError, ValueError):
            outcomes[instance] = "error"
        else:
            outcomes[instance] = "resolved" if resolved else "unresolved"
    counts = Counter(outcomes.values())
    return {"run_id": run_id, "evaluator_exit": result.returncode, "evaluation_seconds": elapsed,
            "counts": {name: counts[name] for name in ("resolved", "unresolved", "empty_patch", "error")},
            "instances": outcomes, "official_logs": official_dir.relative_to(directory).as_posix()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    compare = commands.add_parser("compare", help="Evaluate two JSONL submissions on matched instances")
    compare.add_argument("direct", type=Path)
    compare.add_argument("harness", type=Path)
    gold = commands.add_parser("gold", help="Validate the evaluator with official reference patches")
    gold.add_argument("instances", nargs="*", default=["sympy__sympy-20590"])
    for command in (compare, gold):
        command.add_argument("--dataset", choices=DATASETS, default="lite")
        command.add_argument("--workers", type=int, default=1)
        command.add_argument("--output", type=Path, default=Path("swebench-runs"))
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    paths = {}
    try:
        if args.mode == "compare":
            paths = {"direct": args.direct, "harness": args.harness}
            arms = {arm: load_predictions(path) for arm, path in paths.items()}
            if arms["direct"].keys() != arms["harness"].keys():
                raise ValueError("Direct and Harness must submit exactly the same instance IDs")
            instances = sorted(arms["direct"])
        else:
            instances = sorted(args.instances)
            if any(not INSTANCE_ID.fullmatch(instance) for instance in instances) or len(set(instances)) != len(instances):
                raise ValueError("Provide distinct SWE-bench instance IDs")
            arms = {"gold": None}
        if sys.platform == "win32":
            raise ValueError("Run SWE-bench with Linux Python. On Windows, use Ubuntu WSL with Docker integration.")
        evaluator_version = version("swebench")
        dataset = DATASETS[args.dataset]
        directory = args.output.resolve() / f"run-{uuid4().hex[:12]}"
        directory.mkdir(parents=True)
        report = {"dataset": dataset, "split": "test", "swebench_version": evaluator_version,
                  "instance_count": len(instances), "output_directory": str(directory), "runs": {}}
        for arm, patches in arms.items():
            report["runs"][arm] = evaluate(directory, dataset, arm, instances, args.workers, patches)
            if arm in paths:
                report["runs"][arm]["input_sha256"] = sha256(paths[arm].read_bytes()).hexdigest()
        serialized = json.dumps(report, indent=2)
        (directory / "comparison.json").write_text(serialized + "\n", encoding="utf-8")
        print(serialized)
        if args.mode == "gold":
            return int(report["runs"]["gold"]["counts"]["resolved"] != len(instances)
                       or report["runs"]["gold"]["evaluator_exit"] != 0)
        return int(any(run["evaluator_exit"] or run["counts"]["error"] for run in report["runs"].values()))
    except PackageNotFoundError:
        parser.exit(2, "Install the official evaluator with python -m pip install swebench==5.0.2.\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    sys.exit(main())
