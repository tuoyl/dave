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
var fileSelectorSource = fs.readFileSync(
  path.join(scriptRoot, 'selectors', 'fileSelector.js'),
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
    '    this.attrs = {};',
    '    this.classes = {};',
    '    this.events = {};',
    '    this.visible = true;',
    '    this.value = "";',
    '    this.htmlValue = "";',
    '    this.textValue = "";',
    '    this[0] = {selector: selector};',
    '    this.length = 1;',
    '  }',
    '  JQueryElement.prototype.find = function(selector) {',
    '    if (!this.findResults) { this.findResults = {}; }',
    '    if (!this.findResults[selector]) {',
    '      this.findResults[selector] = new JQueryElement(selector);',
    '    }',
    '    return this.findResults[selector];',
    '  };',
    '  JQueryElement.prototype.append = function(value) { this.childrenList.push(value); this.htmlValue += value; return this; };',
    '  JQueryElement.prototype.remove = function() { this.removed = true; return this; };',
    '  JQueryElement.prototype.show = function() { this.visible = true; return this; };',
    '  JQueryElement.prototype.hide = function() { this.visible = false; return this; };',
    '  JQueryElement.prototype.focus = function() { this.focused = true; return this; };',
    '  JQueryElement.prototype.click = function(callback) {',
    '    if (typeof callback === "function") { this.events.click = callback; }',
    '    else if (this.events.click) { this.events.click({target: this}); }',
    '    this.clicked = true;',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.on = function(eventName, callback) { this.events[eventName] = callback; return this; };',
    '  JQueryElement.prototype.val = function(value) {',
    '    if (arguments.length === 0) { return String(this.value); }',
    '    this.value = value;',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.html = function(value) {',
    '    if (arguments.length === 0) { return this.htmlValue; }',
    '    this.htmlValue = value;',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.text = function(value) {',
    '    if (arguments.length === 0) { return this.textValue; }',
    '    this.textValue = value;',
    '    return this;',
    '  };',
    '  JQueryElement.prototype.attr = function(name, value) { this.attrs[name] = value; return this; };',
    '  JQueryElement.prototype.removeAttr = function(name) { delete this.attrs[name]; return this; };',
    '  JQueryElement.prototype.addClass = function(className) { this.classes[className] = true; return this; };',
    '  JQueryElement.prototype.removeClass = function(className) { delete this.classes[className]; return this; };',
    '  window.$ = function(selector) { return new JQueryElement(selector); };',
    '  window.jQuery = window.$;',
    '  window.$.each = function(items, callback) {',
    '    for (var i = 0; i < items.length; i += 1) { callback(i, items[i]); }',
    '  };',
    '  window.jQuery.map = function(items, callback) {',
    '    var mapped = [];',
    '    for (var i = 0; i < items.length; i += 1) { mapped.push(callback(items[i], i)); }',
    '    return mapped;',
    '  };',
    '  window.jQuery.isNumeric = function(value) { return !isNaN(parseFloat(value)) && isFinite(value); };',
    '  window.FormData = function(form) { this.form = form; };',
    '  window.FileReader = function() { window.lastFileReader = this; };',
    '  window.FileReader.prototype.readAsText = function(file) {',
    '    this.file = file;',
    '    this.result = file.contents;',
    '    if (this.onload) { this.onload(); }',
    '  };',
    '  window.gaTracker = {events: [], sendEvent: function() { this.events.push(Array.prototype.slice.call(arguments)); }};',
    '  window.waitingDialog = {',
    '    hidden: 0,',
    '    hiddenProgress: 0,',
    '    progress: [],',
    '    shown: [],',
    '    hide: function() { this.hidden += 1; },',
    '    hideProgress: function() { this.hiddenProgress += 1; },',
    '    setProgress: function(value) { this.progress.push(value); },',
    '    show: function(message) { this.shown.push(message); }',
    '  };',
    '  window.errors = [];',
    '  window.showError = function(message) { window.errors.push(message || ""); };',
    '  window.logMessages = [];',
    '  window.log = function(message) { window.logMessages.push(message); };',
    '  window.logDebug = window.log;',
    '  window.logErr = window.log;',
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
    '    function triggerInput(selector, files, value) {',
    '      selector.$input.events.change.call({files: files, value: value || ""}, {target: selector.$input});',
    '    }',
    '    var changed = [];',
    '    var uploads = [];',
    '    var selector = new fileSelector(',
    '      "src.file",',
    '      "Source File",',
    '      "SRC",',
    '      function(done, progress, error, formData) {',
    '        uploads.push(formData);',
    '        done(JSON.stringify(["/server/uploaded.evt"]));',
    '      },',
    '      function(files, key) { changed.push({files: files, key: key}); }',
    '    );',
    '    assert(selector.id === "srcfile", "selector id sanitization drifted");',
    '    assert(selector.$input.visible === false, "file input must start hidden");',
    '    assert(selector.btnChoose.visible === true, "choose button initial visibility drifted");',
    '    assert(selector.btnChange.visible === false, "change button initial visibility drifted");',
    '    assert(getFilename("/tmp/data/source.evt") === "source.evt", "Unix filename parsing drifted");',
    '    assert(getFilename("C:\\\\data\\\\source.evt") === "source.evt", "Windows filename parsing drifted");',
    '    selector.onUploadSuccess(["/data/source.evt", "/data/background.evt"]);',
    '    assert(selector.$html.find(".fileName").htmlValue === "source.evt,</br>background.evt", "upload filename rendering drifted");',
    '    assert(selector.btnChoose.visible === false && selector.btnChange.visible === true, "uploaded button visibility drifted");',
    '    selector.setMultiFileEnabled(true);',
    '    assert(selector.multiFileEnabled === true, "multi-file flag drifted");',
    '    assert(selector.$html.find("h3").textValue === "Source Files", "multi-file title drifted");',
    '    assert(selector.btnChoose.htmlValue.indexOf("Choose files") !== -1, "multi-file button text drifted");',
    '    assert(selector.$input.attrs.multiple === "", "multi-file input attr drifted");',
    '    selector.setMultiFileEnabled(false);',
    '    assert(selector.$html.find("h3").textValue === "Source File", "single-file title drifted");',
    '    assert(selector.$input.attrs.multiple === undefined, "single-file input attr drifted");',
    '    selector.disable("Missing RMF");',
    '    assert(selector.$html.find("label").htmlValue.indexOf("Missing RMF") !== -1, "disable warning text drifted");',
    '    assert(selector.btnChoose.visible === false && selector.btnChange.visible === false, "disable button visibility drifted");',
    '    selector.disable("");',
    '    assert(selector.btnChoose.visible === true, "empty disable message must re-enable choose button");',
    '    selector.showInfoText("Use calibrated events", true);',
    '    assert(selector.$html.find("label").htmlValue.indexOf("Use calibrated events") !== -1, "info text drifted");',
    '    selector.onUploadProgress({lengthComputable: true, loaded: 25, total: 100});',
    '    assert(window.waitingDialog.progress[0] === 25, "upload progress drifted");',
    '    triggerInput(selector, [{path: "/local/source.evt", type: "application/fits"}], "C:\\\\fake\\\\source.evt");',
    '    assert(window.waitingDialog.shown[0] === "Uploading file: source.evt", "single-file waiting message drifted");',
    '    assert(changed[0].key === "SRC" && changed[0].files[0] === "/local/source.evt", "local single-file callback drifted");',
    '    selector.setMultiFileEnabled(false);',
    '    triggerInput(selector, [',
    '      {path: "/local/a.evt", type: "application/fits"},',
    '      {path: "/local/b.evt", type: "application/fits"}',
    '    ], "");',
    '    assert(window.errors.indexOf("Multi file not supported") !== -1, "disabled multi-file error drifted");',
    '    selector.setMultiFileEnabled(true);',
    '    triggerInput(selector, [{path: "/tmp/bulk.txt", type: "text/plain", contents: "# comment\\n/a.evt\\n\\n/b.evt\\n"}], "bulk.txt");',
    '    assert(changed[1].files[0] === "/a.evt" && changed[1].files[1] === "/b.evt", "bulk file path parsing drifted");',
    '    triggerInput(selector, [',
    '      {path: "/tmp/bulk.txt", type: "text/plain", contents: "/a.evt\\n"},',
    '      {path: "/local/a.evt", type: "application/fits"}',
    '    ], "bulk.txt");',
    '    assert(window.errors.indexOf("Bulk file must be selected alone, not with other files") !== -1, "mixed bulk-file error drifted");',
    '    window.CONFIG.IS_LOCAL_SERVER = false;',
    '    triggerInput(selector, [{path: null, type: "application/fits"}], "remote.evt");',
    '    assert(uploads.length === 1, "remote upload path must use upload function");',
    '    assert(changed[2].files[0] === "/server/uploaded.evt", "remote upload callback drifted");',
    '    window.CONFIG.IS_LOCAL_SERVER = true;',
    '    var background = new fileSelector("background.file", "Background File", "BCK", function() {}, function(files, key) { changed.push({files: files, key: key}); });',
    '    triggerInput(background, [], "");',
    '    assert(changed[3].key === "BCK" && changed[3].files.length === 0, "empty non-SRC selection reset drifted");',
    '    background.onUploadError({message: "bad"});',
    '    assert(window.waitingDialog.hidden > 0, "upload error must hide waiting dialog");',
    '    assert(background.$input.val() === "", "upload error must clear input");',
    '    window.daveElectron.send("frontend-file-selector-smoke-ok");',
    '  } catch (ex) {',
    '    console.error(ex && ex.stack ? ex.stack : String(ex));',
    '    window.daveElectron.send("frontend-file-selector-smoke-fail");',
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

  ipcMain.once('frontend-file-selector-smoke-ok', function() {
    finish(0);
  });
  ipcMain.once('frontend-file-selector-smoke-fail', function() {
    output += 'Frontend fileSelector renderer smoke reported failure\n';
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
      '<script>' + fileSelectorSource + '</script>' +
      '<script>' + rendererAssertionsScript() + '</script>' +
      '</body></html>'
    )
  );
}


app.on('ready', createSmokeWindow);

timeout = setTimeout(function() {
  output += 'Frontend fileSelector renderer smoke timed out\n';
  finish(2);
}, 15000);
