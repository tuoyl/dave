# Phase 3 Frontend AGN Panel Payload Contracts

## Scope

- Added frontend contract helpers for reading `agnTabpanel.js` and extracting
  `AGNTabPanel` method bodies.
- Added static contracts for AGN panel plot construction, requiring:
  - the primary AGN light curve plot to use `getAGNDataFromServer`;
  - excess variance and fractional variance confidence plots to remain locally
    populated;
  - absolute RMS and fractional RMS plots to remain locally populated;
  - initial append behavior and variance-triggered refresh to remain wired.
- Added a static contract for `getAGNDataFromServer()`, requiring current
  payload data to be sent through `request_lightcurve`, previous requests to be
  aborted, plot readiness to be updated, and derived plots to be populated from
  the light curve response.
- Added a static contract for variance controls, requiring UI values to update
  `agnPlot.plotConfig.variance_opts` before refreshing with current filters.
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

- Frontend contract tests passed: 33 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 526 passed, 2 warnings.
- Full API test suite passed: 590 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when AGN panel code:

- stops routing the primary AGN plot through `getAGNDataFromServer`;
- stops sending the current payload to `request_lightcurve`;
- drops derived confidence/RMS plot population from the light curve response;
- stops writing variance control values into `plotConfig.variance_opts` before
  refresh.

## Known Gaps

- These tests parse `agnTabpanel.js`; they do not execute browser JavaScript.
- The contract verifies payload wiring, not rendered long-term variability
  plots or numerical excess-variance values.
- Remaining frontend work should move from static payload contracts toward GUI
  smoke tests once Electron modernization is ready.
