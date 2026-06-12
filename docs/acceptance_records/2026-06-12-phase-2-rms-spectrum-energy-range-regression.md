# Phase 2 Acceptance Record: RMS Spectrum Energy Range Regression

Date: 2026-06-12

## Scope

This slice expands RMS spectrum coverage beyond the full RMF energy span and
verifies that the direct engine path respects a user-selected energy range.

## Change

- Added `test_get_rms_spectrum_respects_energy_range` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt`, and
  calls `DaveEngine.get_rms_spectrum` with energy range `[128, 640]`.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - narrowed RMF energy band centers `[192.0, 320.0, 448.0, 576.0]`;
  - representative RMS values and errors for the alternate energy window;
  - duration, empty warnings, returned frequency range, and positive finite
    automatic white-noise estimate.

## Acceptance Criteria

- RMS spectrum computes energy band centers from the requested energy range.
- RMS spectrum recomputes RMS values and errors for the alternate energy range
  instead of silently reusing the full `[0, 1024]` behavior.
- The RMF-enriched RMS spectrum baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_spectrum_respects_energy_range -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 99 passed, 84 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` cross-spectrum warnings.

## Known Gaps

- Current background no-op behavior is covered by
  `2026-06-12-phase-2-rms-background-noop-regression.md`; implementing real
  background-aware RMS semantics remains a future science-design slice.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
