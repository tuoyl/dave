# Phase 3 Acceptance Record: Bulk Plot Config List Nonempty Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened the `bulk_analisys.plotConfigs` request schema so the plot config list must be nonempty.
- Empty `plotConfigs` now fails request validation with `invalid_json_field_schema` and expected type `plot_config_list`.
- Added endpoint contract coverage for the empty-list case.
- Preserved successful bulk-analysis behavior for valid `LcPlot` plot configs.

## Files Changed

- `src/main/python/utils/request_validation.py`
- `src/test/python/test/api/test_endpoint_contracts.py`

## Verification

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
```

Result: `655 passed, 2 warnings in 10.74s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.04s`
- Contract assertions: `89 passed in 0.21s`
- Endpoint contracts: `655 passed, 2 warnings in 9.89s`
- Frontend contracts: `49 passed, 2 warnings in 8.83s`
- API route contracts: `47 passed, 12 warnings in 23.25s`

## Notes

- This prevents a bulk-analysis request that would otherwise produce an empty result without running any analysis.
- Other list schemas were not changed because empty lists are valid for several filter and optional input fields.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
