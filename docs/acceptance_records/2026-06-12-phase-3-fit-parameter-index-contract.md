# Phase 3 Acceptance Record: Fit Parameter Index Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened fit-result response contracts so parameter `index` fields must be integers, not merely numeric values.
- Added `integer_parameter_fields` metadata for fit-result success response contracts.
- Moved `index` from `numeric_parameter_fields` to `integer_parameter_fields` for both power-spectrum and Lomb-Scargle fit responses.
- Added contract assertion coverage that rejects non-integer fit parameter indexes.
- Added metadata coverage so future fit-result contracts can only declare integer parameter fields that are also part of the parameter field set.

## Files Changed

- `src/main/python/utils/endpoint_contracts.py`
- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`
- `src/test/python/test/api/test_endpoint_contracts.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/main/python/utils/endpoint_contracts.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py -q
```

Result: `742 passed, 2 warnings in 13.02s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.03s`
- Contract assertions: `88 passed in 0.27s`
- Endpoint contracts: `654 passed, 2 warnings in 10.36s`
- Frontend contracts: `49 passed, 2 warnings in 13.23s`
- API route contracts: `47 passed, 12 warnings in 22.99s`

## Notes

- This narrows the fit-result payload contract around parameter ordering and frontend model-selector mapping.
- Existing route fixtures satisfy the stricter contract, so no runtime compatibility change was required.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
