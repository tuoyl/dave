# Phase 3 Phase Lag Spectrum Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for phase-lag spectra and a modern
  Stingray `EventList` compatibility fix.

## Changes Made

- Replaced manual assignment to `EventList.ncounts` with construction through
  the public `EventList(...)` initializer.
- Added a reusable API payload helper for `get_phase_lag_spectrum`.
- Added a `/get_phase_lag_spectrum` success route test using the RMF-enriched
  `test.evt` cache entry.
- Verified the legacy response shape:
  - energy-bin centers;
  - phase-lag values and errors;
  - duration;
  - warnings;
  - frequency range.
- Registered success response metadata for `get_phase_lag_spectrum`.

## Scientific Impact

Affected workflows:

- Phase-lag spectrum analysis after an RMF file has supplied event energy
  values.

Behavior changed:

- The endpoint now reaches the modern Stingray `LagEnergySpectrum` path instead
  of returning an error caused by assigning to the read-only `EventList.ncounts`
  property. The scientific algorithm and request/response shape are otherwise
  unchanged.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_engine.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_phase_lag_spectrum_for_rmf_enriched_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 3 warnings`
- API tests: `75 passed, 10 warnings`
- Full Python suite: `116 passed, 14 warnings`

## Residual Risk

- This slice uses a generated linear RMF, broad energy range, and a single
  frequency range. Mission RMFs, alternative segmentation, other frequency
  ranges, and frontend rendering still need separate coverage.
