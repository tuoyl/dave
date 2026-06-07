# Phase 3 Enum String Schema Contract Slice

## Scope

- Added schema validation for string fields with known backend/frontend
  enumerations:
  - PDS normalization: `frac`, `abs`, `leahy`, `none`
  - RMS normalization: `frac`, `leahy`
  - PDS/XDS type: `Sng`, `Avg`
  - Lomb-Scargle normalization: `standard`, `model`, `log`, `psd`
  - Pulse-search mode: `z_n_search`, `epoch_folding`
- Applied those schemas to timing, spectral-timing, fitting, Lomb-Scargle, and
  pulse-search endpoints.
- Kept `get_rms_spectrum.norm` narrower than general PDS normalization to match
  existing engine behavior.
- Moved invalid enum values from engine fallbacks or engine error payloads into
  structured request-validation errors.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 547 passed, 12 warnings.

## Contract Coverage

Invalid enum payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending enum field, such as `norm` or `mode`
- `expected_type`: `pds_norm`, `rms_norm`, `pds_type`,
  `lomb_scargle_norm`, or `pulse_search_mode`

## Known Gaps

- This slice does not validate semantic combinations such as whether a segment
  size is meaningful for `Sng` versus `Avg`.
- This slice does not validate plot-style enum values beyond `styles.type`
  presence and string type because `get_plot_data` has older GUI style names
  outside its immediate engine branches.
