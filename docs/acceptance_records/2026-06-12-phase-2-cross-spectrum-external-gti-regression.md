# Phase 2 Acceptance Record: Cross Spectrum External GTI Regression

Date: 2026-06-12

## Scope

This slice fixes and covers Cross spectrum engine behavior when the GUI passes
external GTI files.

## Change

- Updated `DaveEngine.get_cross_spectrum` to check loaded GTIs explicitly with
  `gti is None or len(gti) == 0`.
- Added `test_get_cross_spectrum_uses_external_gti` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_cross_spectrum` directly against the existing
  `test.evt` fixture and `test_Gtis.evt` GTI fixture using averaged Leahy
  normalization.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - the external-GTI frequency grid;
  - representative averaged power and power-error arrays;
  - lag and coherence value/error arrays;
  - duration and empty warning payload.

## Acceptance Criteria

- Cross spectrum accepts loaded numpy GTI arrays without raising truth value
  ambiguity exceptions.
- Cross spectrum uses the external GTIs through the averaged cross-spectrum
  path.
- The existing single-segment Cross spectrum regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_cross_spectrum_uses_external_gti -q
# 1 passed, 7 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 89 passed, 58 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Non-identical source inputs are now covered by
  `2026-06-12-phase-2-cross-spectrum-filtered-second-source-regression.md`.
- Fractional normalization is now covered by
  `2026-06-12-phase-2-cross-spectrum-fractional-normalization-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-cross-spectrum-background-regression.md`.
