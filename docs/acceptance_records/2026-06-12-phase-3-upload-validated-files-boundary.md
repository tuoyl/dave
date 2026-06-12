# Phase 3 Acceptance Record: Upload Validated Files Boundary

Date: 2026-06-12

## Scope

- Updated `/upload` to reuse the file container returned by
  `require_route_form_files()`.
- Added a route-level regression test that proves the endpoint call receives the
  validated file list instead of reading directly from global `request.files`.
- Preserved the existing multipart upload response contract.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_server.py::test_upload_route_stores_file_and_returns_uploaded_filenames src/test/python/test/api/test_server.py::test_upload_route_uses_validated_form_files -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted upload tests: `2 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `792 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `53 passed, 14 warnings` for API route contracts.

## Acceptance

- Upload request parsing now happens once at the route helper boundary.
- Future upload route refactors can rely on the validated form file container
  without reaching back into Flask request globals.
