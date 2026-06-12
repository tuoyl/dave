# Phase 3 Acceptance Record: Frontend AGN Variance Control Contracts

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Added frontend static contract coverage for the AGN long-term variability variance controls.
- Verified that the variance selector keeps the expected input classes for minimum counts, minimum bins, and mean count.
- Verified that each variance input displays defaults and min/max bounds from `variance_opts`.
- Verified that variance inputs remain wired to `onVarianceValuesChanged`.
- Verified that restored AGN tabs derive variance defaults from project duration and bin size, then update the control values.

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

Result: `44 passed, 2 warnings in 23.87s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.13s`
- Contract assertions: `87 passed in 0.43s`
- Endpoint contracts: `653 passed, 2 warnings in 19.01s`
- Frontend contracts: `44 passed, 2 warnings in 12.00s`
- API route contracts: `47 passed, 12 warnings in 41.17s`

## Notes

- This is static frontend contract coverage only. It does not replace a browser-level smoke test for manipulating AGN controls.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
