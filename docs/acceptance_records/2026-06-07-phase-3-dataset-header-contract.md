# Phase 3 Dataset Header Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: `/get_dataset_header` API contract coverage.

## Changes Made

- Added API tests for successful `/get_dataset_header` calls against the
  existing `test.evt` fixture.
- Added API tests for legacy invalid-file behavior on `/get_dataset_header`.

## Scientific Impact

Affected workflows:

- FITS header inspection through the GUI/server contract.

Behavior changed:

- No runtime behavior changed. This is a test-only contract slice.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `44 passed, 3 warnings`
- Full Python suite: `85 passed, 8 warnings`

## Residual Risk

- The test fixes representative `EVENTS` header fields for one FITS event
  fixture. It does not yet define full response schemas for every supported FITS
  HDU type.
