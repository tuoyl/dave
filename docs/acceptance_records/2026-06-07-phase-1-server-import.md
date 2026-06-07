# Acceptance Record: 2026-06-07 Phase 1 Server Import

## Scope

Started Phase 1 from `docs/development_refactor_harness.md`.

This change makes the Flask server importable in the modern `dave-dev`
environment and adds an initial `create_app()` entry point for tests. It also
updates Flask error handler registration to the modern API and stops parsing
runtime `sys.argv` values during module import.

It adds initial API contract coverage for `/clear_cache` and
`/get_dataset_schema`.

## Commands

```bash
PYTHONPATH=src/main/python conda run -n dave-dev python -c "import server; print(server.create_app().name); print(server.app.template_folder)"
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- server import succeeded;
- `create_app().name` returned `dave_srv`;
- app template folder resolved to `src/main/resources/templates`;
- API smoke/contract tests passed: 4 passed;
- full Python suite passed: 45 passed, 11 warnings.

## Scientific Coverage

No scientific workflow changed in this step.

## Known Gaps

- `create_app()` currently returns the existing global Flask app. A full server
  factory that constructs isolated app instances remains future Phase 1 work.
- Most routes still parse request JSON inline and lack structured validation.
- `/get_dataset_schema` still returns HTTP 200 for invalid files with a JSON
  `error` payload. This is legacy-compatible behavior, not the final structured
  error model.
- Existing warnings remain from optional `numba`, HENDRICS NetCDF fallback,
  sorted event times, deprecated Stingray `lcN` arguments, and unclosed files.
