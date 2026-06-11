# Phase 3 Series Element Type Metadata Expansion

## Scope

- Expanded `numeric_series` metadata to covered one-dimensional series in
  plotting, light curve, bootstrap, pulse search, phaseogram, spectral-timing,
  joined light curve, and model-plot result endpoints.
- Expanded `string_series` metadata to warning series that currently return
  lists of strings.
- Left nested payloads undeclared for element typing, including
  `power_by_time`, `phaseogram`, `time_lag`, `coherence`, and model parameter
  dictionaries.
- Did not change response payload construction or route behavior.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 556 passed, 12 warnings.

## Contract Coverage

The shared `series-list` contract assertions now verify simple numeric/string
element types for these additional success response families:

- plot and light curve series;
- bootstrap power summary series;
- dynamical spectrum axis, duration, and warning series;
- pulse search scalar-list result series;
- phaseogram axis/profile summary series;
- divided and joined light curve series;
- cross spectrum frequency, power, duration, and warning series;
- covariance, phase-lag, RMS, and RMS-vs-count-rate scalar-list series;
- model plot result series.

## Known Gaps

- Nested arrays and objects still need dedicated contract metadata and
  assertions.
- Type checks still do not validate numeric finiteness, monotonicity, units, or
  scientific tolerances.
- This slice relies on existing successful API tests as response fixtures; it
  does not add new endpoint-specific success examples.
