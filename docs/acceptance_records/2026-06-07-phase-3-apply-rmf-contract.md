# Phase 3 Apply RMF Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for applying an RMF file to an events
  dataset.

## Changes Made

- Added a test helper that writes a minimal RMF FITS file with an `EBOUNDS`
  table.
- Added an `/apply_rmf_file_to_dataset` success route test using the existing
  `test.evt` fixture and a generated RMF in pytest's temporary directory.
- Verified the legacy response shape: a JSON array mapping channel numbers to
  average energy values.
- Registered success response metadata for `apply_rmf_file_to_dataset`.

## Scientific Impact

Affected workflows:

- RMF application that creates the event `E` column used by covariance, RMS, and
  phase-lag spectrum workflows.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing RMF
  success response and keeps generated RMF data inside the test process.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_apply_rmf_file_to_dataset_returns_energy_channel_map -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 3 warnings`
- API tests: `73 passed, 7 warnings`
- Full Python suite: `114 passed, 11 warnings`

## Residual Risk

- The generated RMF is intentionally minimal and only verifies channel-to-energy
  mapping and endpoint response shape. Real mission RMFs, PI-based channel
  mappings, and downstream energy-spectrum workflows still need separate
  scientific regression coverage.
