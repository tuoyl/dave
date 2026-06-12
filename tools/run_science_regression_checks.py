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


@dataclass(frozen=True)
class WorkflowCoverage:
    name: str
    test_paths: Tuple[str, ...]
    coverage_note: str


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "model")
UTILS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "utils")
TOOLS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "tools")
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
SCIENCE_API_TEST_MODULES = (
    "src/test/python/test/api/test_server.py",
)
SCIENCE_WORKFLOW_COVERAGE: Tuple[WorkflowCoverage, ...] = (
    WorkflowCoverage(
        "FITS events reading",
        (
            "src/test/python/test/utils/test_dave_reader.py",
            "src/test/python/test/utils/test_dataset_helper.py",
        ),
        "Fixture reader and EventList conversion checks.",
    ),
    WorkflowCoverage(
        "FITS light curve reading",
        (
            "src/test/python/test/utils/test_dave_reader.py",
            "src/test/python/test/utils/test_stingray_compat.py",
        ),
        "Fixture reader and HENDRICS lightcurve adapter checks.",
    ),
    WorkflowCoverage(
        "Text table reading",
        ("src/test/python/test/utils/test_dave_reader.py",),
        "Text fixture table shape checks.",
    ),
    WorkflowCoverage(
        "Filtering",
        (
            "src/test/python/test/model/test_dataset.py",
            "src/test/python/test/model/test_table.py",
            "src/test/python/test/utils/test_filters_helper.py",
        ),
        "Dataset/table filter behavior and filter helper checks.",
    ),
    WorkflowCoverage(
        "Light curve generation",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
        ),
        "Engine time/rate/baseline numeric checks plus Lightcurve adapter invariants.",
    ),
    WorkflowCoverage(
        "Joined/divided light curves",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine joined-rate and color-ratio numeric checks plus API route contracts.",
    ),
    WorkflowCoverage(
        "Power spectrum",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
        ),
        "Engine frequency/power numeric checks plus PowerSpectrum adapter invariants.",
    ),
    WorkflowCoverage(
        "Dynamical spectrum",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine frequency-grid numeric checks, adapter grid checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "Cross spectrum",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
        ),
        "Engine frequency/lag/coherence numeric checks plus Crossspectrum adapter invariants.",
    ),
    WorkflowCoverage(
        "Covariance spectrum",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine RMF-enriched covariance numeric checks, adapter covariance checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "Lag-energy spectrum",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine RMF-enriched phase-lag numeric checks, adapter energy-bin checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "RMS spectrum",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine RMF-enriched energy-band numeric checks and API route contracts.",
    ),
    WorkflowCoverage(
        "RMS-vs-countrate",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine RMF-enriched count-rate/RMS numeric checks and API route contracts.",
    ),
    WorkflowCoverage(
        "Lomb-Scargle",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine frequency-power numeric checks, adapter frequency-grid checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "Model fitting",
        (
            "src/test/python/test/utils/test_model_helper.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Model helper checks, PSD fit adapter checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "Bootstrap",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine output-shape/finite-value checks, deterministic simulator adapter checks, and API route contracts; deterministic fitted confidence values remain future work.",
    ),
    WorkflowCoverage(
        "Pulse search",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine Z^2_n and epoch-folding numeric checks, adapter statistic checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "Phaseogram",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine phase-time/profile numeric checks, adapter bin checks, and API route contracts.",
    ),
    WorkflowCoverage(
        "RMF mapping",
        (
            "src/test/python/test/utils/test_dave_engine.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Engine channel-to-energy mapping checks and API route coverage with generated minimal RMF fixtures.",
    ),
    WorkflowCoverage(
        "Intermediate files",
        (
            "src/test/python/test/utils/test_dave_reader.py",
            "src/test/python/test/utils/test_stingray_compat.py",
            "src/test/python/test/api/test_server.py",
        ),
        "Reader round-trip, adapter round-trip, and API file-list contracts.",
    ),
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


def tools_test_files() -> Tuple[str, ...]:
    return tuple(
        sorted(
            _repo_relative(os.path.join(TOOLS_TEST_DIR, filename))
            for filename in os.listdir(TOOLS_TEST_DIR)
            if filename.startswith("test_") and filename.endswith(".py")
        )
    )


def science_compile_paths() -> Tuple[str, ...]:
    return (
        "tools/run_science_regression_checks.py",
    ) + (
        SCIENCE_HELPER_MODULES
        + science_test_files()
        + SCIENCE_API_TEST_MODULES
        + tools_test_files()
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
    Check(
        "science-api-route-contracts",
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

    print("science regression checks passed", flush=True)
    return 0


def check_names(checks: Iterable[Check]) -> Tuple[str, ...]:
    return tuple(check.name for check in checks)


def format_workflow_coverage(workflows: Iterable[WorkflowCoverage]) -> Tuple[str, ...]:
    return tuple(
        "%s: %s [%s]" % (
            workflow.name,
            ", ".join(workflow.test_paths),
            workflow.coverage_note,
        )
        for workflow in workflows
    )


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
    parser.add_argument(
        "--list-workflows",
        action="store_true",
        help="List the scientific workflow coverage inventory without executing checks.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.list:
        for name in check_names(SCIENCE_REGRESSION_CHECKS):
            print(name)
        return 0
    if args.list_workflows:
        for line in format_workflow_coverage(SCIENCE_WORKFLOW_COVERAGE):
            print(line)
        return 0
    return run_checks(SCIENCE_REGRESSION_CHECKS, args.python)


if __name__ == "__main__":
    raise SystemExit(main())
