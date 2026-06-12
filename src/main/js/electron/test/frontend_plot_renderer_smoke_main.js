var fs = require('fs');
var path = require('path');
var electron = require('electron');

if (!process.versions.electron || typeof electron !== 'object' || !electron.app) {
  console.error(
    'Expected to run under Electron with main-process APIs, but got node ' +
    process.version + ' and electron export type ' + typeof electron
  );
  process.exit(3);
}

var app = electron.app;
var BrowserWindow = electron.BrowserWindow;
var ipcMain = electron.ipcMain;
var scriptRoot = path.join(__dirname, '..', '..', '..', 'resources', 'static', 'scripts');
var commonSource = fs.readFileSync(path.join(scriptRoot, 'common.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var configSource = fs.readFileSync(path.join(scriptRoot, 'config.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var plotterSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'plotter.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var plotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'plot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var plotWithSettingsSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'plotWithSettings.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var lcPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'lcPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var pdsPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'pdsPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var freqRangePlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'freqRangePlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var timingPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'timingPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var pgPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'pgPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var dynSpPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'dynSpPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var phPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'phPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var agnPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'agnPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var profilePlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'profilePlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var confidencePlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'confidencePlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var pulseSearchPlotSource = fs.readFileSync(path.join(scriptRoot, 'plots', 'pulseSearchPlot.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var windowRef = null;
var output = '';
var completed = false;
var timeout = null;


function finish(code) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);
  if (windowRef != null) {
    windowRef.close();
    windowRef = null;
  }
  if (code !== 0 && output) {
    console.error(output);
  }
  app.exit(code);
}


function rendererHarnessScript() {
  return [
    '(function() {',
    '  function JQueryElement(markup) {',
    '    this.markup = markup || "";',
    '    this.classes = {};',
    '    this.childNodes = [];',
    '    this.visible = true;',
    '  }',
    '  JQueryElement.prototype.find = function() { return new JQueryElement(""); };',
    '  JQueryElement.prototype.length = 0;',
    '  JQueryElement.prototype.click = function(callback) { this.clickCallback = callback; return this; };',
    '  JQueryElement.prototype.unbind = function() { return this; };',
    '  JQueryElement.prototype.remove = function() { this.removed = true; return this; };',
    '  JQueryElement.prototype.html = function(value) { this.htmlValue = value; return this; };',
    '  JQueryElement.prototype.append = function(value) { this.childNodes.push(value); return this; };',
    '  JQueryElement.prototype.prepend = function(value) { this.childNodes.unshift(value); return this; };',
    '  JQueryElement.prototype.show = function() { this.visible = true; return this; };',
    '  JQueryElement.prototype.hide = function() { this.visible = false; return this; };',
    '  JQueryElement.prototype.fadeIn = function() { this.visible = true; return this; };',
    '  JQueryElement.prototype.fadeOut = function() { this.visible = false; return this; };',
    '  JQueryElement.prototype.toggleClass = function(className) { this.classes[className] = !this.classes[className]; return this; };',
    '  JQueryElement.prototype.hasClass = function(className) { return Boolean(this.classes[className]); };',
    '  JQueryElement.prototype.addClass = function(className) { this.classes[className] = true; return this; };',
    '  JQueryElement.prototype.css = function(value) { this.cssValue = value; return this; };',
    '  JQueryElement.prototype.height = function() { return 100; };',
    '  JQueryElement.prototype.children = function() { return new JQueryElement(""); };',
    '  JQueryElement.prototype.parent = function() { return new JQueryElement(""); };',
    '  JQueryElement.prototype.dialog = function() { return this; };',
    '  JQueryElement.prototype.switchClass = function(fromClass, toClass) { delete this.classes[fromClass]; this.classes[toClass] = true; return this; };',
    '  function cloneValue(value) {',
    '    if (value === null || typeof value !== "object") { return value; }',
    '    if (Array.isArray(value)) { return value.map(cloneValue); }',
    '    var result = {};',
    '    Object.keys(value).forEach(function(key) { result[key] = cloneValue(value[key]); });',
    '    return result;',
    '  }',
    '  function mergeDeep(target, source) {',
    '    Object.keys(source || {}).forEach(function(key) {',
    '      var value = source[key];',
    '      if (value !== null && typeof value === "object" && !Array.isArray(value)) {',
    '        target[key] = mergeDeep(target[key] || {}, value);',
    '      } else {',
    '        target[key] = cloneValue(value);',
    '      }',
    '    });',
    '    return target;',
    '  }',
    '  window.$ = function(markup) { return new JQueryElement(markup); };',
    '  window.$.extend = function() {',
    '    var args = Array.prototype.slice.call(arguments);',
    '    var deep = args[0] === true;',
    '    var target = deep ? args[1] : args[0];',
    '    var sources = deep ? args.slice(2) : args.slice(1);',
    '    sources.forEach(function(source) {',
    '      if (deep) { mergeDeep(target, source); }',
    '      else { Object.keys(source || {}).forEach(function(key) { target[key] = source[key]; }); }',
    '    });',
    '    return target;',
    '  };',
    '  window.jQuery = window.$;',
    '  window.jQuery.isNumeric = function(value) { return !isNaN(parseFloat(value)) && isFinite(value); };',
    '  window.isNull = function(value) { return value === null || value === undefined; };',
    '  window.getTabForSelector = function() { return null; };',
    '  window.gaTracker = {sendEvent: function() {}};',
    '  window.log = function() {};',
    '  window.logErr = function(message) { throw new Error(message); };',
    '  window.logWarn = function() {};',
    '  window.fixedPrecision = function(value, precision) {',
    '    var scale = Math.pow(10, precision);',
    '    return Math.round(value * scale) / scale;',
    '  };',
    '}());',
  ].join('\n');
}


