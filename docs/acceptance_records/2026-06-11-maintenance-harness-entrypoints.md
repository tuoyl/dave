# Maintenance Harness Entrypoints

Date: 2026-06-11

## Scope

- Updated `docs/README.md` to show the Phase 3 API contract and Phase 4 Electron smoke aggregate commands during modern development bootstrap.
- Updated `docs/testing_acceptance_harness.md` so the Continuous Maintenance Harness includes `python tools/run_api_contract_checks.py` and `smoke-phase4`.
- Updated `AGENTS.md` so future agents know which aggregate harness to prefer for API contract work and Electron startup/smoke work.

## Verification

- `rg -n "run_api_contract_checks|smoke-phase4|DAVE_PYTHON_COMMAND=/path/to/dave-python" AGENTS.md docs/README.md docs/testing_acceptance_harness.md`
- `python tools/run_api_contract_checks.py --help`
- `env -u DAVE_PYTHON_COMMAND -u PYTHON node src/main/js/electron/test/electron_phase4_smoke.test.js`
- `conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q`
- `node src/main/js/electron/test/electron_phase4_smoke_runner.test.js`
- `git diff --check`

## Results

- Harness entrypoint references are present in maintainer and agent-facing docs.
- API contract harness help command exits successfully.
- `smoke-phase4` without a Python command fails fast with the expected diagnostic.
- API contract harness unit tests passed: `4 passed`.
- Electron Phase 4 smoke runner unit tests passed.
- Whitespace check passed.

## Known Gaps

- This is a documentation-only maintenance-entrypoint slice. It does not rerun the full API contract aggregate or full Phase 4 smoke aggregate, which were verified in the preceding harness commits.
