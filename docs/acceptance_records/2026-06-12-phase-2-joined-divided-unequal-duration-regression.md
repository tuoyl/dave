# Phase 2 Acceptance Record: Joined/Divided Unequal Duration Regression

Date: 2026-06-12

## Scope

This slice expands direct Joined/divided lightcurve coverage for unequal
lightcurve durations.

## Change

- Added `write_truncated_lightcurve_file` in
  `src/test/python/test/utils/test_dave_engine.py` to generate a temporary
  shorter FITS lightcurve from the existing `Test_Input_2.lc` fixture.
- Added `test_get_joined_lightcurves_warns_for_unequal_durations`.
- Added `test_get_divided_lightcurve_ds_returns_empty_key_for_unequal_durations`.

## Acceptance Criteria

- `DaveEngine.get_joined_lightcurves` returns the current warning payload for
  unequal lightcurve durations.
- `DaveEngine.get_divided_lightcurve_ds` returns the current empty cache-key
  sentinel for unequal lightcurve durations.
- Existing joined/divided numeric, user-filter, and background regressions
  remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_joined_lightcurves_warns_for_unequal_durations src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurve_ds_returns_empty_key_for_unequal_durations -q
# 2 passed, 4 warnings

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 113 passed, 105 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- The current engine behavior is now covered for equal-duration numeric joins,
  color ratios, four-color ratios, user filters, background subtraction, and
  unequal-duration sentinels. Future slices can still redesign warning/error
  payload consistency as part of Phase 3 endpoint contracts.
