# Phase 3 Acceptance Record: Bulk Result Nonempty Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened `bulk_analisys` success response contracts so successful responses must include at least one plot result.
- Each returned plot result must now include at least one generated filename.
- Added contract assertion coverage for empty `plot_configs` and empty per-plot `filenames`.
- Preserved the existing valid bulk light-curve route fixture, which already returns generated output files.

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

Result: `91 passed in 0.16s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.05s`
- Contract assertions: `91 passed in 0.26s`
- Endpoint contracts: `655 passed, 2 warnings in 9.94s`
- Frontend contracts: `49 passed, 2 warnings in 9.14s`
- API route contracts: `47 passed, 12 warnings in 23.64s`

## Notes

- This complements the request-side nonempty `plotConfigs` contract by ensuring the success payload also contains renderable bulk outputs.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
