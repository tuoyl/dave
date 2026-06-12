# Acceptance Record: 2026-06-12 phase-3-positive-band-counts

## Scope

- Tightened route numeric validation for energy/count band controls.
- `n_bands` must now be a positive integer for:
  - `/get_covariance_spectrum`
  - `/get_phase_lag_spectrum`
  - `/get_rms_spectrum`
  - `/get_rms_vs_countrate`
- Reused the route-layer `parse_positive_int` helper so invalid, boolean, zero,
  and negative values return structured `invalid_numeric_field` diagnostics.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `721 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `51 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for spectrum band counts.
- It prevents zero or negative band counts from reaching covariance, phase-lag,
  RMS, and RMS-vs-countrate workflows.
- It does not change valid spectrum calculations, energy range handling,
  frequency range handling, or response payloads.

## Known Gaps

- Upper-bound parity with the frontend `CONFIG.MAX_PLOT_POINTS` limit is not
  enforced server-side in this slice.
- Scientific suitability of requested energy/frequency ranges remains
  dataset-dependent.
