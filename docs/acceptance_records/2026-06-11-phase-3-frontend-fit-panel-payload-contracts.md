# Phase 3 Frontend Fit Panel Payload Contracts

## Scope

- Added frontend contract helpers for reading `fitTabpanel.js` and extracting
  `FitTabPanel` method bodies.
- Added static contracts for fit panel payload construction in:
  - `onFitClicked`;
  - `applyBootstrap`;
  - `launchBayesianParEst`.
- Required fit payload methods to deep-copy the current `plotConfig`, attach
  model definitions, preserve bootstrap defaults, preserve Bayesian priors and
  optional sampling parameters, and call the expected fit/bootstrap Service
  method.
- Added a static contract for `createFitPlot()` requiring the panel to keep the
  PDS defaults, switch to Lomb-Scargle Service methods when `ls_norm` is
  present, and pass the selected data method plus model-data Service method into
  `FitPlot`.
- Preserved frontend and backend runtime behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 26 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 519 passed, 2 warnings.
- Full API test suite passed: 583 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when fit panel code:

- stops copying the current plot configuration before fit/bootstrap requests;
- drops model definitions from fit requests;
- drops bootstrap defaults or the bootstrap Service call;
- drops Bayesian priors or optional sampling parameters;
- stops selecting PDS versus Lomb-Scargle Service methods correctly.

## Known Gaps

- These tests parse `fitTabpanel.js`; they do not execute browser JavaScript.
- The contract verifies payload wiring, not numerical fit output.
- Pulsar and AGN tab panel payload construction are covered by
  `2026-06-11-phase-3-frontend-ph-panel-payload-contracts.md` and
  `2026-06-11-phase-3-frontend-agn-panel-payload-contracts.md`.
