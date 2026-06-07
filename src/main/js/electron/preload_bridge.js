function createDaveElectronApi(electron) {
  return {
    copyToClipboard: function(text) {
      electron.clipboard.writeText(text);
    },
    send: function(eventName) {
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
  createDaveElectronApi: createDaveElectronApi,
  installDaveElectronApi: installDaveElectronApi,
};
