from __future__ import annotations

import subprocess

from tools.run_api_contract_checks import API_CONTRACT_CHECKS, Check, main, parse_args, run_checks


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
