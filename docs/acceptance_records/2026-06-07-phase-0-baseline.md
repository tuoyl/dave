# Acceptance Record: 2026-06-07 Phase 0 Baseline

## Scope

Started Phase 0 from `docs/development_refactor_harness.md`.

This change adds a modern development environment definition, central pytest
configuration, a pip fallback requirements file, and a headless-safe test
fixture backend. It also adds minimal compatibility code needed for modern
Flask/Werkzeug, gevent, Astropy, Stingray, and HENDRICS imports and legacy
fixture reading.

## Commands

Initial environment probes:

```bash
python -c "import flask, numpy, scipy, astropy"
conda run -n py3.12 python --version
conda run -n py3.12 python -m pytest --version
python -m pytest src/test/python --collect-only -q
conda env create --dry-run -f setup/environment-dev.yml
conda run -n dave-dev python -m pip install -r setup/requirements-dev.txt
conda run -n dave-dev python -m pytest src/test/python --collect-only -q
conda run -n dave-dev python -m pytest src/test/python -q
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
- installing an earlier dependency set into the existing `dave-dev` environment
  failed when pip attempted to build `llvmlite` for `numba`;
- `numba` was removed from the default Phase 0 dependency set and documented as
  an optional conda-installed acceleration dependency.
- `conda run -n dave-dev python -m pip install -r setup/requirements-dev.txt`
  completed successfully after removing default `numba`;
- `conda run -n dave-dev python -m pytest src/test/python --collect-only -q`
  collected 41 tests successfully;
- `conda run -n dave-dev python -m pytest src/test/python -q` passed with
  41 tests and 10 warnings.

Expected Phase 0 setup command:

```bash
conda env create -f setup/environment-dev.yml
conda activate dave-dev
python -m pytest src/test/python --collect-only -q
```

## Scientific Coverage

No intentional scientific algorithm changed in this step.

The passing legacy test suite now covers the compatibility changes for:

- DAVE data model conversion from modern Stingray `Lightcurve` and `EventList`
  objects with missing headers;
- FITS event reading through the DAVE/HENDRICS compatibility wrapper;
- intermediate file round trips through modern HENDRICS;
- legacy light curve, power spectrum, cross spectrum, and file helper tests.

## Known Gaps

- The existing test suite is small and mostly legacy Hypothesis tests.
- `numba` is intentionally optional; Stingray warns that some functionality may
  be slower without it.
- HENDRICS warns that NetCDF is unavailable and pickle format is used.
- Resource warnings remain for a few unclosed FITS/light curve files.
- Broader HENDRICS/Stingray compatibility still belongs in Phase 2 adapter work.
