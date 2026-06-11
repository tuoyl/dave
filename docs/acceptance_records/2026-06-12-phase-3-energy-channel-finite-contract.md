# Phase 3 Acceptance Record: Energy Channel Finite Contract

Date: 2026-06-12

## Scope

- Tightened the `energy-channel-map` success response assertion used by `apply_rmf_file_to_dataset`.
- Required every returned energy-channel value to be finite, rejecting `NaN` and infinite values.
- Added a negative regression test for non-finite energy-channel map values.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 33 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 33 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This extends finite numeric response checks beyond `series-list` and `fit-result` to RMF-derived energy maps.
