# Phase 3 Acceptance Record: Bootstrap Parameter Error Index Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened bootstrap `parameter_errors` response contracts so each parameter `index` must be an integer.
- Rejected boolean and non-integer numeric indexes for `parameter_error_object_series`.
- Kept `err` values numeric and finite while making the parameter index rule match the fit-result parameter index contract.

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

Result: `89 passed in 0.31s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.05s`
- Contract assertions: `89 passed in 0.19s`
- Endpoint contracts: `654 passed, 2 warnings in 11.81s`
- Frontend contracts: `49 passed, 2 warnings in 8.26s`
- API route contracts: `47 passed, 12 warnings in 21.90s`

## Notes

- Existing bootstrap route fixtures satisfy the stricter integer index contract.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
