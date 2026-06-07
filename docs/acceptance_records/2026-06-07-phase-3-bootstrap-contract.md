# Phase 3 Bootstrap Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for bootstrap error analysis and a fitting
  compatibility fix.

## Changes Made

- Replaced the legacy undefined `fit_powerspectrum` call inside bootstrap with
  the existing `fit_power_density_spectrum` helper.
- Added a reusable API payload helper for `get_bootstrap_results`.
- Added a `/get_bootstrap_results` success route test using the existing
  `test.evt` fixture, fractional normalization, and one bootstrap iteration.
- Verified the legacy response shape:
  - parameter error entries;
  - simulated power means;
  - simulated power errors.
- Registered success response metadata for `get_bootstrap_results`.

## Scientific Impact

Affected workflows:

- Bootstrap error analysis for fitted power spectra.

Behavior changed:

- The endpoint now reaches the simulation and fitting path for a valid request
  instead of returning an empty result because of an undefined legacy helper.
  The response shape is unchanged.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_engine.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_bootstrap_results_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: 1 passed, 2 warnings in 8.49s.
- API tests: 79 passed, 12 warnings in 12.99s.
- Full Python suite: 120 passed, 16 warnings in 52.76s.

## Residual Risk

- This slice uses one bootstrap iteration to keep the contract test bounded.
  Multi-iteration statistics, model-dependent confidence behavior, and
  numerical tolerances for scientific bootstrap outputs still need separate
  regression coverage.
- The endpoint is slower and noisier than ordinary API tests because Stingray
  fitting emits repeated warnings in this path.
