# Phase 3 Pulse Search Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for pulse search results.

## Changes Made

- Added a reusable API payload helper for `get_pulse_search`.
- Added a `/get_pulse_search` success route test using the existing `test.evt`
  fixture.
- Verified the legacy response shape:
  - frequency series;
  - statistic series;
  - candidate frequency series;
  - candidate statistic series.
- Registered success response metadata for `get_pulse_search`.

## Scientific Impact

Affected workflows:

- Pulse search timing analysis on event data using `z_n_search`.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  response shape for a fixed event fixture and frequency range.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import json; from test.api.api_fixture import get_test_client, local_event_file, event_axis; client=get_test_client(); payload={'filename': local_event_file(), 'bck_filename': '', 'gti_filename': '', 'filters': [], 'axis': event_axis(), 'dt': '16', 'freq_range': [0.001, 0.02], 'mode': 'z_n_search', 'oversampling': '1', 'nharm': '2', 'nbin': '16', 'segment_size': '5000'}; r=client.post('/get_pulse_search', json=payload); print(r.status_code); print(r.get_data(as_text=True)[:1500])"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_pulse_search_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with four series.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `68 passed, 5 warnings`
- Full Python suite: `109 passed, 9 warnings`

## Residual Risk

- This slice covers `z_n_search` with a positive segment size. The
  `epoch_folding` mode, different oversampling values, and candidate peak
  detection thresholds still need separate scientific regression coverage.
