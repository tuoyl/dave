# Phase 2 Acceptance Record: Phaseogram Alternate Binning Regression

Date: 2026-06-12

## Scope

This slice deepens Phaseogram engine regression coverage for alternate phase and
time binning.

## Change

- Added `test_get_phaseogram_respects_alternate_phase_time_binning` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_phaseogram` directly against the existing
  `test.evt` fixture with `nph=12` and `nt=6`.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - the alternate phaseogram matrix row and column dimensions;
  - phase edges, time edges, and doubled mean-phase/profile arrays;
  - representative matrix counts, profile counts, and Poisson confidence
    interval values.

## Acceptance Criteria

- Phaseogram has direct engine-level numeric coverage for a non-default
  phase/time binning configuration.
- The existing Phaseogram engine regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phaseogram_respects_alternate_phase_time_binning -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 67 passed, 32 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Frequency derivatives are now covered by
  `2026-06-12-phase-2-phaseogram-frequency-derivative-regression.md`.
- Binary time-delay correction is now covered by
  `2026-06-12-phase-2-phaseogram-binary-correction-regression.md`.
- External GTI filtering is now covered by
  `2026-06-12-phase-2-phaseogram-external-gti-regression.md`.
- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-phaseogram-background-noop-regression.md`.
- Future science-design work should decide whether Phaseogram should implement
  real background correction.
