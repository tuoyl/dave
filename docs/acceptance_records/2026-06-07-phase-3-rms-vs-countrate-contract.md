# Phase 3 RMS Vs Countrate Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for RMS-vs-countrate results.

## Changes Made

- Added a reusable API payload helper for `get_rms_vs_countrate`.
- Added a `/get_rms_vs_countrate` success route test using the RMF-enriched
  `test.evt` cache entry.
- Verified the legacy response shape:
  - count-rate bins;
  - RMS values and errors;
  - duration;
  - warnings;
  - frequency range;
  - automatically calculated white-noise value.
- Registered success response metadata for `get_rms_vs_countrate`.

## Scientific Impact

Affected workflows:

- RMS-vs-countrate analysis after an RMF file has supplied event energy values.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  RMS-vs-countrate response for a fixture event list and generated linear RMF.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_rms_vs_countrate_for_rmf_enriched_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 3 warnings`
- API tests: `77 passed, 12 warnings`
- Full Python suite: `118 passed, 16 warnings`

## Residual Risk

- This slice uses a generated linear RMF and fixed frequency range. Mission
  RMFs, other segmentation choices, white-noise auto-application, and frontend
  rendering still need separate coverage.
- The automatically calculated white-noise value varies between repeated calls,
  so the contract test validates that it is finite and positive rather than
  pinning an exact numeric value.
- Full-suite runtime is now over one minute in this environment; later test
  harness work should consider explicit markers for slow scientific endpoint
  tests.
