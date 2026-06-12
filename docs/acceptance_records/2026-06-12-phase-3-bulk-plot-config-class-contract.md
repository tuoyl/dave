# Phase 3 Acceptance Record: Bulk Plot Config Class Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened the `bulk_analisys.plotConfigs[].class` request contract.
- `bulk_analisys` now accepts only plot classes that the current bulk backend actively supports for output generation.
- Unsupported plot classes such as `PDSPlot` now fail request validation with a structured `invalid_json_field_schema` response instead of reaching `dave_bulk.bulk_analisys()` and being logged as an unsupported no-op.
- Added endpoint contract coverage for the `plotConfigs[0].class` field path and the `plot_config_class` expected schema.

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

Result: `654 passed, 2 warnings in 29.61s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.08s`
- Contract assertions: `87 passed in 0.43s`
- Endpoint contracts: `654 passed, 2 warnings in 18.90s`
- Frontend contracts: `49 passed, 2 warnings in 14.40s`
- API route contracts: `47 passed, 12 warnings in 33.36s`

## Notes

- This closes the remaining bulk plot-config item schema gap for the current supported backend behavior.
- `PDSPlot` bulk processing remains a separate future scientific feature because the existing implementation logs it as not supported and does not generate output.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
