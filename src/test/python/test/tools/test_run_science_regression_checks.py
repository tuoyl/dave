from __future__ import annotations

import os
import subprocess

from tools.run_science_regression_checks import (
    SCIENCE_REGRESSION_CHECKS,
    Check,
    main,
    parse_args,
    run_checks,
    science_compile_paths,
    science_test_files,
)

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.."))
AGENTS_MD = os.path.join(REPO_ROOT, "AGENTS.md")
DOCS_README_MD = os.path.join(REPO_ROOT, "docs", "README.md")
TESTING_HARNESS_MD = os.path.join(REPO_ROOT, "docs", "testing_acceptance_harness.md")
MODEL_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "model")
UTILS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "utils")


def completed(returncode):
    return subprocess.CompletedProcess(args=(), returncode=returncode)


def current_science_test_paths():
    test_paths = []
    for test_dir in (MODEL_TEST_DIR, UTILS_TEST_DIR):
        for filename in os.listdir(test_dir):
            if filename.startswith("test_") and filename.endswith(".py"):
                test_paths.append(os.path.relpath(os.path.join(test_dir, filename), REPO_ROOT))
    return tuple(sorted(test_paths))


def test_science_regression_checks_include_expected_phases():
    assert [check.name for check in SCIENCE_REGRESSION_CHECKS] == [
        "compile-science-regressions",
        "science-runner-tests",
        "model-regressions",
        "utils-regressions",
    ]


def test_science_test_file_discovery_matches_current_science_tests():
    assert science_test_files() == current_science_test_paths()


def test_compile_phase_uses_discovered_compile_paths():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]

    assert compile_check.name == "compile-science-regressions"
    assert compile_check.args == ("-m", "py_compile") + science_compile_paths()


def test_compile_phase_covers_every_science_test_file():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert not sorted(set(science_test_files()) - compile_paths)


def test_compile_phase_covers_core_science_modules():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert "src/main/python/utils/dave_engine.py" in compile_paths
    assert "src/main/python/utils/dave_reader.py" in compile_paths
    assert "src/main/python/utils/stingray_compat.py" in compile_paths
    assert "src/main/python/model/dataset.py" in compile_paths


def test_parse_args_accepts_python_override():
    args = parse_args(["--python", "/opt/dave/bin/python"])

    assert args.python == "/opt/dave/bin/python"
    assert not args.list


def test_parse_args_accepts_list_mode():
    args = parse_args(["--list"])

    assert args.list


def test_main_lists_checks_without_running_them(capsys):
    status = main(["--list"])

    assert status == 0
    assert capsys.readouterr().out.splitlines() == [
        check.name for check in SCIENCE_REGRESSION_CHECKS
    ]


def test_science_regression_check_phases_are_documented():
    with open(TESTING_HARNESS_MD) as testing_harness_file:
        testing_harness = testing_harness_file.read()

    assert "python tools/run_science_regression_checks.py --list" in testing_harness
    for check in SCIENCE_REGRESSION_CHECKS:
        assert "`%s`" % check.name in testing_harness


def test_science_regression_entrypoint_is_documented_for_agents_and_maintainers():
    with open(AGENTS_MD) as agents_file:
        agents_guide = agents_file.read()
    with open(DOCS_README_MD) as docs_readme_file:
        docs_readme = docs_readme_file.read()

    command = "python tools/run_science_regression_checks.py"
    assert command in agents_guide
    assert command in docs_readme


def test_run_checks_runs_all_checks_in_order(capsys):
    calls = []

    def runner(command):
        calls.append(tuple(command))
        return completed(0)

    status = run_checks(
        [
            Check("first", ("-m", "pytest", "one")),
            Check("second", ("-m", "pytest", "two")),
        ],
        "/env/bin/python",
        runner=runner,
    )

    assert status == 0
    assert calls == [
        ("/env/bin/python", "-m", "pytest", "one"),
        ("/env/bin/python", "-m", "pytest", "two"),
    ]
    assert "science regression checks passed" in capsys.readouterr().out


def test_run_checks_stops_at_first_failure(capsys):
    calls = []

    def runner(command):
        calls.append(tuple(command))
        return completed(7 if len(calls) == 2 else 0)

    status = run_checks(
        [
            Check("first", ("-m", "pytest", "one")),
            Check("second", ("-m", "pytest", "two")),
            Check("third", ("-m", "pytest", "three")),
        ],
        "/env/bin/python",
        runner=runner,
    )

    captured = capsys.readouterr()
    assert status == 7
    assert len(calls) == 2
    assert "second failed with exit code 7" in captured.err
