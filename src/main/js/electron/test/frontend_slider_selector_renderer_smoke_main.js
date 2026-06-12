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
var htmlControlsSource = fs.readFileSync(path.join(scriptRoot, 'htmlControls.js'), 'utf8').replace(/<\/script/gi, '<\\/script');
var sliderSelectorSource = fs.readFileSync(
  path.join(scriptRoot, 'selectors', 'sliderSelector.js'),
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
    '    this.events = {};',
    '    this.visible = true;',
    '    this.value = "";',
    '    this.sliderState = {values: [], options: {}};',
    '  }',
    '  JQueryElement.prototype.find = function(selector) {',
    '    if (!this.findResults) { this.findResults = {}; }',
    '    if (!this.findResults[selector]) {',
    '      this.findResults[selector] = new JQueryElement(selector);',
    '    }',
    '    return this.findResults[selector];',
    '  };',
    '  JQueryElement.prototype.append = function(value) { this.childrenList.push(value); return this; };',
    '  JQueryElement.prototype.remove = function() { this.removed = true; return this; };',
    '  JQueryElement.prototype.show = function() { this.visible = true; return this; };',
    '  JQueryElement.prototype.hide = function() { this.visible = false; return this; };',
    '  JQueryElement.prototype.fadeIn = function() { this.visible = true; return this; };',
    '  JQueryElement.prototype.fadeOut = function() { this.visible = false; return this; };',
    '  JQueryElement.prototype.parent = function() {',
    '    if (!this.parentElement) { this.parentElement = new JQueryElement(this.selector + ":parent"); }',
    '    return this.parentElement;',
    '  };',
    '  JQueryElement.prototype.on = function(eventName, callback) { this.events[eventName] = callback; return this; };',
    '  JQueryElement.prototype.click = function(callback) { this.events.click = callback; return this; };',
    '  JQueryElement.prototype.val = function(value) {',
    '    if (arguments.length === 0) { return String(this.value); }',
    '    this.value = value;',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.addClass = function(className) { this.classes[className] = true; return this; };',
    '  JQueryElement.prototype.removeClass = function(className) { delete this.classes[className]; return this; };',
    '  JQueryElement.prototype.hasClass = function(className) { return Boolean(this.classes[className]); };',
    '  JQueryElement.prototype.switchClass = function(fromClass, toClass) {',
    '    delete this.classes[fromClass];',
    '    this.classes[toClass] = true;',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.slider = function(action, optionName, value) {',
    '    if (typeof action === "object") {',
    '      this.sliderState.config = action;',
    '      this.sliderState.values = action.values.slice();',
    '      this.sliderState.options.step = action.step;',
    '      return this;',
    '    }',
    '    if (action === "values") {',
    '      this.sliderState.values[optionName] = value;',
    '      return this;',
    '    }',
    '    if (action === "option") {',
    '      this.sliderState.options[optionName] = value;',
    '      return this;',
    '    }',
    '    throw new Error("Unsupported slider action: " + action);',
    '  };',
    '  window.$ = function(selector) { return new JQueryElement(selector); };',
    '  window.jQuery = window.$;',
    '  window.jQuery.isNumeric = function(value) { return !isNaN(parseFloat(value)) && isFinite(value); };',
    '  window.gaTracker = {sendEvent: function() {}};',
    '  window.logMessages = [];',
    '  window.log = function(message) { window.logMessages.push(message); };',
    '  window.logInfo = window.log;',
    '  window.logErr = window.log;',
    '  window.getTabForSelector = function(id) { return window.tabs[id] || null; };',
    '  window.tabs = {};',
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
    '    var changes = [];',
    '    var selectors = [];',
    '    var filterData = {table: "EVENTS", column: "TIME", source: null};',
    '    var selector = new sliderSelector(',
    '      "time.filter",',
    '      "Time",',
    '      filterData,',
    '      0,',
    '      10,',
    '      function(changed) { changes.push(changed.id + ":" + changed.fromValue + "-" + changed.toValue); },',
    '      selectors,',
    '      null,',
    '      2,',
    '      0.25',
    '    );',
    '    assert(selector.id === "timefilter", "selector id sanitization drifted");',
    '    assert(selectors.timefilter === selector, "selector registry add drifted");',
    '    assert(selector.container.visible === false, "selector must start collapsed");',
    '    assert(selector.slider.sliderState.config.min === 0, "slider min drifted");',
    '    assert(selector.slider.sliderState.config.max === 10, "slider max drifted");',
    '    assert(selector.slider.sliderState.options.step === 0.25, "fixed step drifted");',
    '    selector.setValues(8.1, 3.2);',
    '    assert(selector.fromValue === 3 && selector.toValue === 8.25, "setValues must swap, snap, and round");',
    '    assert(selector.fromInput.val() === "3", "from input value drifted");',
    '    assert(selector.toInput.val() === "8.25", "to input value drifted");',
    '    assert(selector.slider.sliderState.values[0] === 3, "slider lower value drifted");',
    '    assert(selector.slider.sliderState.values[1] === 8.25, "slider upper value drifted");',
    '    assert(selector.getFilter() === null, "disabled selector must not emit a filter");',
    '    selector.multiplier = 2;',
    '    selector.setEnabled(true);',
    '    assert(selector.enabled === true && selector.container.visible === true, "setEnabled(true) visibility drifted");',
    '    assert(selector.switchBox.classes["fa-minus-square"] === true, "enabled switch class drifted");',
    '    var activeFilter = selector.getFilter();',
    '    assert(activeFilter.from === 6 && activeFilter.to === 16.5, "getFilter multiplier drifted");',
    '    assert(activeFilter.table === "EVENTS" && activeFilter.column === "TIME", "getFilter identity drifted");',
    '    selector.setEnabled(false);',
    '    assert(selector.fromValue === 0 && selector.toValue === 10, "disable must reset disableable selector range");',
    '    assert(selector.container.visible === false, "setEnabled(false) visibility drifted");',
    '    selector.setFilter({table: "EVENTS", column: "TIME", from: 1.2, to: 2.2});',
    '    assert(selector.enabled === true, "setFilter must enable matching selector");',
    '    assert(selector.fromValue === 1 && selector.toValue === 2.25, "setFilter value drifted");',
    '    var beforeApplyChanges = changes.length;',
    '    selector.applyFilter({table: "EVENTS", column: "TIME", from: 1.5, to: 2.0});',
    '    assert(changes.length === beforeApplyChanges + 1, "applyFilter must notify when range narrows");',
    '    assert(selector.fromValue === 1.5 && selector.toValue === 2, "applyFilter range drifted");',
    '    assert(sliderSelectors_getFilters(selectors).length === 1, "static getFilters drifted");',
    '    sliderSelectors_setFilters([], selectors);',
    '    assert(selector.enabled === false, "static setFilters must disable missing optional selector");',
    '    var sourceSelector = new sliderSelector(',
    '      "energy",',
    '      "Energy",',
    '      {table: "EVENTS", column: "E", source: "evt", replaceColumn: "PI"},',
    '      0,',
    '      20,',
    '      function(changed) { changes.push(changed.id); },',
    '      selectors,',
    '      null,',
    '      1',
    '    );',
    '    sliderSelectors_setFiltersEnabled(selectors, "evt", "PI");',
    '    assert(sourceSelector.enabled === true, "source selector enablement drifted");',
    '    sliderSelectors_setFiltersEnabled(selectors, "evt", "PHA");',
    '    assert(sourceSelector.enabled === false, "source selector disablement drifted");',
    '    assert(sliderSelectors_getSelector(selectors, "energy") === sourceSelector, "static getSelector drifted");',
    '    assert(sliderSelectors_getSelectors(selectors, "evt", "PI")[0] === sourceSelector, "static getSelectors drifted");',
    '    var removed = sliderSelectors_removeSelector(selectors, sourceSelector);',
    '    assert(removed.energy === undefined, "static removeSelector must drop selector");',
    '    assert(removed.timefilter === selector, "static removeSelector must preserve other selectors");',
    '    window.daveElectron.send("frontend-slider-selector-smoke-ok");',
    '  } catch (ex) {',
    '    console.error(ex && ex.stack ? ex.stack : String(ex));',
    '    window.daveElectron.send("frontend-slider-selector-smoke-fail");',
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

  ipcMain.once('frontend-slider-selector-smoke-ok', function() {
    finish(0);
  });
  ipcMain.once('frontend-slider-selector-smoke-fail', function() {
    output += 'Frontend sliderSelector renderer smoke reported failure\n';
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
      '<script>' + htmlControlsSource + '</script>' +
      '<script>' + sliderSelectorSource + '</script>' +
      '<script>' + rendererAssertionsScript() + '</script>' +
      '</body></html>'
    )
  );
}


app.on('ready', createSmokeWindow);

timeout = setTimeout(function() {
  output += 'Frontend sliderSelector renderer smoke timed out\n';
  finish(2);
}, 15000);
