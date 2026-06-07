var electron = require('electron');


window.daveElectron = {
  copyToClipboard: function(text) {
    electron.clipboard.writeText(text);
  },
  send: function(eventName) {
    electron.ipcRenderer.send(eventName);
  },
};
