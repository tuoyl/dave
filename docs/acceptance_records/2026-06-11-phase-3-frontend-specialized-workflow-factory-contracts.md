# Phase 3 Frontend Specialized Workflow Factory Contracts

## Scope

- Extended frontend workflow factory contracts to specialized `WfOutputPanel`
  plot factories.
- Added static contracts for:
  - `getJoinedLightCurvesPlot`;
  - `getJoinedLightCurvesFromColorsPlot`;
  - `getPhaseLagPlot`;
  - `getRMSPlot`.
- Required each covered factory to construct the expected plot type, bind the
  expected Service method or delegated data loader, and preserve key payload
  fields such as paired light curve filenames, source/background/GTI filenames,
  axis definitions, mandatory filters, linked plot IDs, and RMS axis type.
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

- Frontend contract tests passed: 23 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 516 passed, 2 warnings.
- Full API test suite passed: 580 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when a covered specialized workflow factory:

- stops constructing the expected plot type;
- drops an expected Service binding or delegated loader;
- drops critical payload fields used by joined light curve, color-derived light
  curve, phase lag, or RMS workflows.

## Known Gaps

- These tests parse `wfOutputPanel.js`; they do not execute browser JavaScript.
- `addRmfPlots()` orchestration and panel-specific controls still need separate
  contracts.
- Fit, pulsar, and AGN tab panel payload construction remains outside this
  slice.
