# Phase 3 Upload Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for multipart file upload.

## Changes Made

- Added a `/upload` success route test using an in-memory ASCII file.
- Redirected the upload target to pytest `tmp_path` during the test so no
  repository fixture files are modified.
- Verified the legacy response shape: a JSON list of uploaded filenames.
- Verified the uploaded file is written to the configured target directory.
- Verified the uploaded filename is recorded in the Flask session.
- Registered success response metadata for `upload`.

## Scientific Impact

Affected workflows:

- GUI file loading entry point for local analysis workflows.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  multipart upload response and session behavior.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_upload_route_stores_file_and_returns_uploaded_filenames -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 2 warnings`
- API tests: `64 passed, 4 warnings`
- Full Python suite: `105 passed, 8 warnings`

## Residual Risk

- This slice covers a valid ASCII upload. FITS, RMF, duplicate filenames, and
  invalid file rejection remain separate upload contract cases.
