# Phase 3 Acceptance Record: Bulk Analysis Nonblank Fields Contract

Date: 2026-06-12

## Scope

- Tightened the `bulk-analysis-result` success response assertion.
- Required `outdir` to contain non-whitespace content.
- Required each plot config `plotId` to contain non-whitespace content.
- Required plot config filenames to contain non-whitespace content.
- Added negative regression tests for blank output directories, plot ids, and plot filenames.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 38 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 38 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This keeps bulk-analysis outputs usable by the frontend by rejecting blank identifiers and file references in the contract harness.
