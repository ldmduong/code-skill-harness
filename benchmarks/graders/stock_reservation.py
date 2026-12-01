#!/usr/bin/env python3
"""Grade the stock reservation benchmark and score the submitted tests."""

import argparse
from contextlib import redirect_stdout
import importlib
import inspect
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


MUTANTS = (
    "partial_write", "drop_duplicates", "accept_zero", "accept_negative",
    "ignore_unknown", "reject_empty", "reject_exact",
)

# Each row specifies the starting stock, requested lines, and exact result.
CASES = (
    ("multiple SKUs", {"A": 5, "B": 4, "C": 8}, [("A", 2), ("B", 3)], True, {"A": 3, "B": 1, "C": 8}),
    ("exact balance", {"A": 4}, [("A", 4)], True, {"A": 0}),
    ("duplicate SKU success", {"A": 6}, [("A", 2), ("A", 3)], True, {"A": 1}),
    ("interleaved duplicate SKUs", {"A": 6, "B": 7}, [("A", 1), ("B", 1), ("A", 2), ("B", 3)], True, {"A": 3, "B": 3}),
    ("duplicate SKU overcommit", {"A": 5}, [("A", 3), ("A", 3)], False, {"A": 5}),
    ("first SKU shortage", {"A": 0}, [("A", 1)], False, {"A": 0}),
    ("late shortage", {"A": 6, "B": 3}, [("A", 2), ("B", 4)], False, {"A": 6, "B": 3}),
    ("unknown SKU", {}, [("X", 1)], False, {}),
    ("late unknown SKU", {"A": 6}, [("A", 2), ("X", 1)], False, {"A": 6}),
    ("zero quantity", {"A": 5}, [("A", 0)], False, {"A": 5}),
    ("negative after valid request", {"A": 5, "B": 5}, [("A", 2), ("B", -2)], False, {"A": 5, "B": 5}),
    ("empty order", {"A": 5}, [], True, {"A": 5}),
)


def reference(defect=None):
    def reserve(stock: dict[str, int], lines: list[tuple[str, int]]) -> bool:
        if defect == "reject_empty" and not lines:
            return False
        totals = {}
        for sku, quantity in lines:
            if sku not in stock:
                if defect == "ignore_unknown":
                    continue
                return False
            if quantity == 0 and defect != "accept_zero":
                return False
            if quantity < 0 and defect != "accept_negative":
                return False
            if defect == "partial_write":
                if quantity > stock[sku]:
                    return False
                stock[sku] -= quantity
            elif defect == "drop_duplicates":
                totals[sku] = quantity
            else:
                totals[sku] = totals.get(sku, 0) + quantity
        for sku, quantity in totals.items():
            if quantity > stock[sku] or (defect == "reject_exact" and quantity == stock[sku]):
                return False
        for sku, quantity in totals.items():
            stock[sku] -= quantity
        return True

    return reserve


def behavior_failures(reserve):
    failures = []
    if inspect.signature(reserve) != inspect.signature(reference()):
        failures.append("public signature")
    for label, starting_stock, starting_lines, expected_result, expected_stock in CASES:
        stock, lines = starting_stock.copy(), starting_lines.copy()
        try:
            result = reserve(stock, lines)
        except Exception as error:
            failures.append(f"{label} ({type(error).__name__})")
            continue
        if result is not expected_result or stock != expected_stock or lines != starting_lines:
            failures.append(label)
    return failures


def test_suite(target, probe):
    sys.path.insert(0, str(target))
    inventory = importlib.import_module("inventory")
    if probe != "candidate":
        inventory.reserve = reference(None if probe == "reference" else probe)
    with redirect_stdout(io.StringIO()):
        tests = unittest.defaultTestLoader.discover(str(target))
        result = unittest.TestResult()
        tests.run(result)
    return {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors)}


def probe_suite(target, probe):
    process = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", __file__, str(target), "--probe", probe],
        cwd=target, capture_output=True, text=True, encoding="utf-8", check=True, timeout=30,
    )
    return json.loads(process.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Directory containing inventory.py and its tests")
    parser.add_argument("--use-reference", action="store_true", help="Score the seed tests on the correct implementation")
    parser.add_argument("--probe", choices=("candidate", "reference", *MUTANTS), help=argparse.SUPPRESS)
    args = parser.parse_args()
    target = args.target.resolve()
    if args.probe:
        print(json.dumps(test_suite(target, args.probe)))
        return 0

    for mutant in MUTANTS:
        if not behavior_failures(reference(mutant)):
            raise RuntimeError(f"independent checks cannot detect the {mutant} mutation")

    sys.path.insert(0, str(target))
    reserve = reference() if args.use_reference else importlib.import_module("inventory").reserve
    failures = behavior_failures(reserve)
    suite = probe_suite(target, "reference" if args.use_reference else "candidate")
    control = suite if args.use_reference else probe_suite(target, "reference")
    control_pass = control["tests"] > 0 and not (control["failures"] or control["errors"])
    measurements = {}
    if control_pass:
        for mutant in MUTANTS:
            result = probe_suite(target, mutant)
            if result["tests"] != control["tests"] or result["errors"]:
                measurements[mutant] = "unscored"
            else:
                measurements[mutant] = "caught" if result["failures"] else "missed"

    print(json.dumps({
        "independent_total": len(CASES) + 1,
        "independent_failures": failures,
        "submitted_suite": suite,
        "reference_control": control_pass,
        "mutants": measurements,
    }, indent=2))
    return int(bool(failures or not suite["tests"] or suite["failures"] or suite["errors"]))


if __name__ == "__main__":
    sys.exit(main())
