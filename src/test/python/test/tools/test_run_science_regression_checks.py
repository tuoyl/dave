from __future__ import annotations

import os
import subprocess

from tools.run_science_regression_checks import (
    SCIENCE_API_TEST_MODULES,
    SCIENCE_REGRESSION_CHECKS,
    SCIENCE_WORKFLOW_COVERAGE,
    Check,
    format_workflow_coverage,
    main,
    parse_args,
    run_checks,
    science_compile_paths,
    science_test_files,
    tools_test_files,
)

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.."))
AGENTS_MD = os.path.join(REPO_ROOT, "AGENTS.md")
DOCS_README_MD = os.path.join(REPO_ROOT, "docs", "README.md")
TESTING_HARNESS_MD = os.path.join(REPO_ROOT, "docs", "testing_acceptance_harness.md")
MODEL_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "model")
UTILS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "utils")
TOOLS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "tools")


def completed(returncode):
    return subprocess.CompletedProcess(args=(), returncode=returncode)


def current_science_test_paths():
    test_paths = []
    for test_dir in (MODEL_TEST_DIR, UTILS_TEST_DIR):
        for filename in os.listdir(test_dir):
            if filename.startswith("test_") and filename.endswith(".py"):
                test_paths.append(os.path.relpath(os.path.join(test_dir, filename), REPO_ROOT))
    return tuple(sorted(test_paths))


def documented_science_workflows():
    with open(TESTING_HARNESS_MD) as testing_harness_file:
        lines = testing_harness_file.read().splitlines()

    in_matrix = False
    workflows = []
    for line in lines:
        if line == "## Scientific Workflow Matrix":
            in_matrix = True
            continue
        if in_matrix and line.startswith("## "):
            break
        if not in_matrix or not line.startswith("|"):
            continue

        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not cells or cells[0] in {"Workflow", "---"}:
            continue
        workflows.append(cells[0])

    return tuple(workflows)


def test_science_regression_checks_include_expected_phases():
    assert [check.name for check in SCIENCE_REGRESSION_CHECKS] == [
        "compile-science-regressions",
        "science-runner-tests",
        "model-regressions",
        "utils-regressions",
        "science-api-route-contracts",
    ]


def test_science_test_file_discovery_matches_current_science_tests():
    assert science_test_files() == current_science_test_paths()


def test_tools_test_file_discovery_matches_current_tools_tests():
    tools_test_paths = tuple(
        sorted(
            os.path.relpath(os.path.join(TOOLS_TEST_DIR, filename), REPO_ROOT)
            for filename in os.listdir(TOOLS_TEST_DIR)
            if filename.startswith("test_") and filename.endswith(".py")
        )
    )

    assert tools_test_files() == tools_test_paths


def test_compile_phase_uses_discovered_compile_paths():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]

    assert compile_check.name == "compile-science-regressions"
    assert compile_check.args == ("-m", "py_compile") + science_compile_paths()


def test_compile_phase_covers_every_science_test_file():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert not sorted(set(science_test_files()) - compile_paths)


def test_compile_phase_covers_every_tools_test_file():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert not sorted(set(tools_test_files()) - compile_paths)


def test_compile_phase_covers_core_science_modules():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert "src/main/python/utils/dave_engine.py" in compile_paths
    assert "src/main/python/utils/dave_reader.py" in compile_paths
    assert "src/main/python/utils/stingray_compat.py" in compile_paths
    assert "src/main/python/model/dataset.py" in compile_paths


def test_compile_phase_covers_science_api_route_contract_tests():
    compile_check = SCIENCE_REGRESSION_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert set(SCIENCE_API_TEST_MODULES).issubset(compile_paths)


def test_science_runner_executes_science_api_route_contract_tests():
    route_contract_check = SCIENCE_REGRESSION_CHECKS[-1]

    assert route_contract_check.name == "science-api-route-contracts"
    assert route_contract_check.args == (
        "-m",
        "pytest",
        "src/test/python/test/api/test_server.py",
        "-q",
    )


