# Phase 2 Acceptance Record: Lomb-Scargle Engine Regression

Date: 2026-06-12

## Scope

Lomb-Scargle already had adapter frequency-grid coverage and API-route
contract coverage. This slice adds direct engine-level numeric coverage for
`DaveEngine.get_lomb_scargle_results`.

## Change

- Added `test_get_lomb_scargle_results_returns_frequency_power_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lomb_scargle_results` directly against the
  existing `test.evt` fixture using the GUI/API periodogram parameters.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the 20-bin frequency and power arrays;
  - the empty power-error payload;
  - representative frequency and power values;
  - the duration and warning payload fields.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Lomb-Scargle now references the engine
  regression test in addition to adapter and API route coverage.

## Acceptance Criteria

- Lomb-Scargle has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Lomb-Scargle coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lomb_scargle_results_returns_frequency_power_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Lomb-Scargle lists engine, adapter, and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 13 passed, 19 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 58 passed, 21 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current fixture frequency-grid path.
- PSD normalization is now covered by
  `2026-06-12-phase-2-lomb-scargle-psd-normalization-regression.md`.
- Explicit frequency ranges are now covered by
  `2026-06-12-phase-2-lomb-scargle-frequency-range-regression.md`.
- Periodogram sampling density is now covered by
  `2026-06-12-phase-2-lomb-scargle-samples-per-peak-regression.md`.
- External GTI filtering is now covered by
  `2026-06-12-phase-2-lomb-scargle-external-gti-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-lomb-scargle-background-regression.md`.
- Non-identical source/background rates are covered by
  `2026-06-12-phase-2-lomb-scargle-decimated-background-regression.md`.
- BACKSCAL-specific scaling is covered by
  `2026-06-12-phase-2-lomb-scargle-backscale-background-regression.md`.
