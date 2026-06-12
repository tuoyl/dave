#!/usr/bin/env python
"""Run the Phase 2/L4 scientific regression maintenance checks."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from dataclasses import dataclass
from typing import Callable, Iterable, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Check:
    name: str
    args: Tuple[str, ...]


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "model")
UTILS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "utils")
SCIENCE_TEST_DIRS = (
    os.path.join(REPO_ROOT, "src", "test", "python", "test", "model"),
    os.path.join(REPO_ROOT, "src", "test", "python", "test", "utils"),
)
SCIENCE_HELPER_MODULES = (
    "src/main/python/model/column.py",
    "src/main/python/model/dataset.py",
    "src/main/python/model/table.py",
    "src/main/python/utils/dataset_helper.py",
    "src/main/python/utils/dave_bulk.py",
    "src/main/python/utils/dave_engine.py",
    "src/main/python/utils/dave_reader.py",
    "src/main/python/utils/filters_helper.py",
    "src/main/python/utils/model_helper.py",
    "src/main/python/utils/stingray_compat.py",
)


def _repo_relative(path: str) -> str:
    return os.path.relpath(path, REPO_ROOT)


def science_test_files() -> Tuple[str, ...]:
    discovered = []
    for test_dir in SCIENCE_TEST_DIRS:
        for filename in os.listdir(test_dir):
            if filename.startswith("test_") and filename.endswith(".py"):
                discovered.append(_repo_relative(os.path.join(test_dir, filename)))
    return tuple(sorted(discovered))


def science_compile_paths() -> Tuple[str, ...]:
    return (
        "tools/run_science_regression_checks.py",
    ) + SCIENCE_HELPER_MODULES + science_test_files() + (
        "src/test/python/test/tools/test_run_science_regression_checks.py",
    )


SCIENCE_REGRESSION_CHECKS: Tuple[Check, ...] = (
    Check(
        "compile-science-regressions",
        ("-m", "py_compile") + science_compile_paths(),
    ),
    Check(
        "science-runner-tests",
        ("-m", "pytest", "src/test/python/test/tools/test_run_science_regression_checks.py", "-q"),
    ),
    Check(
        "model-regressions",
        ("-m", "pytest", "src/test/python/test/model", "-q"),
    ),
    Check(
        "utils-regressions",
        ("-m", "pytest", "src/test/python/test/utils", "-q"),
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

    print("science regression checks passed", flush=True)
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
        for name in check_names(SCIENCE_REGRESSION_CHECKS):
            print(name)
        return 0
    return run_checks(SCIENCE_REGRESSION_CHECKS, args.python)


if __name__ == "__main__":
    raise SystemExit(main())
