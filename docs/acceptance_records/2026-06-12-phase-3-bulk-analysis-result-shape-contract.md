# Phase 3 Acceptance Record: Bulk Analysis Result Shape Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened the `bulk-analysis-result` success response contract for `bulk_analisys`.
- Required the top-level success payload to contain exactly `outdir` and `plot_configs`.
- Required each plot result object to contain exactly `plotId` and `filenames`.
- Added negative assertion tests for unexpected top-level fields and unexpected plot result fields.

## Files Changed

- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
```

Result: `79 passed in 0.27s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.04s`
- Contract assertions: `79 passed in 0.19s`
- Endpoint contracts: `653 passed, 2 warnings in 9.22s`
- Frontend contracts: `40 passed, 2 warnings in 8.27s`
- API route contracts: `47 passed, 12 warnings in 18.99s`

## Notes

- This slice fixes response-shape drift protection only. It intentionally preserves the current acceptance of empty `plot_configs` and empty `filenames` lists.
- Existing `bulk_analisys` route fixtures already return the exact declared response keys.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
