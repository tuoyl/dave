# Phase 2 Acceptance Record: Lightcurve Variance Regression

Date: 2026-06-12

## Scope

This slice expands direct Light curve generation coverage for explicit
long-term variability options.

## Change

- Added `test_get_lightcurve_populates_variance_sections` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lightcurve` against `test.evt` with
  `variance_opts={"min_counts": 50, "min_bins": 2, "mean_count": 2}` while
  disabling baseline and mean-flux smoothing.
- The test verifies:
  - the 23-section result shape expected by the GUI/API contract;
  - empty baseline and mean-flux sections when smoothing is disabled;
  - populated long-term variability sections for chunk times, lengths, means,
    mean errors, excess variance, excess variance means, fractional RMS,
    grouped chunk means, and confidence values;
  - empty warning payload.

## Acceptance Criteria

- Lightcurve generation populates the variance-related result sections when
  explicit variance options are provided.
- The variance output sections have stable lengths and representative numeric
  values for the fixture.
- The baseline lightcurve regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_populates_variance_sections -q
# 1 passed, 6 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 106 passed, 98 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
Stingray lightcurve deprecation warnings, fractional-RMS sqrt, and low-`n_ave`
phase-lag/cross-spectrum warnings.

## Known Gaps

- Background subtraction is now covered separately. Future slices should add
  Light curve generation coverage for FITS lightcurve inputs.
