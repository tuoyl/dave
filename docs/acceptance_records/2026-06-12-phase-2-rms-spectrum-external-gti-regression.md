# Phase 2 Acceptance Record: RMS Spectrum External GTI Regression

Date: 2026-06-12

## Scope

This slice adds direct RMS spectrum coverage for the GUI path where the user
provides an external GTI file. The previous GTI fix updated RMS spectrum logic,
but the direct regression only covered RMS-vs-countrate.

## Change

- Added `test_get_rms_spectrum_uses_external_single_gti` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt`, and
  passes the same FITS fixture as the external single-interval GTI source.
- The test verifies:
  - the six-section RMS spectrum result shape expected by the GUI/API contract;
  - RMF energy band centers `[128.0, 384.0, 640.0, 896.0]`;
  - representative RMS values and errors;
  - external-GTI duration `[1017.783001]`;
  - empty warnings, requested frequency range, and positive finite automatic
    white-noise estimate.

## Acceptance Criteria

- RMS spectrum accepts a loaded numpy GTI array without raising a truth-value
  ambiguity error.
- RMS spectrum has direct engine-level numeric coverage for an external
  single-interval GTI.
- The RMF-enriched RMS spectrum baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_spectrum_uses_external_single_gti -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 94 passed, 72 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` cross-spectrum warnings.

## Known Gaps

- RMS spectrum alternate frequency range behavior is now covered separately.
  Future slices should still add broader RMS spectrum coverage for alternate
  energy ranges.
- Current background no-op behavior is now covered by
  `2026-06-12-phase-2-rms-background-noop-regression.md`; implementing real
  background-aware RMS semantics remains a future science-design slice.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
