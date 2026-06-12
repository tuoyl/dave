# Phase 2 Acceptance Record: Pulse Search Candidate Threshold Regression

Date: 2026-06-12

## Scope

This slice adds Pulse search adapter-boundary coverage for candidate peak
threshold edge cases.

## Change

- Added `test_find_best_pulse_peaks_includes_threshold_equal_peak` in
  `src/test/python/test/utils/test_stingray_compat.py`.
- Added `test_find_best_pulse_peaks_returns_empty_arrays_below_threshold`.
- Added `test_find_best_pulse_peaks_orders_candidates_by_statistic`.
- These tests lock the current Stingray `search_best_peaks` contract behind
  DAVE's adapter:
  - local peaks equal to the threshold are retained;
  - peaks below the threshold return empty candidate arrays;
  - multiple candidates are returned in descending statistic order.

## Acceptance Criteria

- Pulse search candidate threshold boundaries have direct regression coverage.
- The adapter behavior is explicit before future changes to Pulse search
  endpoint or frontend candidate handling.
- Existing Pulse search engine regressions for no-candidate, candidate,
  external-GTI, background no-op, and epoch-folding paths remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py::test_find_best_pulse_peaks_includes_threshold_equal_peak src/test/python/test/utils/test_stingray_compat.py::test_find_best_pulse_peaks_returns_empty_arrays_below_threshold src/test/python/test/utils/test_stingray_compat.py::test_find_best_pulse_peaks_orders_candidates_by_statistic -q
# 3 passed, 2 warnings

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_stingray_compat.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 118 passed, 107 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- Future science-design work should decide whether Pulse search should
  implement real background-aware event weighting or subtraction semantics.
