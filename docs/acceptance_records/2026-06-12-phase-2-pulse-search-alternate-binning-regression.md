# Phase 2 Acceptance Record: Pulse Search Alternate Binning Regression

Date: 2026-06-12

## Scope

This slice deepens Pulse search engine regression coverage for alternate
harmonic and profile-bin settings.

## Change

- Added `test_get_pulse_search_respects_alternate_harmonic_bin_settings` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_pulse_search` directly against the existing
  `test.evt` fixture with `mode="z_n_search"`, `nharm=3`, and `nbin=32`.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the 20-bin frequency and statistic arrays;
  - representative Z-statistic values after changing harmonic/bin controls;
  - the empty candidate-frequency and candidate-statistic payloads for this
    fixture path.

## Acceptance Criteria

- Pulse search has direct engine-level numeric coverage for non-default
  harmonic and profile-bin controls.
- Existing Pulse search regressions for `z_n_search` defaults and
  `epoch_folding` candidate peaks remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_pulse_search_respects_alternate_harmonic_bin_settings -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 77 passed, 42 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- External GTI filtering is now covered by
  `2026-06-12-phase-2-pulse-search-external-gti-regression.md`.
- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-pulse-search-background-noop-regression.md`.
- Future science-design work should decide whether Pulse search should
  implement real background-aware event weighting or subtraction semantics.
- Candidate threshold edge cases are covered by
  `2026-06-12-phase-2-pulse-search-candidate-threshold-regression.md`.
