# Phase 5 Acceptance Record: Frontend Schema Project Config Runtime

Date: 2026-06-13

## Scope

- Added a VM-backed JavaScript runtime contract for legacy `Schema` and
  `ProjectConfig` behavior.
- Covered event, light-curve, GTI, and RMF schema classification.
- Covered frontend timing defaults, time-resolution fallback, total duration,
  GTI-derived segment sizing, event-count ratio, channel column selection, and
  energy-range text extraction.
- Covered project file bookkeeping, RMF channel/energy lookup, plot-id
  bookkeeping, time-range derived defaults, combined project defaults, and
  serializable workspace config output.

## Validation

Commands run:

```bash
node --check src/main/js/electron/test/frontend_schema_project_config_runtime.test.js
node src/main/js/electron/test/frontend_schema_project_config_runtime.test.js
npm --prefix src/main/js/electron test
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_frontend_contract.py -q
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4
```

Results:

- Node syntax check passed.
- Frontend schema/project config runtime test passed.
- Electron npm test suite passed.
- Python frontend contract tests: `61 passed, 2 warnings`.
- Electron Phase 4 smoke aggregate passed.

## Acceptance

- Schema inspection and project-configuration defaults now have executable
  frontend runtime coverage before deeper workflow refactors.
- Future frontend modernization can change implementation structure while
  preserving FITS schema classification, timing defaults, energy range display,
  and workspace config compatibility.
