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
    '    var expectedPublicServiceMethods = [',
    '      "append_file_to_dataset",',
    '      "apply_rmf_file_to_dataset",',
    '      "clear_cache",',
    '      "get_dataset_header",',
    '      "get_dataset_schema",',
    '      "make_ajax_call",',
    '      "request_bootstrap_results",',
    '      "request_bulk_analisys",',
    '      "request_covariance_spectrum",',
    '      "request_cross_spectrum",',
    '      "request_divided_lightcurve_ds",',
    '      "request_divided_lightcurves_from_colors",',
    '      "request_dynamical_spectrum",',
    '      "request_fit_lomb_scargle_result",',
    '      "request_fit_powerspectrum_result",',
    '      "request_intermediate_files",',
    '      "request_joined_lightcurves",',
    '      "request_lightcurve",',
    '      "request_lomb_scargle_results",',
    '      "request_phase_lag_spectrum",',
    '      "request_phaseogram",',
    '      "request_plot_data",',
    '      "request_plot_data_from_models",',
    '      "request_power_density_spectrum",',
    '      "request_pulse_search",',
    '      "request_rms_spectrum",',
    '      "request_rms_vs_countrate",',
    '      "set_config",',
    '      "subscribe_to_server_messages",',
    '      "upload_form_data"',
    '    ].sort();',
    '    function getPublicServiceMethods(service) {',
    '      return Object.keys(service).filter(function(name) {',
    '        return typeof service[name] === "function";',
    '      }).sort();',
    '    }',
    '    function assertAjaxJsonCall(call, endpoint, payload) {',
    '      assert(call.type === "POST", endpoint + " must use POST");',
    '      assert(call.url === "http://renderer.test/" + endpoint, endpoint + " URL drifted");',
    '      assert(call.contentType === "application/json;charset=UTF-8", endpoint + " content type drifted");',
    '      assert(JSON.stringify(JSON.parse(call.data)) === JSON.stringify(payload), endpoint + " payload drifted");',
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
    '    assert(',
    '      JSON.stringify(getPublicServiceMethods(service)) === JSON.stringify(expectedPublicServiceMethods),',
    '      "Service public method runtime contract drifted"',
    '    );',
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
    '    var schemaParams = {selected: "spectrum"};',
    '    var seenSchemaParams = null;',
    '    service.get_dataset_schema("obs.evt", function(response, params) { seenSchemaParams = params; }, error, schemaParams);',
    '    assert(getCalls[0].url === "http://renderer.test/get_dataset_schema", "schema URL drifted");',
    '    assert(getCalls[0].data.filename === "obs.evt", "schema filename drifted");',
    '    assert(getCalls[0].failCallback === error, "schema error callback drifted");',
    '    getCalls[0].doneCallback({columns: ["TIME"]});',
    '    assert(seenSchemaParams === schemaParams, "schema params forwarding drifted");',
    '    service.get_dataset_header("obs.evt", success);',
    '    assert(getCalls[1].url === "http://renderer.test/get_dataset_header", "header URL drifted");',
    '    assert(getCalls[1].doneCallback === success, "header success callback drifted");',
    '    assert(getCalls[1].failCallback === success, "header failure callback drifted");',
    '    var appendParams = {appendIndex: 2};',
    '    var seenAppendParams = null;',
    '    service.append_file_to_dataset("first.evt", "next.evt", function(response, params) { seenAppendParams = params; }, error, appendParams);',
    '    assert(ajaxCalls[2].error === error, "append error callback drifted");',
    '    ajaxCalls[2].success({ok: true});',
    '    assert(seenAppendParams === appendParams, "append params forwarding drifted");',
    '    assertAjaxJsonCall(ajaxCalls[2], "append_file_to_dataset", {filename: "first.evt", nextfile: "next.evt"});',
    '    service.apply_rmf_file_to_dataset("obs.evt", "cal.rmf", "PI", success);',
    '    assert(getCalls[2].url === "http://renderer.test/apply_rmf_file_to_dataset", "RMF URL drifted");',
    '    assert(getCalls[2].data.filename === "obs.evt", "RMF filename drifted");',
    '    assert(getCalls[2].data.rmf_filename === "cal.rmf", "RMF file drifted");',
    '    assert(getCalls[2].data.column === "PI", "RMF column drifted");',
    '    assert(getCalls[2].doneCallback === success, "RMF success callback drifted");',
    '    assert(getCalls[2].failCallback === success, "RMF failure callback drifted");',
    '    var payload = {filename: "obs.evt", dt: 1.5, nested: {keep: "value"}};',
    '    var wrapperCases = [',
    '      ["request_plot_data", "get_plot_data", payload],',
    '      ["request_lightcurve", "get_lightcurve", payload],',
    '      ["request_divided_lightcurves_from_colors", "get_divided_lightcurves_from_colors", payload],',
    '      ["request_joined_lightcurves", "get_joined_lightcurves", payload],',
    '      ["request_divided_lightcurve_ds", "get_divided_lightcurve_ds", payload],',
    '      ["request_power_density_spectrum", "get_power_density_spectrum", payload],',
    '      ["request_dynamical_spectrum", "get_dynamical_spectrum", payload],',
    '      ["request_cross_spectrum", "get_cross_spectrum", payload],',
    '      ["request_covariance_spectrum", "get_covariance_spectrum", payload],',
    '      ["request_phase_lag_spectrum", "get_phase_lag_spectrum", payload],',
    '      ["request_rms_spectrum", "get_rms_spectrum", payload],',
    '      ["request_rms_vs_countrate", "get_rms_vs_countrate", payload],',
    '      ["request_plot_data_from_models", "get_plot_data_from_models", payload],',
    '      ["request_fit_powerspectrum_result", "get_fit_powerspectrum_result", payload],',
    '      ["request_bootstrap_results", "get_bootstrap_results", payload],',
    '      ["request_bulk_analisys", "bulk_analisys", payload],',
    '      ["request_lomb_scargle_results", "get_lomb_scargle_results", payload],',
    '      ["request_fit_lomb_scargle_result", "get_fit_lomb_scargle_result", payload],',
    '      ["request_pulse_search", "get_pulse_search", payload],',
    '      ["request_phaseogram", "get_phaseogram", payload]',
    '    ];',
    '    wrapperCases.forEach(function(testCase) {',
    '      var result = service[testCase[0]](testCase[2], success);',
    '      assert(typeof result.abort === "function", testCase[0] + " must return ajax handle");',
    '      assert(ajaxCalls[ajaxCalls.length - 1].success === success, testCase[0] + " callback drifted");',
    '      assertAjaxJsonCall(ajaxCalls[ajaxCalls.length - 1], testCase[1], testCase[2]);',
    '    });',
    '    var files = ["plot-a.json", "plot-b.json"];',
    '    service.request_intermediate_files(files, success);',
    '    assertAjaxJsonCall(ajaxCalls[ajaxCalls.length - 1], "get_intermediate_files", {filepaths: files});',
    '    var configPayload = {display: {theme: "legacy"}};',
    '    service.set_config(configPayload, success);',
    '    assertAjaxJsonCall(ajaxCalls[ajaxCalls.length - 1], "set_config", configPayload);',
    '    service.clear_cache(success);',
    '    assertAjaxJsonCall(ajaxCalls[ajaxCalls.length - 1], "clear_cache", null);',
    '    service.subscribe_to_server_messages(function(message) {',
    '      assert(message === "server-ready", "SSE payload drifted");',
    '    });',
    '    assert(eventSources[0].url === "http://renderer.test/subscribe", "SSE URL drifted");',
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
