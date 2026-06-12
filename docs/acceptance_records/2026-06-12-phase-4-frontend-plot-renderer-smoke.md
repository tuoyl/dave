# Phase 4 Frontend Plot Renderer Smoke

Date: 2026-06-12

## Scope

- Added `smoke-frontend-plot` as a Phase 4 smoke check.
- The smoke launches Electron with a hidden `BrowserWindow`, loads the legacy
  `common.js`, `config.js`, `plotter.js`, `plot.js`, `plotWithSettings.js`,
  `lcPlot.js`, `pdsPlot.js`, `freqRangePlot.js`, `timingPlot.js`,
  `pgPlot.js`, `dynSpPlot.js`, `phPlot.js`, `agnPlot.js`, `profilePlot.js`,
  `confidencePlot.js`, and `pulseSearchPlot.js` scripts in the renderer, and
  injects controlled jQuery, Plotly-adjacent, logging, and tab lookup globals.
- Verifies representative `Plot.getPlotlyConfig` behavior for:
  - 2D scatter/line payload generation with error bars;
  - log-axis preparation;
  - marker scatter payload generation;
  - colored scatter colorbar payload generation;
  - two-series `colors_ligthcurve` payload generation.
- Expanded the smoke to cover representative specialized plot subclasses:
  - `ProfilePlot` confidence-band shape payload generation;
  - `ConfidencePlot` interval cross-line payload generation;
  - `PulseSearchPlot` candidate-frequency marker payload generation.
- Expanded the smoke to cover representative `PlotWithSettings` descendants:
  - `LcPlot` gap insertion, GTI shape, baseline trace, and mean-flux trace
    payload generation;
  - `PDSPlot` error-bar propagation and frequency-weighted label generation;
  - `FreqRangePlot` selected-frequency exclusion shape payload generation.
- Expanded the smoke to cover representative timing visualization payloads:
  - `DynSpPlot` 2D heatmap z-matrix generation and 3D log-axis surface
    payload generation;
  - `PhPlot` phaseogram heatmap payload generation and guide-line overlays.
- Expanded the smoke to cover additional legacy timing visualization payloads:
  - `TimingPlot` error-bar propagation and GTI shape payload generation;
  - `PgPlot` default frequency range calculation and axis-filter propagation
    decisions;
  - `AgnPlot` multi-panel long-term variability trace and y-axis payload
    generation.
- Added the smoke to `package.json`, the Phase 4 aggregate smoke runner, preload
  IPC allowlist synchronization, and the testing acceptance harness.
- Did not change production frontend or backend behavior.

## Commands

```bash
npm --prefix src/main/js/electron run smoke-frontend-plot
node src/main/js/electron/test/preload_bridge.test.js
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
npm --prefix src/main/js/electron test -- --runInBand
git diff --check
```

## Results

- Frontend Plot renderer smoke passed.
- Preload bridge allowlist synchronization tests passed.
- Phase 4 smoke runner contract passed.
- Electron default test runner passed.
- Whitespace validation passed.

## Maintenance Coverage

- This starts browser-backed Plotly payload coverage for the legacy frontend
  and representative specialized and settings-backed plot subclasses without
  requiring a full DAVE DOM workflow or a running Python backend.
- The default Electron test runner now syntax-checks both the Plot smoke wrapper
  and the renderer main script.
- The Phase 4 smoke runner now includes `smoke-frontend-plot`, so aggregate GUI
  smoke runs exercise the Plot renderer boundary.

## Known Gaps

- The smoke uses controlled jQuery and helper globals. It does not drive full
  tab panels, Plotly rendering, real hover/selection events, upload controls, or
  complete analysis workflows.
- Specialized plot subclasses with heavier tab-panel, selector, fit-model,
  color-scale editor, or settings interactions remain covered by static
  frontend contracts and backend/API response contracts until dedicated renderer
  or workflow smokes are added.
