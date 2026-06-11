# Phase 3 Acceptance Record: API Contract Runner List Mode

Date: 2026-06-12

## Scope

- Added `--list` to `tools/run_api_contract_checks.py` so maintainers can inspect the aggregate Phase 3 check phases without running them.
- Added unit tests for `--list` parsing and `main(["--list"])` output.
- Documented `python tools/run_api_contract_checks.py --list` in the L3 API contract test harness section.

## Acceptance Commands

```bash
python -m py_compile tools/run_api_contract_checks.py src/test/python/test/tools/test_run_api_contract_checks.py
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py --list
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_run_api_contract_checks.py`: 6 passed.
- `tools/run_api_contract_checks.py --list`: printed the six aggregate phases.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 32 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This gives future agents a cheap way to verify the Phase 3 aggregate contents before running the full contract suite.
