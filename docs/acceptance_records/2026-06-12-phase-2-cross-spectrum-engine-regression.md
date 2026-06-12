# Phase 2 Acceptance Record: Cross Spectrum Engine Regression

Date: 2026-06-12

## Scope

Cross spectrum already had adapter coverage and a broad engine smoke test. This
slice adds direct engine-level numeric coverage for
`DaveEngine.get_cross_spectrum`.

## Change

- Added `test_get_cross_spectrum_returns_frequency_lag_and_coherence_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_cross_spectrum` directly against the existing
  `test.evt` fixture for both source inputs using the GUI/API single-segment
  Leahy-normalized parameters.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - the 31-bin frequency and power arrays;
  - the power-error payload for the single-cross-spectrum path;
  - zero lag values and empty lag-error payload;
  - unit coherence values and empty coherence-error payload;
  - duration and warning payload fields.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Cross spectrum now documents engine
  numeric checks instead of only smoke coverage.

## Acceptance Criteria

- Cross spectrum has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Cross spectrum coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_cross_spectrum_returns_frequency_lag_and_coherence_grid -q
# 1 passed, 5 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Cross spectrum lists engine frequency/lag/coherence numeric checks

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 18 passed, 26 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 63 passed, 28 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current single-segment
  Leahy-normalized identical-input fixture path.
- Averaged cross spectra with external GTI inputs are now covered by
  `2026-06-12-phase-2-cross-spectrum-external-gti-regression.md`.
- Non-identical source inputs are now covered by
  `2026-06-12-phase-2-cross-spectrum-filtered-second-source-regression.md`.
- Fractional normalization is now covered by
  `2026-06-12-phase-2-cross-spectrum-fractional-normalization-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-cross-spectrum-background-regression.md`.
