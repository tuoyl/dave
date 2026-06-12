# Phase 2 Acceptance Record: Phaseogram Engine Regression

Date: 2026-06-12

## Scope

Phaseogram already had adapter bin coverage and API-route contract coverage.
This slice adds direct engine-level numeric coverage for
`DaveEngine.get_phaseogram`.

## Change

- Added `test_get_phaseogram_returns_phase_time_profile_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_phaseogram` directly against the existing
  `test.evt` fixture using the GUI/API phaseogram parameters.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - the phaseogram matrix dimensions and representative matrix values;
  - phase-bin, time-bin, and mean-phase arrays;
  - profile values and Poisson confidence interval payload.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Phaseogram now references the engine
  regression test in addition to adapter and API route coverage.

## Acceptance Criteria

- Phaseogram has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Phaseogram coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phaseogram_returns_phase_time_profile_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Phaseogram lists engine, adapter, and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 15 passed, 21 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 60 passed, 23 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and phase-lag low-`n_ave` warnings.

## Known Gaps

- Alternate phase/time binning is now covered by
  `2026-06-12-phase-2-phaseogram-alternate-binning-regression.md`.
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
