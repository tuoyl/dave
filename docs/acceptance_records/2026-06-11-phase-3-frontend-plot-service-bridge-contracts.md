# Phase 3 Frontend Plot Service Bridge Contracts

## Scope

- Added frontend contract helpers for reading `plot.js` and extracting Plot
  method bodies.
- Added a static contract test for `Plot.refreshData()` requiring it to:
  - update the current `plotConfig` before the request;
  - abort an existing in-flight request before replacing it;
  - pass the current `plotConfig` and `onPlotDataReceived` callback into the
    configured `getDataFromServerFn`.
- Added a static contract test for `Plot.updatePlotConfig()` requiring the
  selected bin size to be written to `plotConfig.dt`, which is part of the
  request payload sent through most plotting Service methods.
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

- Frontend contract tests passed: 21 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 514 passed, 2 warnings.
- Full API test suite passed: 578 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when:

- `Plot.refreshData()` stops using `plotConfig` as the payload for its Service
  function;
- the request payload is sent before `updatePlotConfig()` refreshes the current
  bin size;
- a previous request is no longer aborted before a replacement request is
  stored;
- `Plot.updatePlotConfig()` no longer writes `plotConfig.dt`.

## Known Gaps

- These tests parse `plot.js`; they do not execute browser JavaScript.
- The contract verifies the generic Plot request bridge, not every specialized
  panel-specific payload mutation.
- Dynamic request functions assembled outside the current Plot constructor
  pattern are not covered.
