var assert = require('assert');
var PreloadBridge = require('../preload_bridge');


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
testRejectsUnsupportedIpcEvent();
testInstallFallsBackToWindowApi();
testInstallUsesContextBridgeWhenAvailable();

console.log('preload_bridge tests passed');
