# Phase 3 Dynamical Spectrum Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: `/get_dynamical_spectrum` API contract coverage.

## Changes Made

- Added reusable `dynamical_spectrum_payload()` API test helper.
- Added API tests for successful `/get_dynamical_spectrum` responses using the
  existing `test.evt` event fixture.
- Added API tests for legacy invalid-source behavior on
  `/get_dynamical_spectrum`.

## Scientific Impact

Affected workflows:

- Dynamical power spectrum generation through the GUI/server contract.

Behavior changed:

- No runtime behavior changed. This is a test-only contract slice.
- The test fixes representative frequency bins, time bins, power matrix
  structure, duration, and warning payload for the current event fixture.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `55 passed, 3 warnings`
- Full Python suite: `96 passed, 7 warnings`

## Residual Risk

- This covers one event fixture with `dt=16`, `segment_size=128`, `norm=leahy`,
  and a narrow frequency range. Rebinning, backgrounds, extra GTI files, and
  alternative normalizations still need separate contracts.
