# Acceptance Record: 2026-06-12 phase-3-phaseogram-frontend-bounds-contract

## Scope

- Aligned `/get_phaseogram` backend bin-count validation with the frontend
  Phaseogram controls.
- Added bounded positive integer contracts for `nph` and `nt`.
- Added frontend static contract coverage for the Phaseogram control defaults,
  minimums, maximums, and default plot configuration initialization.

## Change

- `/get_phaseogram` now rejects `nph` values above `256`.
- `/get_phaseogram` now rejects `nt` values above `512`.
- Existing zero, negative, non-integer, and boolean diagnostics continue to use
  the route-layer numeric validation helpers.
- `test_frontend_contract.py` now checks the `PhPlot.ph_opts` bounds for:
  - `nph`: default `64`, min `1`, max `256`;
  - `nt`: default `128`, min `1`, max `512`.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_over_max_positive_integer_controls src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_zero_positive_integer_controls src/test/python/test/api/test_frontend_contract.py::test_phaseogram_plot_control_bounds_match_backend_contracts -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Focused endpoint/frontend contracts passed: `22 passed, 2 warnings`.
- Endpoint plus frontend contract suites passed: `810 passed, 2 warnings`.
- API contract runner tests passed: `12 passed`.
- Contract assertions passed: `104 passed`.
- Endpoint contracts passed: `753 passed, 2 warnings`.
- Frontend contracts passed: `57 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Phaseogram controls.
- It prevents out-of-range phase and time bin counts from reaching the
  phaseogram workflow, matching the frontend control maximums.
- It does not change valid phaseogram calculations, binary parameter handling,
  derivative controls, or response payloads.

## Known Gaps

- The backend still does not enforce the frontend display relationship that
  keeps `nt >= nph * 2`; that relationship remains a UI behavior.
- Browser-level PH control smoke coverage remains a Phase 4/5 gap.
