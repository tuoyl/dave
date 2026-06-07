# Phase 3 Cross Spectrum Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: `/get_cross_spectrum` API contract coverage and single-cross-spectrum
  coherence compatibility.

## Changes Made

- Added reusable `cross_spectrum_payload()` API test helper.
- Added API tests for successful `/get_cross_spectrum` responses using the
  existing `test.evt` event fixture as both input datasets.
- Added API tests for legacy invalid-source behavior for source 1 and source 2.
- Avoided deprecated `Crossspectrum.coherence()` for single cross spectra by
  returning an array of ones directly, matching modern Stingray guidance that
  single-cross-spectrum coherence is identically 1.

## Scientific Impact

Affected workflows:

- Cross spectrum generation through the GUI/server contract.

Behavior changed:

- No expected numeric behavior change for single cross spectra. Coherence
  remains all ones, but no deprecated Stingray API is called.
- The test fixes representative frequency, power, lag, coherence, duration, and
  warning payload structure for the current event fixture.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/api/api_fixture.py
conda run -n dave-dev python -W error::DeprecationWarning -m pytest src/test/python/test/api/test_server.py::test_get_cross_spectrum_for_local_events_file src/test/python/test/utils/test_dave_engine.py::test_get_cross_spectrum -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted cross spectrum tests with `DeprecationWarning` as error: `2 passed, 4 warnings`
- API tests: `53 passed, 3 warnings`
- Full Python suite: `94 passed, 7 warnings`

## Residual Risk

- This covers single cross spectrum with the same fixture on both inputs.
  Averaged cross spectrum, different source/background inputs, GTI combinations,
  and representative nonzero lag/coherence cases still need separate contracts.
