# Acceptance Record: 2026-06-12 phase-3-nonempty-priors-contract

## Scope

- Tightened optional Bayesian prior validation for present-but-empty payloads.
- A provided `priors` field must now be a non-empty list.
- Each model-level prior map in that list must contain at least one prior
  definition.
- Omitting `priors` remains valid for non-Bayesian fitting.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `675 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for optional Bayesian prior inputs used by
  fitting workflows.
- It prevents empty `priors` payloads from silently falling back to ordinary
  maximum-likelihood fitting.
- It does not change non-Bayesian fitting, valid prior payloads, or sampler
  behavior.

## Known Gaps

- Prior list length, unknown prior parameters, and fixed-parameter prior maps
  are now covered by
  `2026-06-12-phase-3-model-prior-alignment-contract.md`.
- Free-parameter prior coverage is now covered by
  `2026-06-12-phase-3-model-prior-coverage-contract.md`.
