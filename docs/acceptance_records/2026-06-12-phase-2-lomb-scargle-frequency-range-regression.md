# Phase 2 Acceptance Record: Lomb-Scargle Frequency Range Regression

Date: 2026-06-12

## Scope

This slice deepens Lomb-Scargle engine regression coverage for explicit
frequency-range controls.

## Change

- Added `test_get_lomb_scargle_results_respects_frequency_range` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lomb_scargle_results` directly against the
  existing `test.evt` fixture with a narrowed `freq_range=[0.005, 0.012]`.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the narrowed 8-point frequency grid;
  - representative standard-normalized power values;
  - duration and warning payload fields.

## Acceptance Criteria

- Lomb-Scargle has direct engine-level numeric coverage for explicit frequency
  range controls.
- Existing Lomb-Scargle regressions for the default fixture range and PSD
  normalization remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lomb_scargle_results_respects_frequency_range -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 73 passed, 38 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Periodogram sampling density is now covered by
  `2026-06-12-phase-2-lomb-scargle-samples-per-peak-regression.md`.
- External GTI filtering is now covered by
  `2026-06-12-phase-2-lomb-scargle-external-gti-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-lomb-scargle-background-regression.md`.
- Non-identical source/background rates are covered by
  `2026-06-12-phase-2-lomb-scargle-decimated-background-regression.md`.
- BACKSCAL-specific scaling is covered by
  `2026-06-12-phase-2-lomb-scargle-backscale-background-regression.md`, with
  direct lightcurve subtraction coverage in
  `2026-06-12-phase-2-lightcurve-backscale-background-regression.md`.
