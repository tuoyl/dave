# Phase 3 Power Density Spectrum Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: `/get_power_density_spectrum` API contract coverage and Hypothesis
  deadline stability for IO-heavy tests.

## Changes Made

- Added reusable `power_density_spectrum_payload()` test helper for event-file
  PDS API requests.
- Added API tests for successful `/get_power_density_spectrum` responses using
  the existing `test.evt` event fixture.
- Added API tests for legacy invalid-source behavior on
  `/get_power_density_spectrum`.
- Added `src/test/python/conftest.py` to load a DAVE Hypothesis profile with
  `deadline=None`.

## Scientific Impact

Affected workflows:

- Event-to-power-density-spectrum generation through the GUI/server contract.

Behavior changed:

- No runtime behavior changed. The API changes are test-only.
- Hypothesis test execution no longer fails on wall-clock deadline jitter for
  FITS/HENDRICS IO-heavy property tests.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurve_ds -q
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_reader.py::test_get_file_dataset -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `50 passed, 3 warnings`
- Targeted engine deadline check: `1 passed, 3 warnings`
- Targeted reader deadline check: `1 passed, 2 warnings`
- Full Python suite: `91 passed, 8 warnings`

Observed before fix:

- Full suite had two Hypothesis `DeadlineExceeded` flaky failures in
  `test_get_divided_lightcurve_ds` and `test_get_file_dataset`.

## Residual Risk

- The PDS contract covers a no-background, no-extra-GTI event PDS with
  `dt=16`, `nsegm=1`, `type=Sng`, and `norm=leahy`.
- Averaged PDS, rebinning, background files, GTI combinations, and invalid
  numeric values still need endpoint-specific tests.
