# Phase 3 Covariance Spectrum Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for covariance spectra.

## Changes Made

- Added a reusable API payload helper for `get_covariance_spectrum`.
- Added a test helper that applies a minimal generated RMF to the local event
  fixture before requesting energy-dependent products.
- Added a `/get_covariance_spectrum` success route test using the RMF-enriched
  `test.evt` cache entry.
- Verified the legacy response shape:
  - energy-bin centers;
  - covariance values and errors.
- Registered success response metadata for `get_covariance_spectrum`.

## Scientific Impact

Affected workflows:

- Covariance spectrum analysis after an RMF file has supplied event energy
  values.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  covariance response for a fixture event list and generated linear RMF.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_covariance_spectrum_for_rmf_enriched_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 3 warnings`
- API tests: `74 passed, 9 warnings`
- Full Python suite: `115 passed, 13 warnings`

## Residual Risk

- This slice uses a generated linear RMF and a broad reference band. Mission
  RMFs, narrower reference bands, different band counts, and frontend rendering
  still need separate science or GUI coverage.
