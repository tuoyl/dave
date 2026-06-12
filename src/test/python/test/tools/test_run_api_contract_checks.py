from __future__ import annotations

import os
import subprocess

from tools.run_api_contract_checks import (
    API_CONTRACT_MODULES,
    API_CONTRACT_CHECKS,
    Check,
    api_contract_compile_paths,
    api_contract_test_files,
    main,
    parse_args,
    run_checks,
    tools_test_files,
)

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.."))
AGENTS_MD = os.path.join(REPO_ROOT, "AGENTS.md")
DOCS_README_MD = os.path.join(REPO_ROOT, "docs", "README.md")
TESTING_HARNESS_MD = os.path.join(REPO_ROOT, "docs", "testing_acceptance_harness.md")
API_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "api")
TOOLS_TEST_DIR = os.path.join(REPO_ROOT, "src", "test", "python", "test", "tools")


def completed(returncode):
    return subprocess.CompletedProcess(args=(), returncode=returncode)


def test_api_contract_checks_include_expected_phases():
    assert [check.name for check in API_CONTRACT_CHECKS] == [
        "compile-api-contracts",
        "api-contract-runner-tests",
        "contract-assertions",
        "endpoint-contracts",
        "frontend-contracts",
        "api-route-contracts",
    ]


def test_compile_phase_covers_every_api_contract_test_file():
    compile_check = API_CONTRACT_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert compile_check.name == "compile-api-contracts"
    assert not sorted(set(api_contract_test_files()) - compile_paths)


def test_api_contract_test_file_discovery_matches_current_api_tests():
    api_test_paths = tuple(
        sorted(
            os.path.relpath(os.path.join(API_TEST_DIR, filename), REPO_ROOT)
            for filename in os.listdir(API_TEST_DIR)
            if filename.startswith("test_") and filename.endswith(".py")
        )
    )

    assert api_contract_test_files() == api_test_paths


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
    compile_check = API_CONTRACT_CHECKS[0]

    assert compile_check.args == ("-m", "py_compile") + api_contract_compile_paths()


def test_compile_phase_covers_api_contract_assertion_helpers():
    compile_check = API_CONTRACT_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert "src/test/python/test/api/contract_assertions.py" in compile_paths


def test_compile_phase_covers_api_contract_runtime_modules():
    compile_check = API_CONTRACT_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert set(API_CONTRACT_MODULES).issubset(compile_paths)
    assert "src/main/python/server.py" in compile_paths
    assert "src/main/python/utils/dave_endpoint.py" in compile_paths
    assert "src/main/python/utils/request_validation.py" in compile_paths


def test_compile_phase_covers_every_tools_test_file():
    compile_check = API_CONTRACT_CHECKS[0]
    compile_paths = set(compile_check.args[2:])

    assert not sorted(set(tools_test_files()) - compile_paths)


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
        check.name for check in API_CONTRACT_CHECKS
    ]


def test_api_contract_check_phases_are_documented():
    with open(TESTING_HARNESS_MD) as testing_harness_file:
        testing_harness = testing_harness_file.read()

    assert "python tools/run_api_contract_checks.py --list" in testing_harness
    assert (
        "/path/to/dave-python tools/run_api_contract_checks.py "
        "--python /path/to/dave-python"
    ) in testing_harness
    for check in API_CONTRACT_CHECKS:
        assert "`%s`" % check.name in testing_harness


def test_api_contract_entrypoint_is_documented_for_agents_and_maintainers():
    with open(AGENTS_MD) as agents_file:
        agents_guide = agents_file.read()
    with open(DOCS_README_MD) as docs_readme_file:
        docs_readme = docs_readme_file.read()

    command = "python tools/run_api_contract_checks.py"
    override_command = (
        "/path/to/dave-python tools/run_api_contract_checks.py "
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
    assert "api contract checks passed" in capsys.readouterr().out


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
