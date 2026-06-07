# Phase 3 Light Curve Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: `/get_lightcurve` API contract coverage.

## Changes Made

- Added reusable `lightcurve_payload()` test helper for event-file light curve
  API requests.
- Added API tests for successful `/get_lightcurve` responses using the existing
  `test.evt` event fixture.
- Added API tests for legacy invalid-source behavior on `/get_lightcurve`.

## Scientific Impact

Affected workflows:

- Event-to-light-curve generation through the GUI/server contract.

Behavior changed:

- No runtime behavior changed. This is a test-only contract slice.
- The test fixes representative payload lengths and numeric values for the
  current event fixture and `dt=16` binning.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `48 passed, 3 warnings`
- Full Python suite: `89 passed, 8 warnings`

## Residual Risk

- This covers a no-background, no-extra-GTI event light curve. Background
  subtraction, GTI file combinations, variance options, and light curve FITS
  inputs still need separate endpoint contract tests.
