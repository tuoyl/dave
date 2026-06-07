# Phase 3 Intermediate Files Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for intermediate file list requests.

## Changes Made

- Added a reusable API payload helper for `get_intermediate_files`.
- Added a `/get_intermediate_files` success route test for an empty file list.
- Registered success response metadata for `get_intermediate_files`.
- Updated response contract metadata tests to include the new covered endpoint.

## Scientific Impact

Affected workflows:

- Intermediate file request plumbing between the GUI and backend.

Behavior changed:

- No runtime behavior changed. The new test documents the existing legacy
  response shape for an empty request: an empty JSON list.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `60 passed, 3 warnings`
- Full Python suite: `101 passed, 7 warnings`

## Residual Risk

- This slice does not exercise conversion of real FITS inputs into HENDRICS
  intermediate files. That remains a separate scientific workflow test because
  it writes derived data products.
