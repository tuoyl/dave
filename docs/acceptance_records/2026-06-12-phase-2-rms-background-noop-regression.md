# Phase 2 Acceptance Record: RMS Background No-op Regression

Date: 2026-06-12

## Scope

This slice locks the current legacy behavior for RMS endpoints when callers pass
a background file. `DaveEngine.get_rms_spectrum` and
`DaveEngine.get_rms_vs_countrate` accept `bck_destination`, but their current
implementations build spectra directly from RMF-enriched event lists and do not
apply background subtraction.

## Change

- Added `assert_result_sections_allclose` in
  `src/test/python/test/utils/test_dave_engine.py` for comparing multi-section
  engine result payloads.
- Added `test_get_rms_spectrum_preserves_legacy_background_noop_behavior`.
- Added `test_get_rms_vs_countrate_preserves_legacy_background_noop_behavior`.
- Each test:
  - creates a deterministic minimal RMF and applies it to `test.evt`;
  - calls the engine endpoint once without background and once with `test.evt`
    passed as `bck_destination`;
  - verifies that the plotted contract sections are unchanged;
  - verifies the automatic white-noise estimates remain finite and positive.

The automatic white-noise scalar is not asserted as exactly equal because the
existing RMF/RMS tests already treat it as a finite positive estimate rather
than a deterministic golden value.

## Acceptance Criteria

- RMS spectrum has direct engine-level coverage for current background-input
  behavior.
- RMS-vs-countrate has direct engine-level coverage for current background-input
  behavior.
- The tests make the no-op explicit so future work can distinguish accidental
  background regressions from an intentional science-design change.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_spectrum_preserves_legacy_background_noop_behavior src/test/python/test/utils/test_dave_engine.py::test_get_rms_vs_countrate_preserves_legacy_background_noop_behavior -q
# 2 passed, 8 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 97 passed, 80 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` cross-spectrum warnings.

## Known Gaps

- This slice intentionally preserves existing no-op behavior. A future science
  design slice should decide whether RMS endpoints should apply event weighting,
  lightcurve subtraction, BACKSCAL scaling, or another background-aware
  convention.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
