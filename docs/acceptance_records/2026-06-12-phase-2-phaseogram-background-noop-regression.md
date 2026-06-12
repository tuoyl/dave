# Phase 2 Acceptance Record: Phaseogram Background No-Op Regression

Date: 2026-06-12

## Scope

This slice documents and protects the current Phaseogram engine compatibility
behavior for background inputs.

## Change

- Added `test_get_phaseogram_preserves_legacy_background_noop_behavior` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_phaseogram` twice against the existing
  `test.evt` fixture:
  - once without `bck_destination`;
  - once with a valid background destination.
- The test asserts both results are identical.

## Rationale

The Phaseogram route and frontend request payload include `bck_filename`, but
`DaveEngine.get_phaseogram` currently does not apply background subtraction.
Locking this behavior makes the compatibility boundary explicit before a future
science-design slice decides whether and how background-corrected phaseograms
should be computed.

## Acceptance Criteria

- Phaseogram has direct engine-level coverage for the current background-input
  behavior.
- Existing Phaseogram regressions for default binning, alternate binning,
  frequency derivatives, binary correction, and external GTI filtering remain
  valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phaseogram_preserves_legacy_background_noop_behavior -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 71 passed, 36 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Future science-design work should decide whether Phaseogram should implement
  real background correction and define the expected event/lightcurve semantics
  before changing the engine behavior.
