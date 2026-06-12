# Acceptance Record: 2026-06-12 phase-3-pulse-search-positive-segment-size

## Scope

- Tightened Pulse Search route numeric validation for `segment_size`.
- `segment_size` must now be a positive float for `/get_pulse_search`.
- Added a route-layer `parse_positive_float` helper that preserves the existing
  `invalid_numeric_field` response shape for non-numeric and boolean values.
- Left other analysis routes using plain `parse_float` for `segment_size`
  because several PDS and RMS workflows use `0` as an existing sentinel value.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `709 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Pulse Search controls.
- It prevents zero or negative segment lengths from reaching the pulse search
  workflow, matching the frontend control minimum.
- It does not change valid pulse search calculations, mode selection,
  frequency-range handling, or response payloads.

## Known Gaps

- Frontend max-bound parity for Pulse Search `segment_size` is covered by
  `2026-06-12-phase-3-pulse-search-segment-size-bounds-contract.md`.
- Frequency-range suitability remains dataset-dependent and needs scientific
  workflow coverage before deeper validation.
