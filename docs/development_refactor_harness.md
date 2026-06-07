# Development And Refactor Harness

This document defines how DAVE should be developed and refactored. It is meant
to keep future agent work incremental, testable, and scientifically defensible.

## Goals

DAVE should become a maintainable GUI frontend for Stingray that lets
astronomers load event and light curve data, run timing and spectral-timing
analysis, visualize results, and export intermediate products.

The modernization goal is not to preserve old implementation details. It is to
preserve scientific behavior and user workflows while replacing obsolete
runtime, packaging, and GUI infrastructure.

## Non-Goals For Early Refactors

- Do not rewrite the whole UI before the backend has regression tests.
- Do not replace Flask and Electron in one change.
- Do not change endpoint names or response shapes until the frontend contract is
  documented and tested.
- Do not remove legacy functionality because it is hard to port. Mark it,
  test it, then decide whether to keep, redesign, or deprecate it.
- Do not copy built Stingray sources into DAVE as a long-term solution.

## Architectural Boundaries

### Python Server

`src/main/python/server.py` owns HTTP routing and process lifecycle only.

Target direction:

- keep route names stable during migration;
- move request parsing and validation out of route functions;
- use modern Flask APIs;
- return consistent JSON responses and status codes;
- make server creation importable for tests.

### Endpoint Layer

`src/main/python/utils/dave_endpoint.py` owns translating HTTP request values
into internal filenames, cache keys, and engine calls.

Target direction:

- keep frontend contract compatibility here;
- validate required parameters;
- convert input types once;
- return structured success or error payloads;
- avoid swallowing exceptions without diagnostics.

### Scientific Engine

`src/main/python/utils/dave_engine.py` currently mixes domain orchestration,
Stingray calls, plotting payload generation, and error handling.

Target direction:

- split pure scientific operations from HTTP and GUI concerns;
- introduce a Stingray adapter module for API differences;
- keep result payload construction deterministic and tested;
- avoid changing algorithms and refactors in the same change.

### Data Reading And Data Model

`src/main/python/utils/dave_reader.py`, `src/main/python/utils/dataset_helper.py`,
and `src/main/python/model/` own FITS, text, intermediate files, table models,
GTIs, events, RMF mapping, and DAVE-specific data structures.

Target direction:

- keep FITS parsing behavior covered by fixture tests;
- document supported HDU names from `config.py`;
- preserve GTI and time offset semantics;
- isolate use of private Stingray APIs such as `_get_gti_from_extension`.

### Frontend

`src/main/resources/static/scripts/service.js` is the API boundary between UI and
server. Most requests go through `make_ajax_call`.

Target direction:

- preserve `Service` method names during backend migration;
- add contract tests around request payloads and response handling;
- avoid UI framework migration until endpoint behavior is locked down.

### Electron

`src/main/js/electron/main.js` starts the Python server and opens the GUI.

Target direction:

- modernize Electron separately from backend behavior;
- define and check the supported Node/npm runtime before dependency upgrades;
- replace deprecated APIs and unsafe renderer integration;
- make server startup command configurable and observable;
- test that startup, connection, shutdown, and port-conflict flows work.

## Refactor Phases

### Phase 0: Baseline And Tooling

Purpose: make the project runnable and testable without changing behavior.

Tasks:

- add a modern development environment definition;
- make Python tests collect and run in a supported Python version;
- document the legacy environment separately from the modern target;
- add a single test command for backend tests;
- record current failures as expected baseline issues, not as silent skips.

Definition of done:

- a fresh maintainer can create an environment from documented commands;
- `python -m pytest src/test/python -q` reaches real test execution;
- missing optional runtime pieces are documented;
- no scientific code behavior changed.

### Phase 1: Python Packaging And Server Factory

Purpose: make backend code importable and testable.

Tasks:

- add a package/module layout that does not rely on ad hoc `sys.path` edits;
- introduce an application factory for Flask tests;
- replace deprecated Flask APIs;
- use explicit JSON serialization for NumPy values;
- keep old route URLs stable.

Definition of done:

- tests can import server code without starting Electron;
- endpoint tests can use Flask's test client;
- route behavior is unchanged for existing frontend calls.

### Phase 2: Stingray Adapter

Purpose: isolate changes required by modern Stingray.

Tasks:

- create a small adapter boundary for Lightcurve, EventList, GTI, spectra,
  modeling, Lomb-Scargle, and pulse search operations;
