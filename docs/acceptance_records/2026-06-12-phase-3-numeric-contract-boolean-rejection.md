# Phase 3 Acceptance Record: Numeric Contract Boolean Rejection

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Added a shared numeric predicate for success response contract assertions so `bool` is not accepted as a numeric value.
- Applied the stricter numeric check to scalar series, numeric series, numeric error values, numeric matrices, nested numeric value objects, bootstrap parameter error objects, fit parameters, fit statistics, and existing finite-number checks.
- Preserved the explicit `fixed` boolean fit-parameter field as the only fit-result boolean field.
- Added negative contract tests for boolean values in numeric error arrays, matrices, nested value objects, parameter error objects, scalar series, fit parameters, and fit statistics.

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

Result: `83 passed in 0.41s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.06s`
- Contract assertions: `83 passed in 0.20s`
- Endpoint contracts: `653 passed, 2 warnings in 12.40s`
- Frontend contracts: `40 passed, 2 warnings in 9.44s`
- API route contracts: `47 passed, 12 warnings in 23.08s`

## Notes

- Existing API route fixtures do not emit boolean values for numeric response fields.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
