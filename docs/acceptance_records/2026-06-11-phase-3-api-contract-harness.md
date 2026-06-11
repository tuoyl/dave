# Phase 3 API Contract Harness

Date: 2026-06-11

## Scope

- Added `tools/run_api_contract_checks.py` as the aggregate Phase 3 API contract maintenance command.
- The runner executes API contract compilation, contract assertion tests, endpoint schema contract tests, frontend service contract tests, and API route success/error contract tests in sequence.
- Added `src/test/python/test/tools/test_run_api_contract_checks.py` so the runner command list and first-failure behavior are covered by the default Python test tree.
- Updated `docs/testing_acceptance_harness.md` so L3 points at `python tools/run_api_contract_checks.py`, with direct pytest commands kept as a fallback.

## Verification

- `python -m py_compile tools/run_api_contract_checks.py src/test/python/test/tools/test_run_api_contract_checks.py`
- `conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q`
- `conda run -n dave-dev python tools/run_api_contract_checks.py`
- `conda run -n dave-dev python -m pytest src/test/python/test/tools --collect-only -q`
- `git diff --check`

## Results

- API contract harness unit tests passed: `4 passed`.
- API contract aggregate passed:
  - contract assertions: `17 passed`;
  - endpoint contracts: `493 passed, 2 warnings`;
  - frontend contracts: `39 passed, 2 warnings`;
  - API route contracts: `47 passed, 12 warnings`.
- The new tool tests are collected from the default Python test tree.
- Whitespace check passed.

## Known Gaps

- This harness covers Phase 3 API contracts only. Full scientific regression and Electron smoke coverage remain separate L4/L5 checks.
