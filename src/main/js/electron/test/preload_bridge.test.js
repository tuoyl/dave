var assert = require('assert');
var fs = require('fs');
var path = require('path');
var PreloadBridge = require('../preload_bridge');


var PRELOAD_SMOKE_MAIN_JS = path.join(__dirname, 'preload_smoke_main.js');
var FRONTEND_FILE_SELECTOR_SMOKE_MAIN_JS = path.join(__dirname, 'frontend_file_selector_renderer_smoke_main.js');
var FRONTEND_OUTPUT_PANEL_SMOKE_MAIN_JS = path.join(__dirname, 'frontend_output_panel_renderer_smoke_main.js');
var FRONTEND_PLOT_SMOKE_MAIN_JS = path.join(__dirname, 'frontend_plot_renderer_smoke_main.js');
var FRONTEND_SERVICE_SMOKE_MAIN_JS = path.join(__dirname, 'frontend_service_renderer_smoke_main.js');
var FRONTEND_SLIDER_SELECTOR_SMOKE_MAIN_JS = path.join(__dirname, 'frontend_slider_selector_renderer_smoke_main.js');


function createFakeElectron() {
  var calls = {
    clipboardText: null,
    sentEvents: [],
    exposedName: null,
    exposedApi: null,
  };
  return {
    calls: calls,
    electron: {
      clipboard: {
        writeText: function(text) {
          calls.clipboardText = text;
        },
      },
      ipcRenderer: {
        send: function(eventName) {
          calls.sentEvents.push(eventName);
        },
      },
    },
  };
}


function smokeEventNames(filePath, pattern) {
  var source = fs.readFileSync(filePath, 'utf8');
  var eventNames = {};
  var matches;

  while ((matches = pattern.exec(source)) !== null) {
    eventNames[matches[0]] = true;
  }

  return Object.keys(eventNames).sort();
}


function preloadSmokeEventNames() {
  return smokeEventNames(PRELOAD_SMOKE_MAIN_JS, /preload-smoke-[a-z-]+/g);
}


function frontendServiceSmokeEventNames() {
  return smokeEventNames(FRONTEND_SERVICE_SMOKE_MAIN_JS, /frontend-service-smoke-[a-z-]+/g);
}


function frontendFileSelectorSmokeEventNames() {
  return smokeEventNames(
    FRONTEND_FILE_SELECTOR_SMOKE_MAIN_JS,
    /frontend-file-selector-smoke-[a-z-]+/g
  );
}


function frontendPlotSmokeEventNames() {
  return smokeEventNames(FRONTEND_PLOT_SMOKE_MAIN_JS, /frontend-plot-smoke-[a-z-]+/g);
}


function frontendOutputPanelSmokeEventNames() {
  return smokeEventNames(
    FRONTEND_OUTPUT_PANEL_SMOKE_MAIN_JS,
    /frontend-output-panel-smoke-[a-z-]+/g
  );
}


function frontendSliderSelectorSmokeEventNames() {
  return smokeEventNames(
    FRONTEND_SLIDER_SELECTOR_SMOKE_MAIN_JS,
    /frontend-slider-selector-smoke-[a-z-]+/g
  );
}


function testCreateDaveElectronApi() {
  var fake = createFakeElectron();
  var api = PreloadBridge.createDaveElectronApi(fake.electron);

  api.copyToClipboard('abc');
  api.send('onBrowserReady');

  assert.strictEqual(fake.calls.clipboardText, 'abc');
  assert.deepStrictEqual(fake.calls.sentEvents, ['onBrowserReady']);
}


function testAllowedIpcEventsIncludeRendererEvents() {
  [
    'connectedToServer',
    'disableLogError',
    'enableLogError',
    'onBrowserReady',
    'relaunchServer',
  ].forEach(function(eventName) {
    assert.strictEqual(PreloadBridge.isAllowedIpcEvent(eventName), true);
  });
}


function testAllowedIpcEventsIncludePreloadSmokeEvents() {
  [
    'preload-smoke-fail-missing-bridge',
    'preload-smoke-fail-require-available',
    'preload-smoke-ok',
  ].forEach(function(eventName) {
    assert.strictEqual(PreloadBridge.isAllowedIpcEvent(eventName), true);
  });
}


