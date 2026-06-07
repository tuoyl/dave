# Phase 2 Cross Spectrum Stingray Compatibility Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Modern Stingray cross spectrum constructor compatibility.

## Changes Made

- Updated DAVE cross spectrum creation from deprecated `lc1`/`lc2` keyword
  arguments to modern `data1`/`data2` keyword arguments for:
  - `Crossspectrum`
  - `AveragedCrossspectrum`

## Scientific Impact

Affected workflows:

- Cross spectrum generation from two light curves or event-derived light curves.

Behavior changed:

- No expected numeric behavior change. This change follows Stingray's modern API
  naming for the same input light curve objects.
- The previous Stingray `DeprecationWarning` for `lcN` keywords is removed.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_engine.py
conda run -n dave-dev python -W error::DeprecationWarning -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_cross_spectrum -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted cross spectrum test: `1 passed, 3 warnings`
- Full Python suite: `91 passed, 7 warnings`

## Residual Risk

- Current regression coverage asserts that cross spectrum execution succeeds.
  Representative frequency, power, lag, and coherence values still need a
  dedicated scientific regression test before deeper cross spectrum refactors.
