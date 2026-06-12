# Phase 3 Acceptance Record: Frontend Bulk Analysis Rendering Contracts

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Added frontend static contract coverage for the bulk analysis upload and rendering workflow.
- Verified that bulk text-file paths are filtered and sent through `request_intermediate_files`.
- Verified that intermediate file results are stored with the `BULK` project-config key before the second dialog opens.
- Verified that selected visible plot configs, bulk filenames, and generated `outdir` are sent to `request_bulk_analisys`.
- Verified that `bulk_analisys` success responses clear old bulk plots, register result buttons, map `plot_configs[].filenames` into hidden bulk `LcPlot` instances, and register those plot IDs under `BULK`.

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

Result: `47 passed, 2 warnings in 10.18s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.05s`
- Contract assertions: `87 passed in 0.20s`
- Endpoint contracts: `653 passed, 2 warnings in 11.73s`
- Frontend contracts: `47 passed, 2 warnings in 8.99s`
- API route contracts: `47 passed, 12 warnings in 20.32s`

## Notes

- This closes part of the earlier frontend bulk-result rendering gap with static contracts. It does not replace a browser/Electron smoke test for the bulk dialog.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
