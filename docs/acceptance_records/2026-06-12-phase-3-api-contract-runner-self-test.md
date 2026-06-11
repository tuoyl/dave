# Phase 3 Acceptance Record: API Contract Runner Self Test

Date: 2026-06-12

## Scope

- Added `tools/run_api_contract_checks.py` and its unit test file to the aggregate compile step.
- Added an `api-contract-runner-tests` phase to the Phase 3 aggregate API contract command.
- Updated the runner unit test so the expected aggregate phase order includes the new self-test phase.

## Acceptance Commands

```bash
python -m py_compile tools/run_api_contract_checks.py src/test/python/test/tools/test_run_api_contract_checks.py
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_run_api_contract_checks.py`: 4 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 4 passed.
  - Contract assertions: 32 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- The Phase 3 aggregate command now fails if its own phase list or first-failure behavior tests break.
