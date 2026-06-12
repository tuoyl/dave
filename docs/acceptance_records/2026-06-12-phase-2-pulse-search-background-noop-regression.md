# Phase 2 Acceptance Record: Pulse Search Background No-Op Regression

Date: 2026-06-12

## Scope

This slice documents and protects the current Pulse search engine compatibility
behavior for background inputs.

## Change

- Added `test_get_pulse_search_preserves_legacy_background_noop_behavior` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_pulse_search` twice against the existing
  `test.evt` fixture:
  - once without `bck_destination`;
  - once with a valid background destination.
- The test asserts both result payloads are numerically identical.

## Rationale

The Pulse search route and frontend request payload include `bck_filename`, but
`DaveEngine.get_pulse_search` currently computes directly from filtered event
times and does not apply background subtraction. Locking this behavior makes the
compatibility boundary explicit before a future science-design slice decides
whether and how background-aware pulse searches should be computed.

## Acceptance Criteria

- Pulse search has direct engine-level coverage for the current background-input
  behavior.
- Existing Pulse search regressions for default `z_n_search`, alternate
  harmonic/bin settings, external GTI filtering, and `epoch_folding` candidate
  peaks remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_pulse_search_preserves_legacy_background_noop_behavior -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 79 passed, 44 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Future science-design work should decide whether Pulse search should
  implement real background-aware event weighting or subtraction semantics.
- Candidate threshold edge cases are covered by
  `2026-06-12-phase-2-pulse-search-candidate-threshold-regression.md`.