function testPreloadSmokeEventsMatchBridgeAllowlist() {
  preloadSmokeEventNames().forEach(function(eventName) {
    assert.strictEqual(
      PreloadBridge.isAllowedIpcEvent(eventName),
      true,
      eventName + ' must be allowed by preload bridge'
    );
  });
}


function testFrontendServiceSmokeEventsMatchBridgeAllowlist() {
  frontendServiceSmokeEventNames().forEach(function(eventName) {
    assert.strictEqual(
      PreloadBridge.isAllowedIpcEvent(eventName),
      true,
      eventName + ' must be allowed by preload bridge'
    );
  });
}


function testFrontendFileSelectorSmokeEventsMatchBridgeAllowlist() {
  frontendFileSelectorSmokeEventNames().forEach(function(eventName) {
    assert.strictEqual(
      PreloadBridge.isAllowedIpcEvent(eventName),
      true,
      eventName + ' must be allowed by preload bridge'
    );
  });
}


function testFrontendPlotSmokeEventsMatchBridgeAllowlist() {
  frontendPlotSmokeEventNames().forEach(function(eventName) {
    assert.strictEqual(
      PreloadBridge.isAllowedIpcEvent(eventName),
      true,
      eventName + ' must be allowed by preload bridge'
    );
  });
}


function testFrontendOutputPanelSmokeEventsMatchBridgeAllowlist() {
  frontendOutputPanelSmokeEventNames().forEach(function(eventName) {
    assert.strictEqual(
      PreloadBridge.isAllowedIpcEvent(eventName),
      true,
      eventName + ' must be allowed by preload bridge'
    );
  });
}


function testFrontendSliderSelectorSmokeEventsMatchBridgeAllowlist() {
  frontendSliderSelectorSmokeEventNames().forEach(function(eventName) {
    assert.strictEqual(
      PreloadBridge.isAllowedIpcEvent(eventName),
      true,
      eventName + ' must be allowed by preload bridge'
    );
  });
}


function testRejectsUnsupportedIpcEvent() {
  var fake = createFakeElectron();
  var api = PreloadBridge.createDaveElectronApi(fake.electron);

  assert.throws(function() {
    api.send('arbitraryEvent');
  }, /Unsupported Electron IPC event/);
  assert.deepStrictEqual(fake.calls.sentEvents, []);
}


function testInstallFallsBackToWindowApi() {
  var fake = createFakeElectron();
  var targetWindow = {};
  var api = PreloadBridge.installDaveElectronApi(targetWindow, fake.electron);

  assert.strictEqual(targetWindow.daveElectron, api);
  assert.strictEqual(typeof targetWindow.daveElectron.copyToClipboard, 'function');
  assert.strictEqual(typeof targetWindow.daveElectron.send, 'function');
}


function testInstallUsesContextBridgeWhenAvailable() {
  var fake = createFakeElectron();
  var targetWindow = {};
  fake.electron.contextBridge = {
    exposeInMainWorld: function(name, api) {
      fake.calls.exposedName = name;
      fake.calls.exposedApi = api;
    },
  };

  var api = PreloadBridge.installDaveElectronApi(targetWindow, fake.electron);

  assert.strictEqual(targetWindow.daveElectron, undefined);
  assert.strictEqual(fake.calls.exposedName, 'daveElectron');
  assert.strictEqual(fake.calls.exposedApi, api);
}


testCreateDaveElectronApi();
testAllowedIpcEventsIncludeRendererEvents();
testAllowedIpcEventsIncludePreloadSmokeEvents();
testPreloadSmokeEventsMatchBridgeAllowlist();
testFrontendServiceSmokeEventsMatchBridgeAllowlist();
testFrontendFileSelectorSmokeEventsMatchBridgeAllowlist();
testFrontendPlotSmokeEventsMatchBridgeAllowlist();
testFrontendOutputPanelSmokeEventsMatchBridgeAllowlist();
testFrontendSliderSelectorSmokeEventsMatchBridgeAllowlist();
testRejectsUnsupportedIpcEvent();
testInstallFallsBackToWindowApi();
testInstallUsesContextBridgeWhenAvailable();

console.log('preload_bridge tests passed');
