# Phase 3 Frontend RMF Workflow Orchestration Contracts

## Scope

- Added a static frontend contract for `WfOutputPanel.addRmfPlots()`.
- Required RMF workflow orchestration to preserve:
  - covariance spectrum plot construction and `request_covariance_spectrum`
    binding;
  - RMS energy plot factory call;
  - RMS count-rate plot factory call;
  - phase lag plot factory call;
  - `RMF` plot ID registration for all four plots;
  - append behavior with refresh enabled;
  - `waitingPlotType` hide behavior and final reset.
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

- Frontend contract tests passed: 24 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 517 passed, 2 warnings.
- Full API test suite passed: 581 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when RMF workflow orchestration:

- drops covariance, RMS energy, RMS count-rate, or phase lag plot setup;
- stops registering any RMF-derived plot under the `RMF` plot ID;
- stops appending RMF-derived plots with refresh enabled;
- stops respecting or resetting `waitingPlotType`.

## Known Gaps

- These tests parse `wfOutputPanel.js`; they do not execute browser JavaScript.
- The contract verifies orchestration wiring, not rendered Plotly output.
- Fit, pulsar, AGN, and upload panel payload construction still need dedicated
  frontend contracts.
