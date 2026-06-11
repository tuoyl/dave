#!/usr/bin/env python
"""Run the Phase 3 API contract maintenance checks."""

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from typing import Callable, Iterable, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Check:
    name: str
    args: Tuple[str, ...]


API_CONTRACT_CHECKS: Tuple[Check, ...] = (
    Check(
        "compile-api-contracts",
        (
            "-m",
            "py_compile",
            "tools/run_api_contract_checks.py",
            "src/main/python/utils/endpoint_contracts.py",
            "src/test/python/test/api/contract_assertions.py",
            "src/test/python/test/api/test_contract_assertions.py",
            "src/test/python/test/api/test_endpoint_contracts.py",
            "src/test/python/test/api/test_frontend_contract.py",
            "src/test/python/test/api/test_server.py",
            "src/test/python/test/tools/test_run_api_contract_checks.py",
        ),
    ),
    Check(
        "api-contract-runner-tests",
        ("-m", "pytest", "src/test/python/test/tools/test_run_api_contract_checks.py", "-q"),
    ),
    Check(
        "contract-assertions",
        ("-m", "pytest", "src/test/python/test/api/test_contract_assertions.py", "-q"),
    ),
    Check(
        "endpoint-contracts",
        ("-m", "pytest", "src/test/python/test/api/test_endpoint_contracts.py", "-q"),
    ),
    Check(
        "frontend-contracts",
        ("-m", "pytest", "src/test/python/test/api/test_frontend_contract.py", "-q"),
    ),
    Check(
        "api-route-contracts",
        ("-m", "pytest", "src/test/python/test/api/test_server.py", "-q"),
    ),
)


def run_checks(
    checks: Iterable[Check],
    python_executable: str,
    runner: Optional[Callable[[Sequence[str]], subprocess.CompletedProcess]] = None,
) -> int:
    run_command = runner or subprocess.run

    for check in checks:
        command = (python_executable,) + check.args
        print("Running %s..." % check.name, flush=True)
        result = run_command(command)
        if result.returncode != 0:
            print("%s failed with exit code %s" % (check.name, result.returncode), file=sys.stderr)
            return result.returncode or 1

    print("api contract checks passed", flush=True)
    return 0


def check_names(checks: Iterable[Check]) -> Tuple[str, ...]:
    return tuple(check.name for check in checks)


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--python",
        default=sys.executable,
        help="Python executable used to run py_compile and pytest checks.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List the checks run by this harness without executing them.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.list:
        for name in check_names(API_CONTRACT_CHECKS):
            print(name)
        return 0
    return run_checks(API_CONTRACT_CHECKS, args.python)


if __name__ == "__main__":
    raise SystemExit(main())
