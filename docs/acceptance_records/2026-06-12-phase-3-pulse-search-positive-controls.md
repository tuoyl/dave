# Acceptance Record: 2026-06-12 phase-3-pulse-search-positive-controls

## Scope

- Tightened Pulse Search route numeric validation.
- `oversampling`, `nharm`, and `nbin` must now be positive integers.
- Reused the route-layer `parse_positive_int` helper so non-integer and
  boolean values still return the existing `invalid_numeric_field` diagnostics.
- Kept `segment_size` unchanged in this slice because it follows the float
  conversion path and should be handled separately.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `707 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Pulse Search controls.
- It prevents zero or negative integer control values from reaching the pulse
  search workflow.
- It does not change valid pulse search calculations, mode selection, segment
  handling, or response payloads.

## Known Gaps

- `segment_size` positivity and frontend upper-bound parity are not enforced by
  this slice.
- Frequency-range suitability remains dataset-dependent and needs scientific
  workflow coverage before deeper validation.
