# Phase 3 Frontend Workflow Plot Factory Contracts

## Scope

- Added frontend contract helpers for reading `wfOutputPanel.js` and extracting
  `WfOutputPanel` method bodies.
- Added whitespace-normalized JavaScript token assertions for legacy source
  snippets with multiline object literals.
- Added static contracts for the three base workflow plot factories:
  - `getLightCurvePlot`;
  - `getPDSPlot`;
  - `getDynamicalSpectrumPlot`.
- Required each covered factory to bind the expected Service method and include
  the core request payload fields: selector key, source/background/GTI
  filenames, axis definitions, and mandatory filters.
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

- Frontend contract tests passed: 22 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 515 passed, 2 warnings.
- Full API test suite passed: 579 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when a covered workflow plot factory:

- stops constructing the expected plot type;
- stops binding to the expected Service method;
- drops source, background, GTI, axis, or mandatory-filter payload fields.

## Known Gaps

- These tests parse source files; they do not execute browser JavaScript.
- Only the base light curve, PDS, and dynamical spectrum workflow factories are
  covered in this slice.
- Specialized workflow factories, fit panels, and pulsar/AGN panels still need
  dedicated payload construction contracts.
