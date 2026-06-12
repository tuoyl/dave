# Phase 2 Acceptance Record: Dynamical External GTI Regression

Date: 2026-06-12

## Scope

This slice fixes and covers Dynamical spectrum engine behavior when the GUI
passes an external GTI file.

## Change

- Updated `DaveEngine.get_dynamical_spectrum` to check loaded GTIs explicitly
  with `gti is None or len(gti) == 0`.
- Added `test_get_dynamical_spectrum_uses_external_gti` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_dynamical_spectrum` directly against the
  existing `test.evt` fixture and `test_Gtis.evt` GTI fixture.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - the filtered frequency grid;
  - representative per-GTI time-bin power arrays;
  - the external-GTI time bins and duration payload;
  - that the warning payload remains empty instead of reporting default GTI
    splitting.

## Acceptance Criteria

- Dynamical spectrum accepts a loaded numpy GTI array without raising a truth
  value ambiguity exception.
- Dynamical spectrum uses the external GTI rather than falling back to the
  default lightcurve GTI split path.
- The existing default, frequency-range, and segment-size Dynamical spectrum
  regressions remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_dynamical_spectrum_uses_external_gti -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 82 passed, 47 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Background input handling is now covered by
  `2026-06-12-phase-2-dynamical-background-regression.md`.
