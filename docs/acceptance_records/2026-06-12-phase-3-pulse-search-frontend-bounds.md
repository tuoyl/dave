# Acceptance Record: 2026-06-12 phase-3-pulse-search-frontend-bounds

## Scope

- Tightened Pulse Search frontend contract coverage for advanced controls.
- `segment_size` now uses `getInputFloatValueCropped` in the PH tab so
  fractional segment lengths are preserved before reaching the positive-float
  server contract.
- Added frontend contract tests for Pulse Search control defaults and bounds:
  `oversampling`, `nharm`, `nbin`, and `segment_size`.
- Kept `oversampling`, `nharm`, and `nbin` on integer cropping because the
  server route contract requires positive integers for those controls.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Frontend contracts passed: `51 passed, 2 warnings`.
- Endpoint contracts passed: `709 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a frontend/API parity slice for Pulse Search controls.
- It preserves non-integer segment lengths entered by users while still
  enforcing the frontend lower bound of `1`.
- It does not change pulse search algorithms, response payloads, or candidate
  frequency rendering.

## Known Gaps

- The frontend contract now locks the current Pulse Search bounds, but deeper
  validation of scientifically meaningful frequency ranges remains
  dataset-dependent.
- The legacy PH tab still builds controls via string templates; a later Phase 5
  modernization should move these into testable view/component helpers.
