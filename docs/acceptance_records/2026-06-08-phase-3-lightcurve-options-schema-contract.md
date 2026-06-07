# Phase 3 Lightcurve Options Schema Contract Slice

## Scope

- Added `lightcurve_stat_options` schema validation for:
  - `get_lightcurve.baseline_opts`
  - `get_lightcurve.meanflux_opts`
- Added `lightcurve_variance_options` schema validation for optional
  `get_lightcurve.variance_opts`.
- Declared `variance_opts` as an optional object field.
- Required `baseline_opts` and `meanflux_opts` to contain integer-compatible
  `niter`.
- Required float-compatible `lam` and `p` only when `niter` is active.
- Kept disabled statistical options such as `{ "niter": 0 }` valid.
- Kept absent or empty `variance_opts` valid.
- Required variance option numeric fields only when variance calculation is
  requested with a positive `min_counts`.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 381 passed, 2 warnings.
- Full API test suite passed: 435 passed, 12 warnings.

## Contract Coverage

Invalid lightcurve option payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending path, such as `baseline_opts.p`
- `expected_type`: `option_item`, `integer`, or `float`

## Known Gaps

- This slice does not validate semantic ranges such as positive smoothing
  values, asymmetry bounds, or variance chunk-size feasibility.
- This slice does not redesign the lightcurve option object names or endpoint
  shape.