- port one scientific workflow at a time;
- keep golden or fixture-based comparisons for each workflow;
- document differences between legacy and current Stingray behavior.

Definition of done:

- DAVE no longer depends on copied Stingray build artifacts;
- adapter tests pass against the selected Stingray version;
- every changed workflow has a regression test.

### Phase 3: Endpoint Contracts

Purpose: make the GUI/server contract explicit.

Tasks:

- define required input keys for every endpoint;
- document response payload fields and error shapes;
- reject invalid input with structured errors;
- add contract tests using the Flask test client.

Definition of done:

- every `Service` method has a matching backend test;
- frontend can distinguish user input errors from server failures;
- legacy response compatibility is documented.

### Phase 4: Electron Modernization

Purpose: make the desktop shell maintainable.

Tasks:

- upgrade Electron in a dedicated change;
- replace old `request` usage with a maintained HTTP client or built-in API;
- avoid exposing unrestricted Node APIs to renderer pages;
- make the Python command, port, log path, and environment configurable.

Definition of done:

- Electron starts the Python server in development mode;
- connection retry and shutdown work;
- a port conflict is reported clearly;
- GUI smoke test passes on at least one supported platform.

### Phase 5: Frontend Modernization

Purpose: improve maintainability after contracts are covered.

Tasks:

- keep the initial screen as the actual analysis application, not a landing page;
- preserve workflows for file loading, schema inspection, filters, plotting,
  timing analysis, model fitting, and exports;
- replace old libraries only behind tests or with visual regression snapshots;
- keep Plotly result payload compatibility unless explicitly migrated.

Definition of done:

- common workflows are faster or clearer without losing functionality;
- layout works on expected desktop sizes;
- scientific output panels still match backend responses.

### Phase 6: Release And Distribution

Purpose: produce installable builds.

Tasks:

- define supported operating systems and Python versions;
- build distributables in CI;
- verify bundled Python/Electron runtime behavior;
- document known limitations and data provenance.

Definition of done:

- reproducible build commands exist;
- release artifacts launch and pass smoke tests;
- release notes include scientific behavior changes.

## Endpoint Inventory

The frontend currently calls these server operations through `service.js`:

- `upload`
- `get_dataset_schema`
- `get_dataset_header`
- `append_file_to_dataset`
- `apply_rmf_file_to_dataset`
- `get_plot_data`
- `get_lightcurve`
- `get_divided_lightcurves_from_colors`
- `get_joined_lightcurves`
- `get_divided_lightcurve_ds`
- `get_power_density_spectrum`
- `get_dynamical_spectrum`
- `get_cross_spectrum`
- `get_covariance_spectrum`
- `get_phase_lag_spectrum`
- `get_rms_spectrum`
- `get_rms_vs_countrate`
- `get_plot_data_from_models`
- `get_fit_powerspectrum_result`
- `get_bootstrap_results`
- `get_intermediate_files`
- `bulk_analisys`
- `set_config`
- `clear_cache`
- `get_lomb_scargle_results`
- `get_fit_lomb_scargle_result`
- `get_pulse_search`
- `get_phaseogram`
- `subscribe`
- `publish`
- `shutdown`

Keep these stable until the API contract phase explicitly changes them.

## Change Workflow For Agents

Use this loop for every nontrivial change:

1. Read `AGENTS.md` and this document.
2. Check `git status --short`.
3. Identify the smallest phase-aligned change.
4. Add or update tests first when scientific behavior can change.
5. Make the implementation change.
6. Run the strongest relevant checks from `testing_acceptance_harness.md`.
7. Record failures and residual risk.
8. Update docs when commands, expectations, or contracts change.

## Commit Sizing Rules

Prefer small commits with one reason to exist:

- environment/bootstrap only;
- one backend workflow;
- one endpoint contract group;
- one Electron startup behavior;
- one frontend workflow.

Avoid mixing:

- dependency upgrades and algorithm changes;
- formatting-only changes and behavior changes;
- route renames and frontend rewrites;
- generated files and hand-written source edits.

## Deprecation Policy

A feature can be deprecated only when:

- the current behavior is documented;
- the replacement path exists or the feature is proven scientifically obsolete;
- maintainers agree on the migration path;
- user-visible release notes are written.

Until then, treat broken legacy behavior as a bug to triage, not as dead code.
