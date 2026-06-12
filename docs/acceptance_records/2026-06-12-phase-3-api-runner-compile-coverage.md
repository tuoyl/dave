# Phase 3 API Runner Compile Coverage

Date: 2026-06-12

## Scope

- Added runner meta-tests that require the `compile-api-contracts` phase to
  cover every `src/test/python/test/api/test_*.py` API contract test file.
- Added an assertion that the API contract assertion helper module remains in
  the compile phase.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py --list
conda run -n dave-dev python tools/run_api_contract_checks.py
python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q
PYTHONPATH=.:src/main/python:src/test/python python -c "from test.tools import test_run_api_contract_checks as t; t.test_compile_phase_covers_every_api_contract_test_file(); t.test_compile_phase_covers_api_contract_assertion_helpers(); print('api runner compile coverage meta-tests passed')"
python -m py_compile tools/run_api_contract_checks.py src/test/python/test/tools/test_run_api_contract_checks.py
python tools/run_api_contract_checks.py --list
git diff --check
```

## Results

- `conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q`
  passed: 10 tests.
- `conda run -n dave-dev python tools/run_api_contract_checks.py --list`
  listed all current Phase 3 runner phases.
- `conda run -n dave-dev python tools/run_api_contract_checks.py` passed.
  Current phase results were 10 runner tests, 93 contract assertion tests, 728
  endpoint contract tests, 53 frontend contract tests, and 47 API route
  contract tests.
- The direct meta-test function execution passed.
- The API runner and runner tests passed `py_compile`.
- The aggregate Phase 3 runner listed its current phases successfully.
- Whitespace validation passed.

## Environment Limitation

- The formal pytest command did not run in the current shell because the default
  Python is 3.7.10 with pytest 6.2.5, while `pyproject.toml` requires
  pytest 7.0 or newer.
- Retrying with `-c /dev/null` reached `src/test/python/conftest.py` and then
  failed because the current environment does not have `hypothesis` installed.
- The documented `dave-dev` conda environment satisfies these prerequisites and
  was used for the authoritative Phase 3 aggregate result above.

## Scientific Coverage

- No scientific behavior changed.
- This strengthens Phase 3 API contract maintenance by preventing newly-added
  API contract test files from being omitted from the runner compile phase.

## Known Gaps

- Warnings are existing environment/library warnings from optional `numba`,
  HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve
  handling.