function rendererAssertionsScript() {
  return [
    '(function() {',
    '  try {',
    '    function assert(condition, message) {',
    '      if (!condition) { throw new Error(message); }',
    '    }',
    '    function baseConfig(type) {',
    '      return {',
    '        dt: 1,',
    '        xAxisType: "linear",',
    '        yAxisType: "linear",',
    '        styles: {',
    '          type: type,',
    '          title: type + " title",',
    '          labels: ["Time", "Rate", "Color"]',
    '        }',
    '      };',
    '    }',
    '    function makePlot(type) {',
    '      return new Plot("plot-" + type, baseConfig(type), null, null, null, null, "", false);',
    '    }',
    '    function makeSubclassConfig(type) {',
    '      return {',
    '        dt: 1,',
    '        xAxisType: "linear",',
    '        yAxisType: "linear",',
    '        styles: {',
    '          type: type,',
    '          title: type + " subclass",',
    '          labels: ["Phase", "Power", "Confidence", "Candidate"]',
    '        }',
    '      };',
    '    }',
    '    var xyData = [',
    '      {values: [1, 2, 3], error_values: [0.1, 0.1, 0.1]},',
    '      {values: [4, 5, 6], error_values: [0.2, 0.2, 0.2]}',
    '    ];',
    '    var xyPlot = makePlot("2d");',
    '    xyPlot.plotConfig.yAxisType = "log";',
    '    var xyConfig = xyPlot.getPlotlyConfig(xyData);',
    '    assert(xyConfig.data.length === 1, "2d plot trace count drifted");',
    '    assert(xyConfig.data[0].type === "scatter", "2d plot trace type drifted");',
    '    assert(xyConfig.data[0].error_y.array[0] === 0.2, "2d y-error drifted");',
    '    assert(xyConfig.layout.yaxis.type === "log", "2d log y-axis drifted");',
    '    var scatterConfig = makePlot("scatter").getPlotlyConfig(xyData);',
    '    assert(scatterConfig.data[0].mode === "markers", "scatter marker mode drifted");',
    '    assert(scatterConfig.layout.xaxis.title === "Time", "scatter x-label drifted");',
    '    var coloredConfig = makePlot("scatter_colored").getPlotlyConfig([',
    '      xyData[0],',
    '      xyData[1],',
    '      {values: [7, 8, 9]}',
    '    ]);',
    '    assert(coloredConfig.data[0].marker.color[2] === 9, "colored scatter values drifted");',
    '    assert(coloredConfig.data[0].marker.colorbar.title === "Amplitude<br>Map", "colored scatter colorbar drifted");',
    '    var colorsConfig = makePlot("colors_ligthcurve").getPlotlyConfig([',
    '      xyData[0],',
    '      xyData[1],',
    '      {values: [10, 11, 12]}',
    '    ]);',
    '    assert(colorsConfig.data.length === 2, "colors lightcurve trace count drifted");',
    '    assert(colorsConfig.data[1].name === "Color", "colors lightcurve second label drifted");',
    '    var profilePlot = new ProfilePlot("profile", makeSubclassConfig("profile"), null, null, null, null, "", false);',
    '    var profileConfig = profilePlot.getPlotlyConfig([',
    '      {values: [0, 0.5, 1]},',
    '      {values: [2, 3, 2]},',
    '      {values: [1.5, 2.5]}',
    '    ]);',
    '    assert(profileConfig.data[0].line.shape === "hvh", "profile line shape drifted");',
    '    assert(profileConfig.layout.shapes[0].y0 === 1.5, "profile confidence lower bound drifted");',
    '    var confidencePlot = new ConfidencePlot("confidence", makeSubclassConfig("confidence"), null, null, null, null, "", false);',
    '    confidencePlot.minX = 0;',
    '    confidencePlot.maxX = 10;',
    '    var confidenceConfig = confidencePlot.getPlotlyConfig([',
    '      {values: [1, 2, 3]},',
    '      {values: [4, 5, 6]},',
    '      {values: [5, 4, 6]},',
    '      {values: [5, 3, 7]}',
    '    ]);',
    '    assert(confidenceConfig.data.length === 6, "confidence trace count drifted");',
    '    assert(confidenceConfig.data[1].line.color === "#222222", "confidence best line color drifted");',
    '    var pulsePlot = new PulseSearchPlot("pulse", makeSubclassConfig("2d"), null, null, null, null, "", false);',
    '    pulsePlot.minY = 0;',
    '    pulsePlot.maxY = 100;',
    '    var pulseConfig = pulsePlot.getPlotlyConfig([',
    '      {values: [1, 2, 3], error_values: [0, 0, 0]},',
    '      {values: [10, 20, 30], error_values: [1, 1, 1]},',
    '      {values: [2.5]},',
    '      {values: [4]}',
    '    ]);',
    '    assert(pulseConfig.data.length === 2, "pulse search candidate trace drifted");',
    '    assert(pulsePlot.candidateFreqs[0].freq === 2.5, "pulse search candidate frequency drifted");',
    '    assert(pulseConfig.data[1].line.color === CONFIG.PLOT_CONFIG.CANDIDATE_FREQ_COLOR, "pulse search candidate color drifted");',
    '    var lcPlot = new LcPlot("lc", makeSubclassConfig("2d"), null, null, null, null, "", false);',
    '    lcPlot.setLegendText = function(text) { this.legendText = text; };',
    '    var lcConfig = lcPlot.getPlotlyConfig([',
    '      {values: [0, 1, 8]},',
    '      {values: [10, 11, 12]},',
    '      {values: [1, 1, 1]},',
    '      {values: [0, 5]},',
    '      {values: [2, 8]},',
    '      {values: [9, 9, 9]},',
    '      {values: [10, 10, 10]}',
    '    ]);',
    '    assert(lcConfig.data.length === 3, "lightcurve baseline or mean-flux trace count drifted");',
    '    assert(lcConfig.layout.shapes.length === 1, "lightcurve GTI shape drifted");',
    '    assert(lcConfig.data[1].line.color === CONFIG.PLOT_CONFIG.BASELINE_COLOR, "lightcurve baseline color drifted");',
    '    assert(lcConfig.data[2].line.color === CONFIG.PLOT_CONFIG.MEANFLUX_COLOR, "lightcurve mean-flux color drifted");',
    '    var pdsConfigObject = makeSubclassConfig("2d");',
    '    pdsConfigObject.styles.labels = ["Frequency (Hz)", "Power"];',
    '    var pdsPlot = new PDSPlot("pds", pdsConfigObject, null, null, null, null, "", false);',
    '    pdsPlot.plotConfig.norm = "frac";',
    '    pdsPlot.plotConfig.plotType = "X*Y";',
    '    var pdsConfig = pdsPlot.getPlotlyConfig([',
    '      {values: [1, 2, 3]},',
    '      {values: [4, 5, 6], error_values: [0.4, 0.5, 0.6]}',
    '    ]);',
    '    assert(pdsConfig.data[0].error_y.array[1] === 0.5, "PDS y-error drifted");',
    '    assert(pdsConfig.layout.yaxis.title === "$(rms/mean)^{2}$", "PDS X*Y frac label drifted");',
    '    var freqConfigObject = makeSubclassConfig("2d");',
    '    var freqPlot = new FreqRangePlot("freq", freqConfigObject, null, null, null, null, "", false);',
    '    freqPlot.data = [',
    '      {values: [1, 2, 3]},',
    '      {values: [4, 5, 6]},',
    '      {values: []},',
    '      {values: []}',
    '    ];',
    '    freqPlot.plotConfig.selected_freq_range = [1.5, 2.5];',
    '    var freqConfig = freqPlot.getPlotlyConfig([',
    '      {values: [1, 2, 3]},',
    '      {values: [4, 5, 6], error_values: [0.4, 0.5, 0.6]}',
    '    ]);',
    '    assert(freqConfig.layout.shapes.length === 2, "frequency-range exclusion shape drifted");',
    '    assert(freqConfig.layout.shapes[0].x1 === 1.5, "frequency-range lower exclusion drifted");',
    '    var timingPlot = new TimingPlot("timing", makeSubclassConfig("2d"), null, null, function() {}, null, "", false);',
    '    var timingConfig = timingPlot.getPlotlyConfig([',
    '      {values: [0, 1, 2]},',
    '      {values: [5, 6, 7]},',
    '      {values: [0.5, 0.5, 0.5]},',
    '      {values: [0, 1.5]},',
    '      {values: [0.75, 2]}',
    '    ]);',
    '    assert(timingConfig.data[0].error_y.array[2] === 0.5, "timing y-error drifted");',
    '    assert(timingConfig.layout.shapes.length === 1, "timing GTI shape drifted");',
    '    var pgConfigObject = makeSubclassConfig("2d");',
    '    var pgPlot = new PgPlot("periodogram", pgConfigObject, null, null, null, null, "", false);',
    '    pgPlot.data = [{values: [0.1, 0.2, 0.4]}, {values: [3, 2, 1]}, {values: [9]}, {values: []}];',
    '    var pgRange = pgPlot.getDefaultFreqRange();',
    '    assert(pgRange[0] === 0.1 && pgRange[1] === 0.4, "periodogram default frequency range drifted");',
    '    assert(pgPlot.mustPropagateAxisFilter(0) === true, "periodogram x-axis propagation drifted");',
    '    assert(pgPlot.mustPropagateAxisFilter(1) === false, "periodogram y-axis propagation drifted");',
    '    var dynConfigObject = makeSubclassConfig("2d");',
    '    var dynPlot = new DynSpPlot("dyn", dynConfigObject, null, null, null, null, "", false);',
    '    dynPlot.plotConfig.plotStyle = "2d";',
    '    var dyn2dConfig = dynPlot.getPlotlyConfig([',
    '      {values: [1, 2]},',
    '      {values: [{values: [10, 20]}, {values: [30, 40]}]},',
    '      {values: [100, 200]}',
    '    ]);',
    '    assert(dyn2dConfig.data[0].type === "heatmap", "dynsp 2d trace type drifted");',
    '    assert(dyn2dConfig.data[0].z[1][0] === 20, "dynsp 2d z transpose drifted");',
    '    dynPlot.plotConfig.plotStyle = "3d";',
    '    dynPlot.plotConfig.zAxisType = "log";',
    '    var dyn3dConfig = dynPlot.getPlotlyConfig([',
    '      {values: [1, 2]},',
    '      {values: [{values: [10, 20]}, {values: [30, 40]}]},',
    '      {values: [100, 200]}',
    '    ]);',
    '    assert(dyn3dConfig.data[0].type === "surface", "dynsp 3d trace type drifted");',
    '    assert(dyn3dConfig.layout.scene.zaxis.type === "log", "dynsp 3d z-axis type drifted");',
    '    var phaseConfigObject = makeSubclassConfig("2d");',
    '    var phasePlot = new PhPlot("phaseogram", phaseConfigObject, null, null, null, null, "", false);',
    '    phasePlot.showLines = true;',
    '    phasePlot.plotConfig.tmp_df = 0.1;',
    '    var phaseConfig = phasePlot.getPlotlyConfig([',
    '      {values: [[1, 2], [3, 4]]},',
    '      {values: [0, 0.5]},',
    '      {values: [10, 20]}',
    '    ]);',
    '    assert(phaseConfig.data[0].type === "heatmap", "phaseogram heatmap type drifted");',
    '    assert(phaseConfig.data.length === 6, "phaseogram guide-line count drifted");',
    '    assert(phaseConfig.layout.xaxis.range[1] === 2.0, "phaseogram line x-range drifted");',
    '    var agnConfigObject = makeSubclassConfig("2d");',
    '    var agnPlot = new AgnPlot("agn", agnConfigObject, null, null, null, null, "", false);',
    '    agnPlot.setLegendText = function(text) { this.legendText = text; };',
    '    var agnData = [];',
    '    for (var agnIndex = 0; agnIndex < 23; agnIndex += 1) {',
    '      agnData.push({values: [agnIndex + 1, agnIndex + 2], error_values: [0.1, 0.2]});',
    '    }',
    '    agnData[0].values = [0, 1];',
    '    agnData[1].values = [10, 11];',
    '    agnData[2].values = [0.5, 0.5];',
    '    agnData[3].values = [0.25];',
    '    agnData[4].values = [0.75];',
    '    agnData[22].values = [""];',
    '    var agnConfig = agnPlot.getPlotlyConfig(agnData);',
    '    assert(agnConfig.data.length === 8, "AGN multi-panel trace count drifted");',
    '    assert(agnConfig.data[0].yaxis === "y5", "AGN variability y-axis assignment drifted");',
    '    assert(agnConfig.data[5].yaxis === "y6", "AGN lightcurve y-axis assignment drifted");',
    '    assert(agnConfig.layout.yaxis6.title === agnPlot.axisLabels[5], "AGN lightcurve axis label drifted");',
    '    window.daveElectron.send("frontend-plot-smoke-ok");',
    '  } catch (ex) {',
    '    console.error(ex && ex.stack ? ex.stack : String(ex));',
    '    window.daveElectron.send("frontend-plot-smoke-fail");',
    '  }',
    '}());',
  ].join('\n');
}


