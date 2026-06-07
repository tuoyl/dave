# API Test Fixture Helpers Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: API test maintainability.

## Changes Made

- Added `src/test/python/test/api/api_fixture.py` with reusable helpers for:
  - Flask test client creation;
  - local event fixture file resolution;
  - common event axis payloads;
  - common `/get_plot_data` payloads.
- Updated API tests to reuse the shared helpers.

## Scientific Impact

Affected workflows:

- None. This is a test infrastructure refactor.

Behavior changed:

- No runtime behavior changed.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `46 passed, 3 warnings`
- Full Python suite: `87 passed, 8 warnings`

## Residual Risk

- The helper currently covers only event-file based API tests. Light curve, PDS,
  RMF, and multi-file payload helpers should be added as those endpoint
  contracts are expanded.
