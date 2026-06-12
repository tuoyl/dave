# Phase 3 Acceptance Record: Fit Optional Statistics Finiteness

Date: 2026-06-12

## Scope

This slice strengthens the fit-result success-response contract for optional
statistics fields.

## Change

- Added
  `test_fit_result_contract_rejects_non_finite_optional_statistics_fields`.
- Updated the earlier fit-result field contract record so it no longer lists
  `fixed` flags or statistic finiteness as open gaps.

## Acceptance Criteria

- Optional fit statistic fields such as `sobs`, `sexp`, and `ssd` are validated
  by the same finite-number rule as required statistic fields.
- The full Phase 3 API contract runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_fit_result_contract_rejects_non_finite_optional_statistics_fields -q
# 1 passed in 0.18s

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed in 0.07s
# contract-assertions: 105 passed in 0.39s
# endpoint-contracts: 761 passed, 2 warnings in 28.51s
# frontend-contracts: 58 passed, 2 warnings in 8.85s
# api-route-contracts: 49 passed, 12 warnings in 21.54s
# api contract checks passed
```

## Known Gaps

- Fit parameter bounds, units, statistic ranges, and scientific tolerances
  remain future contract or science-design work.
