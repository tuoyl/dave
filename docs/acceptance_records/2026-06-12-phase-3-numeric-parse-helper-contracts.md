# Acceptance Record: 2026-06-12 Phase 3 numeric parse helper contracts

## Scope

- Added direct contract tests for numeric request parsing helpers in
  `utils.request_validation`.
- The tests cover one-time conversion of frontend string values and structured
  `RequestValidationError` payloads for invalid, non-positive, and over-limit
  numeric controls.
- No production backend, frontend, Electron, or scientific algorithm behavior
  changed.

## Commands

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/test/python/test/api/test_endpoint_contracts.py src/main/python/utils/request_validation.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
git diff --check
```

All commands passed.

## Scientific Coverage

- No scientific workflow code changed.
- This is Phase 3 request parsing coverage for the numeric controls used by
  timing, spectra, fitting, bootstrap, pulse-search, and phaseogram endpoints.

## Known Gaps

- Endpoint-specific parameter coverage remains in the existing Flask route
  contract tests. These direct tests only pin the shared helper behavior.