function createSmokeWindow() {
  windowRef = new BrowserWindow({
    show: false,
    width: 640,
    height: 480,
    webPreferences: {
      nodeIntegration: false,
      preload: path.join(__dirname, '..', 'preload.js'),
    },
  });

  ipcMain.once('frontend-plot-smoke-ok', function() {
    finish(0);
  });
  ipcMain.once('frontend-plot-smoke-fail', function() {
    output += 'Frontend Plot renderer smoke reported failure\n';
    finish(1);
  });

  windowRef.webContents.on('console-message', function(event, level, message) {
    output += 'renderer console[' + level + ']: ' + message + '\n';
  });
  windowRef.webContents.on('did-fail-load', function(event, errorCode, errorDescription) {
    output += 'Renderer failed to load: ' + errorCode + ' ' + errorDescription + '\n';
    finish(1);
  });

  windowRef.loadURL(
    'data:text/html;charset=utf-8,' + encodeURIComponent(
      '<!doctype html><html><body>' +
      '<script>' + rendererHarnessScript() + '</script>' +
      '<script>' + commonSource + '</script>' +
      '<script>' + configSource + '</script>' +
      '<script>' + plotterSource + '</script>' +
      '<script>' + plotSource + '</script>' +
      '<script>' + plotWithSettingsSource + '</script>' +
      '<script>' + lcPlotSource + '</script>' +
      '<script>' + pdsPlotSource + '</script>' +
      '<script>' + freqRangePlotSource + '</script>' +
      '<script>' + timingPlotSource + '</script>' +
      '<script>' + pgPlotSource + '</script>' +
      '<script>' + dynSpPlotSource + '</script>' +
      '<script>' + phPlotSource + '</script>' +
      '<script>' + agnPlotSource + '</script>' +
      '<script>' + profilePlotSource + '</script>' +
      '<script>' + confidencePlotSource + '</script>' +
      '<script>' + pulseSearchPlotSource + '</script>' +
      '<script>' + rendererAssertionsScript() + '</script>' +
      '</body></html>'
    )
  );
}


app.on('ready', createSmokeWindow);

timeout = setTimeout(function() {
  output += 'Frontend Plot renderer smoke timed out\n';
  finish(2);
}, 15000);
