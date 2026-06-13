# Testing And Acceptance Harness

This document defines how DAVE changes should be tested and accepted.

## Current Baseline Observations

As of the initial maintenance audit:

- The default local Python was 3.7.10.
- `python -m pytest src/test/python -q` failed during collection because
  `hypothesis` was missing.
- The existing `dave` conda environment used Python 3.6.13 and could import
  Stingray 0.3, but lacked `pytest` and `hypothesis`.
- The sibling Stingray repository requires Python `>=3.8`.
- Node was `v25.6.0`, while DAVE pins Electron 1.7.10 and has no
  `node_modules` installed.

These observations are not acceptance targets. They are the starting point to
replace with a reproducible modern baseline.

## Test Ladder

Use the highest level that applies to the change.

### L0: Static And Documentation Checks

Required for documentation-only changes.

Commands:

```bash
git status --short
```

Acceptance:

- new docs link to real files;
- commands are copy-pasteable from the repo root unless stated otherwise;
- current limitations are explicit.

### L1: Python Test Collection

Required for environment, packaging, import, and test harness changes.

Commands:

```bash
python --version
python -m pytest src/test/python --collect-only -q
```

Acceptance:

- tests collect without import errors;
- missing optional scientific dependencies are skipped explicitly, not by
  collection failure;
- test paths no longer rely on accidental global environment state.

### L2: Backend Unit Tests

Required for changes under `src/main/python/model/` and most helpers.

Commands:

```bash
python -m pytest src/test/python/test/model src/test/python/test/utils -q
```

Acceptance:

- data model tests pass;
- helper tests pass;
- no unexpected warnings are introduced.

### L3: Backend API Contract Tests

Required for changes in `server.py`, `dave_endpoint.py`, request parsing,
response serialization, and errors.

Target commands after Phase 1:

```bash
python tools/run_api_contract_checks.py
```

When the shell's default `python` is not the maintained DAVE development
environment, run the same aggregate checks with an explicit modern interpreter:

```bash
/path/to/dave-python tools/run_api_contract_checks.py --python /path/to/dave-python
```

List the current aggregate phases without running them:

```bash
python tools/run_api_contract_checks.py --list
```

The current aggregate phases are:

- `compile-api-contracts`
- `api-contract-runner-tests`
- `contract-assertions`
- `endpoint-contracts`
- `frontend-contracts`
- `api-route-contracts`

Direct pytest fallback:

```bash
python -m pytest src/test/python/test/api/test_contract_assertions.py -q
python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
python -m pytest src/test/python/test/api/test_frontend_contract.py -q
python -m pytest src/test/python/test/api/test_server.py -q
```

Acceptance:

- every `Service` method has a matching server route test;
- every `Service` transport declaration matches the Flask route HTTP method;
- missing or malformed input returns structured JSON errors;
- successful responses retain documented field names and compatible types;
- every declared success response contract kind has a test assertion helper, and
  each current API success test verifies its response against
  `SUCCESS_RESPONSE_CONTRACTS`;
- the endpoint contract meta-tests derive the current API success-test endpoint
  inventory from `test_server.py`, instead of relying on a hand-maintained
  duplicate list.

### L4: Scientific Regression Tests

Required for changes in `dave_engine.py`, `dataset_helper.py`, `dave_reader.py`,
Stingray adapter code, fitting, spectra, GTI handling, filters, and RMF mapping.

Current aggregate command:

```bash
python tools/run_science_regression_checks.py
```

When the shell's default `python` is not the maintained DAVE development
environment, run the same aggregate checks with an explicit modern interpreter:

```bash
/path/to/dave-python tools/run_science_regression_checks.py --python /path/to/dave-python
```

List the current scientific regression phases without running them:

```bash
python tools/run_science_regression_checks.py --list
```

List the current scientific workflow coverage inventory without running tests:

```bash
python tools/run_science_regression_checks.py --list-workflows
```

The current aggregate phases are:

- `compile-science-regressions`
- `science-runner-tests`
- `model-regressions`
- `utils-regressions`
- `science-api-route-contracts`

