# Acceptance Record: 2026-06-12 phase-3-lomb-scargle-frontend-bounds-contract

## Scope

- Aligned Lomb-Scargle backend sampling-control validation with the frontend
  Periodogram controls.
- Added bounded positive integer contracts for `nyquist_factor` and
  `samples_per_peak`.
- Added frontend static contract coverage for both Lomb-Scargle plot classes
  that initialize and expose those controls.

## Change

- `/get_lomb_scargle_results` now rejects `nyquist_factor` and
  `samples_per_peak` values above `100`.
- `/get_fit_lomb_scargle_result` now rejects `nyquist_factor` and
  `samples_per_peak` values above `100`.
- Existing zero, negative, non-integer, and boolean diagnostics continue to use
  the route-layer numeric validation helpers.
- `test_frontend_contract.py` now checks the `PgPlot` and `FreqRangePlot`
  `ls_opts` bounds and default plot-config initialization for:
  - `samples_per_peak`: default `5`, min `1`, max `100`;
  - `nyquist_factor`: default `1`, min `1`, max `100`.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_over_max_positive_integer_controls src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_zero_positive_integer_controls src/test/python/test/api/test_frontend_contract.py::test_lomb_scargle_plot_control_bounds_match_backend_contracts -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Focused endpoint/frontend contracts passed: `26 passed, 2 warnings`.
- API contract runner tests passed: `12 passed`.
- Contract assertions passed: `104 passed`.
- Endpoint contracts passed: `757 passed, 2 warnings`.
- Frontend contracts passed: `58 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Lomb-Scargle analysis and fitting
  controls.
- It prevents out-of-range Lomb-Scargle sampling-control values from reaching
  the workflow, matching the frontend control maximums.
- It does not change valid Lomb-Scargle calculations, model fitting, frequency
  range behavior, or response payloads.

## Known Gaps

- Frequency-range suitability remains dataset-dependent and needs scientific
  workflow coverage before deeper validation.
- The static frontend checks do not execute browser JavaScript; browser-level
  Periodogram control smoke coverage remains Phase 4/5 work.
