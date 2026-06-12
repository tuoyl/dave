# Phase 3 Frontend PH Panel Payload Contracts

## Scope

- Added frontend contract helpers for reading `phTabpanel.js` and extracting
  `PHTabPanel` method bodies.
- Added static contracts for PH panel plot construction, requiring:
  - PDS frequency range plot to bind `request_power_density_spectrum`;
  - pulse search plot to bind `request_pulse_search`;
  - profile and phaseogram plots to remain locally populated;
  - initial hidden/append behavior and first PDS refresh to remain wired.
- Added static contracts for pulse-search request payload updates, including
  frequency range, oversampling, harmonics, phase bins, and segment size.
- Added static contracts for phaseogram request payload flow, requiring current
  `phPlot.plotConfig` to be sent to `request_phaseogram` after aborting any
  existing request and marking plots as not ready.
- Added static contracts for PH controls that update frequency, time/phase bin,
  and derivative payload fields before refresh.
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

- Frontend contract tests passed: 30 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 523 passed, 2 warnings.
- Full API test suite passed: 587 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when PH panel code:

- stops binding PDS, pulse-search, profile, or phaseogram plots as expected;
- drops pulse-search payload updates before showing the pulse-search plot;
- stops sending the current `phPlot.plotConfig` to the phaseogram endpoint;
- stops writing phaseogram control values into the request payload.

## Known Gaps

- These tests parse `phTabpanel.js`; they do not execute browser JavaScript.
- The contract verifies payload wiring, not rendered phaseogram/profile output.
- AGN tab panel payload construction is covered by
  `2026-06-11-phase-3-frontend-agn-panel-payload-contracts.md`.
