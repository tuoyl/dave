# Phase 2 Acceptance Record: Lomb-Scargle BACKSCAL Background Regression

Date: 2026-06-12

## Scope

This slice fixes and covers Lomb-Scargle background subtraction when source and
background event files provide BACKSCAL headers with a non-integer scaling
ratio.

## Change

- Imported `make_lightcurve` into `src/main/python/utils/dave_engine.py` for
  the existing BACKSCAL background branch.
- Converted background lightcurve counts and errors to floating arrays before
  applying the BACKSCAL ratio. This preserves fractional scaling and avoids
  NumPy integer in-place casting failures.
- Added `write_event_file_with_backscale` in
  `src/test/python/test/utils/test_dave_engine.py`.
- Added
  `test_get_lomb_scargle_results_applies_backscale_background_scaling`.
- The test calls `DaveEngine.get_lomb_scargle_results` with temporary event
  FITS files using `BACKSCAL=2` for the source and `BACKSCAL=4` for a
  decimated background.

## Acceptance Criteria

- Lomb-Scargle BACKSCAL background scaling returns a normal four-section
  periodogram response instead of an engine warning payload.
- Fractional source/background BACKSCAL ratios are accepted without integer
  casting errors.
- Representative frequency, power, duration, and warning payload values are
  stable.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lomb_scargle_results_applies_backscale_background_scaling -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 115 passed, 107 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- The shared BACKSCAL lightcurve subtraction helper is also covered directly by
  `2026-06-12-phase-2-lightcurve-backscale-background-regression.md`.
  Other downstream workflows can still receive dedicated BACKSCAL regression
  tests in future slices.
