# Acceptance Record: 2026-06-12 phase-3-positive-bootstrap-iterations

## Scope

- Tightened Bootstrap route numeric validation.
- `n_iter` must now be a positive integer for `/get_bootstrap_results`.
- Reused the route-layer `parse_positive_int` helper so invalid, boolean, zero,
  and negative values return structured `invalid_numeric_field` diagnostics.
- Left `seed` unchanged because negative seed values are the existing frontend
  convention for the default random seed.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `723 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `51 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Bootstrap controls.
- It prevents zero or negative iteration counts from reaching the bootstrap
  workflow.
- It does not change valid bootstrap calculations, model handling, red-noise
  handling, seed behavior, or response payloads.

## Known Gaps

- The Bootstrap dialog still parses numeric inputs directly instead of using a
  bounded frontend control helper.
- Server-side upper-bound parity for expensive iteration counts is not enforced
  in this slice.
