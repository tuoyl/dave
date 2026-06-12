# Phase 3 Acceptance Record: Error Values Numeric Series Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened `series-list` success response contract assertions for `error_values`.
- Required `error_values` to appear only on series declared in `numeric_series`.
- Rejected `error_values` on string series, numeric matrix series, and nested numeric value-object series.
- Added negative assertion tests for each rejected non-numeric-series shape.

## Files Changed

- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
```

Result: `87 passed in 0.22s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.05s`
- Contract assertions: `87 passed in 0.20s`
- Endpoint contracts: `653 passed, 2 warnings in 11.43s`
- Frontend contracts: `40 passed, 2 warnings in 8.78s`
- API route contracts: `47 passed, 12 warnings in 21.61s`

## Notes

- Existing route fixtures only emit `error_values` on ordinary numeric plotting series.
- This slice does not change frontend payloads or scientific computations; it prevents response shape drift at the API contract layer.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
