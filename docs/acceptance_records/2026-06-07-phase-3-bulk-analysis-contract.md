# Phase 3 Bulk Analysis Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for bulk light-curve analysis.

## Changes Made

- Added reusable API helpers for intermediate-file fixtures and
  `bulk_analisys` payloads.
- Added a `/bulk_analisys` success route test using the existing
  `PN_source_lightcurve_raw_lc.p` intermediate light curve fixture.
- Verified the legacy response shape:
  - absolute output directory;
  - per-plot result entries with plot id and produced filenames.
- Verified the expected bulk output file is written under the temporary upload
  directory.
- Registered success response metadata for `bulk_analisys`.

## Scientific Impact

Affected workflows:

- Bulk analysis for selected light-curve plots.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing bulk
  LcPlot response contract using a fixture intermediate light curve.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_bulk_analisys_for_intermediate_lightcurve_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 2 warnings`
- API tests: `78 passed, 12 warnings`
- Full Python suite: `119 passed, 16 warnings`

## Residual Risk

- This slice covers the LcPlot branch with an existing light-curve intermediate
  file. Bulk event-file conversion, multiple files, filters, unsupported PDS
  configs, and frontend rendering of bulk results still need separate coverage.
