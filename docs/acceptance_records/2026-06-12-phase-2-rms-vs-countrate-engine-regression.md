# Phase 2 Acceptance Record: RMS-vs-countrate Engine Regression

Date: 2026-06-12

## Scope

RMS-vs-countrate is a distinct scientific endpoint and workflow, but the L4
scientific workflow matrix did not list it separately from RMS spectrum. This
slice adds RMS-vs-countrate to the workflow matrix and gives it direct
engine-level numeric coverage.

## Change

- Added `RMS-vs-countrate` to the Scientific Workflow Matrix in
  `docs/testing_acceptance_harness.md`.
- Added `RMS-vs-countrate` to `SCIENCE_WORKFLOW_COVERAGE` in
  `tools/run_science_regression_checks.py`.
- Added `test_get_rms_vs_countrate_returns_rmf_enriched_count_rate_bins` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF file, applies it to `test.evt`,
  then calls `DaveEngine.get_rms_vs_countrate` directly.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - sorted count-rate bins;
  - representative RMS values and errors;
  - duration, warning list, frequency range, and positive automatic white-noise
    estimate.

## Acceptance Criteria

- RMS-vs-countrate is explicitly tracked in the L4 workflow matrix.
- RMS-vs-countrate has direct engine-level numeric coverage after RMF
  enrichment.
- The workflow coverage inventory remains synchronized with the testing
  harness matrix.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_vs_countrate_returns_rmf_enriched_count_rate_bins -q
# 1 passed, 4 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# RMS-vs-countrate is listed with engine and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 9 passed, 14 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 54 passed, 16 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, and low-segment RMS warnings.

## Known Gaps

- The direct engine regression now covers the fixture numeric path.
- External single-interval GTI handling is now covered by
  `2026-06-12-phase-2-rms-vs-countrate-external-gti-regression.md`.
- Alternate frequency range handling is now covered by
  `2026-06-12-phase-2-rms-vs-countrate-frequency-range-regression.md`.
- Current background no-op behavior is now covered by
  `2026-06-12-phase-2-rms-background-noop-regression.md`; implementing real
  background-aware RMS semantics remains a future science-design slice.
