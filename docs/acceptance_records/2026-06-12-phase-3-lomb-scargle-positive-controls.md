# Acceptance Record: 2026-06-12 phase-3-lomb-scargle-positive-controls

## Scope

- Tightened Lomb-Scargle request numeric validation.
- `nyquist_factor` and `samples_per_peak` must now be positive integers for:
  - `get_lomb_scargle_results`
  - `get_fit_lomb_scargle_result`
- Kept non-integer and boolean diagnostics in the numeric validation layer.
- Aligned backend validation with the frontend controls, which use a minimum
  value of `1` for both fields.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `701 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Lomb-Scargle analysis and fitting
  controls.
- It prevents zero or negative sampling-control values from reaching the
  Lomb-Scargle workflow.
- It does not change valid Lomb-Scargle calculations, model fitting, or
  response payloads.

## Known Gaps

- Frontend max-bound parity for `nyquist_factor` and `samples_per_peak` is
  covered by `2026-06-12-phase-3-lomb-scargle-frontend-bounds-contract.md`.
- Frequency-range suitability remains dataset-dependent and needs scientific
  workflow coverage before deeper validation.
