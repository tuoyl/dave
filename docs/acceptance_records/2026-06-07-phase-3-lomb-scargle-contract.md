# Phase 3 Lomb-Scargle Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for Lomb-Scargle periodogram results.

## Changes Made

- Added a reusable API payload helper for `get_lomb_scargle_results`.
- Added a `/get_lomb_scargle_results` success route test using the existing
  `test.evt` fixture.
- Verified the legacy response shape:
  - frequency series;
  - power series with an empty `error_values` array;
  - duration series;
  - warnings series.
- Registered success response metadata for `get_lomb_scargle_results`.

## Scientific Impact

Affected workflows:

- Lomb-Scargle timing analysis for event-derived light curves.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  response shape and representative numeric values for a fixed fixture and
  frequency range.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import json; from test.api.api_fixture import get_test_client, local_event_file, event_axis; client=get_test_client(); payload={'filename': local_event_file(), 'bck_filename': '', 'gti_filename': '', 'filters': [], 'axis': event_axis(), 'dt': '16', 'freq_range': [0.001, 0.02], 'nyquist_factor': '1', 'ls_norm': 'standard', 'samples_per_peak': '1'}; r=client.post('/get_lomb_scargle_results', json=payload); print(r.status_code); data=r.get_data(as_text=True); print(data[:1500])"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_lomb_scargle_results_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with four series.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `67 passed, 5 warnings`
- Full Python suite: `108 passed, 9 warnings`

## Residual Risk

- This slice fixes the frequency range and uses the `standard` normalization.
  Other Lomb-Scargle normalizations, automatic frequency bounds, and fitting
  workflows still need separate regression coverage.
