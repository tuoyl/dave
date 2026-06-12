# DAVE Agent Maintenance Guide

This file is the entry point for any agent working on DAVE.

DAVE is a legacy GUI and local Flask API for astronomical timing and spectral
analysis on top of Stingray. Treat this repository as a scientific application:
behavioral regressions in analysis outputs are higher risk than ordinary UI
regressions.

## Required Reading

Before changing code, read these documents:

- [docs/README.md](docs/README.md)
- [docs/development_refactor_harness.md](docs/development_refactor_harness.md)
- [docs/testing_acceptance_harness.md](docs/testing_acceptance_harness.md)
- [docs/agent_work_log_template.md](docs/agent_work_log_template.md)

## Current Architecture

- Python server entry point: `src/main/python/server.py`
- HTTP endpoint wrapper layer: `src/main/python/utils/dave_endpoint.py`
- Core scientific calculations: `src/main/python/utils/dave_engine.py`
- FITS and intermediate file reading: `src/main/python/utils/dave_reader.py`
- DAVE data model: `src/main/python/model/`
- Browser API client: `src/main/resources/static/scripts/service.js`
- Electron shell: `src/main/js/electron/`
- Python tests: `src/test/python/`
- Test data: `src/test/resources/`

## Agent Rules

1. Preserve the current user-facing API until an acceptance document says it can
   change. Frontend calls are centralized in `service.js`; endpoint names are a
   compatibility contract.
2. Do not vendor a built copy of Stingray into `src/main/python`. Prefer an
   installed or editable Stingray dependency and isolate API compatibility in an
   adapter layer.
3. Do not refactor UI, Flask, Electron, and Stingray compatibility in the same
   change. Keep changes small enough to test and revert.
4. For scientific functions, add or update regression tests before changing the
   algorithmic path. Tests should compare shape, units where available, key
   values, and warning/error behavior.
5. Use existing fixture data under `src/test/resources/` before adding new data.
   If new data is needed, document source, provenance, and why the existing data
   is insufficient.
6. Keep generated artifacts, caches, build products, and vendored dependency
   bundles out of commits unless the project explicitly decides otherwise.
7. Record every nontrivial maintenance session using
   `docs/agent_work_log_template.md`.

## Minimum Check Before Finalizing A Change

Run the strongest available check for the change scope:

```bash
git status --short
python -m pytest src/test/python -q
```

For API contract work, prefer the aggregate Phase 3 harness:

```bash
python tools/run_api_contract_checks.py
```

For scientific model, data reading, engine, filter, and Stingray adapter work,
prefer the aggregate Phase 2/L4 harness:

```bash
python tools/run_science_regression_checks.py
```

If the host default `python` is not the maintained DAVE development
environment, use the runner override documented in the testing harness:

```bash
/path/to/dave-python tools/run_api_contract_checks.py --python /path/to/dave-python
/path/to/dave-python tools/run_science_regression_checks.py --python /path/to/dave-python
```

For Electron startup, preload, connection, shutdown, and smoke-runner changes,
prefer the aggregate Phase 4 harness:

```bash
DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4
```

For Electron dependency upgrade work, run the Node/npm runtime gate before
changing `package.json` or lock metadata:

```bash
npm --prefix src/main/js/electron run check-node-runtime
```

Use `DAVE_PHASE4_SMOKE_TIMEOUT_MS=<milliseconds>` to override the default
`120000` ms per-check smoke timeout on slow CI hosts or when diagnosing a hung
Electron smoke process.

If the current environment cannot run tests, report the exact failure and follow
the bootstrap plan in `docs/testing_acceptance_harness.md`.
