# Phase 3 Model Schema Contract Slice

## Scope

- Extended `JSON_FIELD_SCHEMAS` with:
  - `model_list` for endpoint payloads that accept DAVE model definitions;
  - `numeric_list` for `get_plot_data_from_models.x_values`.
- Added model item validation for the currently supported frontend/backend
  model types:
  - `Const`
  - `Gaussian`
  - `Lorentz`
  - `PowerLaw`
  - `BrokenPowerLaw`
- Validated required model parameters, numeric parameter values, optional
  `color` type, and optional `fixed` parameter references.
- Kept model fitting and Astropy/Stingray behavior unchanged.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 341 passed, 2 warnings.
- Full API test suite passed: 395 passed, 12 warnings.

## Contract Coverage

Invalid model and model-plot sub-structures now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending model path, such as `models[0].amplitude`
- `expected_type`: `object`, `model_item`, `model_type`, `model_param`,
  `string`, `list`, or `float`

## Known Gaps

- Optional Bayesian fitting payloads, including `priors` and
  `sampling_params`, are still not schema-validated.
- This slice validates model definitions syntactically. It does not validate
  scientific suitability of starting values or constraints for a specific
  dataset.
