from __future__ import annotations

import os


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.."))
AGENTS_MD = os.path.join(REPO_ROOT, "AGENTS.md")
TESTING_HARNESS_MD = os.path.join(REPO_ROOT, "docs", "testing_acceptance_harness.md")
RELEASE_NOTES_TEMPLATE_MD = os.path.join(REPO_ROOT, "docs", "release_notes_template.md")


REQUIRED_CONTINUOUS_MAINTENANCE_COMMANDS = (
    "git status --short",
    "python --version",
    "python -m pytest src/test/python --collect-only -q",
    "python -m pytest src/test/python -q",
    "python tools/run_science_regression_checks.py",
    "python tools/run_api_contract_checks.py",
    "node --version",
    "npm --prefix src/main/js/electron --version",
    "npm --prefix src/main/js/electron run check-node-runtime",
    "DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4",
    "DAVE_PHASE4_SMOKE_TIMEOUT_MS=180000 DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4",
)


def _section_lines(source, heading):
    lines = source.splitlines()
    start = lines.index(heading)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("## "):
            return lines[start:index]
    return lines[start:]


def _first_fenced_block(section_lines):
    in_block = False
    block_lines = []
    for line in section_lines:
        if line.startswith("```"):
            if in_block:
                return block_lines
            in_block = True
            continue
        if in_block:
            block_lines.append(line)
    return block_lines


def continuous_maintenance_commands():
    with open(TESTING_HARNESS_MD) as testing_harness_file:
        testing_harness = testing_harness_file.read()

    section = _section_lines(testing_harness, "## Continuous Maintenance Harness")
    return tuple(line for line in _first_fenced_block(section) if line.strip())


def test_continuous_maintenance_harness_documents_required_commands_in_order():
    assert continuous_maintenance_commands() == REQUIRED_CONTINUOUS_MAINTENANCE_COMMANDS


def test_agents_guide_points_at_phase_specific_maintenance_entrypoints():
    with open(AGENTS_MD) as agents_file:
        agents_guide = agents_file.read()

    for command in (
        "git status --short",
        "python -m pytest src/test/python -q",
        "python tools/run_science_regression_checks.py",
        "python tools/run_api_contract_checks.py",
        "DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4",
        "npm --prefix src/main/js/electron run check-node-runtime",
        "DAVE_PHASE4_SMOKE_TIMEOUT_MS=<milliseconds>",
    ):
        assert command in agents_guide


def test_release_notes_template_covers_release_gate_disclosures():
    with open(TESTING_HARNESS_MD) as testing_harness_file:
        testing_harness = testing_harness_file.read()
    with open(RELEASE_NOTES_TEMPLATE_MD) as release_notes_file:
        release_notes_template = release_notes_file.read()

    assert "docs/release_notes_template.md" in testing_harness
    for heading in (
        "## Dependency Upgrades",
        "## API Changes",
        "## Scientific Behavior Changes",
        "## GUI And Packaging Changes",
        "## Verification",
        "## Known Gaps",
    ):
        assert heading in release_notes_template