Long-term target command after the scientific test package is split out:

```bash
python -m pytest src/test/python/test/science -q
```

Acceptance:

- fixture outputs match expected shapes and representative numeric values;
- tolerances are documented per workflow;
- GTI, time offset, background, and filtering behavior are covered;
- warnings are asserted when scientifically relevant.

### L5: GUI Smoke Tests

Required for changes in frontend scripts, templates, styles, and Electron
startup.

Target checks after Electron modernization:

```bash
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron start
```

Current Phase 4 helper checks:

```bash
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
python -m pytest src/test/python/test/api/test_frontend_contract.py -q
DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4
```

List the current Phase 4 smoke phases without running them:

```bash
npm --prefix src/main/js/electron run list-smoke-phase4
```

Individual Phase 4 smoke checks for targeted diagnosis:

```bash
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-config-error
npm --prefix src/main/js/electron run smoke-connection-retry-limit
npm --prefix src/main/js/electron run smoke-environment-startup-path-error
npm --prefix src/main/js/electron run smoke-frontend-file-selector
npm --prefix src/main/js/electron run smoke-frontend-output-panel
npm --prefix src/main/js/electron run smoke-frontend-plot
npm --prefix src/main/js/electron run smoke-frontend-service
npm --prefix src/main/js/electron run smoke-frontend-slider-selector
npm --prefix src/main/js/electron run smoke-log-directory-conflict
npm --prefix src/main/js/electron run smoke-port-conflict
npm --prefix src/main/js/electron run smoke-spawn-error
npm --prefix src/main/js/electron run smoke-startup-path-error
DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-python-server
```

Electron dependency upgrade precondition:

```bash
npm --prefix src/main/js/electron run check-node-runtime
```

Current `npm test` coverage:

- Electron test runner syntax-check discovery for every first-party `.js` file
  outside `node_modules`;
- Electron test runner default execution discovery for every non-smoke `.test.js`
  file;
- Electron configuration loading and normalization;
- Electron BrowserWindow options, security flags, hidden-window smoke flag, and
  preload path construction;
- Electron application menu template roles and callbacks;
- preload script syntax for the renderer bridge;
- preload bridge contextBridge/fallback API installation;
- Electron runtime diagnostics for smoke-test readiness;
- Electron Node/npm runtime target parsing and upgrade gate diagnostics;
- Electron dependency boundary checks for deprecated `request` and
  `request-promise` usage;
- Electron config environment overrides for Python command, server URL, script
  directory, build version, logs, connection retry interval, HTTP timeout, max
  connection retries, and environment launch settings;
- Electron startup path validation before spawning Python or environment
  scripts;
- Electron Python server URL validation before startup;
- Electron child-process environment cleanup for smoke runners;
- Python server startup plan construction and configured log directory
  creation;
- built-in HTTP client success, non-2xx, callback, and timeout behavior;
- port availability and port-conflict detection.
- frontend bin selector runtime contracts for bin-size default calculation,
  linear/log slider conversion, project-config updates, aliasing warnings,
  range/title updates, step changes, and enablement state.
- frontend bulk-analysis runtime contracts for bulk text-file parsing,
  intermediate-file requests, visible plot selection, bulk request payloads,
  generated lightcurve plot config, previous-result cleanup, and error paths.
- frontend history manager and info-panel runtime contracts for cloned action
  history, undo/reset behavior, FITS header display, show/hide controls, and
  show-all header inspection.
- frontend model selector runtime contracts for fitting model creation, loaded
  model restoration, fixed parameters, fitted estimates, apply-all behavior,
  model save/load, LaTeX export, callback wiring, and history undo/reset.
- frontend schema/project configuration runtime contracts for FITS schema
  classification, timing defaults, energy-range text extraction, file state,
  RMF channel lookup, plot-id bookkeeping, and serializable workspace config.

These helper checks do not replace a full GUI smoke test.

`check-electron-runtime` verifies that the local Electron binary exposes
main-process APIs before window-based smoke tests run. It should fail fast with
a diagnostic when the installed `electron` package resolves to a Node-like
runtime, only exports a binary path, or is launched with an environment that
forces Node mode.

