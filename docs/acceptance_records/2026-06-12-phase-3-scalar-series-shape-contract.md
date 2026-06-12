# Phase 3 Acceptance Record: Scalar Series Shape Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened `series-list` success response contract assertions for declared scalar series.
- Required scalar series entries, such as `auto_white_noise`, to contain exactly `values`.
- Rejected `error_values` and any other extra fields on scalar series entries.
- Added a negative assertion test for scalar series carrying `error_values`.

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

Result: `84 passed in 0.21s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.03s`
- Contract assertions: `84 passed in 0.20s`
- Endpoint contracts: `653 passed, 2 warnings in 10.63s`
- Frontend contracts: `40 passed, 2 warnings in 8.66s`
- API route contracts: `47 passed, 12 warnings in 23.33s`

## Notes

- Existing API route fixtures already return scalar series entries with only `values`.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
