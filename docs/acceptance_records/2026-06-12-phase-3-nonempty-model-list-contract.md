# Acceptance Record: 2026-06-12 phase-3-nonempty-model-list-contract

## Scope

- Tightened model-related request contracts to reject empty `models` lists.
- Added `non_empty_model_list` request schema validation.
- Applied the schema to:
  - `get_plot_data_from_models.models`
  - `get_fit_powerspectrum_result.models`
  - `get_bootstrap_results.models`
  - `get_fit_lomb_scargle_result.models`
- Preserved the existing per-model validation for type, required parameters,
  optional color, and fixed parameter references.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `661 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for model plotting, power-spectrum fitting,
  Lomb-Scargle fitting, and bootstrap fitting inputs.
- It prevents empty model requests from reaching the scientific engine.
- It does not change any model formula, fitting algorithm, bootstrap algorithm,
  or valid non-empty model payload behavior.

## Known Gaps

- The contract validates that at least one syntactically valid model exists.
  It does not validate whether the chosen model is scientifically appropriate
  for a particular dataset or frequency range.
