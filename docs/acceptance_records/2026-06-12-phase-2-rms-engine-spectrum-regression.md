# Phase 2 Acceptance Record: RMS Engine Spectrum Regression

Date: 2026-06-12

## Scope

The scientific workflow inventory identified RMS spectrum as protected mainly by
API-route contract coverage. This slice adds direct engine-level numeric
coverage for `DaveEngine.get_rms_spectrum` using RMF-enriched event data.

## Change

- Added `test_get_rms_spectrum_returns_rmf_enriched_energy_bands` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF file, applies it to the existing
  `test.evt` fixture, then calls `DaveEngine.get_rms_spectrum` directly.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - RMF energy band centers `[128.0, 384.0, 640.0, 896.0]`;
  - representative RMS values and RMS errors for the direct engine path;
  - duration, warning list, frequency range, and positive automatic white-noise
    estimate.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so RMS spectrum now references the engine
  regression test in addition to API route coverage.

## Acceptance Criteria

- RMS spectrum has direct engine-level numeric coverage after RMF enrichment.
- The workflow coverage inventory reflects the deeper RMS coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_spectrum_returns_rmf_enriched_energy_bands -q
# 1 passed, 4 warnings

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 8 passed, 12 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# RMS spectrum now lists src/test/python/test/utils/test_dave_engine.py and src/test/python/test/api/test_server.py

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 53 passed, 14 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, and low-segment RMS warnings.

## Known Gaps

- RMS spectrum external single-interval GTI behavior is now covered separately.
- RMS spectrum alternate frequency range behavior is now covered separately.
  Future slices should still add broader RMS spectrum coverage for alternate
  energy ranges.
- Current background no-op behavior is now covered by
  `2026-06-12-phase-2-rms-background-noop-regression.md`; implementing real
  background-aware RMS semantics remains a future science-design slice.
