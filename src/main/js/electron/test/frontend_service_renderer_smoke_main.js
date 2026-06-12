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
var servicePath = path.join(__dirname, '..', '..', '..', 'resources', 'static', 'scripts', 'service.js');
var serviceSource = fs.readFileSync(servicePath, 'utf8').replace(/<\/script/gi, '<\\/script');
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


function rendererAssertionsScript() {
  return [
    '(function() {',
    '  try {',
    '    var ajaxCalls = [];',
    '    var getCalls = [];',
    '    var eventSources = [];',
    '    var uploadProgressListeners = [];',
    '    function assert(condition, message) {',
    '      if (!condition) {',
    '        throw new Error(message);',
    '      }',
    '    }',
    '    window.isNull = function(value) { return value === null || value === undefined; };',
    '    window.log = function() {};',
    '    window.EventSource = function(url) { this.url = url; eventSources.push(this); };',
    '    window.$ = {',
    '      ajax: function(options) { ajaxCalls.push(options); return {abort: function() {}}; },',
    '      ajaxSettings: {',
    '        xhr: function() {',
    '          return {',
    '            upload: {',
    '              addEventListener: function(eventName, callback, useCapture) {',
    '                uploadProgressListeners.push({eventName: eventName, callback: callback, useCapture: useCapture});',
    '              }',
    '            }',
    '          };',
    '        }',
    '      },',
    '      get: function(url, data) {',
    '        var call = {url: url, data: data, doneCallback: null, failCallback: null};',
    '        getCalls.push(call);',
    '        return {',
    '          done: function(callback) { call.doneCallback = callback; return this; },',
    '          fail: function(callback) { call.failCallback = callback; return this; }',
    '        };',
    '      }',
    '    };',
    '    var service = new Service("http://renderer.test");',
    '    function success() {}',
    '    function error() {}',
    '    service.make_ajax_call("get_lightcurve", {dt: 1}, success, error);',
    '    assert(ajaxCalls.length === 1, "make_ajax_call must use $.ajax");',
    '    assert(ajaxCalls[0].url === "http://renderer.test/get_lightcurve", "make_ajax_call URL drifted");',
    '    assert(ajaxCalls[0].success === success, "make_ajax_call success callback drifted");',
    '    assert(ajaxCalls[0].error === error, "make_ajax_call error callback drifted");',
    '    service.upload_form_data(success, success, error, {form: true});',
    '    ajaxCalls[1].xhr();',
    '    assert(ajaxCalls[1].url === "http://renderer.test/upload", "upload URL drifted");',
    '    assert(uploadProgressListeners.length === 1, "upload progress listener missing");',
    '    service.get_dataset_header("obs.evt", success);',
    '    assert(getCalls[0].url === "http://renderer.test/get_dataset_header", "header URL drifted");',
    '    assert(getCalls[0].doneCallback === success, "header success callback drifted");',
    '    assert(getCalls[0].failCallback === success, "header failure callback drifted");',
    '    service.subscribe_to_server_messages(function(message) {',
    '      assert(message === "server-ready", "SSE payload drifted");',
    '    });',
    '    eventSources[0].onmessage({data: "server-ready"});',
    '    window.daveElectron.send("frontend-service-smoke-ok");',
    '  } catch (ex) {',
    '    console.error(ex && ex.stack ? ex.stack : String(ex));',
    '    window.daveElectron.send("frontend-service-smoke-fail");',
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

  ipcMain.once('frontend-service-smoke-ok', function() {
    finish(0);
  });
  ipcMain.once('frontend-service-smoke-fail', function() {
    output += 'Frontend Service renderer smoke reported failure\n';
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
      '<script>' + serviceSource + '</script>' +
      '<script>' + rendererAssertionsScript() + '</script>' +
      '</body></html>'
    )
  );
}


app.on('ready', createSmokeWindow);

timeout = setTimeout(function() {
  output += 'Frontend Service renderer smoke timed out\n';
  finish(2);
}, 15000);
