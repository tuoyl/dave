# Phase 2 Acceptance Record: RMS-vs-countrate External GTI Regression

Date: 2026-06-12

## Scope

This slice fixes and covers RMS-vs-countrate engine behavior when the GUI
passes an external single-interval GTI file.

## Change

- Updated RMS and RMS-vs-countrate GTI checks, plus automatic white-noise GTI
  checks, to use explicit `gti is None or len(gti) == 0` tests.
- Added `test_get_rms_vs_countrate_uses_external_single_gti` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF file, applies it to `test.evt`,
  then calls `DaveEngine.get_rms_vs_countrate` with `test.evt` also used as an
  external single-interval GTI source.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - sorted count-rate bins;
  - representative RMS values and errors;
  - duration, empty warning list, frequency range, and a finite positive
    automatic white-noise estimate.

## Acceptance Criteria

- RMS-vs-countrate accepts a loaded numpy GTI array without raising a truth
  value ambiguity exception.
- RMS-vs-countrate has direct engine-level numeric coverage for an external
  single-interval GTI.
- The existing RMF-enriched RMS-vs-countrate regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_vs_countrate_uses_external_single_gti -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 93 passed, 70 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Multi-interval GTIs still surface Stingray's single-PDS GTI limitation in the
  automatic white-noise path.
- Alternate frequency range handling is now covered separately.
- Current background no-op behavior is now covered by
  `2026-06-12-phase-2-rms-background-noop-regression.md`; implementing real
  background-aware RMS semantics remains a future science-design slice.
