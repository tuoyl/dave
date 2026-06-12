# Acceptance Record: 2026-06-12 phase-3-bootstrap-iteration-frontend-bounds

## Scope

- Tightened Bootstrap frontend contract coverage for iteration controls.
- The Bootstrap dialog now crops `n_iter` through `getInputIntValueCropped`
  with a frontend range of `1` to `100000`.
- Added frontend contract coverage that locks the positive-integer crop path for
  `n_iter`.
- Kept `mean`, `red_noise`, and `seed` on the existing parsing path because
  they do not share the same positive iteration-count semantics.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Frontend contracts passed: `52 passed, 2 warnings`.
- Endpoint contracts passed: `723 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a frontend/API parity slice for Bootstrap controls.
- It prevents common invalid iteration counts from being sent by the GUI while
  leaving the server route contract as the authoritative validation layer.
- It does not change valid bootstrap calculations, model handling, seed
  behavior, red-noise handling, or response payloads.

## Known Gaps

- The upper bound is frontend-only in this slice.
- The Bootstrap dialog still builds controls as string templates; a later
  frontend modernization should move this to a testable component/helper.
