# Phase 2 Acceptance Record: Lomb-Scargle PSD Normalization Regression

Date: 2026-06-12

## Scope

This slice deepens Lomb-Scargle engine regression coverage for alternate
periodogram normalization.

## Change

- Added `test_get_lomb_scargle_results_respects_psd_normalization` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lomb_scargle_results` directly against the
  existing `test.evt` fixture with `ls_norm="psd"`.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the frequency grid length and representative frequency values;
  - PSD-normalized power values, duration payload, and warning payload.

## Acceptance Criteria

- Lomb-Scargle has direct engine-level numeric coverage for a non-default
  normalization.
- The existing standard-normalization Lomb-Scargle regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lomb_scargle_results_respects_psd_normalization -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 72 passed, 37 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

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
  `2026-06-12-phase-2-lomb-scargle-backscale-background-regression.md`, with
  direct lightcurve subtraction coverage in
  `2026-06-12-phase-2-lightcurve-backscale-background-regression.md`.
