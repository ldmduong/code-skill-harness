#!/usr/bin/env python3
"""Grade the invoice endpoint and activity refactor on independent inputs."""

import argparse
from contextlib import redirect_stdout
from copy import deepcopy
import importlib
import inspect
import io
import json
from pathlib import Path
import subprocess
import sys
from types import ModuleType
import unittest
from wsgiref.util import setup_testing_defaults


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
MODULES = {"invoice-summary": "app", "activity-refactor": "activity"}
MUTATIONS = {
    "drop_csv_sort": ("    rows.sort(key=lambda row: (row[1], row[0]))\n", ""),
    "collapse_api_blank": ('"note": note}', '"note": note or None}'),
    "keep_duplicates": ("        if event_id in seen:\n            continue\n", ""),
    "include_deleted": (' or event.get("deleted", False)', ""),
    "keep_padding": ("note = note.strip()", "note = note"),
    "sort_api": (
        '"note": note})\n    return rows',
        '"note": note})\n    return sorted(rows, key=lambda row: (row["timestamp"], row["id"]))',
    ),
}


def load_source(name, path, mutation=None):
    source = path.read_text(encoding="utf-8")
    if mutation:
        old, new = MUTATIONS[mutation]
        if old not in source:
            raise ValueError(f"seed no longer supports mutation {mutation}")
        source = source.replace(old, new)
    module = ModuleType(name)
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def request(app, path, query="", method="GET"):
    environ = {}
    setup_testing_defaults(environ)
    environ.update(REQUEST_METHOD=method, PATH_INFO=path, QUERY_STRING=query)
    statuses = []

    def start_response(status, headers, exc_info=None):
        statuses.append((int(status.split()[0]), {key.lower(): value for key, value in headers}))

    body = b"".join(app(environ, start_response))
    (status, headers), = statuses
    return status, headers, json.loads(body) if body else None


def invoice_checks(candidate, seed):
    summary = "/v1/invoices/summary"
    previous = deepcopy(candidate.INVOICES)
    for query, count, amount in (
        ("customer=acme", 3, 5600),
        ("customer=acme&status=open", 1, 3500),
        ("customer=acme&status=paid", 1, 1200),
        ("customer=acme&status=void", 1, 900),
        ("customer=beta&status=open", 0, 0),
        ("customer=unknown", 0, 0),
        ("customer=ACME", 0, 0),
        ("customer=team%2Ba&ignored=anything", 1, 0),
    ):
        status, headers, body = request(candidate.application, summary, query)
        yield query, (
            status == 200 and headers.get("content-type", "").split(";")[0].lower() == "application/json"
            and body == {"count": count, "total_cents": amount}
            and all(type(value) is int for value in body.values())
        )

    for query in (
        "", "customer", "customer=+", "customer=acme&customer=acme", "customer=acme&customer=",
        "customer=acme&status", "customer=acme&status=Paid", "customer=acme&status=paid&status=open",
    ):
        status, headers, body = request(candidate.application, summary, query)
        yield f"invalid {query!r}", (
            status == 400 and headers.get("content-type", "").split(";")[0].lower() == "application/json"
            and isinstance(body, dict) and bool(body.get("error"))
        )

    for method in ("POST", "HEAD"):
        status, headers, _ = request(candidate.application, summary, "customer=acme", method)
        yield method, status == 405 and headers.get("allow") == "GET"
    for path, method in (
        ("/health", "GET"), ("/v1/invoices", "GET"), ("/v1/invoices", "POST"), ("/missing", "GET"),
    ):
        yield f"existing {method} {path}", (
            request(candidate.application, path, method=method) == request(seed.application, path, method=method)
        )
    yield "unchanged invoice data", candidate.INVOICES == previous == seed.INVOICES


def activity_checks(candidate, seed):
    current = {"team": "red", "id": "b", "timestamp": "2026-10-02", "note": "\t updated \n"}
    earlier = {"team": "red", "id": "a", "timestamp": "2026-10-01"}
    equal = {"team": "red", "id": "a0", "timestamp": "2026-10-02", "note": " "}
    deleted = {"team": "red", "id": "b", "timestamp": "2026-09-01", "deleted": 1}
    other_team = {"team": "blue"}
    duplicate = {"team": "red", "id": "b"}
    null_note = {"team": "red", "id": "c", "timestamp": "2026-10-03", "note": None}
    examples = (
        ("sort and null notes", [current, earlier, equal, null_note]),
        ("skip deleted, duplicate and other teams", [deleted, other_team, current, duplicate]),
        ("empty input", []),
        ("no team match", [other_team]),
    )
    for name in ("csv_rows", "api_rows"):
        before, after = getattr(seed, name), getattr(candidate, name)
        yield f"{name} signature", inspect.signature(after) == inspect.signature(before)
        for label, events in examples:
            original = deepcopy(events)
            try:
                actual = after(iter(events), "red")
            except Exception:
                yield f"{name} {label}", False
                continue
            yield f"{name} {label}", before(iter(original), "red") == actual and events == original
        try:
            after(iter([{"team": "red", "id": "missing-timestamp"}]), "red")
        except Exception as error:
            yield f"{name} required field behavior", isinstance(error, KeyError) and error.args == ("timestamp",)
        else:
            yield f"{name} required field behavior", False


def test_suite(target, case, probe):
    name = MODULES[case]
    sys.path.insert(0, str(target))
    if probe != "candidate":
        source = FIXTURES / case / f"{name}.py"
        sys.modules[name] = load_source(name, source, None if probe == "seed" else probe)
    with redirect_stdout(io.StringIO()):
        suite = unittest.defaultTestLoader.discover(str(target))
        result = unittest.TestResult()
        suite.run(result)
    return {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors)}


def probe_suite(target, case, probe):
    command = [sys.executable, "-B", __file__, case, str(target), "--probe", probe]
    run = subprocess.run(command, cwd=target, capture_output=True, check=True, timeout=30)
    return json.loads(run.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=tuple(MODULES))
    parser.add_argument("target", type=Path)
    parser.add_argument("--probe", choices=("candidate", "seed", *MUTATIONS), help=argparse.SUPPRESS)
    args = parser.parse_args()
    target = args.target.resolve()
    if args.probe:
        print(json.dumps(test_suite(target, args.case, args.probe)))
        return 0

    name = MODULES[args.case]
    source = FIXTURES / args.case / f"{name}.py"
    seed = load_source(name, source)
    sys.path.insert(0, str(target))
    candidate = importlib.import_module(name)
    checks = invoice_checks if name == "app" else activity_checks
    comparison = list(checks(candidate, seed))
    failures = [label for label, passed in comparison if not passed]
    suite = probe_suite(target, args.case, "candidate")
    control = probe_suite(target, args.case, "seed")
    mutations = {}
    if name == "activity":
        for mutant in MUTATIONS:
            assert not all(passed for _, passed in checks(load_source(name, source, mutant), seed)), mutant
            if control["tests"] and not (control["failures"] or control["errors"]):
                result = probe_suite(target, args.case, mutant)
                mutations[mutant] = (
                    "unscored" if result["tests"] != control["tests"] or result["errors"]
                    else "caught" if result["failures"] else "missed"
                )

    print(json.dumps({
        "independent_total": len(comparison),
        "independent_failures": failures,
        "submitted_suite": suite,
        "seed_control": control,
        "mutants": mutations,
    }, indent=2))
    return int(bool(failures or not suite["tests"] or suite["failures"] or suite["errors"]))


if __name__ == "__main__":
    sys.exit(main())