Electron smoke runners scrub inherited `ELECTRON_RUN_AS_NODE` before launching
the Electron child process. Some IDE and agent hosts set this variable for their
own runtime, and inheriting it would incorrectly force Electron smoke tests to
run as plain Node processes.

`smoke-preload` starts a hidden Electron window and requires a working Electron
binary. If the installed `electron` package exposes only a Node-like runtime,
the command must fail with an explicit environment diagnostic instead of
silently passing.

`smoke-app-startup` starts the real Electron app entry point with a temporary
configuration that connects to a controlled local HTTP server. It verifies the
splash-triggered readiness probe and the subsequent main-window server load.

`smoke-config-error` starts the real Electron app entry point with a missing
configuration file. It verifies that Electron still loads the splash page,
reports the configuration error through the splash UI error path, and does not
try to launch the Python server.

`smoke-startup-path-error` starts the real Electron app entry point with a
temporary Python startup configuration whose `python.path` points at a missing
file. It verifies that Electron reports the configuration error through the
splash UI before trying to spawn Python.

`smoke-environment-startup-path-error` starts the real Electron app entry point
with a temporary environment startup configuration whose `environment.path`
points at a missing file while Python startup is disabled. It verifies that
Electron reports the configuration error through the splash UI before trying to
spawn the environment launcher.

`smoke-frontend-file-selector` starts a hidden Electron renderer, loads the
legacy file-selector script with controlled DOM, upload, `FileReader`, and
dialog globals, and verifies local Electron file paths, remote upload fallback,
bulk text-file parsing, progress/error handling, multi-file toggles, and
button/label state without starting the Python backend.

`smoke-frontend-output-panel` starts a hidden Electron renderer, loads the
legacy output-panel script with controlled DOM/jQuery globals, and verifies plot
append/remove, config save/restore, resize, ready-state, broadcast, drag-drop,
and dataset-refresh behavior without starting the Python backend.

`smoke-frontend-plot` starts a hidden Electron renderer, loads the legacy
plotting scripts with controlled jQuery and Plotly globals, and verifies
representative Plotly configuration generation for the base `Plot`, selected
`PlotWithSettings` descendants, and lightweight specialized plot subclasses in
a real BrowserWindow renderer without starting the Python backend.

`smoke-frontend-slider-selector` starts a hidden Electron renderer, loads the
legacy numeric selector/filter scripts with controlled DOM, jQuery, and
jQuery-UI slider globals, and verifies value snapping, range resets, filter
serialization, filter application, and selector registry helpers without
starting the Python backend.

`smoke-connection-retry-limit` starts the real Electron app entry point with a
temporary configuration that connects to a closed local port and sets a finite
connection retry limit. It verifies that Electron reports an explicit retry-
limit error through the splash UI instead of retrying forever.

`smoke-log-directory-conflict` starts the real Electron app entry point with a
temporary Python startup configuration whose log directory path already exists
as a file. It verifies that Electron reports the log directory setup error
through the splash UI before trying to spawn Python.

`smoke-port-conflict` starts the real Electron app entry point while a temporary
listener occupies the configured Python server port. It verifies that the
Electron main process reports the port conflict through the same error path used
by the splash UI.

`smoke-spawn-error` starts the real Electron app entry point with a Python
command that cannot be spawned. It verifies that the Electron main process
reports the launch failure through the splash UI instead of crashing on an
unhandled child-process `error` event. It also verifies that configured Python
launch metadata appears in the debug command log.

`smoke-python-server` starts the real Electron app entry point with a temporary
configuration that launches the Python server process, waits for the main window
to load the server root page, exercises schema loading, one plot request, and
one timing/lightcurve request against the launched server, runs the existing
Electron shutdown path, and verifies that the server port no longer responds.
Set `DAVE_PYTHON_COMMAND` to the Python executable for the DAVE development
environment.

`smoke-frontend-service` starts a hidden Electron renderer, loads the legacy
`service.js` script with controlled jQuery and `EventSource` globals, and
verifies Service callback wiring in a real BrowserWindow renderer without
starting the Python backend.

