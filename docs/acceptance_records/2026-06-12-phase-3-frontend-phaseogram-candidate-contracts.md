# Phase 3 Acceptance Record: Frontend Phaseogram Candidate Contracts

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Added frontend static contract coverage for the PH/Pulsar tab candidate-frequency workflow.
- Verified that discovered pulse candidates populate the chooser, update the frequency selector, reveal phaseogram/profile controls, and hide those plots when no candidates are available.
- Verified that candidate selection writes `candidateFrequency`, updates the frequency selector, and triggers the existing frequency-change path that updates the phaseogram request payload.
- Verified that phaseogram API responses route `data[0:3]` to `phPlot` and `data[3:6]` to `prPlot`.

## Files Changed

- `src/test/python/test/api/test_frontend_contract.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
```

Result: `42 passed, 2 warnings in 9.93s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.06s`
- Contract assertions: `87 passed in 0.32s`
- Endpoint contracts: `653 passed, 2 warnings in 12.10s`
- Frontend contracts: `42 passed, 2 warnings in 9.57s`
- API route contracts: `47 passed, 12 warnings in 21.94s`

## Notes

- This is static frontend contract coverage only. It does not replace an Electron/browser smoke test that drives the PH controls end to end.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
