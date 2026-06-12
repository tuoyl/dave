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
var outputPanelSource = fs.readFileSync(
  path.join(scriptRoot, 'outputPanels', 'outputPanel.js'),
  'utf8'
).replace(/<\/script/gi, '<\\/script');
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
    '  function JQueryElement(selector) {',
    '    this.selector = selector || "";',
    '    this.childrenList = [];',
    '    this.classes = {};',
    '    this.length = 0;',
    '    this.visible = false;',
    '    this.removed = false;',
    '  }',
    '  JQueryElement.prototype.clone = function() {',
    '    var copy = new JQueryElement(this.selector + ":clone");',
    '    copy.length = this.length;',
    '    return copy;',
    '  };',
    '  JQueryElement.prototype.removeClass = function(className) { delete this.classes[className]; return this; };',
    '  JQueryElement.prototype.addClass = function(className) { this.classes[className] = true; return this; };',
    '  JQueryElement.prototype.show = function() { this.visible = true; return this; };',
    '  JQueryElement.prototype.hide = function() { this.visible = false; return this; };',
    '  JQueryElement.prototype.html = function(value) { this.htmlValue = value; return this; };',
    '  JQueryElement.prototype.append = function(value) { this.childrenList.push(value); return this; };',
    '  JQueryElement.prototype.insertBefore = function(value) { this.insertedBefore = value; return this; };',
    '  JQueryElement.prototype.first = function() { return this; };',
    '  JQueryElement.prototype.remove = function() { this.removed = true; return this; };',
    '  JQueryElement.prototype.trigger = function(eventName) { this.triggered = eventName; return this; };',
    '  JQueryElement.prototype.sortable = function(action, optionName, value) {',
    '    if (action === "option") {',
    '      this.sortableOption = {name: optionName, value: value};',
    '    } else {',
    '      this.sortableConfig = action;',
    '    }',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.find = function(selector) {',
    '    if (!this.findResults) { this.findResults = {}; }',
    '    if (!this.findResults[selector]) {',
    '      this.findResults[selector] = new JQueryElement(selector);',
    '    }',
    '    return this.findResults[selector];',
    '  };',
    '  window.$ = function(selector) {',
    '    var element = new JQueryElement(selector);',
    '    if (typeof selector === "string" && selector.indexOf(".OutputPanelTemplate") === 0) {',
    '      element.length = 1;',
    '    }',
    '    return element;',
    '  };',
    '  window.isNull = function(value) { return value === null || value === undefined; };',
    '  window.waitingDialog = {hideCount: 0, hide: function() { this.hideCount += 1; }};',
    '  window.logMessages = [];',
    '  window.log = function(message) { window.logMessages.push(message); };',
    '  window.cloneHtmlElement = function(id, classSelector) {',
    '    var root = window.$("." + classSelector).clone().removeClass(classSelector).addClass(id);',
    '    root.id = id;',
    '    root.body = new JQueryElement(".outputPanelBody");',
    '    root.findResults = {".outputPanelBody": root.body};',
    '    return root;',
    '  };',
    '  window.tabHtml = new JQueryElement(".tab");',
    '  window.getTabForSelector = function() { return {html: window.tabHtml, $html: window.tabHtml}; };',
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
    '    function makePlot(id, visible) {',
    '      var calls = {',
    '        config: 0,',
    '        datasetValues: 0,',
    '        differed: 0,',
    '        events: 0,',
    '        readyStates: [],',
    '        resize: 0,',
    '        setConfig: []',
    '      };',
    '      return {',
    '        id: id,',
    '        calls: calls,',
    '        isReady: false,',
    '        isVisible: visible,',
    '        $html: window.$("." + id),',
    '        getConfig: function() { calls.config += 1; return {id: id, visible: visible}; },',
    '        onDatasetValuesChanged: function(filters) { calls.datasetValues += 1; calls.filters = filters; },',
    '        receivePlotEvent: function(name, data, senderId) {',
    '          calls.events += 1;',
    '          calls.event = {name: name, data: data, senderId: senderId};',
    '        },',
    '        redrawDiffered: function() { calls.differed += 1; },',
    '        resize: function() { calls.resize += 1; },',
    '        setConfig: function(config, tab) { calls.setConfig.push({config: config, tab: tab}); },',
    '        setReadyState: function(ready) { calls.readyStates.push(ready); }',
    '      };',
    '    }',
    '    var filters = {energy: [1, 2]};',
    '    var container = window.$(".container");',
    '    var panel = new OutputPanel(',
    '      "panel1",',
    '      "OutputPanelTemplate",',
    '      container,',
    '      {request_lightcurve: function() {}},',
    '      function() {},',
    '      function() { return filters; }',
    '    );',
    '    assert(container.htmlValue === panel.$html, "OutputPanel must attach cloned root to container");',
    '    assert(panel.$html.visible === true, "OutputPanel root must be shown");',
    '    assert(panel.$body === panel.$html.body, "OutputPanel body lookup drifted");',
    '    assert(panel.containsId("panel1") === true, "OutputPanel must contain its own id");',
    '    var plotA = makePlot("plotA", true);',
    '    var plotB = makePlot("plotB", false);',
    '    panel.appendPlot(plotA, true);',
    '    panel.appendPlot(plotB, false);',
    '    assert(panel.plots.length === 2, "appendPlot must avoid duplicate plot ids");',
    '    assert(panel.$body.childrenList[0] === plotA.$html, "appendPlot must append first plot html");',
    '    assert(panel.$body.childrenList[1] === plotB.$html, "appendPlot must append second plot html");',
    '    panel.appendPlot(plotA, false);',
    '    assert(panel.plots.length === 2, "appendPlot must avoid duplicate plot registry entries");',
    '    assert(plotA.calls.datasetValues === 1, "appendPlot refreshData must refresh plot data once");',
    '    assert(plotA.calls.filters === filters, "appendPlot must pass output-panel filters");',
    '    assert(plotB.calls.datasetValues === 0, "appendPlot refreshData=false must not refresh plot data");',
    '    assert(panel.containsId("plotA") === true, "containsId must include child plots");',
    '    assert(panel.getPlotById("plotB") === plotB, "getPlotById must return matching plot");',
    '    var configs = panel.getConfig();',
    '    assert(configs.length === 2, "getConfig must preserve plot count");',
    '    assert(configs[0].id === "plotA" && configs[1].id === "plotB", "getConfig order drifted");',
    '    panel.setConfig([{zoom: 1}, {zoom: 2}]);',
    '    assert(plotA.calls.setConfig[0].config.zoom === 1, "setConfig must route first config");',
    '    assert(plotB.calls.setConfig[0].config.zoom === 2, "setConfig must route second config");',
    '    assert(plotA.calls.setConfig[0].tab.$html === window.tabHtml, "setConfig must pass tab object");',
    '    panel.resize();',
    '    assert(plotA.calls.resize === 1 && plotB.calls.resize === 1, "resize must fan out to plots");',
    '    panel.setPlotsReadyState(true);',
    '    assert(plotA.calls.readyStates[0] === true, "visible plot ready state drifted");',
    '    assert(plotB.calls.readyStates.length === 0, "hidden plot ready state should not change");',
    '    panel.broadcastEvent("axis-filter", {x: [0, 1]}, "sender");',
    '    assert(plotA.calls.event.name === "axis-filter", "broadcast event name drifted");',
    '    assert(plotB.calls.event.senderId === "sender", "broadcast sender drifted");',
    '    panel.redrawAllDiffered();',
    '    assert(plotA.calls.differed === 1, "visible plot redraw drifted");',
    '    assert(plotB.calls.differed === 0, "hidden plot redraw should be skipped");',
    '    panel.onDatasetValuesChanged({manual: true});',
    '    assert(window.waitingDialog.hideCount === 1, "dataset change must hide waiting dialog");',
    '    assert(plotA.calls.datasetValues === 2, "dataset change must refresh first plot");',
    '    assert(plotB.calls.datasetValues === 1, "dataset change must refresh second plot");',
    '    assert(plotB.calls.filters.manual === true, "dataset change must forward explicit filters");',
    '    panel.enableDragDrop(false);',
    '    assert(panel.$body.sortableConfig.revert === true, "drag-drop init drifted");',
    '    assert(panel.$body.sortableOption.value === true, "drag-drop disabled option drifted");',
    '    panel.enableDragDrop(true);',
    '    assert(panel.$body.sortableOption.value === false, "drag-drop enabled option drifted");',
    '    panel.removePlotsById(["plotA"]);',
    '    assert(plotA.$html.removed === true, "removePlotsById must remove plot html");',
    '    assert(panel.getPlotById("plotA") === null, "removePlotsById must remove plot from registry");',
    '    assert(panel.plots.length === 1 && panel.plots[0] === plotB, "removePlotsById must preserve remaining plots");',
    '    window.daveElectron.send("frontend-output-panel-smoke-ok");',
    '  } catch (ex) {',
    '    console.error(ex && ex.stack ? ex.stack : String(ex));',
    '    window.daveElectron.send("frontend-output-panel-smoke-fail");',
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

  ipcMain.once('frontend-output-panel-smoke-ok', function() {
    finish(0);
  });
  ipcMain.once('frontend-output-panel-smoke-fail', function() {
    output += 'Frontend OutputPanel renderer smoke reported failure\n';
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
      '<script>' + outputPanelSource + '</script>' +
      '<script>' + rendererAssertionsScript() + '</script>' +
      '</body></html>'
    )
  );
}


app.on('ready', createSmokeWindow);

timeout = setTimeout(function() {
  output += 'Frontend OutputPanel renderer smoke timed out\n';
  finish(2);
}, 15000);
