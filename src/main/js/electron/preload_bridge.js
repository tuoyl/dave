var ALLOWED_IPC_EVENTS = [
  'connectedToServer',
  'disableLogError',
  'enableLogError',
  'frontend-file-selector-smoke-fail',
  'frontend-file-selector-smoke-ok',
  'frontend-output-panel-smoke-fail',
  'frontend-output-panel-smoke-ok',
  'frontend-plot-smoke-fail',
  'frontend-plot-smoke-ok',
  'frontend-service-smoke-fail',
  'frontend-service-smoke-ok',
  'frontend-slider-selector-smoke-fail',
  'frontend-slider-selector-smoke-ok',
  'onBrowserReady',
  'preload-smoke-fail-missing-bridge',
  'preload-smoke-fail-require-available',
  'preload-smoke-ok',
  'relaunchServer',
];


function isAllowedIpcEvent(eventName) {
  return ALLOWED_IPC_EVENTS.indexOf(eventName) !== -1;
}


function createDaveElectronApi(electron) {
  return {
    copyToClipboard: function(text) {
      electron.clipboard.writeText(text);
    },
    send: function(eventName) {
      if (!isAllowedIpcEvent(eventName)) {
        throw new Error('Unsupported Electron IPC event: ' + eventName);
      }
      electron.ipcRenderer.send(eventName);
    },
  };
}


function installDaveElectronApi(targetWindow, electron) {
  var api = createDaveElectronApi(electron);
  if (electron.contextBridge && electron.contextBridge.exposeInMainWorld) {
    electron.contextBridge.exposeInMainWorld('daveElectron', api);
  } else {
    targetWindow.daveElectron = api;
  }
  return api;
}


module.exports = {
  ALLOWED_IPC_EVENTS: ALLOWED_IPC_EVENTS,
  createDaveElectronApi: createDaveElectronApi,
  installDaveElectronApi: installDaveElectronApi,
  isAllowedIpcEvent: isAllowedIpcEvent,
};
