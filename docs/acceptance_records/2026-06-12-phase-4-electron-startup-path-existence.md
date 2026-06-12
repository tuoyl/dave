# Phase 4 Electron Startup Path Existence Validation

Date: 2026-06-12

## Scope

- Added Electron configuration validation for startup script filesystem
  existence before the main process attempts to spawn a backend.
- Kept Python startup mode precedence: when `python.enabled` is true, DAVE
  validates `python.path`; when Python startup is disabled and
  `environment.enabled` is true, DAVE validates `environment.path`.
- Preserved disabled-server-mode behavior so test and externally managed
  server workflows can still connect without a local startup script.

## Commands

```bash
node --check src/main/js/electron/electron_config.js
node --check src/main/js/electron/test/electron_config.test.js
node src/main/js/electron/test/electron_config.test.js
npm --prefix src/main/js/electron test -- --runInBand
git diff --check
```

## Results

- Targeted Electron config syntax and unit checks passed.
- Full Electron default test suite passed.
- Whitespace validation passed.

## Maintenance Coverage

- `electron_config.test.js` now covers reusable existing-path validation.
- Config validation rejects missing `python.path` filesystem targets before
  launch.
- Config validation rejects missing `environment.path` filesystem targets when
  Python startup mode is disabled.
- `loadConfig` returns the standard splash configuration error for a missing
  startup path override.

## Known Gaps

- The check verifies path existence only. Interpreter availability, shell
  behavior, permissions, port conflicts, and child-process spawn diagnostics
  remain covered by Phase 4 smoke tests.
