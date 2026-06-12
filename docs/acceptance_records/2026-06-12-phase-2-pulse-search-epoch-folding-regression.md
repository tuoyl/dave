# Phase 2 Acceptance Record: Pulse Search Epoch-Folding Regression

Date: 2026-06-12

## Scope

Pulse search already had engine-level coverage for the `z_n_search` path. This
slice adds direct engine-level numeric coverage for the `epoch_folding` mode and
its candidate-peak payload.

## Change

- Added `test_get_pulse_search_epoch_folding_returns_candidate_peaks` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_pulse_search` directly against the existing
  `test.evt` fixture using the GUI/API frequency range, binning, and segment
  settings with `mode="epoch_folding"`.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the 20-bin frequency and epoch-folding statistic arrays;
  - representative statistic values;
  - the four candidate frequencies and candidate statistic values returned by
    the current fixture path.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Pulse search now documents both
  engine `Z^2_n` and epoch-folding numeric checks.

## Acceptance Criteria

- Pulse search has direct engine-level numeric coverage for both supported
  modes.
- Candidate peak arrays are covered by a fixture-based regression test.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_pulse_search_epoch_folding_returns_candidate_peaks -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Pulse search lists engine Z^2_n and epoch-folding numeric checks

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 21 passed, 29 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 66 passed, 31 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- This slice covers the current epoch-folding fixture path with candidate
  detections.
- Alternate harmonic/bin settings are now covered by
  `2026-06-12-phase-2-pulse-search-alternate-binning-regression.md`.
- External GTI filtering is now covered by
  `2026-06-12-phase-2-pulse-search-external-gti-regression.md`.
- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-pulse-search-background-noop-regression.md`.
- Future science-design work should decide whether Pulse search should
  implement real background-aware event weighting or subtraction semantics.
- Candidate threshold edge cases are covered by
  `2026-06-12-phase-2-pulse-search-candidate-threshold-regression.md`.
- A fixed-seed Bootstrap probe still showed non-repeatable fitted errors and
  power errors across repeated calls, so Bootstrap golden confidence regression
  remains a separate algorithm/reproducibility task.
