# Acceptance Record: 2026-06-12 phase-3-pulse-search-segment-size-bounds-contract

## Scope

- Aligned `/get_pulse_search` backend `segment_size` validation with the
  frontend Pulse Search control maximum.
- Added a bounded positive float route helper for expensive numeric controls
  that accept fractional values.

## Change

- Added `parse_bounded_positive_float` to the route-layer validation helpers.
- `/get_pulse_search` now rejects `segment_size` values above `100000`.
- Existing zero, negative, non-numeric, and boolean diagnostics continue to use
  the route-layer numeric validation path.
- Left other analysis routes using plain `parse_float` for `segment_size`
  because several PDS and RMS workflows use `0` as an existing sentinel value.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_over_max_positive_float_controls src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_zero_positive_float_controls src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_negative_positive_float_controls -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Focused endpoint contracts passed: `3 passed, 2 warnings`.
- API contract runner tests passed: `12 passed`.
- Contract assertions passed: `104 passed`.
- Endpoint contracts passed: `758 passed, 2 warnings`.
- Frontend contracts passed: `58 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Pulse Search controls.
- It prevents out-of-range segment lengths from reaching the pulse search
  workflow, matching the frontend control maximum.
- It does not change valid pulse search calculations, mode selection,
  frequency-range handling, or response payloads.

## Known Gaps

- Frequency-range suitability remains dataset-dependent and needs scientific
  workflow coverage before deeper validation.
- The legacy PH tab still builds controls via string templates; a later Phase 5
  modernization should move these into testable view/component helpers.