def test_science_workflow_inventory_matches_testing_harness_matrix():
    assert tuple(workflow.name for workflow in SCIENCE_WORKFLOW_COVERAGE) == documented_science_workflows()


def test_science_workflow_inventory_paths_exist():
    missing_paths = []

    for workflow in SCIENCE_WORKFLOW_COVERAGE:
        assert workflow.test_paths
        assert workflow.coverage_note
        for test_path in workflow.test_paths:
            if not os.path.exists(os.path.join(REPO_ROOT, test_path)):
                missing_paths.append("%s: %s" % (workflow.name, test_path))

    assert not missing_paths


def test_bootstrap_workflow_inventory_includes_simulator_adapter_coverage():
    bootstrap_workflow = next(
        workflow for workflow in SCIENCE_WORKFLOW_COVERAGE if workflow.name == "Bootstrap"
    )

    assert "src/test/python/test/utils/test_stingray_compat.py" in bootstrap_workflow.test_paths
    assert "deterministic simulator adapter checks" in bootstrap_workflow.coverage_note


def test_science_workflow_inventory_references_current_test_files():
    current_test_paths = set(science_test_files())
    unexpected_paths = []

    for workflow in SCIENCE_WORKFLOW_COVERAGE:
        for test_path in workflow.test_paths:
            if test_path not in current_test_paths and test_path not in SCIENCE_API_TEST_MODULES:
                unexpected_paths.append("%s: %s" % (workflow.name, test_path))

    assert not unexpected_paths


def test_parse_args_accepts_python_override():
    args = parse_args(["--python", "/opt/dave/bin/python"])

    assert args.python == "/opt/dave/bin/python"
    assert not args.list


def test_parse_args_accepts_list_mode():
    args = parse_args(["--list"])

    assert args.list


def test_parse_args_accepts_list_workflows_mode():
    args = parse_args(["--list-workflows"])

    assert args.list_workflows


def test_main_lists_checks_without_running_them(capsys):
    status = main(["--list"])

    assert status == 0
    assert capsys.readouterr().out.splitlines() == [
        check.name for check in SCIENCE_REGRESSION_CHECKS
    ]


def test_format_workflow_coverage_lists_name_paths_and_note():
    lines = format_workflow_coverage(SCIENCE_WORKFLOW_COVERAGE)

    assert len(lines) == len(SCIENCE_WORKFLOW_COVERAGE)
    assert lines[0].startswith("FITS events reading: ")
    assert "src/test/python/test/utils/test_dave_reader.py" in lines[0]
    assert lines[0].endswith("]")


def test_main_lists_workflow_coverage_without_running_checks(capsys):
    status = main(["--list-workflows"])

    assert status == 0
    assert capsys.readouterr().out.splitlines() == list(
        format_workflow_coverage(SCIENCE_WORKFLOW_COVERAGE)
    )


def test_science_regression_check_phases_are_documented():
    with open(TESTING_HARNESS_MD) as testing_harness_file:
        testing_harness = testing_harness_file.read()

    assert "python tools/run_science_regression_checks.py --list" in testing_harness
    assert "python tools/run_science_regression_checks.py --list-workflows" in testing_harness
    assert (
        "/path/to/dave-python tools/run_science_regression_checks.py "
        "--python /path/to/dave-python"
    ) in testing_harness
    for check in SCIENCE_REGRESSION_CHECKS:
        assert "`%s`" % check.name in testing_harness


def test_science_regression_entrypoint_is_documented_for_agents_and_maintainers():
    with open(AGENTS_MD) as agents_file:
        agents_guide = agents_file.read()
    with open(DOCS_README_MD) as docs_readme_file:
        docs_readme = docs_readme_file.read()

    command = "python tools/run_science_regression_checks.py"
    override_command = (
        "/path/to/dave-python tools/run_science_regression_checks.py "
        "--python /path/to/dave-python"
    )
    assert command in agents_guide
    assert command in docs_readme
    assert override_command in agents_guide
    assert override_command in docs_readme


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
