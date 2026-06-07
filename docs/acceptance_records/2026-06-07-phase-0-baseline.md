# Acceptance Record: 2026-06-07 Phase 0 Baseline

## Scope

Started Phase 0 from `docs/development_refactor_harness.md`.

This change adds a modern development environment definition, central pytest
configuration, a pip fallback requirements file, and a headless-safe test
fixture backend. No production or scientific calculation code changed.

## Commands

Initial environment probes:

```bash
python -c "import flask, numpy, scipy, astropy"
conda run -n py3.12 python --version
conda run -n py3.12 python -m pytest --version
python -m pytest src/test/python --collect-only -q
conda env create --dry-run -f setup/environment-dev.yml
```

Observed baseline:

- base Python has Flask, NumPy, SciPy, Astropy, and a `stingray` import, but is
  missing `hypothesis` and `pylru`;
- base HENDRICS import fails because the installed package expects
  `stingray.utils`;
- `py3.12` exists but is missing pytest and most DAVE runtime dependencies.
- base pytest is 6.2.5, while the new project configuration requires pytest
  7.0 or newer so that `pythonpath` test configuration is available;
- the initial full-conda `setup/environment-dev.yml` collected package metadata
  but did not finish solving in the time budget for this maintenance step;
- after reducing the conda solve surface to Python, pip, and `libmagic`,
  `conda env create --dry-run -f setup/environment-dev.yml` completed
  successfully without creating an environment.

Expected Phase 0 setup command:

```bash
conda env create -f setup/environment-dev.yml
conda activate dave-dev
python -m pytest src/test/python --collect-only -q
```

## Scientific Coverage

No scientific workflow changed in this step.

## Known Gaps

- The new `dave-dev` environment has not yet been created in this workspace;
  only dry-run solving has been verified.
- Existing tests are still legacy Hypothesis tests and may expose real product
  or dependency-compatibility failures once the environment is complete.
- HENDRICS/Stingray compatibility is still unresolved and belongs in Phase 2's
  adapter work.