`smoke-phase4` runs the Electron runtime check and every current Phase 4 smoke
runner in sequence. It requires `DAVE_PYTHON_COMMAND` or `PYTHON` to point at
the DAVE development Python because it includes `smoke-python-server`.
Each child smoke check has a default timeout of `120000` milliseconds. Override
it with `DAVE_PHASE4_SMOKE_TIMEOUT_MS` when a CI host is slower or when
diagnosing a hung Electron process:

```bash
DAVE_PHASE4_SMOKE_TIMEOUT_MS=180000 DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4
```

The frontend contract test also verifies that first-party renderer code no
longer imports Electron APIs directly, and that the BrowserWindow is configured
with a preload bridge and `nodeIntegration: false`.

Current Phase 4 Electron dependency baseline:

- `package.json` pins `electron` to `1.8.8`;
- `package.json` pins `electron-packager` to `10.1.2`;
- `npm-shrinkwrap.json` locks the npm 4 dependency tree because the current
  local npm baseline does not generate `package-lock.json`;
- `electron_dependency_contract.test.js` verifies that top-level Electron
  dependencies and dev dependencies remain locked to the same versions in
  `npm-shrinkwrap.json`;
- `electron_package_test_contract.test.js` verifies that `npm test` runs the
  Electron test runner, and that the runner syntax-checks every first-party
  Electron `.js` file outside `node_modules` and executes every non-smoke
  Electron `.test.js` file by default;
- dependency changes must happen in dedicated slices and rerun the runtime and
  preload smoke commands.

`check-node-runtime` is a precondition for the dedicated Electron dependency
upgrade slice. It currently targets Node `>=24.15.0` and npm `>=11.0.0`,
matching the Node line embedded by the supported Electron stable releases as of
2026-06-07. It is expected to fail in the legacy local Node 7/npm 4 environment;
do not add it to default `npm test` until the project has moved off the legacy
Electron dependency baseline.

Acceptance:

- app starts the Python server or connects to a configured server;
- splash page transitions to the main GUI;
- schema loading, one plot request, and one timing request can be exercised;
- shutdown stops the child server process.

### L6: Release Checks

Required before publishing a build.

Target checks:

```bash
python -m pytest src/test/python -q
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run build-linux
npm --prefix src/main/js/electron run build-darwin
```

Acceptance:

- supported platform builds are produced;
- packaged app launches on the target platform;
- logs are written to the configured location;
- release notes list dependency, API, and scientific behavior changes.

## Scientific Workflow Matrix

Each workflow needs fixture coverage before refactoring its implementation.

| Workflow | Primary Code | Minimum Fixtures | Acceptance Signals |
| --- | --- | --- | --- |
| FITS events reading | `dave_reader.py` | `test.evt`, `test_Gtis.evt` | event table, GTI table, headers, time start |
| FITS light curve reading | `dave_reader.py` | `Test_Input_2.lc`, `PN_source_lightcurve_raw.lc` | time, counts/rate, errors, GTIs |
| Text table reading | `dave_reader.py` | `Test_Input_1.txt` | schema, numeric columns, row count |
| Filtering | `filters_helper.py`, `dataset.py` | event and text fixtures | inclusive bounds, colors, GTI intersections |
| Light curve generation | `dave_engine.py` | event fixtures | bins, count rate, errors, GTIs |
| Joined/divided light curves | `dave_engine.py` | light curve fixtures | aligned time axis, ratio behavior |
| Power spectrum | `dave_engine.py` | event or light curve fixtures | freq/power shape, norm, segment handling |
| Dynamical spectrum | `dave_engine.py` | event or light curve fixtures | time/frequency grid, power matrix |
| Cross spectrum | `dave_engine.py` | two compatible inputs | freq, power, lag or phase components |
| Covariance spectrum | `dave_engine.py` | events with energy/PI | band definitions, covariance values |
| Lag-energy spectrum | `dave_engine.py` | events with energy/PI | frequency range, energy bins, lag values |
| RMS spectrum | `dave_engine.py` | events with energy/PI | RMS values and white-noise handling |
| RMS-vs-countrate | `dave_engine.py` | events with energy/PI | sorted count-rate bins, RMS values, white-noise handling |
| Lomb-Scargle | `dave_engine.py` | uneven or light curve fixture | frequency range, power peaks |
| Model fitting | `model_helper.py`, `dave_engine.py` | synthetic or fixture PDS | parameter names, fixed params, priors |
| Bootstrap | `dave_engine.py`, `stingray_compat.py` | deterministic seed | reproducible simulation output, finite confidence output |
| Pulse search | `dave_engine.py` | event fixture | statistic array, candidate peaks |
| Phaseogram | `dave_engine.py` | event fixture | phase bins, time bins, binary params |
| RMF mapping | `dave_engine.py` | event plus RMF fixture | E column values and cache invalidation |
| Intermediate files | `dave_reader.py` | generated temp files | round trip for Lightcurve/EventList |

