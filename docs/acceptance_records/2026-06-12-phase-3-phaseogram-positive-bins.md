# Acceptance Record: 2026-06-12 phase-3-phaseogram-positive-bins

## Scope

- Tightened Phaseogram route numeric validation.
- `nph` and `nt` must now be positive integers for `/get_phaseogram`.
- Reused the route-layer `parse_positive_int` helper so non-integer and boolean
  values still return the existing `invalid_numeric_field` diagnostics.
- Kept the existing frontend relationship between `nph` and `nt` as a UI-level
  behavior in this slice; the route contract only enforces positive bin counts.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `713 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `51 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for Phaseogram controls.
- It prevents zero or negative phase/time bin counts from reaching the
  phaseogram workflow, matching the frontend control minimums.
- It does not change valid phaseogram calculations, binary parameter handling,
  derivative controls, or response payloads.

## Known Gaps

- Frontend max-bound parity for `nph` and `nt` is covered by
  `2026-06-12-phase-3-phaseogram-frontend-bounds-contract.md`.
- The backend still does not enforce the frontend display relationship that
  keeps `nt >= nph * 2`.
- Browser-level PH control smoke coverage remains a Phase 4/5 gap.
