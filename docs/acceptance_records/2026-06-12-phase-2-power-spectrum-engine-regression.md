# Phase 2 Acceptance Record: Power Spectrum Engine Regression

Date: 2026-06-12

## Scope

Power spectrum already had adapter coverage and a broad engine smoke test. This
slice adds direct engine-level numeric coverage for
`DaveEngine.get_power_density_spectrum`.

## Change

- Added `test_get_power_density_spectrum_returns_frequency_power_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_power_density_spectrum` directly against the
  existing `test.evt` fixture using the GUI/API single-segment Leahy-normalized
  parameters.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the 31-bin frequency and power arrays;
  - the power-error payload for the single-power-spectrum path;
  - representative frequency and power values;
  - duration and warning payload fields.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Power spectrum now documents engine
  numeric checks instead of only smoke coverage.

## Acceptance Criteria

- Power spectrum has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Power spectrum coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_power_density_spectrum_returns_frequency_power_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Power spectrum lists engine frequency/power numeric checks

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 17 passed, 23 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 62 passed, 25 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current single-segment
  Leahy-normalized fixture path.
- Averaged spectra with external GTI input are now covered by
  `2026-06-12-phase-2-power-spectrum-external-gti-regression.md`.
- Frequency rebinning is now covered by
  `2026-06-12-phase-2-power-spectrum-rebinning-regression.md`.
- Fractional normalization is now covered by
  `2026-06-12-phase-2-power-spectrum-fractional-normalization-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-power-spectrum-background-regression.md`.
