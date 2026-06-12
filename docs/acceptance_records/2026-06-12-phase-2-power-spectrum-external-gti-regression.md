# Phase 2 Acceptance Record: Power Spectrum External GTI Regression

Date: 2026-06-12

## Scope

This slice fixes and covers Power spectrum engine behavior when the GUI passes
an external GTI file.

## Change

- Updated `create_power_density_spectrum` to check loaded GTIs explicitly with
  `gti is None or len(gti) == 0`.
- Added `test_get_power_density_spectrum_uses_external_gti` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_power_density_spectrum` directly against the
  existing `test.evt` fixture and `test_Gtis.evt` GTI fixture using averaged
  Leahy normalization.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the external-GTI frequency grid;
  - representative averaged power and power-error arrays;
  - duration and empty warning payload.

## Acceptance Criteria

- Power spectrum accepts a loaded numpy GTI array without raising a truth value
  ambiguity exception.
- Power spectrum uses the external GTI rather than falling back to the default
  lightcurve GTI path.
- The existing single-segment Power spectrum regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_power_density_spectrum_uses_external_gti -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 85 passed, 50 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Frequency rebinning is now covered by
  `2026-06-12-phase-2-power-spectrum-rebinning-regression.md`.
- Fractional normalization is now covered by
  `2026-06-12-phase-2-power-spectrum-fractional-normalization-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-power-spectrum-background-regression.md`.