## Numeric Acceptance Rules

Use strict comparisons for:

- array lengths;
- response keys;
- table and column names;
- frequency/time bin count;
- deterministic seeded simulation output;
- error payload fields.

Use tolerances for:

- floating point spectra;
- fitted parameters;
- bootstrap confidence values;
- calculations affected by modern dependency behavior.

Every tolerance must include a short reason in the test.

## API Acceptance Rules

For each endpoint:

- required request fields are documented in a test;
- numeric strings from the frontend are converted once;
- missing files and invalid cache keys return JSON errors;
- server exceptions are logged and converted to structured errors;
- success responses are JSON serializable without frontend-side fixes.

## Environment Acceptance Rules

The target development environment must define:

- Python version compatible with the selected Stingray version;
- required Python runtime dependencies;
- test dependencies;
- optional scientific acceleration dependencies;
- Node version compatible with the selected Electron version;
- exact commands for setup, test, and GUI launch.

Legacy environment files may remain for historical comparison, but they must be
clearly labeled as legacy.

Current Phase 0 environment files:

- `setup/environment.yml` is the legacy Python 3.5 environment.
- `setup/environment-dev.yml` is the modern conda development environment.
- `setup/requirements-dev.txt` is a pip-only fallback for existing Python
  environments.
- `pyproject.toml` contains pytest configuration and test import paths.

## Continuous Maintenance Harness

Agents should maintain these checks as the project evolves:

```bash
git status --short
python --version
python -m pytest src/test/python --collect-only -q
python -m pytest src/test/python -q
python tools/run_science_regression_checks.py
python tools/run_api_contract_checks.py
node --version
npm --prefix src/main/js/electron --version
npm --prefix src/main/js/electron run check-node-runtime
DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4
DAVE_PHASE4_SMOKE_TIMEOUT_MS=180000 DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4
```

For Python aggregate runners, prefer the documented `--python` override when
the host default `python` is legacy or otherwise fails the project pytest
version gate.

If a command is not expected to pass yet, document:

- exact failing command;
- first relevant error;
- whether the failure is environmental, test debt, or product behavior;
- next task needed to make the command meaningful.

## Acceptance Record

For nontrivial changes, add a short record using this format:

```markdown
# Acceptance Record: YYYY-MM-DD short-title

## Scope

What changed.

## Commands

Commands run and pass/fail result.

## Scientific Coverage

Workflows affected and tests covering them.

## Known Gaps

Remaining risks or skipped checks.
```

Store records under `docs/acceptance_records/` once that directory is created by
the first change that needs it.

## Release Gate

A release candidate is acceptable only when:

- all supported environment setup commands are documented and tested;
- backend tests pass;
- GUI smoke tests pass;
- packaged application starts and shuts down cleanly;
- scientific workflow matrix has coverage for every released feature;
- release notes disclose dependency upgrades and scientific behavior changes.

Use `docs/release_notes_template.md` for release-candidate notes. The template
keeps dependency upgrades, API changes, scientific behavior changes, GUI and
packaging changes, verification commands, and known gaps explicit.
